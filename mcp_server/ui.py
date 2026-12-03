"""3D Interactive Skill Constellation & MCP Hub UI for Shakthi MCP."""

from __future__ import annotations

import json
from typing import Any, Dict, List


def render_home_page(base_url: str, skills: List[Dict[str, Any]]) -> str:
    """Render the 3D interactive Shakthi MCP Skill Registry & Configurator page."""
    clean_base = base_url.rstrip("/")

    # Group high-level overview by category (scales cleanly to 100-200+ skills)
    grouped: Dict[str, List[Dict[str, str]]] = {}
    for s in skills:
        cat = s["category"]
        grouped.setdefault(cat, []).append({
            "name": s["name"],
            "summary": (s.get("description") or "")[:140].strip(),
        })

    categories_payload = [
        {
            "id": cat,
            "label": cat.upper() if len(cat) <= 3 else cat.capitalize(),
            "count": len(items),
            "skills": sorted(items, key=lambda x: x["name"]),
        }
        for cat, items in sorted(grouped.items())
    ]

    categories_json = json.dumps(categories_payload)
    total_skills = len(skills)
    total_categories = len(categories_payload)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Shakthi MCP — 3D Skill Registry &amp; Agent Hub</title>
  <style>
    :root {{
      --bg: #050811;
      --bg-panel: rgba(13, 19, 34, 0.82);
      --bg-solid: #0d1322;
      --bg-code: #070b14;
      --border: rgba(99, 130, 190, 0.22);
      --border-strong: rgba(56, 189, 248, 0.45);
      --text: #f1f5f9;
      --text-muted: #94a3b8;
      --text-dim: #64748b;
      --accent: #38bdf8;
      --accent-strong: #0284c7;
      --indigo: #818cf8;
      --green: #34d399;
      --green-soft: rgba(52, 211, 153, 0.14);
      --radius: 14px;
      --radius-sm: 9px;
      --font-sans: Inter, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      --font-mono: "JetBrains Mono", "Fira Code", ui-monospace, SFMono-Regular, Menlo, monospace;
    }}

    * {{ box-sizing: border-box; }}

    html, body {{
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--text);
      font-family: var(--font-sans);
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
      overflow-x: hidden;
    }}

    a {{ color: var(--accent); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    button {{ font-family: inherit; }}

    :focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }}

    .container {{
      max-width: 1240px;
      margin: 0 auto;
      padding: 0 20px;
    }}

    /* Topbar */
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 40;
      background: rgba(5, 8, 17, 0.82);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
    }}

    .topbar-inner {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      min-height: 62px;
      flex-wrap: wrap;
      padding: 8px 0;
    }}

    .brand {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}

    .brand-mark {{
      width: 36px;
      height: 36px;
      border-radius: 10px;
      background: linear-gradient(135deg, #0ea5e9, #6366f1);
      display: grid;
      place-items: center;
      font-weight: 800;
      font-size: 16px;
      color: #fff;
      box-shadow: 0 0 20px rgba(56, 189, 248, 0.3);
    }}

    .brand h1 {{
      margin: 0;
      font-size: 17px;
      font-weight: 700;
      letter-spacing: -0.01em;
    }}

    .brand p {{
      margin: 0;
      font-size: 12px;
      color: var(--text-muted);
    }}

    .status-row {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }}

    .pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 5px 11px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 600;
      border: 1px solid var(--border);
      background: var(--bg-panel);
      color: var(--text-muted);
    }}

    .pill-live {{
      background: var(--green-soft);
      border-color: rgba(52, 211, 153, 0.35);
      color: var(--green);
    }}

    .dot {{
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--green);
      box-shadow: 0 0 8px var(--green);
    }}

    /* 3D Stage Section */
    .stage-section {{
      padding: 22px 0 26px;
    }}

    .stage-header {{
      display: flex;
      align-items: flex-end;
      justify-content: space-between;
      gap: 20px;
      flex-wrap: wrap;
      margin-bottom: 16px;
    }}

    .eyebrow {{
      font-size: 11.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: var(--accent);
      margin-bottom: 6px;
    }}

    .stage-header h2 {{
      margin: 0 0 6px;
      font-size: clamp(24px, 3.2vw, 34px);
      line-height: 1.15;
      letter-spacing: -0.02em;
    }}

    .stage-header p {{
      margin: 0;
      color: var(--text-muted);
      font-size: 14.5px;
      max-width: 64ch;
    }}

    .stage-layout {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) 340px;
      gap: 16px;
      align-items: stretch;
    }}

    .stage-shell {{
      position: relative;
      height: clamp(440px, 60vh, 580px);
      min-width: 0;
      border-radius: var(--radius);
      border: 1px solid var(--border);
      background:
        radial-gradient(circle at 50% 45%, rgba(56, 189, 248, 0.11), transparent 55%),
        radial-gradient(circle at 20% 80%, rgba(99, 102, 241, 0.1), transparent 45%),
        #050811;
      overflow: hidden;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.55);
    }}

    #constellation-canvas {{
      width: 100%;
      height: 100%;
      display: block;
      cursor: grab;
      touch-action: none;
    }}

    #constellation-canvas:active {{
      cursor: grabbing;
    }}

    /* Floating 3D projected labels */
    #labels-layer {{
      position: absolute;
      inset: 0;
      pointer-events: none;
      overflow: hidden;
    }}

    .node-label {{
      position: absolute;
      transform: translate(-50%, -50%);
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 11.5px;
      font-weight: 700;
      letter-spacing: 0.02em;
      color: #f8fafc;
      background: rgba(9, 14, 26, 0.78);
      border: 1px solid rgba(148, 163, 184, 0.28);
      backdrop-filter: blur(6px);
      white-space: nowrap;
      pointer-events: auto;
      cursor: pointer;
      transition: border-color 0.15s ease, transform 0.15s ease, background 0.15s ease;
    }}

    .node-label:hover,
    .node-label.active {{
      border-color: var(--accent);
      background: rgba(14, 116, 144, 0.45);
    }}

    .node-label.core-label {{
      background: rgba(14, 165, 233, 0.24);
      border-color: rgba(56, 189, 248, 0.7);
      font-size: 12.5px;
      padding: 5px 12px;
    }}

    /* HUD Controls (Top-Left) */
    .hud-controls {{
      position: absolute;
      top: 14px;
      left: 14px;
      z-index: 10;
      display: flex;
      gap: 6px;
      flex-wrap: wrap;
    }}

    .hud-btn {{
      border: 1px solid var(--border);
      background: var(--bg-panel);
      backdrop-filter: blur(10px);
      color: var(--text);
      font-size: 12px;
      font-weight: 600;
      padding: 6px 11px;
      border-radius: 8px;
      cursor: pointer;
    }}

    .hud-btn:hover {{
      border-color: var(--border-strong);
    }}

    .hud-btn.active {{
      background: rgba(14, 165, 233, 0.22);
      border-color: var(--accent);
      color: var(--accent);
    }}

    .hud-hint {{
      position: absolute;
      bottom: 14px;
      left: 14px;
      z-index: 10;
      font-size: 11.5px;
      color: var(--text-muted);
      background: var(--bg-panel);
      border: 1px solid var(--border);
      backdrop-filter: blur(8px);
      padding: 5px 11px;
      border-radius: 8px;
    }}

    /* Domain Overview Panel (Dedicated column on desktop, stacked cleanly below on tablet/mobile) */
    .hud-inspector {{
      height: clamp(440px, 60vh, 580px);
      background: var(--bg-solid);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      display: flex;
      flex-direction: column;
      overflow: hidden;
      min-width: 0;
    }}

    @media (max-width: 980px) {{
      .stage-layout {{
        grid-template-columns: 1fr;
      }}
      .stage-shell {{
        height: clamp(340px, 50vh, 460px);
      }}
      .hud-inspector {{
        height: auto;
        max-height: 360px;
      }}
    }}

    @media (max-width: 600px) {{
      .stage-shell {{
        height: clamp(300px, 46vh, 390px);
      }}
      .hud-controls {{
        top: 10px;
        left: 10px;
        right: 10px;
      }}
      .hud-btn {{
        font-size: 11px;
        padding: 5px 8px;
      }}
      .hud-hint {{
        display: none;
      }}
    }}

    .inspector-head {{
      padding: 14px 16px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
    }}

    .inspector-head h3 {{
      margin: 0;
      font-size: 15px;
      font-weight: 700;
    }}

    .cat-count {{
      font-size: 11.5px;
      font-weight: 700;
      color: var(--accent);
      background: rgba(56, 189, 248, 0.14);
      padding: 3px 8px;
      border-radius: 999px;
    }}

    .inspector-body {{
      flex: 1;
      overflow-y: auto;
      padding: 12px 14px;
      display: grid;
      gap: 8px;
      align-content: start;
    }}

    .mini-skill {{
      padding: 10px 12px;
      border-radius: 9px;
      background: rgba(20, 29, 49, 0.72);
      border: 1px solid rgba(99, 130, 190, 0.18);
    }}

    .mini-skill-name {{
      font-family: var(--font-mono);
      font-size: 12.5px;
      font-weight: 700;
      color: var(--text);
      margin-bottom: 3px;
    }}

    .mini-skill-desc {{
      font-size: 12px;
      color: var(--text-muted);
      line-height: 1.4;
    }}

    .inspector-foot {{
      padding: 10px 14px;
      border-top: 1px solid var(--border);
      font-size: 11.5px;
      color: var(--text-dim);
      background: rgba(7, 11, 20, 0.6);
    }}

    /* Accessible Category Bar below 3D Stage */
    .node-bar {{
      margin-top: 14px;
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      align-items: center;
    }}

    .node-pill {{
      border: 1px solid var(--border);
      background: var(--bg-solid);
      color: var(--text-muted);
      border-radius: 999px;
      padding: 6px 13px;
      font-size: 12.5px;
      font-weight: 600;
      cursor: pointer;
    }}

    .node-pill:hover {{
      border-color: var(--border-strong);
      color: var(--text);
    }}

    .node-pill.active {{
      background: rgba(56, 189, 248, 0.16);
      border-color: var(--accent);
      color: var(--accent);
    }}

    /* Bottom Grid: Configurator + Why Shakthi MCP */
    .lower-grid {{
      padding: 10px 0 60px;
      display: grid;
      grid-template-columns: 1.05fr 0.95fr;
      gap: 24px;
      align-items: start;
    }}

    @media (max-width: 960px) {{
      .lower-grid {{
        grid-template-columns: 1fr;
      }}
    }}

    .panel {{
      background: var(--bg-solid);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 22px;
    }}

    .panel-header {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      margin-bottom: 14px;
      flex-wrap: wrap;
    }}

    .panel-title {{
      margin: 0;
      font-size: 16px;
      font-weight: 700;
    }}

    .transport-toggle {{
      display: inline-flex;
      background: var(--bg-code);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 3px;
      gap: 3px;
    }}

    .transport-btn {{
      border: 0;
      background: transparent;
      color: var(--text-muted);
      font-size: 12px;
      font-weight: 600;
      padding: 5px 10px;
      border-radius: 6px;
      cursor: pointer;
    }}

    .transport-btn.active {{
      background: var(--accent-strong);
      color: #fff;
    }}

    .endpoint-box {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      background: var(--bg-code);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 10px 12px;
      margin-bottom: 14px;
    }}

    .endpoint-url {{
      font-family: var(--font-mono);
      font-size: 13px;
      color: var(--accent);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}

    .tabs {{
      display: flex;
      gap: 6px;
      flex-wrap: wrap;
      margin-bottom: 12px;
    }}

    .tab-btn {{
      background: rgba(20, 29, 49, 0.7);
      border: 1px solid var(--border);
      color: var(--text-muted);
      font-size: 12.5px;
      font-weight: 600;
      padding: 6px 12px;
      border-radius: 8px;
      cursor: pointer;
    }}

    .tab-btn.active {{
      background: rgba(56, 189, 248, 0.14);
      border-color: var(--accent);
      color: var(--accent);
    }}

    .code-block-wrap {{
      background: var(--bg-code);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      margin-bottom: 12px;
    }}

    .code-block-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 7px 12px;
      border-bottom: 1px solid var(--border);
      font-size: 11.5px;
      color: var(--text-muted);
    }}

    pre.code {{
      margin: 0;
      padding: 12px;
      font-family: var(--font-mono);
      font-size: 12px;
      line-height: 1.5;
      overflow-x: auto;
      color: #e2e8f0;
    }}

    .btn {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      border-radius: 7px;
      border: 1px solid var(--border);
      background: rgba(25, 36, 58, 0.9);
      color: var(--text);
      font-size: 12px;
      font-weight: 600;
      padding: 6px 11px;
      cursor: pointer;
    }}

    .btn-primary {{
      background: var(--accent-strong);
      border-color: var(--accent-strong);
      color: #fff;
    }}

    .btn-copied {{
      background: var(--green-soft) !important;
      border-color: var(--green) !important;
      color: var(--green) !important;
    }}

    .story-stack {{
      display: grid;
      gap: 12px;
    }}

    .story-card {{
      background: rgba(17, 25, 43, 0.72);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      padding: 14px 16px;
    }}

    .story-card h3 {{
      margin: 0 0 6px;
      font-size: 14.5px;
      color: var(--text);
    }}

    .story-card p {{
      margin: 0;
      font-size: 13px;
      color: var(--text-muted);
    }}

    @media (prefers-reduced-motion: reduce) {{
      * {{
        transition: none !important;
        animation: none !important;
      }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="container topbar-inner">
      <div class="brand">
        <div class="brand-mark" aria-hidden="true">S</div>
        <div>
          <h1>Shakthi MCP</h1>
          <p>Centralized Skill Registry &amp; Remote MCP Hub</p>
        </div>
      </div>
      <div class="status-row">
        <span class="pill pill-live"><span class="dot" aria-hidden="true"></span> Live</span>
        <span class="pill">{total_skills} Skills</span>
        <span class="pill">{total_categories} Domains</span>
        <span class="pill">Streamable HTTP + SSE</span>
        <a class="pill" href="/health" target="_blank" rel="noopener">Health</a>
      </div>
    </div>
  </header>

  <main class="container">
    <section class="stage-section" aria-label="3D Skill Registry Topology">
      <div class="stage-header">
        <div>
          <div class="eyebrow">3D Skill Topology &middot; High-Level Registry Map</div>
          <h2>One Centralized Brain. Every Coding Agent.</h2>
          <p>
            Explore the live skill domains orbiting <strong>Shakthi MCP</strong>. As your registry grows to 100+ skills,
            this spatial map keeps every domain scannable—while agents pull the exact instructions on demand.
          </p>
        </div>
      </div>

      <div class="stage-layout">
        <div class="stage-shell" id="stage-shell">
          <canvas id="constellation-canvas" aria-label="Interactive 3D diagram of Shakthi MCP skill categories"></canvas>
          <div id="labels-layer" aria-hidden="true"></div>

          <div class="hud-controls">
            <button type="button" class="hud-btn active" id="btn-auto-orbit">Auto-Orbit: On</button>
            <button type="button" class="hud-btn" id="btn-zoom-in">Zoom +</button>
            <button type="button" class="hud-btn" id="btn-zoom-out">Zoom &minus;</button>
            <button type="button" class="hud-btn" id="btn-reset-cam">Reset View</button>
          </div>

          <div class="hud-hint">Drag to rotate 360&deg; &middot; Scroll to zoom &middot; Click any domain node to inspect</div>
        </div>

        <aside class="hud-inspector" id="hud-inspector" aria-label="Selected domain overview">
          <div class="inspector-head">
            <h3 id="inspector-title">All Domains</h3>
            <span class="cat-count" id="inspector-count">{total_skills} skills</span>
          </div>
          <div class="inspector-body" id="inspector-body"></div>
          <div class="inspector-foot" id="inspector-foot">
            Agents fetch full <code>SKILL.md</code>, references, and scripts via <code>get_skill</code> / <code>export_skill_bundle</code>.
          </div>
        </aside>
      </div>

      <div class="node-bar" id="node-bar" role="group" aria-label="Select skill domain node"></div>
    </section>

    <section class="lower-grid" aria-label="Connect coding agents and architecture overview">
      <div class="panel">
        <div class="panel-header">
          <h2 class="panel-title">Connect Your Coding Agent</h2>
          <div class="transport-toggle" role="group" aria-label="MCP Transport">
            <button type="button" class="transport-btn active" data-transport="http">Streamable HTTP (/mcp)</button>
            <button type="button" class="transport-btn" data-transport="sse">Legacy SSE (/sse)</button>
          </div>
        </div>

        <div class="endpoint-box">
          <span class="endpoint-url" id="live-endpoint-url">{clean_base}/mcp</span>
          <button type="button" class="btn btn-primary" id="copy-url-btn">Copy URL</button>
        </div>

        <div class="tabs" role="tablist" aria-label="Coding Agent">
          <button type="button" role="tab" aria-selected="true" class="tab-btn active" data-agent="claude">Claude Code</button>
          <button type="button" role="tab" aria-selected="false" class="tab-btn" data-agent="antigravity">Antigravity</button>
          <button type="button" role="tab" aria-selected="false" class="tab-btn" data-agent="windsurf">Windsurf / Devin</button>
          <button type="button" role="tab" aria-selected="false" class="tab-btn" data-agent="cursor">Cursor</button>
          <button type="button" role="tab" aria-selected="false" class="tab-btn" data-agent="generic">Generic JSON</button>
        </div>

        <div class="code-block-wrap" id="cli-block-wrap">
          <div class="code-block-head">
            <span id="cli-label">Claude Code CLI</span>
            <button type="button" class="btn" id="copy-cli-btn">Copy Command</button>
          </div>
          <pre class="code" id="cli-code"></pre>
        </div>

        <div class="code-block-wrap" style="margin-bottom: 0;">
          <div class="code-block-head">
            <span id="json-label">Configuration File</span>
            <button type="button" class="btn" id="copy-json-btn">Copy JSON</button>
          </div>
          <pre class="code" id="json-code"></pre>
        </div>
      </div>

      <div class="panel">
        <div class="panel-header">
          <h2 class="panel-title">Why Shakthi MCP?</h2>
        </div>
        <div class="story-stack">
          <div class="story-card">
            <h3>1. Consistent Engineering Standards</h3>
            <p>
              Keep shared rules—like <strong>Router &rarr; Service Layer &rarr; Repository Layer</strong>, clean Python,
              testing, and UI standards—in one central registry instead of every developer reinventing them.
            </p>
          </div>
          <div class="story-card">
            <h3>2. Zero Manual Repo Cloning</h3>
            <p>
              Stop copying skill folders into every project by hand. Connect any workspace to this single MCP URL
              and pull only the skill your task needs.
            </p>
          </div>
          <div class="story-card">
            <h3>3. Built for Scale (Streamable HTTP)</h3>
            <p>
              Powered by modern MCP Streamable HTTP (<code>/mcp</code>) with backwards-compatible <code>/sse</code>,
              exposing <code>list_skills</code>, <code>search_skills</code>, <code>get_skill</code>, and <code>export_skill_bundle</code>.
            </p>
          </div>
        </div>
      </div>
    </section>
  </main>

  <script src="https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js"></script>
  <script>
    const CATEGORIES = {categories_json};
    const SERVER_BASE_URL = {json.dumps(clean_base)};
    const LIVE_ORIGIN = (window.location && window.location.origin && window.location.origin !== "null")
      ? window.location.origin
      : SERVER_BASE_URL;

    let selectedCatId = "all";
    let currentTransport = "http";
    let currentAgent = "claude";

    // =========================================================================
    // 1. Inspector & Accessible Node Bar (Zero-3D-Dependency Fallback + Sync)
    // =========================================================================
    function escapeHtml(str) {{
      return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    function renderNodeBar() {{
      const bar = document.getElementById("node-bar");
      const total = CATEGORIES.reduce((sum, c) => sum + c.count, 0);
      const items = [
        `<button type="button" class="node-pill ${{selectedCatId === 'all' ? 'active' : ''}}" data-node="all">Core Overview (${{total}})</button>`
      ];
      for (const c of CATEGORIES) {{
        items.push(
          `<button type="button" class="node-pill ${{selectedCatId === c.id ? 'active' : ''}}" data-node="${{c.id}}">${{escapeHtml(c.label)}} (${{c.count}})</button>`
        );
      }}
      bar.innerHTML = items.join("");
    }}

    function renderInspector() {{
      const title = document.getElementById("inspector-title");
      const count = document.getElementById("inspector-count");
      const body = document.getElementById("inspector-body");

      if (selectedCatId === "all") {{
        const total = CATEGORIES.reduce((sum, c) => sum + c.count, 0);
        title.textContent = "Shakthi MCP Core";
        count.textContent = `${{total}} skills`;
        body.innerHTML = CATEGORIES.map(c => `
          <div class="mini-skill" style="cursor: pointer;" onclick="selectDomain('${{escapeHtml(c.id)}}')">
            <div class="mini-skill-name">${{escapeHtml(c.label)}} &middot; ${{c.count}} skill${{c.count === 1 ? "" : "s"}}</div>
            <div class="mini-skill-desc">${{c.skills.map(s => escapeHtml(s.name)).join(", ")}}</div>
          </div>
        `).join("");
        return;
      }}

      const cat = CATEGORIES.find(c => c.id === selectedCatId);
      if (!cat) return;
      title.textContent = `${{cat.label}} Domain`;
      count.textContent = `${{cat.count}} skill${{cat.count === 1 ? "" : "s"}}`;
      body.innerHTML = cat.skills.map(s => `
        <div class="mini-skill">
          <div class="mini-skill-name">${{escapeHtml(s.name)}}</div>
          <div class="mini-skill-desc">${{escapeHtml(s.summary || "Reusable skill loaded on demand via MCP.")}}</div>
        </div>
      `).join("");
    }}

    window.selectDomain = function(catId) {{
      selectedCatId = catId;
      renderNodeBar();
      renderInspector();
      if (window.__focus3DNode) window.__focus3DNode(catId);
    }};

    document.getElementById("node-bar").addEventListener("click", e => {{
      const btn = e.target.closest("[data-node]");
      if (!btn) return;
      window.selectDomain(btn.dataset.node);
    }});

    // =========================================================================
    // 2. Agent Configurator & Copy Helpers
    // =========================================================================
    function getEndpointUrl() {{
      return currentTransport === "http" ? `${{LIVE_ORIGIN}}/mcp` : `${{LIVE_ORIGIN}}/sse`;
    }}

    function copyText(text, btn, originalText) {{
      navigator.clipboard.writeText(text).then(() => {{
        if (!btn) return;
        const prev = originalText || btn.textContent;
        btn.textContent = "Copied!";
        btn.classList.add("btn-copied");
        setTimeout(() => {{
          btn.textContent = prev;
          btn.classList.remove("btn-copied");
        }}, 1600);
      }});
    }}

    function updateConfigurator() {{
      const url = getEndpointUrl();
      document.getElementById("live-endpoint-url").textContent = url;

      document.querySelectorAll(".transport-btn").forEach(btn => {{
        btn.classList.toggle("active", btn.dataset.transport === currentTransport);
      }});

      document.querySelectorAll("[data-agent]").forEach(btn => {{
        const active = btn.dataset.agent === currentAgent;
        btn.classList.toggle("active", active);
        btn.setAttribute("aria-selected", active ? "true" : "false");
      }});

      const cliWrap = document.getElementById("cli-block-wrap");
      const cliCode = document.getElementById("cli-code");
      const cliLabel = document.getElementById("cli-label");
      const jsonLabel = document.getElementById("json-label");
      const jsonCode = document.getElementById("json-code");
      const tName = currentTransport === "http" ? "http" : "sse";

      if (currentAgent === "claude") {{
        cliWrap.style.display = "block";
        cliLabel.textContent = "Claude Code CLI (run in terminal)";
        cliCode.textContent = `claude mcp add --transport ${{tName}} shakthi-mcp ${{url}}`;
        jsonLabel.textContent = "~/.claude.json or .mcp.json";
        jsonCode.textContent = JSON.stringify({{ mcpServers: {{ "shakthi-mcp": {{ type: tName, url }} }} }}, null, 2);
      }} else if (currentAgent === "antigravity") {{
        cliWrap.style.display = "none";
        jsonLabel.textContent = "Antigravity mcp_config.json";
        jsonCode.textContent = JSON.stringify({{
          mcpServers: {{ "shakthi-mcp": currentTransport === "http" ? {{ serverUrl: url }} : {{ url }} }}
        }}, null, 2);
      }} else if (currentAgent === "windsurf") {{
        cliWrap.style.display = "none";
        jsonLabel.textContent = "Windsurf (~/.codeium/windsurf/mcp_config.json) & Devin MCP Settings";
        jsonCode.textContent = JSON.stringify({{ mcpServers: {{ "shakthi-mcp": {{ serverUrl: url }} }} }}, null, 2);
      }} else if (currentAgent === "cursor") {{
        cliWrap.style.display = "none";
        jsonLabel.textContent = "Cursor (~/.cursor/mcp.json or .cursor/mcp.json)";
        jsonCode.textContent = JSON.stringify({{ mcpServers: {{ "shakthi-mcp": {{ url }} }} }}, null, 2);
      }} else {{
        cliWrap.style.display = "none";
        jsonLabel.textContent = "Standard MCP JSON";
        jsonCode.textContent = JSON.stringify({{ mcpServers: {{ "shakthi-mcp": {{ type: tName, url }} }} }}, null, 2);
      }}
    }}

    document.querySelectorAll(".transport-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        currentTransport = btn.dataset.transport;
        updateConfigurator();
      }});
    }});

    document.querySelectorAll("[data-agent]").forEach(btn => {{
      btn.addEventListener("click", () => {{
        currentAgent = btn.dataset.agent;
        updateConfigurator();
      }});
    }});

    document.getElementById("copy-url-btn").addEventListener("click", e => {{
      copyText(getEndpointUrl(), e.currentTarget, "Copy URL");
    }});
    document.getElementById("copy-cli-btn").addEventListener("click", e => {{
      copyText(document.getElementById("cli-code").textContent, e.currentTarget, "Copy Command");
    }});
    document.getElementById("copy-json-btn").addEventListener("click", e => {{
      copyText(document.getElementById("json-code").textContent, e.currentTarget, "Copy JSON");
    }});

    // =========================================================================
    // 3. Interactive 3D Skill Constellation (Three.js + Graceful Fallback)
    // =========================================================================
    (function init3DScene() {{
      const canvas = document.getElementById("constellation-canvas");
      const labelsLayer = document.getElementById("labels-layer");
      const shell = document.getElementById("stage-shell");
      const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

      if (typeof THREE === "undefined") {{
        labelsLayer.innerHTML = `<div style="position:absolute;inset:0;display:grid;place-items:center;color:#94a3b8;font-size:13px;">3D view unavailable offline — use the domain pills below to explore.</div>`;
        return;
      }}

      const renderer = new THREE.WebGLRenderer({{ canvas, antialias: true, alpha: true }});
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));

      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(48, 1, 0.1, 100);

      // Orbit state
      let spherical = {{ theta: 0.35, phi: 1.18, radius: 11.8 }};
      let targetSpherical = {{ ...spherical }};
      let lookAtTarget = new THREE.Vector3(0, 0, 0);
      let currentLookAt = new THREE.Vector3(0, 0, 0);
      let autoOrbit = !reducedMotion;

      // Lights
      scene.add(new THREE.AmbientLight(0x94a3b8, 1.3));
      const keyLight = new THREE.DirectionalLight(0x38bdf8, 2.2);
      keyLight.position.set(8, 12, 10);
      scene.add(keyLight);
      const rimLight = new THREE.PointLight(0x818cf8, 2.0, 30);
      rimLight.position.set(-8, -4, -6);
      scene.add(rimLight);

      // Background starfield
      const starGeo = new THREE.BufferGeometry();
      const starCount = 260;
      const starPos = new Float32Array(starCount * 3);
      for (let i = 0; i < starCount * 3; i++) {{
        starPos[i] = (Math.random() - 0.5) * 42;
      }}
      starGeo.setAttribute("position", new THREE.BufferAttribute(starPos, 3));
      const stars = new THREE.Points(
        starGeo,
        new THREE.PointsMaterial({{ color: 0x64748b, size: 0.08, transparent: true, opacity: 0.65 }})
      );
      scene.add(stars);

      // Central Shakthi MCP Core
      const coreGroup = new THREE.Group();
      const coreMesh = new THREE.Mesh(
        new THREE.IcosahedronGeometry(1.12, 1),
        new THREE.MeshStandardMaterial({{
          color: 0x0ea5e9,
          emissive: 0x0369a1,
          emissiveIntensity: 0.7,
          roughness: 0.25,
          metalness: 0.65,
          wireframe: false,
        }})
      );
      const coreWire = new THREE.Mesh(
        new THREE.IcosahedronGeometry(1.32, 1),
        new THREE.MeshBasicMaterial({{ color: 0x38bdf8, wireframe: true, transparent: true, opacity: 0.35 }})
      );
      const ringGeo = new THREE.TorusGeometry(2.1, 0.015, 12, 96);
      const ringMat = new THREE.MeshBasicMaterial({{ color: 0x38bdf8, transparent: true, opacity: 0.22 }});
      const orbitRing = new THREE.Mesh(ringGeo, ringMat);
      orbitRing.rotation.x = Math.PI / 2.2;
      coreGroup.add(coreMesh, coreWire, orbitRing);
      scene.add(coreGroup);

      // Palette for domain nodes
      const palette = [0x38bdf8, 0x818cf8, 0x34d399, 0xfbbf24, 0xf472b6, 0xa78bfa, 0x2dd4bf];
      const interactiveMeshes = [coreMesh];
      const domainNodes = [];
      const pulseParticles = [];

      // Create label element helper
      const labelElements = [];
      function createLabel(text, id, isCore) {{
        const el = document.createElement("button");
        el.type = "button";
        el.className = "node-label" + (isCore ? " core-label active" : "");
        el.textContent = text;
        el.dataset.id = id;
        el.addEventListener("click", () => window.selectDomain(id));
        labelsLayer.appendChild(el);
        labelElements.push(el);
        return el;
      }}

      const coreLabel = createLabel("Shakthi MCP", "all", true);

      // Position category nodes on a balanced 3D orbital ring
      const count = CATEGORIES.length || 1;
      const orbitRadius = 4.6;
      CATEGORIES.forEach((cat, idx) => {{
        const angle = (idx / count) * Math.PI * 2;
        const yOffset = Math.sin(angle * 2) * 1.15;
        const pos = new THREE.Vector3(
          Math.cos(angle) * orbitRadius,
          yOffset,
          Math.sin(angle) * orbitRadius
        );

        const color = palette[idx % palette.length];
        const nodeGeo = new THREE.SphereGeometry(0.46 + Math.min(cat.count, 10) * 0.025, 24, 24);
        const nodeMat = new THREE.MeshStandardMaterial({{
          color,
          emissive: color,
          emissiveIntensity: 0.35,
          roughness: 0.3,
          metalness: 0.5,
        }});
        const mesh = new THREE.Mesh(nodeGeo, nodeMat);
        mesh.position.copy(pos);
        mesh.userData = {{ domainId: cat.id, basePos: pos.clone(), phase: idx * 0.9 }};
        scene.add(mesh);
        interactiveMeshes.push(mesh);

        // Satellite dots for individual skills around this domain node (scales cleanly!)
        const satGroup = new THREE.Group();
        satGroup.position.copy(pos);
        const satCount = Math.min(cat.count, 16);
        for (let sIdx = 0; sIdx < satCount; sIdx++) {{
          const sa = (sIdx / satCount) * Math.PI * 2;
          const sr = 0.92;
          const sat = new THREE.Mesh(
            new THREE.SphereGeometry(0.075, 10, 10),
            new THREE.MeshBasicMaterial({{ color, transparent: true, opacity: 0.85 }})
          );
          sat.position.set(Math.cos(sa) * sr, Math.sin(sa * 2) * 0.22, Math.sin(sa) * sr);
          satGroup.add(sat);
        }}
        scene.add(satGroup);

        // Connection line from Core -> Category Node
        const lineGeo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, 0, 0), pos]);
        const lineMat = new THREE.LineBasicMaterial({{ color, transparent: true, opacity: 0.32 }});
        const line = new THREE.Line(lineGeo, lineMat);
        scene.add(line);

        // Animated data pulse particle along the connection
        const pulse = new THREE.Mesh(
          new THREE.SphereGeometry(0.07, 10, 10),
          new THREE.MeshBasicMaterial({{ color: 0xffffff }})
        );
        scene.add(pulse);
        pulseParticles.push({{ mesh: pulse, start: new THREE.Vector3(0, 0, 0), end: pos, t: (idx / count) }});

        const labelEl = createLabel(`${{cat.label}} (${{cat.count}})`, cat.id, false);
        domainNodes.push({{ id: cat.id, mesh, satGroup, line, labelEl, pos, color }});
      }});

      // Responsive base camera distance so the full constellation fits on mobile, tablet, and desktop
      function getBaseRadius() {{
        const aspect = (shell.clientWidth || 1) / (shell.clientHeight || 1);
        if (aspect < 0.95) return 16.2;
        if (aspect < 1.25) return 14.0;
        return 12.2;
      }}

      // Resize handling
      function resize() {{
        const w = shell.clientWidth;
        const h = shell.clientHeight;
        if (!w || !h) return;
        renderer.setSize(w, h, false);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        if (selectedCatId === "all") {{
          targetSpherical.radius = getBaseRadius();
        }}
      }}
      window.addEventListener("resize", resize);
      if (typeof ResizeObserver !== "undefined") {{
        new ResizeObserver(resize).observe(shell);
      }}
      resize();

      // Pointer drag-orbit + click raycasting
      const raycaster = new THREE.Raycaster();
      const pointer = new THREE.Vector2();
      let isDragging = false;
      let dragDist = 0;
      let prevX = 0;
      let prevY = 0;

      canvas.addEventListener("pointerdown", e => {{
        isDragging = true;
        dragDist = 0;
        prevX = e.clientX;
        prevY = e.clientY;
        canvas.setPointerCapture(e.pointerId);
      }});

      canvas.addEventListener("pointermove", e => {{
        if (!isDragging) return;
        const dx = e.clientX - prevX;
        const dy = e.clientY - prevY;
        dragDist += Math.hypot(dx, dy);
        prevX = e.clientX;
        prevY = e.clientY;
        targetSpherical.theta -= dx * 0.007;
        targetSpherical.phi = Math.max(0.35, Math.min(2.6, targetSpherical.phi - dy * 0.007));
      }});

      canvas.addEventListener("pointerup", e => {{
        isDragging = false;
        if (dragDist < 6) {{
          const rect = canvas.getBoundingClientRect();
          pointer.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
          pointer.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
          raycaster.setFromCamera(pointer, camera);
          const hits = raycaster.intersectObjects(interactiveMeshes);
          if (hits.length > 0) {{
            const hit = hits[0].object;
            if (hit === coreMesh) window.selectDomain("all");
            else if (hit.userData && hit.userData.domainId) window.selectDomain(hit.userData.domainId);
          }}
        }}
      }});

      canvas.addEventListener("wheel", e => {{
        e.preventDefault();
        targetSpherical.radius = Math.max(5.5, Math.min(18, targetSpherical.radius + e.deltaY * 0.008));
      }}, {{ passive: false }});

      // Focus camera on selected node
      window.__focus3DNode = function(catId) {{
        labelElements.forEach(el => el.classList.toggle("active", el.dataset.id === catId));
        if (catId === "all") {{
          lookAtTarget.set(0, 0, 0);
          targetSpherical.radius = getBaseRadius();
          return;
        }}
        const target = domainNodes.find(n => n.id === catId);
        if (target) {{
          lookAtTarget.copy(target.pos).multiplyScalar(0.45);
          targetSpherical.radius = Math.max(8.4, getBaseRadius() - 2.6);
          targetSpherical.theta = Math.atan2(target.pos.x, target.pos.z) + 0.35;
        }}
      }};

      // HUD buttons
      const autoBtn = document.getElementById("btn-auto-orbit");
      autoBtn.classList.toggle("active", autoOrbit);
      autoBtn.textContent = `Auto-Orbit: ${{autoOrbit ? "On" : "Off"}}`;
      autoBtn.addEventListener("click", () => {{
        autoOrbit = !autoOrbit;
        autoBtn.classList.toggle("active", autoOrbit);
        autoBtn.textContent = `Auto-Orbit: ${{autoOrbit ? "On" : "Off"}}`;
      }});
      document.getElementById("btn-zoom-in").addEventListener("click", () => {{
        targetSpherical.radius = Math.max(5.5, targetSpherical.radius - 1.5);
      }});
      document.getElementById("btn-zoom-out").addEventListener("click", () => {{
        targetSpherical.radius = Math.min(20, targetSpherical.radius + 1.5);
      }});
      document.getElementById("btn-reset-cam").addEventListener("click", () => {{
        targetSpherical = {{ theta: 0.35, phi: 1.18, radius: getBaseRadius() }};
        window.selectDomain("all");
      }});

      // Projection helper for 2D labels (clamped inside stage bounds so labels never clip)
      const projVec = new THREE.Vector3();
      function updateLabel(el, worldPos, yOffset = 0.72) {{
        const w = shell.clientWidth;
        const h = shell.clientHeight;
        projVec.copy(worldPos);
        projVec.y += yOffset;
        projVec.project(camera);
        if (projVec.z > 1) {{
          el.style.display = "none";
          return;
        }}
        el.style.display = "block";
        const rawX = (projVec.x * 0.5 + 0.5) * w;
        const rawY = (-projVec.y * 0.5 + 0.5) * h;
        const x = Math.max(56, Math.min(w - 56, rawX));
        const y = Math.max(54, Math.min(h - 36, rawY));
        el.style.left = `${{x}}px`;
        el.style.top = `${{y}}px`;
      }}

      // Render loop
      let lastTime = performance.now();
      function animate(now) {{
        requestAnimationFrame(animate);
        const dt = Math.min((now - lastTime) / 1000, 0.05);
        lastTime = now;

        if (autoOrbit && !isDragging && selectedCatId === "all") {{
          targetSpherical.theta += dt * 0.14;
        }}

        spherical.theta += (targetSpherical.theta - spherical.theta) * 0.08;
        spherical.phi += (targetSpherical.phi - spherical.phi) * 0.08;
        spherical.radius += (targetSpherical.radius - spherical.radius) * 0.08;
        currentLookAt.lerp(lookAtTarget, 0.08);

        camera.position.set(
          currentLookAt.x + spherical.radius * Math.sin(spherical.phi) * Math.sin(spherical.theta),
          currentLookAt.y + spherical.radius * Math.cos(spherical.phi),
          currentLookAt.z + spherical.radius * Math.sin(spherical.phi) * Math.cos(spherical.theta)
        );
        camera.lookAt(currentLookAt);

        if (!reducedMotion) {{
          coreMesh.rotation.y += dt * 0.35;
          coreWire.rotation.y -= dt * 0.2;
          orbitRing.rotation.z += dt * 0.25;
          stars.rotation.y += dt * 0.015;

          domainNodes.forEach(n => {{
            n.satGroup.rotation.y += dt * 0.55;
            const selected = selectedCatId === n.id;
            n.mesh.scale.setScalar(selected ? 1.26 : 1.0);
            n.line.material.opacity = selected ? 0.85 : 0.28;
          }});

          pulseParticles.forEach(p => {{
            p.t = (p.t + dt * 0.42) % 1;
            p.mesh.position.lerpVectors(p.start, p.end, p.t);
          }});
        }}

        renderer.render(scene, camera);
        updateLabel(coreLabel, coreGroup.position, 1.55);
        domainNodes.forEach(n => updateLabel(n.labelEl, n.mesh.position, 0.78));
      }}
      requestAnimationFrame(animate);
    }})();

    // Init
    renderNodeBar();
    renderInspector();
    updateConfigurator();
  </script>
</body>
</html>"""
