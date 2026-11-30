# JARKOS Motion UI ✨

A zero-dependency motion and glassmorphism UI engine: 7 canvas-physics themes, an AI-agent skill installer, and a design-brief generator. Built for dark dashboards, portfolios, and landing pages, with first-class Arabic and Kurdish (RTL) support.

**[▶ Live gallery](https://amanj940.github.io/jarkos-motion-ui/docs/)** · MIT License · by [Amanj Kozer (JARKOS 888)](https://github.com/amanj940), Erbil

![Waves](docs/screenshots/waves.png)
![Cyber HUD](docs/screenshots/hud.png)
![Neural AI](docs/screenshots/neural.png)
![RTL with Hologram](docs/screenshots/rtl-holo.png)

## 🎨 Themes

| Theme | Motion | Intensity |
|---|---|---|
| `waves` | Sine waves that follow the pointer | low |
| `hud` | PCB pulses, rotating HUD rings, laser scanline | high |
| `glass` | Frosted glass with drifting light orbs | medium |
| `core3d` | Rotating 3D wireframe core | medium |
| `neural` | 42 linked nodes that connect to the cursor | high |
| `nebula` | Parallax starfield in three depth layers | low |
| `holo` | Falling binary data columns | medium |
| `auto` | Cycles through all themes every 12 seconds | — |

## 🚀 Quick start

Install into any project with the CLI (Python 3.8+, no other dependencies):

```bash
python3 cli/jarkos-ui.py list
python3 cli/jarkos-ui.py init --target ./my-site
```

Then add two lines to your HTML:

```html
<html dir="rtl" lang="ar" data-jk-theme="waves">
<link rel="stylesheet" href="./jarkos-ui/jarkos-ui.css">
<script src="./jarkos-ui/jarkos-motion.js" defer></script>
```

Switch at runtime:

```js
JarkosMotion.setMode('neural');  // or 'auto'
JarkosMotion.setSpeed(1.5);      // 0 to 3
```

## 🤖 Install for AI coding agents

Give your agent the design system as project instructions:

```bash
python3 cli/jarkos-ui.py init --ai all --target .
# or pick agents: --ai claude,cursor,windsurf,copilot,gemini
```

| Agent | File written |
|---|---|
| Claude Code | `.claude/skills/jarkos-motion-ui/SKILL.md` |
| Cursor | `.cursor/rules/jarkos-motion-ui.mdc` |
| Windsurf | `.windsurf/rules/jarkos-motion-ui.md` |
| GitHub Copilot | `.github/copilot-instructions.md` (appended block) |
| Gemini CLI | `GEMINI.md` (appended block) |

Re-running the command replaces the appended block instead of duplicating it.

## 🧭 Generate a design brief

```bash
python3 cli/jarkos-ui.py generate "AI agent dashboard for monitoring MCP servers" --rtl
```

This writes `design-system/MASTER.md` (chosen theme, palette, motion rules, RTL notes, and anti-patterns to avoid) and `design-system/tokens.css`. Theme selection is keyword-based; use `--style <id>` to force one.

## 🌐 RTL and LTR

Direction-sensitive parts of the CSS (such as the HUD corner accents) use logical CSS properties (`inset-inline-end`, `border-inline-end`), so they mirror on right-to-left pages. The canvas engines themselves are direction-agnostic: their animations do not flip. Use `dir="rtl"` on `<html>` and an Arabic-capable font such as Cairo for body text. More direction-aware styling is planned.

## 🛠 Development

- `engines/jarkos-motion.js`: canvas engine. Reduced-motion users get a slower animation, not a hidden canvas.
- `themes/`: CSS per theme; `jarkos-all.css` bundles all of them.
- `cli/jarkos-ui.py`: installer, search and generator. `search` queries the data, `generate` builds a design system, and `init --ai claude` installs the skill with its scripts and data.
- `skills/jarkos-motion-ui/`: the skill. `SKILL.md` is the agent instructions, `data/*.csv` holds the design data (styles, palettes, typography, motion, RTL, rules, anti-patterns), and `scripts/search.py` runs BM25 search and generates `MASTER.md` and `tokens.css`.
- `docs/index.html`: the live gallery. The site root redirects here.

Check syntax with `node --check engines/jarkos-motion.js` and `python3 -m py_compile cli/jarkos-ui.py`.

## 📄 License

MIT. See [LICENSE](LICENSE).
