#!/usr/bin/env python3
"""
JARKOS Motion UI - CLI & AI Design System Injector (v1.0.0)
Author: Amanj Kozer (JARKOS 888)
"""
import argparse, json, os, shutil, sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOG_PATH = os.path.join(ROOT_DIR, "catalog.json")
THEMES_DIR = os.path.join(ROOT_DIR, "themes")
ENGINE_PATH = os.path.join(ROOT_DIR, "engines", "jarkos-motion.js")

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

def cmd_init(args):
    target = os.path.abspath(args.target)
    assets_dir = os.path.join(target, "jarkos-ui")
    os.makedirs(assets_dir, exist_ok=True)

    # نسخ محرك الحركة والحزمة الكاملة أو الثيم المحدد
    shutil.copy2(ENGINE_PATH, os.path.join(assets_dir, "jarkos-motion.js"))
    if args.theme == "all":
        shutil.copy2(os.path.join(THEMES_DIR, "jarkos-all.css"), os.path.join(assets_dir, "jarkos-ui.css"))
    else:
        base_css = open(os.path.join(THEMES_DIR, "base.css"), encoding="utf-8").read()
        theme_file = os.path.join(THEMES_DIR, f"{args.theme}.css")
        if not os.path.exists(theme_file):
            print(f"❌ Theme '{args.theme}' not found. Run 'list' to see available themes.")
            sys.exit(1)
        theme_css = open(theme_file, encoding="utf-8").read()
        with open(os.path.join(assets_dir, "jarkos-ui.css"), "w", encoding="utf-8") as out:
            out.write(base_css + "\n\n" + theme_css)

    print(f"✅ JARKOS Motion UI installed into: {assets_dir}")
    print("\n📌 Add these 2 lines to your HTML:")
    print('   <link rel="stylesheet" href="./jarkos-ui/jarkos-ui.css">')
    print('   <script src="./jarkos-ui/jarkos-motion.js" defer></script>')
    if args.theme != "all":
        print(f'   And add data-jk-theme="{args.theme}" to your <html> tag.')

def main():
    parser = argparse.ArgumentParser(description="JARKOS Motion UI CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List all available visual & motion styles")
    p_list.add_argument("--json", action="store_true", help="Output as JSON for AI Agents")
    p_list.set_defaults(func=cmd_list)

    p_init = sub.add_parser("init", help="Install JARKOS Motion UI into a project")
    p_init.add_argument("--theme", default="all", help="Theme ID (waves, hud, glass, core3d, neural, nebula, holo, or all)")
    p_init.add_argument("--target", default=".", help="Target project directory")
    p_init.set_defaults(func=cmd_init)

    args = parser.parse_args()
    args.func(args)

if __name__ == "__main__":
    main()
