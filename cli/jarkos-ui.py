#!/usr/bin/env python3
"""
JARKOS Motion UI - CLI & AI Design System Injector (v1.1.0)
Author: Amanj Kozer (JARKOS 888) — MIT License
"""
import argparse, json, os, re, shutil, sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_PATH = os.path.join(ROOT_DIR, "catalog.json")
THEMES_DIR = os.path.join(ROOT_DIR, "themes")
ENGINE_PATH = os.path.join(ROOT_DIR, "engines", "jarkos-motion.js")
SKILL_PATH = os.path.join(ROOT_DIR, "SKILL.md")

MARK_START = "<!-- jarkos-motion-ui:start -->"
MARK_END = "<!-- jarkos-motion-ui:end -->"

# Where each AI coding agent looks for project instructions / skills.
AI_TARGETS = {
    "claude":   ".claude/skills/jarkos-motion-ui/SKILL.md",
    "cursor":   ".cursor/rules/jarkos-motion-ui.mdc",
    "windsurf": ".windsurf/rules/jarkos-motion-ui.md",
    "copilot":  ".github/copilot-instructions.md",
    "gemini":   "GEMINI.md",
}


def load_catalog():
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def cmd_list(args):
    data = load_catalog()
    if args.json:
        print(json.dumps(data["styles"], ensure_ascii=False, indent=2))
        return
    print(f"\n✨ {data['name']} v{data['version']} — Available Styles:\n")
    for s in data["styles"]:
        print(f"  • [{s['id']:<7}] {s['name']:<16} | {s['category']:<20} | Accent: {s['accent']}")
        print(f"              {s['description']}\n")


def skill_body():
    """SKILL.md without its YAML frontmatter."""
    text = open(SKILL_PATH, encoding="utf-8").read()
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            return parts[2].lstrip("\n")
    return text


def skill_description():
    for line in open(SKILL_PATH, encoding="utf-8").read().splitlines():
        if line.startswith("description:"):
            return line.split(":", 1)[1].strip()
    return "JARKOS Motion UI design system"


def write_ai_file(kind, rel_path, target):
    dest = os.path.join(target, rel_path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)

    if kind == "cursor":
        content = (
            "---\n"
            f"description: {skill_description()}\n"
            "globs:\n"
            "alwaysApply: false\n"
            "---\n\n"
            + skill_body()
        )
        with open(dest, "w", encoding="utf-8") as f:
            f.write(content)
        return dest

    if kind in ("claude", "windsurf"):
        shutil.copy2(SKILL_PATH, dest)
        return dest

    # copilot / gemini: append a delimited block, replacing it if it already exists
    block = f"{MARK_START}\n{skill_body().strip()}\n{MARK_END}\n"
    existing = open(dest, encoding="utf-8").read() if os.path.exists(dest) else ""
    if MARK_START in existing and MARK_END in existing:
        head = existing.split(MARK_START, 1)[0]
        tail = existing.split(MARK_END, 1)[1]
        new = head + block + tail.lstrip("\n")
    else:
        new = (existing.rstrip() + "\n\n" if existing.strip() else "") + block
    with open(dest, "w", encoding="utf-8") as f:
        f.write(new)
    return dest


def install_ai(ai_arg, target):
    kinds = list(AI_TARGETS) if ai_arg == "all" else [k.strip() for k in ai_arg.split(",")]
    unknown = [k for k in kinds if k not in AI_TARGETS]
    if unknown:
        print(f"❌ Unknown agent(s): {', '.join(unknown)}. Choose from: {', '.join(AI_TARGETS)} or 'all'.")
        sys.exit(1)
    for kind in kinds:
        path = write_ai_file(kind, AI_TARGETS[kind], target)
        print(f"🤖 {kind:<9} → {os.path.relpath(path, target)}")


def cmd_init(args):
    target = os.path.abspath(args.target)
    assets_dir = os.path.join(target, "jarkos-ui")
    os.makedirs(assets_dir, exist_ok=True)

    shutil.copy2(ENGINE_PATH, os.path.join(assets_dir, "jarkos-motion.js"))
    if args.theme == "all":
        shutil.copy2(os.path.join(THEMES_DIR, "jarkos-all.css"), os.path.join(assets_dir, "jarkos-ui.css"))
    else:
        theme_file = os.path.join(THEMES_DIR, f"{args.theme}.css")
        if not os.path.exists(theme_file):
            print(f"❌ Theme '{args.theme}' not found. Run 'list' to see available themes.")
            sys.exit(1)
        base_css = open(os.path.join(THEMES_DIR, "base.css"), encoding="utf-8").read()
        theme_css = open(theme_file, encoding="utf-8").read()
        with open(os.path.join(assets_dir, "jarkos-ui.css"), "w", encoding="utf-8") as out:
            out.write(base_css + "\n\n" + theme_css)

    print(f"✅ JARKOS Motion UI installed into: {assets_dir}")
    print("\n📌 Add these 2 lines to your HTML:")
    print('   <link rel="stylesheet" href="./jarkos-ui/jarkos-ui.css">')
    print('   <script src="./jarkos-ui/jarkos-motion.js" defer></script>')
    if args.theme != "all":
        print(f'   And add data-jk-theme="{args.theme}" to your <html> tag.')

    if args.ai:
        print("\n🧠 Installing AI-agent instructions:")
        install_ai(args.ai, target)


DATA_DIR = os.path.join(ROOT_DIR, "data")


def load_data(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def pick_theme(prompt, intents, fallback):
    """Score each theme by how many of its intent keywords appear as whole words in the brief."""
    text = prompt.lower()
    scores = {
        t: [k for k in kws if re.search(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", text)]
        for t, kws in intents.items()
    }
    best = max(scores, key=lambda t: len(scores[t]))
    if not scores[best]:
        return fallback, []
    return best, scores[best]


def build_master(prompt, theme, matched, rtl, style_info, palette, motion, rules, anti):
    dir_attr = 'dir="rtl" lang="ar"' if rtl else 'dir="ltr" lang="en"'
    why = ", ".join(matched) if matched else "no keyword match, used fallback"
    lines = [
        "# MASTER.md — JARKOS Motion Design System",
        "",
        f"**Brief:** {prompt}",
        f"**Direction:** {'RTL (Arabic/Kurdish)' if rtl else 'LTR'}",
        "",
        "## Chosen theme",
        f"- Theme: `{theme}` ({style_info['name']}, {style_info['category']})",
        f"- Matched keywords: {why}",
        f"- Motion: {motion['motion']}",
        f"- Intensity: {motion['intensity']}",
        "",
        "## HTML",
        "```html",
        f'<html {dir_attr} data-jk-theme="{theme}">',
        '<link rel="stylesheet" href="./jarkos-ui/jarkos-ui.css">',
        '<script src="./jarkos-ui/jarkos-motion.js" defer></script>',
        "```",
        "",
        "## Palette",
        "| Token | Value |",
        "|---|---|",
    ]
    for key, val in palette.items():
        lines.append(f"| {key} | `{val}` |")
    lines += ["", "## Global rules"]
    lines += [f"- {r}" for r in rules]
    if rtl:
        lines += [
            "- RTL: set `dir` on `<html>`, use logical CSS properties everywhere, and mirror icon direction only where meaning changes.",
            "- Use an Arabic-capable font stack (e.g. Cairo) for body text.",
        ]
    lines += ["", "## Anti-patterns to avoid"]
    lines += [f"- **{a['id']}:** {a['rule']}" for a in anti]
    lines += ["", "_Generated by `jarkos-ui generate`. Tokens are in `tokens.css`._", ""]
    return "\n".join(lines)


def build_tokens(theme, palette):
    body = "\n".join(f"  --jk-{k.replace('_', '-')}: {v};" for k, v in palette.items())
    return (
        "/* Generated by jarkos-ui generate — theme: " + theme + " */\n"
        ":root {\n" + body + "\n}\n"
    )


def cmd_generate(args):
    intents = load_data("intents.json")
    palettes = load_data("palettes.json")["palettes"]
    motion_all = load_data("motion_rules.json")
    anti = load_data("anti_patterns.json")["anti_patterns"]
    catalog = {s["id"]: s for s in load_catalog()["styles"]}

    theme, matched = (args.style, []) if args.style else pick_theme(args.prompt, intents["intents"], intents["fallback"])
    if theme not in catalog:
        print(f"❌ Unknown style '{theme}'. Run 'list' to see available styles.")
        sys.exit(1)

    master = build_master(
        args.prompt, theme, matched, args.rtl,
        catalog[theme], palettes[theme], motion_all["themes"][theme],
        motion_all["global_rules"], anti,
    )
    out_dir = os.path.abspath(args.out)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "MASTER.md"), "w", encoding="utf-8") as f:
        f.write(master)
    with open(os.path.join(out_dir, "tokens.css"), "w", encoding="utf-8") as f:
        f.write(build_tokens(theme, palettes[theme]))

    print(f"🎯 Theme selected: {theme} ({catalog[theme]['name']})")
    if matched:
        print(f"   matched: {', '.join(matched)}")
    print(f"📄 {os.path.join(args.out, 'MASTER.md')}")
    print(f"🎨 {os.path.join(args.out, 'tokens.css')}")


def main():
    parser = argparse.ArgumentParser(description="JARKOS Motion UI CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List all available visual & motion styles")
    p_list.add_argument("--json", action="store_true", help="Output as JSON for AI Agents")
    p_list.set_defaults(func=cmd_list)

    p_init = sub.add_parser("init", help="Install JARKOS Motion UI into a project")
    p_init.add_argument("--theme", default="all", help="Theme ID (waves, hud, glass, core3d, neural, nebula, holo, or all)")
    p_init.add_argument("--target", default=".", help="Target project directory")
    p_init.add_argument(
        "--ai",
        help="Also install agent instructions: claude, cursor, windsurf, copilot, gemini (comma-separated) or 'all'",
    )
    p_init.set_defaults(func=cmd_init)

    p_gen = sub.add_parser("generate", help="Generate MASTER.md and tokens.css for a design brief")
    p_gen.add_argument("prompt", help='Design brief, e.g. "AI SaaS dashboard"')
    p_gen.add_argument("--rtl", action="store_true", help="Target Arabic/Kurdish RTL layout")
    p_gen.add_argument("--style", help="Force a theme id instead of auto-selecting")
    p_gen.add_argument("--out", default="design-system", help="Output directory")
    p_gen.set_defaults(func=cmd_generate)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
