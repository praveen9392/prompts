"""Prompt Skills MCP Server.

Exposes reusable engineering, architecture, QA, UX, documentation, and MAO
skills as MCP Tools, Prompts, and Resources over SSE / Streamable HTTP.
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
from starlette.responses import JSONResponse, Response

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
    name="prompt-skills-hub",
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

            skills_map[skill_name] = {
                "name": skill_name,
                "category": category,
                "path": str(skill_dir),
                "skill_md_path": str(skill_md),
                "has_readme": readme_md.is_file(),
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
# Custom Web Routes (Health, Info, Root)
# ============================================================================

@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Any) -> JSONResponse:
    """Health check endpoint for Render."""
    return JSONResponse({
        "status": "healthy",
        "service": "prompt-skills-hub",
        "total_skills": len(SKILLS_REGISTRY),
    })


@mcp.custom_route("/", methods=["GET"])
async def root_index(request: Any) -> Response:
    """Welcome page with connection instructions."""
    categories = sorted(list({s["category"] for s in SKILLS_REGISTRY.values()}))
    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Prompt Skills MCP Server</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; line-height: 1.6; max-width: 800px; margin: 40px auto; padding: 0 20px; color: #24292e; }}
        h1 {{ color: #0366d6; }}
        pre {{ background: #f6f8fa; padding: 16px; border-radius: 6px; overflow-x: auto; }}
        code {{ background: #f6f8fa; padding: 2px 4px; border-radius: 3px; }}
        .badge {{ display: inline-block; background: #2ea44f; color: white; padding: 3px 8px; border-radius: 12px; font-size: 12px; }}
    </style>
</head>
<body>
    <h1>Prompt Skills MCP Server <span class="badge">Active</span></h1>
    <p>Central MCP Hub providing <strong>{len(SKILLS_REGISTRY)} skills</strong> across categories: <code>{', '.join(categories)}</code>.</p>

    <h2>Endpoints</h2>
    <ul>
        <li><strong>SSE Connection:</strong> <code>/sse</code></li>
        <li><strong>Health Check:</strong> <code>/health</code></li>
    </ul>

    <h2>How to Connect AI Clients</h2>
    <p>Add this to your client configuration (Claude Code, Antigravity, Windsurf, Devin):</p>
    <pre><code>{{
  "mcpServers": {{
    "prompt-skills": {{
      "url": "https://&lt;your-render-service&gt;.onrender.com/sse"
    }}
  }}
}}</code></pre>
</body>
</html>"""
    return Response(content=html, media_type="text/html")


# Build Starlette ASGI app with Render-safe transport security (allows Render host headers)
security_settings = TransportSecuritySettings(enable_dns_rebinding_protection=False)
app = mcp.sse_app(
    sse_path="/sse",
    message_path="/messages",
    transport_security=security_settings,
)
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
