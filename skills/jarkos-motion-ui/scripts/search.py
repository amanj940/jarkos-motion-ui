#!/usr/bin/env python3
"""
JARKOS Motion UI — design intelligence search (BM25 over CSV domains).

Usage:
  search.py "<query>" [--domain <name>] [-n 3] [--json]
  search.py --design-system "<brief>" [--rtl] [--style <id>] [--stack <id>] [--out design-system]

Data lives in ../data relative to this file, so the script works both in the repo
(skills/jarkos-motion-ui/scripts) and in an installed skill folder.
Standard library only.
"""
import argparse, csv, json, math, os, re
from collections import Counter

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
DOMAINS = ["styles", "palettes", "typography", "motion", "rtl", "rules", "anti_patterns",
           "stacks", "charts", "ux", "reasoning"]
K1, B = 1.5, 0.75
STOP = {"a", "an", "the", "and", "or", "of", "for", "to", "in", "on", "with", "my", "our",
        "is", "are", "this", "that", "it", "be", "we", "i", "build", "make", "design", "need"}
CHART_HINTS = {"chart", "charts", "graph", "analytics", "dashboard", "metrics", "stats", "data", "kpi"}
TOKEN_NAMES = {  # palette column -> CSS custom property read by themes/*.css
    "bg": "--jk-bg-base", "surface": "--jk-surface", "accent": "--jk-accent",
    "accent_strong": "--jk-accent-strong", "secondary": "--jk-secondary",
}


def tokenize(text):
    return [t for t in re.findall(r"\w+", text.lower()) if t not in STOP]


def load(domain):
    path = os.path.join(DATA_DIR, f"{domain}.csv")
    if not os.path.exists(path):
        raise SystemExit(f"missing data file: {path}")
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def doc_text(row):
    # Keyword fields count twice so explicit tags outrank incidental word matches.
    tags = " ".join(row.get(k, "") for k in ("keywords", "product_keywords"))
    return " ".join(row.values()) + " " + tags.replace("|", " ")


def bm25(query, rows):
    docs = [tokenize(doc_text(r)) for r in rows]
    n = len(docs)
    if n == 0:
        return []
    avgdl = sum(len(d) for d in docs) / n
    df = Counter()
    for d in docs:
        df.update(set(d))
    q_terms = set(tokenize(query))
    scored = []
    for row, d in zip(rows, docs):
        tf = Counter(d)
        s = 0.0
        for term in q_terms:
            if term not in tf:
                continue
            idf = math.log((n - df[term] + 0.5) / (df[term] + 0.5) + 1)
            f = tf[term]
            s += idf * f * (K1 + 1) / (f + K1 * (1 - B + B * len(d) / avgdl))
        if s > 0:
            scored.append((s, row))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored


def search(query, domain=None, n=3):
    domains = [domain] if domain else DOMAINS
    hits = []
    for dom in domains:
        for score, row in bm25(query, load(dom)):
            hits.append({"domain": dom, "score": round(score, 3), "row": row})
    hits.sort(key=lambda h: h["score"], reverse=True)
    return hits[:n]


def by_id(domain, row_id):
    for r in load(domain):
        if r.get("id") == row_id:
            return r
    return None


def css_value(v):
    # CSV stores rgba components with semicolons so the file needs no quoting.
    return v.replace(";", ",") if v.startswith("rgba") else v


def pick_style_from_rule(rule):
    """reasoning.csv lists preferred styles separated by |; use the first one that exists."""
    for candidate in rule["preferred_style"].split("|"):
        row = by_id("styles", candidate.strip())
        if row:
            return row
    return None


def design_system(brief, rtl=False, style_id=None, stack_id=None):
    reason = None
    if style_id:
        style = by_id("styles", style_id)
        if style is None:
            raise SystemExit(f"unknown style id: {style_id}")
    else:
        rule_hits = bm25(brief, load("reasoning"))
        style = None
        for _, rule in rule_hits:
            style = pick_style_from_rule(rule)
            if style:
                reason = rule
                break
        if style is None:
            top = search(brief, "styles", 1)
            style = top[0]["row"] if top else by_id("styles", "waves")
    theme = style["id"]

    palette = by_id("palettes", theme) or by_id("palettes", "waves")
    motion = next((r for r in load("motion") if r["theme"] == theme), None)

    typo_rows = load("typography")
    if rtl:
        # JetBrains Mono has no Arabic glyphs, so RTL headings must use an Arabic-capable face.
        typo_rows = [r for r in typo_rows if r["heading_font"] in ("Cairo", "Noto Naskh Arabic")]
    typo_hits = bm25(brief + (" arabic rtl" if rtl else ""), typo_rows)
    typography = typo_hits[0][1] if typo_hits else by_id("typography", "classic-arabic")

    anti = [h["row"] for h in search(brief, "anti_patterns", 5)]
    ux = [h["row"] for h in search(brief + (" rtl arabic" if rtl else ""), "ux", 6)]
    charts = []
    if CHART_HINTS & set(tokenize(brief)):
        charts = [h["row"] for h in search(brief, "charts", 2)]
    stack = by_id("stacks", stack_id) if stack_id else None
    if stack_id and stack is None:
        raise SystemExit(f"unknown stack id: {stack_id}")

    return {
        "brief": brief, "rtl": rtl, "style": style, "palette": palette, "motion": motion,
        "typography": typography, "reason": reason, "anti": anti, "ux": ux, "charts": charts,
        "stack": stack, "rules": load("rules"), "rtl_rules": load("rtl") if rtl else [],
    }


def render_master(ds):
    style, pal, mot, typo = ds["style"], ds["palette"], ds["motion"], ds["typography"]
    dir_attr = 'dir="rtl" lang="ar"' if ds["rtl"] else 'dir="ltr" lang="en"'
    lines = ["# MASTER.md — JARKOS Motion Design System", "",
             f"**Brief:** {ds['brief']}",
             f"**Direction:** {'RTL (Arabic / Kurdish)' if ds['rtl'] else 'LTR'}", "",
             "## Style", f"- Theme: `{style['id']}` — {style['name']} ({style['category']})",
             f"- Engine: {style['engine']}",
             f"- Best for: {style['best_for'].replace('|', ', ')}", f"- Radius: {style['radius']}"]
    if ds["reason"]:
        lines += [f"- Why: {ds['reason']['rationale']}"]
    lines += [""]
    if mot:
        lines += ["## Motion", f"- {mot['motion']}", f"- Intensity: {mot['intensity']}",
                  f"- Reduced motion: {mot['reduced_motion']}", ""]
    if pal:
        lines += ["## Palette", "| Token | Value |", "|---|---|"]
        for k in ["bg", "surface", "accent", "accent_strong", "secondary"]:
            lines.append(f"| {k} | `{css_value(pal[k])}` |")
        lines.append("")
    typo_heading = ds["typography"]
    lines += ["## Typography",
              f"- Heading: {typo_heading['heading_font']} · Body: {typo_heading['body_font']}",
              f"- Mood: {typo_heading['mood']} · RTL: {typo_heading['rtl_support']}",
              f"- Note: {typo_heading['notes']}", ""]
    lines += ["## HTML"]
    if mot:
        lines += ["```html", f'<html {dir_attr} data-jk-theme="{style["id"]}">',
                  '<link rel="stylesheet" href="./jarkos-ui/jarkos-ui.css">',
                  '<script src="./jarkos-ui/jarkos-motion.js" defer></script>', "```", ""]
    else:
        lines += ["```html", f"<html {dir_attr}>",
                  '<link rel="stylesheet" href="./tokens.css">', "```",
                  "This style is CSS-only, so no canvas engine is loaded.", ""]
    if ds["stack"]:
        lines += [f"## Stack: {ds['stack']['name']}", f"- {ds['stack']['guidance']}",
                  f"- Avoid: {ds['stack']['avoid']}", ""]
    if ds["charts"]:
        lines += ["## Charts"] + [f"- {c['name']}: {c['best_for']} (avoid: {c['avoid']})"
                                  for c in ds["charts"]] + [""]
    lines += ["## UX guidelines"] + [f"- {u['rule']}" for u in ds["ux"]] + [""]
    lines += ["## Rules"] + [f"- {r['rule']}" for r in ds["rules"]] + [""]
    if ds["rtl_rules"]:
        lines += ["## RTL rules"] + [f"- {r['rule']}" for r in ds["rtl_rules"]] + [""]
    lines += ["## Anti-patterns to avoid"] + [f"- **{a['id']}:** {a['rule']}" for a in ds["anti"]]
    if ds["reason"]:
        lines += [f"- **{ds['reason']['id']}:** avoid {ds['reason']['pair_avoid']} for this product type"]
    lines += ["", "_Generated by search.py --design-system. Tokens are in tokens.css._", ""]
    return "\n".join(lines)


def render_tokens(ds):
    pal = ds["palette"]
    lines = [f"  {TOKEN_NAMES[k]}: {css_value(pal[k])};" for k in TOKEN_NAMES]
    return (f"/* Generated by search.py — theme: {ds['style']['id']} */\n"
            ":root {\n" + "\n".join(lines) + "\n}\n")


def print_hits(hits):
    for h in hits:
        row = h["row"]
        title = row.get("name") or row.get("id") or ""
        body = (row.get("rule") or row.get("guidance") or row.get("motion")
                or row.get("best_for") or row.get("rationale") or row.get("mood") or "")
        print(f"[{h['domain']}] {title} (score {h['score']})\n    {body}")


def main(argv=None):
    p = argparse.ArgumentParser(description="JARKOS Motion UI design intelligence search")
    p.add_argument("query", nargs="?", help="search text, or the brief with --design-system")
    p.add_argument("--domain", choices=DOMAINS)
    p.add_argument("-n", type=int, default=3)
    p.add_argument("--json", action="store_true")
    p.add_argument("--design-system", action="store_true", help="write MASTER.md and tokens.css")
    p.add_argument("--rtl", action="store_true")
    p.add_argument("--style", help="force a style id instead of auto-selecting")
    p.add_argument("--stack", help="add stack guidance, e.g. react, nextjs, vue")
    p.add_argument("--out", default="design-system")
    args = p.parse_args(argv)

    if not args.query:
        p.error("a query is required")

    if args.design_system:
        ds = design_system(args.query, rtl=args.rtl, style_id=args.style, stack_id=args.stack)
        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, "MASTER.md"), "w", encoding="utf-8") as f:
            f.write(render_master(ds))
        with open(os.path.join(args.out, "tokens.css"), "w", encoding="utf-8") as f:
            f.write(render_tokens(ds))
        print(f"theme: {ds['style']['id']} ({ds['style']['name']})")
        if ds["reason"]:
            print(f"reason: {ds['reason']['id']}")
        print(f"wrote {os.path.join(args.out, 'MASTER.md')} and tokens.css")
        return

    hits = search(args.query, args.domain, args.n)
    if args.json:
        print(json.dumps([{"domain": h["domain"], "score": h["score"], **h["row"]} for h in hits],
                         ensure_ascii=False, indent=2))
    elif not hits:
        print("no matches; try broader keywords or another --domain")
    else:
        print_hits(hits)


if __name__ == "__main__":
    main()
