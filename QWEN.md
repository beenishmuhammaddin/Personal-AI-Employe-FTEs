# Personal AI Employee (Digital FTE) - Project Context

## Project Overview

This repository contains a **Personal AI Employee** hackathon project - a blueprint for building autonomous "Digital FTEs" (Full-Time Equivalents) that operate 24/7 to manage personal and business affairs. The project uses a **local-first, agent-driven architecture** with human-in-the-loop oversight.

**Core Concept:** Transform Claude Code from a reactive chatbot into a proactive business partner that autonomously monitors communications, manages tasks, handles accounting, and generates executive briefings.

**Tagline:** *Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.*

## Architecture

The system follows a **Perception → Reasoning → Action** pattern:

| Layer | Component | Purpose |
|-------|-----------|---------|
| **Brain** | Claude Code | Reasoning engine with Ralph Wiggum persistence loop |
| **Memory/GUI** | Obsidian (Markdown vault) | Dashboard, long-term memory, task tracking |
| **Senses (Watchers)** | Python scripts | Monitor Gmail, WhatsApp, filesystems, bank transactions |
| **Hands (MCP)** | Model Context Protocol servers | External actions (email, browser automation, payments) |

### Key Architectural Patterns

1. **Watcher Pattern:** Lightweight Python scripts run continuously, creating `.md` files in `/Needs_Action` when events occur
2. **Ralph Wiggum Loop:** A Stop hook that keeps Claude iterating until tasks are complete (prevents "lazy agent" problem)
3. **Human-in-the-Loop (HITL):** Sensitive actions require approval via file movement (`/Pending_Approval` → `/Approved`)
4. **File-Based Orchestration:** Agents communicate by writing/reading Markdown files (no complex message queues)

## Directory Structure

```
Personal-AI-Employe-FTEs/
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Main blueprint document
├── skills-lock.json          # Qwen skill registry
├── .qwen/skills/
│   └── browsing-with-playwright/   # Browser automation skill
│       ├── SKILL.md                # Skill documentation
│       ├── references/
│       │   └── playwright-tools.md # MCP tool reference (22 tools)
│       └── scripts/
│           ├── mcp-client.py       # Universal MCP client (HTTP + stdio)
│           ├── start-server.sh     # Start Playwright MCP server
│           ├── stop-server.sh      # Stop Playwright MCP server
│           └── verify.py           # Server health check
└── QWEN.md                   # This file
```

## Building and Running

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| [Claude Code](https://claude.com/product/claude-code) | Active subscription | Primary reasoning engine |
| [Obsidian](https://obsidian.md/download) | v1.10.6+ | Knowledge base & dashboard |
| [Python](https://www.python.org/downloads/) | 3.13+ | Watcher scripts & orchestration |
| [Node.js](https://nodejs.org) | v24+ LTS | MCP servers & automation |
| [GitHub Desktop](https://desktop.github.com/download/) | Latest | Version control |

**Hardware:** Minimum 8GB RAM, 4-core CPU, 20GB free disk. Recommended: 16GB RAM, 8-core CPU, SSD.

### Browser Automation Skill Setup

The project includes a Playwright-based browser automation skill for web interactions:

```bash
# Start the Playwright MCP server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Verify server is running
python .qwen/skills/browsing-with-playwright/scripts/verify.py

# Stop the server when done
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh
```

### MCP Client Usage

The `mcp-client.py` script connects to MCP servers via HTTP or stdio:

```bash
# List available tools
python mcp-client.py list --url http://localhost:8808

# Call a tool
python mcp-client.py call --url http://localhost:8808 --tool browser_navigate \
  --params '{"url": "https://example.com"}'

# Emit tool schemas as markdown
python mcp-client.py emit --url http://localhost:8808
```

### Obsidian Vault Structure (To Create)

```
AI_Employee_Vault/
├── Dashboard.md              # Real-time summary (bank balance, pending messages)
├── Company_Handbook.md       # Rules of engagement
├── Business_Goals.md         # Q1/Q2 objectives, metrics
├── Inbox/                    # Raw incoming items
├── Needs_Action/             # Items requiring processing
├── In_Progress/<agent>/      # Claimed tasks (prevents double-work)
├── Pending_Approval/         # Awaiting human approval
├── Approved/                 # Approved actions (triggers execution)
├── Done/                     # Completed tasks
├── Plans/                    # Claude-generated plans
├── Briefings/                # Monday Morning CEO briefings
└── Accounting/
    └── Current_Month.md      # Transaction log
```

## Development Conventions

### Coding Style
- **Python:** Use type hints, ABC for base classes, logging module for watchers
- **Shell Scripts:** Bash with proper error handling and PID file management
- **Markdown:** YAML frontmatter for metadata, GitHub-flavored syntax

### Testing Practices
- Each skill includes a `verify.py` script for health checks
- Server lifecycle scripts (`start-server.sh`, `stop-server.sh`) manage state via PID files
- MCP client supports both HTTP and stdio transports for flexibility

### Agent Skill Pattern
All AI functionality should be implemented as [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview):
- Skills are self-contained modules with clear entry points
- Skills include documentation (`SKILL.md`) and references
- Skills use `mcp-client.py` for external system interactions

## Hackathon Tiers

| Tier | Time | Deliverables |
|------|------|--------------|
| **Bronze** | 8-12 hrs | Obsidian vault, 1 watcher, Claude reading/writing, basic folders |
| **Silver** | 20-30 hrs | 2+ watchers, MCP server, HITL workflow, scheduling |
| **Gold** | 40+ hrs | Full integration, Odoo accounting, social media, Ralph Wiggum loop |
| **Platinum** | 60+ hrs | Cloud deployment, work-zone specialization, A2A upgrade |

## Key Files Reference

| File | Purpose |
|------|---------|
| `Personal AI Employee Hackathon 0_...md` | Complete architectural blueprint (1201 lines) |
| `.qwen/skills/browsing-with-playwright/SKILL.md` | Browser automation skill guide |
| `.qwen/skills/browsing-with-playwright/references/playwright-tools.md` | 22 MCP tool schemas |
| `.qwen/skills/browsing-with-playwright/scripts/mcp-client.py` | Universal MCP client |
| `skills-lock.json` | Qwen skill registry |

## Wednesday Research Meetings

- **When:** Every Wednesday at 10:00 PM PKT
- **Zoom:** [Join Meeting](https://us06web.zoom.us/j/87188707642?pwd=a9XloCsinvn1JzICbPc2YGUvWTbOTr.1) (ID: 871 8870 7642, Passcode: 744832)
- **YouTube:** [Panaversity Channel](https://www.youtube.com/@panaversity)

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Playwright server not responding | Run `bash scripts/stop-server.sh && bash scripts/start-server.sh` |
| Element not found in browser | Run `browser_snapshot` first to get current refs |
| Claude exits prematurely | Implement Ralph Wiggum Stop hook pattern |
| Double-work by agents | Use claim-by-move rule (`/In_Progress/<agent>/`) |
| MCP tool call fails | Check server logs, verify tool name and parameters |
