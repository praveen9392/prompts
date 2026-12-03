"""Shakthi MCP Server.

Exposes reusable engineering, architecture, QA, UX, UI, documentation, and MAO
skills as MCP Tools, Prompts, and Resources over Streamable HTTP (/mcp) and
backwards-compatible SSE (/sse).
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from mcp.server.mcpserver import MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

try:
    from mcp_server.ui import render_home_page
except ImportError:
    from ui import render_home_page

# Root directory containing the skills categories
REPO_ROOT = Path(__file__).resolve().parent.parent

EXCLUDED_DIRS = {
    "mcp_server",
    ".git",
    ".gemini",
    ".github",
    ".venv",
    "__pycache__",
    "node_modules",
}

mcp = MCPServer(
    name="shakthi-mcp",
    version="1.0.0",
    description="Central MCP Hub for Architecture, Engineering, QA, UX, Docs, and MAO skills.",
)


def _parse_skill_metadata(skill_md_path: Path) -> Dict[str, str]:
    """Extract name and description from YAML frontmatter if present, else fallback."""
    try:
        content = skill_md_path.read_text(encoding="utf-8")
        frontmatter_match = re.match(r"^---\s*\n(.*?)\n---\s*\n", content, re.DOTALL)
        if frontmatter_match:
            data = yaml.safe_load(frontmatter_match.group(1))
            if isinstance(data, dict):
                return {
                    "name": str(data.get("name", "")),
                    "description": str(data.get("description", "")),
                }

        # Fallback to first non-header line
        lines = [line.strip() for line in content.splitlines() if line.strip() and not line.startswith("#")]
        fallback_desc = lines[0] if lines else "No description available"
        return {"name": "", "description": fallback_desc}
    except Exception:
        return {"name": "", "description": "Failed to parse description"}


def _scan_skills() -> Dict[str, Dict[str, Any]]:
    """Scan the repository for skills with SKILL.md."""
    skills_map: Dict[str, Dict[str, Any]] = {}
    if not REPO_ROOT.exists():
        return skills_map

    for cat_dir in REPO_ROOT.iterdir():
        if not cat_dir.is_dir() or cat_dir.name.startswith(".") or cat_dir.name in EXCLUDED_DIRS:
            continue

        category = cat_dir.name
        for skill_dir in cat_dir.iterdir():
            if not skill_dir.is_dir():
                continue

            skill_md = skill_dir / "SKILL.md"
            if not skill_md.is_file():
                continue

            skill_name = skill_dir.name
            readme_md = skill_dir / "README.md"
            meta = _parse_skill_metadata(skill_md)
            rel_files = sorted(
                p.relative_to(skill_dir).as_posix()
                for p in skill_dir.rglob("*")
                if p.is_file() and "__pycache__" not in p.parts
            )

            skills_map[skill_name] = {
                "name": skill_name,
                "category": category,
                "path": str(skill_dir),
                "skill_md_path": str(skill_md),
                "has_readme": readme_md.is_file(),
                "files": rel_files,
                "file_count": len(rel_files),
                "description": meta["description"],
                "summary": meta["description"][:240] + ("..." if len(meta["description"]) > 240 else ""),
            }

    return skills_map


SKILLS_REGISTRY = _scan_skills()


# ============================================================================
# MCP Tools
# ============================================================================

@mcp.tool()
def list_skills(category: Optional[str] = None) -> List[Dict[str, Any]]:
    """List all available skills in the catalog, optionally filtered by category.

    Args:
        category: Filter by category (e.g. 'architecture', 'engineering', 'qa', 'ux', 'documentation', 'mao').

    Returns:
        List of skills with name, category, summary, and description.
    """
    results = []
    for skill in SKILLS_REGISTRY.values():
        if category and skill["category"].lower() != category.lower():
            continue
        results.append({
            "name": skill["name"],
            "category": skill["category"],
            "description": skill["description"],
            "has_readme": skill["has_readme"],
        })
    return sorted(results, key=lambda x: (x["category"], x["name"]))


@mcp.tool()
def search_skills(query: str) -> List[Dict[str, Any]]:
    """Search skills by keyword in skill name, category, or content.

    Args:
        query: Search term (e.g., 'python', 'refactor', 'test', 'review', 'architect').

    Returns:
        Matching skills.
    """
    q = query.lower()
    matches = []
    for name, skill in SKILLS_REGISTRY.items():
        if q in name.lower() or q in skill["category"].lower() or q in skill["description"].lower():
            matches.append({
                "name": name,
                "category": skill["category"],
                "description": skill["summary"],
                "match": "name/category/description",
            })
            continue

        # Check in SKILL.md content
        try:
            content = Path(skill["skill_md_path"]).read_text(encoding="utf-8")
            if q in content.lower():
                matches.append({
                    "name": name,
                    "category": skill["category"],
                    "description": skill["summary"],
                    "match": "content",
                })
        except Exception:
            pass

    return matches


@mcp.tool()
def get_skill(name: str) -> Dict[str, Any]:
    """Retrieve the full SKILL.md and README.md content for a given skill.

    Args:
        name: The exact name of the skill (e.g. 'clean-production-python', 'refactor').

    Returns:
        Dictionary containing skill details, SKILL.md text, and optional README.md text.
    """
    if name not in SKILLS_REGISTRY:
        return {
            "error": f"Skill '{name}' not found. Use list_skills to view available skills.",
            "available_skills": sorted(list(SKILLS_REGISTRY.keys())),
        }

    skill = SKILLS_REGISTRY[name]
    skill_md_content = Path(skill["skill_md_path"]).read_text(encoding="utf-8")

    readme_content = ""
    readme_path = Path(skill["path"]) / "README.md"
    if readme_path.is_file():
        readme_content = readme_path.read_text(encoding="utf-8")

    return {
        "name": skill["name"],
        "category": skill["category"],
        "description": skill["description"],
        "skill_md": skill_md_content,
        "readme": readme_content,
    }


@mcp.tool()
def export_skill_bundle(name: str) -> Dict[str, Any]:
    """Export all files (SKILL.md, README.md, references, scripts, templates) for a skill.

    Use this when you want an agent to install or mirror the skill folder locally.

    Args:
        name: Name of the skill to export.

    Returns:
        Dictionary with relative file paths and their contents.
    """
    if name not in SKILLS_REGISTRY:
        return {"error": f"Skill '{name}' not found."}

    skill = SKILLS_REGISTRY[name]
    skill_dir = Path(skill["path"])
    files: Dict[str, str] = {}

    for file_path in skill_dir.rglob("*"):
        if file_path.is_file():
            rel_path = file_path.relative_to(skill_dir).as_posix()
            try:
                files[rel_path] = file_path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                files[rel_path] = "[Binary file omitted]"

    return {
        "name": skill["name"],
        "category": skill["category"],
        "files": files,
    }


# ============================================================================
# MCP Resources
# ============================================================================

@mcp.resource("skill://{category}/{name}")
def get_skill_resource(category: str, name: str) -> str:
    """Read a skill's SKILL.md as an MCP Resource."""
    if name in SKILLS_REGISTRY and SKILLS_REGISTRY[name]["category"].lower() == category.lower():
        return Path(SKILLS_REGISTRY[name]["skill_md_path"]).read_text(encoding="utf-8")
    return f"Error: Skill '{category}/{name}' not found."


@mcp.resource("skill-catalog://all")
def get_catalog_resource() -> str:
    """Read summary catalog of all registered skills."""
    lines = ["# Skills Catalog\n"]
    for skill in sorted(SKILLS_REGISTRY.values(), key=lambda x: (x["category"], x["name"])):
        lines.append(f"- **{skill['category']}/{skill['name']}**: {skill['summary']}")
    return "\n".join(lines)


# ============================================================================
# MCP Prompts
# ============================================================================

@mcp.prompt()
def apply_skill(skill_name: str, context: Optional[str] = None) -> str:
    """Load instructions and apply a specific skill to a task.

    Args:
        skill_name: Name of the skill to apply.
        context: Optional task description or context.
    """
    if skill_name not in SKILLS_REGISTRY:
        return f"Unknown skill: {skill_name}. Please pick from {', '.join(sorted(SKILLS_REGISTRY.keys()))}."

    skill = SKILLS_REGISTRY[skill_name]
    instructions = Path(skill["skill_md_path"]).read_text(encoding="utf-8")
    prompt_text = f"You are tasked with following the '{skill_name}' skill instructions:\n\n{instructions}"
    if context:
        prompt_text += f"\n\nTask Context:\n{context}"
    return prompt_text


# ============================================================================
# Custom Web Routes (Health, Skill APIs, Interactive UI)
# ============================================================================

def _resolve_base_url(request: Request) -> str:
    """Resolve the external base URL (respecting Render reverse-proxy headers)."""
    proto = request.headers.get("x-forwarded-proto", request.url.scheme).split(",")[0].strip()
    host = (
        request.headers.get("x-forwarded-host")
        or request.headers.get("host")
        or request.url.netloc
    ).split(",")[0].strip()
    if host:
        return f"{proto}://{host}"
    return str(request.base_url).rstrip("/")


@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> JSONResponse:
    """Health check endpoint for Render."""
    return JSONResponse({
        "status": "healthy",
        "service": "shakthi-mcp",
        "total_skills": len(SKILLS_REGISTRY),
        "transports": ["streamable-http", "sse"],
        "endpoints": {
            "mcp": "/mcp",
            "sse": "/sse",
        },
    })


@mcp.custom_route("/api/skills", methods=["GET"])
async def api_list_skills(request: Request) -> JSONResponse:
    """JSON catalog of all skills for the web UI."""
    category = request.query_params.get("category")
    items = [
        {
            "name": s["name"],
            "category": s["category"],
            "description": s["description"],
            "has_readme": s["has_readme"],
            "file_count": s["file_count"],
        }
        for s in sorted(SKILLS_REGISTRY.values(), key=lambda x: (x["category"], x["name"]))
        if not category or s["category"].lower() == category.lower()
    ]
    return JSONResponse({"total": len(items), "skills": items})


@mcp.custom_route("/api/skills/{name}", methods=["GET"])
async def api_get_skill(request: Request) -> JSONResponse:
    """JSON detail payload for a single skill."""
    name = request.path_params.get("name", "")
    if name not in SKILLS_REGISTRY:
        return JSONResponse({"error": f"Skill '{name}' not found."}, status_code=404)

    skill = SKILLS_REGISTRY[name]
    data = get_skill(name)
    data["files"] = skill["files"]
    data["file_count"] = skill["file_count"]
    return JSONResponse(data)


@mcp.custom_route("/", methods=["GET"])
async def root_index(request: Request) -> Response:
    """Interactive Shakthi MCP Skill Registry & Configurator UI."""
    base_url = _resolve_base_url(request)
    skills_payload = [
        {
            "name": s["name"],
            "category": s["category"],
            "description": s["description"],
            "has_readme": s["has_readme"],
            "file_count": s["file_count"],
        }
        for s in sorted(SKILLS_REGISTRY.values(), key=lambda x: (x["category"], x["name"]))
    ]
    html = render_home_page(base_url=base_url, skills=skills_payload)
    return Response(content=html, media_type="text/html")


# Build Starlette ASGI app with Streamable HTTP (/mcp) + backwards-compatible SSE (/sse)
# and Render-safe transport security (allows Render proxy host headers).
security_settings = TransportSecuritySettings(enable_dns_rebinding_protection=False)

app = mcp.streamable_http_app(
    streamable_http_path="/mcp",
    stateless_http=True,
    transport_security=security_settings,
)

# Mount legacy /sse and /messages routes alongside /mcp without breaking existing clients
_sse_app = mcp.sse_app(
    sse_path="/sse",
    message_path="/messages",
    transport_security=security_settings,
)
_existing_paths = {getattr(r, "path", None) for r in app.routes}
for _route in _sse_app.routes:
    if getattr(_route, "path", None) not in _existing_paths:
        app.routes.append(_route)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


def run_local() -> None:
    """Run locally for development."""
    import uvicorn
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("mcp_server.server:app", host="0.0.0.0", port=port, reload=True)


if __name__ == "__main__":
    run_local()
