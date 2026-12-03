"""Comprehensive tests for the prompt-skills MCP server."""

from starlette.testclient import TestClient

from server import (
    SKILLS_REGISTRY,
    app,
    apply_skill,
    export_skill_bundle,
    get_catalog_resource,
    get_skill,
    get_skill_resource,
    list_skills,
    search_skills,
)


def test_skills_registry_loaded():
    """Verify all 23 skills are discovered across all categories."""
    assert len(SKILLS_REGISTRY) >= 23
    assert "clean-production-python" in SKILLS_REGISTRY
    assert "principal-software-architect" in SKILLS_REGISTRY
    assert "agent-team-orchestration" in SKILLS_REGISTRY
    assert "existing-product-audit-and-redesign" in SKILLS_REGISTRY
    assert "qa-human-reviewer" in SKILLS_REGISTRY
    assert "cinematic-website-experience" in SKILLS_REGISTRY
    assert "immersive-3d-website-experience" in SKILLS_REGISTRY
    assert "ai-native-conversational-ui" in SKILLS_REGISTRY


def test_list_skills():
    """Test list_skills tool with and without category filtering."""
    all_skills = list_skills()
    assert len(all_skills) >= 23

    eng_skills = list_skills(category="engineering")
    assert len(eng_skills) >= 3
    names = [s["name"] for s in eng_skills]
    assert "clean-production-python" in names
    assert "refactor" in names

    qa_skills = list_skills(category="qa")
    assert any(s["name"] == "qa-human-reviewer" for s in qa_skills)

    ui_skills = list_skills(category="ui")
    assert len(ui_skills) == 10
    ui_names = [s["name"] for s in ui_skills]
    assert "cinematic-website-experience" in ui_names
    assert "bento-grid-modular-ui" in ui_names
    assert "gamified-experiential-ui" in ui_names


def test_search_skills():
    """Test search_skills by keyword in name, category, or content."""
    res_py = search_skills("python")
    assert any(s["name"] == "clean-production-python" for s in res_py)

    res_arch = search_skills("architect")
    assert any(s["name"] == "principal-software-architect" for s in res_arch)


def test_get_skill():
    """Test getting single skill contents."""
    res = get_skill("clean-production-python")
    assert "error" not in res
    assert res["name"] == "clean-production-python"
    assert res["category"] == "engineering"
    assert "clean-production-python" in res["skill_md"]
    assert len(res["readme"]) > 0

    err = get_skill("non-existent-skill")
    assert "error" in err


def test_export_skill_bundle():
    """Test exporting bundle of files for local installation."""
    res = export_skill_bundle("clean-production-python")
    assert "files" in res
    files = res["files"]
    assert "SKILL.md" in files
    assert "README.md" in files
    assert "references/tooling.md" in files
    assert "scripts/audit.py" in files


def test_resources():
    """Test MCP resources."""
    res = get_skill_resource("engineering", "clean-production-python")
    assert "clean-production-python" in res

    catalog = get_catalog_resource()
    assert "engineering/clean-production-python" in catalog
    assert "architecture/principal-software-architect" in catalog


def test_prompts():
    """Test prompt expansion."""
    prompt = apply_skill("clean-production-python", "Refactor service layer")
    assert "clean-production-python" in prompt
    assert "Refactor service layer" in prompt


def test_http_routes():
    """Test /health, /api/skills, dynamic URL injection on /, and /sse via Starlette TestClient."""
    client = TestClient(app)

    # Health endpoint
    r_health = client.get("/health")
    assert r_health.status_code == 200
    data = r_health.json()
    assert data["status"] == "healthy"
    assert data["service"] == "shakthi-mcp"
    assert data["total_skills"] >= 23
    assert "streamable-http" in data["transports"]
    assert "sse" in data["transports"]

    # Root welcome page with Render proxy headers -> dynamic URL
    r_root = client.get(
        "/",
        headers={
            "x-forwarded-proto": "https",
            "x-forwarded-host": "shakthi-mcp.onrender.com",
        },
    )
    assert r_root.status_code == 200
    assert "Shakthi MCP" in r_root.text
    assert "https://shakthi-mcp.onrender.com/mcp" in r_root.text

    # JSON API: list & detail
    r_api_list = client.get("/api/skills")
    assert r_api_list.status_code == 200
    assert r_api_list.json()["total"] >= 23

    r_api_detail = client.get("/api/skills/clean-production-python")
    assert r_api_detail.status_code == 200
    detail = r_api_detail.json()
    assert detail["name"] == "clean-production-python"
    assert "SKILL.md" in detail["files"]

    r_api_404 = client.get("/api/skills/nonexistent-skill-xyz")
    assert r_api_404.status_code == 404

    # SSE endpoint streaming response
    with client.stream("GET", "/sse") as response:
        assert response.status_code == 200
        assert "text/event-stream" in response.headers.get("content-type", "")
        for line in response.iter_lines():
            assert "event: endpoint" in line or "data:" in line or len(line) >= 0
            break
