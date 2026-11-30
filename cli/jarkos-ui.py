#!/usr/bin/env python3
"""
JARKOS Motion UI — CLI (v1.1.0)
Commands: list, init (with --ai), search, generate.
Author: Amanj Kozer (JARKOS 888) — MIT License
"""
import argparse, importlib.util, json, os, shutil, sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_PATH = os.path.join(ROOT_DIR, "catalog.json")
THEMES_DIR = os.path.join(ROOT_DIR, "themes")
ENGINE_PATH = os.path.join(ROOT_DIR, "engines", "jarkos-motion.js")
SKILL_DIR = os.path.join(ROOT_DIR, "skills", "jarkos-motion-ui")
SKILL_PATH = os.path.join(SKILL_DIR, "SKILL.md")
SEARCH_PATH = os.path.join(SKILL_DIR, "scripts", "search.py")

MARK_START = "<!-- jarkos-motion-ui:start -->"
MARK_END = "<!-- jarkos-motion-ui:end -->"

# Where each agent reads project instructions. Only Claude Code gets the full bundle
# (SKILL.md + scripts + data), because it is the one that runs the search script.
AI_TARGETS = {
    "claude":   ".claude/skills/jarkos-motion-ui/SKILL.md",
    "cursor":   ".cursor/rules/jarkos-motion-ui.mdc",
    "windsurf": ".windsurf/rules/jarkos-motion-ui.md",
    "copilot":  ".github/copilot-instructions.md",
    "gemini":   "GEMINI.md",
}


def load_search_module():
    spec = importlib.util.spec_from_file_location("jarkos_search", SEARCH_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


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


def cmd_search(args):
    mod = load_search_module()
    argv = [args.query, "-n", str(args.n)]
    if args.domain:
        argv += ["--domain", args.domain]
    if args.json:
        argv.append("--json")
    mod.main(argv)


def cmd_generate(args):
    mod = load_search_module()
    ds = mod.design_system(args.prompt, rtl=args.rtl, style_id=args.style, stack_id=args.stack)
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "MASTER.md"), "w", encoding="utf-8") as f:
        f.write(mod.render_master(ds))
    with open(os.path.join(args.out, "tokens.css"), "w", encoding="utf-8") as f:
        f.write(mod.render_tokens(ds))
    print(f"🎯 Theme selected: {ds['style']['id']} ({ds['style']['name']})")
    print(f"📄 {os.path.join(args.out, 'MASTER.md')}")
    print(f"🎨 {os.path.join(args.out, 'tokens.css')}")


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


def install_claude_bundle(target):
    """Copy SKILL.md, scripts/ and data/ so Claude Code can run search.py in this project."""
    dest = os.path.join(target, AI_TARGETS["claude"]).rsplit("/SKILL.md", 1)[0]
    os.makedirs(dest, exist_ok=True)
    shutil.copy2(SKILL_PATH, os.path.join(dest, "SKILL.md"))
    for sub in ("scripts", "data"):
        shutil.copytree(os.path.join(SKILL_DIR, sub), os.path.join(dest, sub), dirs_exist_ok=True)
    return dest


def write_ai_file(kind, rel_path, target):
    dest = os.path.join(target, rel_path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)

    if kind == "cursor":
        content = ("---\n"
                   f"description: {skill_description()}\n"
                   "globs:\n"
                   "alwaysApply: false\n"
                   "---\n\n" + skill_body())
        with open(dest, "w", encoding="utf-8") as f:
            f.write(content)
        return dest

    if kind == "windsurf":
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
        if kind == "claude":
            folder = install_claude_bundle(target)
            print(f"🤖 claude    → {os.path.relpath(folder, target)}/ (SKILL.md + scripts + data)")
        else:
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


def main():
    parser = argparse.ArgumentParser(description="JARKOS Motion UI CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List all available visual & motion styles")
    p_list.add_argument("--json", action="store_true", help="Output as JSON for AI Agents")
    p_list.set_defaults(func=cmd_list)

    p_search = sub.add_parser("search", help="BM25 search over the design-intelligence data")
    p_search.add_argument("query", help='e.g. "radar dashboard" or "arabic rtl layout"')
    p_search.add_argument("--domain", choices=["styles", "palettes", "typography", "motion", "rtl", "rules", "anti_patterns", "stacks", "charts", "ux", "reasoning"])
    p_search.add_argument("-n", type=int, default=3)
    p_search.add_argument("--json", action="store_true")
    p_search.set_defaults(func=cmd_search)

    p_init = sub.add_parser("init", help="Install JARKOS Motion UI into a project")
    p_init.add_argument("--theme", default="all", help="Theme ID (waves, hud, glass, core3d, neural, nebula, holo, or all)")
    p_init.add_argument("--target", default=".", help="Target project directory")
    p_init.add_argument("--ai", help="Also install agent instructions: claude, cursor, windsurf, copilot, gemini (comma-separated) or 'all'")
    p_init.set_defaults(func=cmd_init)

    p_gen = sub.add_parser("generate", help="Generate MASTER.md and tokens.css for a design brief")
    p_gen.add_argument("prompt", help='Design brief, e.g. "AI SaaS dashboard"')
    p_gen.add_argument("--rtl", action="store_true", help="Target Arabic/Kurdish RTL layout")
    p_gen.add_argument("--style", help="Force a style id instead of auto-selecting")
    p_gen.add_argument("--stack", help="Add stack guidance: html-tailwind, react, nextjs, vue, svelte, three-js, flutter, shadcn-ui")
    p_gen.add_argument("--out", default="design-system", help="Output directory")
    p_gen.set_defaults(func=cmd_generate)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
