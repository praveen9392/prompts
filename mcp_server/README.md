# Shakthi MCP Server

A remote MCP (Model Context Protocol) server that exposes all reusable skills from this repository to AI coding assistants (Claude Code, Antigravity, Windsurf, Devin) via **Streamable HTTP (`/mcp`)** and backwards-compatible **SSE (`/sse`)**.

---

## Capabilities Provided

| MCP Feature | Names | Description |
|---|---|---|
| **Tools** | `list_skills`, `search_skills`, `get_skill`, `export_skill_bundle` | List skills, search by keywords, read instructions, or export file trees directly into `.claude/skills` or `.agents/skills`. |
| **Prompts** | `apply_skill` | Ready-to-use prompt template that loads the complete skill instructions into your model context. |
| **Resources** | `skill://{category}/{name}`, `skill-catalog://all` | Direct URI resource access for agents that read MCP resources. |

---

## Local Development & Testing

1. **Install dependencies with uv:**
   ```bash
   cd mcp_server
   uv sync
   ```

2. **Run test suite:**
   ```bash
   uv run pytest
   ```

3. **Start local server:**
   ```bash
   uv run uvicorn server:app --host 0.0.0.0 --port 8000
   ```
   Endpoints available:
   - Interactive Skill Registry UI: `http://localhost:8000/`
   - Health check: `http://localhost:8000/health`
   - MCP Streamable HTTP (Recommended): `http://localhost:8000/mcp`
   - MCP Legacy SSE: `http://localhost:8000/sse`

---

## Deploy to Render (Free Tier)

### Option A: Using Blueprint (`render.yaml`)
1. Push your repository to GitHub.
2. In the [Render Dashboard](https://dashboard.render.com/), click **New +** -> **Blueprint**.
3. Select this repository. Render automatically reads `render.yaml` and provisions the Docker web service.

### Option B: Manual Web Service
1. In Render, select **New +** -> **Web Service**.
2. Connect your repository.
3. Configure:
   - **Language / Runtime:** `Docker`
   - **Dockerfile Path:** `./Dockerfile`
   - **Health Check Path:** `/health`
   - **Plan:** `Free`

---

## Connecting Coding Agents

Once deployed, add the server to your agent's MCP configuration:

### 1. Claude Code (`~/.claude.json`, `.mcp.json`, or CLI)
```bash
claude mcp add --transport http shakthi-mcp https://shakthi-mcp.onrender.com/mcp
```
Or in JSON:
```json
{
  "mcpServers": {
    "shakthi-mcp": {
      "type": "http",
      "url": "https://shakthi-mcp.onrender.com/mcp"
    }
  }
}
```

### 2. Antigravity / Windsurf / Devin (`mcp_config.json`)
```json
{
  "mcpServers": {
    "shakthi-mcp": {
      "serverUrl": "https://shakthi-mcp.onrender.com/mcp"
    }
  }
}
```
