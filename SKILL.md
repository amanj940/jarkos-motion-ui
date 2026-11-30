---
name: jarkos-motion-ui
description: Interactive 7-engine canvas motion & dark glassmorphic design system with RTL/LTR-aware logical CSS by Amanj Kozer (JARKOS 888).
version: 1.0.0
---

# JARKOS Motion UI — AI Agent Skill

Use this skill when building modern dark-mode portfolios, AI dashboards, developer hubs, or interactive landing pages requiring hardware-accelerated Canvas backgrounds and RTL-ready glassmorphism.

## Available Visual & Motion Themes (`data-jk-theme`)
1. `waves`: Organic golden/cyan silk waves reacting to pointer coordinates.
2. `hud`: Sci-Fi telemetry grid with falling data pulses and sharp corner brackets.
3. `glass`: Apple-inspired frosted glass (`backdrop-filter: blur(24px)`) with floating light orbs.
4. `core3d`: Spatial 3D wireframe geometry and orbital ellipses.
5. `neural`: Autonomous AI synaptic network connecting nodes to user cursor.
6. `nebula`: Deep space parallax starfield.
7. `holo`: Matrix-style emerald binary data stream.
8. `auto`: Cycles smoothly across all 7 engines every 12 seconds.

## CLI Usage for Agents
- Inspect catalog in JSON: `python3 cli/jarkos-ui.py list --json`
- Inject full system into a project: `python3 cli/jarkos-ui.py init --theme all --target ./public`
- Inject a single theme: `python3 cli/jarkos-ui.py init --theme neural --target ./public`

## Component Classes
- `.jk-card`: Interactive card with cursor-tracking radial spotlight (`--mx`, `--my`) and direction-aware (logical CSS) corner accents.
- `.jk-btn-primary`: High-contrast accent CTA button with glow shadow.
