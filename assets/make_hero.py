"""Draw the README hero (light and dark) from benchmark/results/heldout3/.

usage: python3 assets/make_hero.py   (then rsvg-convert renders the PNGs)
Emphasis form: Answer Concisely in the accent blue, every comparison in neutral gray, values labeled on every bar.
"""
import json
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
rows = [json.loads(l) for f in sorted((ROOT / "benchmark/results/heldout3").glob("*.jsonl"))
        for l in f.read_text().splitlines() if l.strip()]


def mean_tokens(model, arm, kind="qa"):
    return st.mean(r["reply_tokens_o200k"] for r in rows if r["model"] == model and r["arm"] == arm and r["kind"] == kind)


SESSION, REMINDER, CAVE_SESSION, CAVE_TURN = 63, 5, 1128, 90
PANELS = [
    ("Instructions added", "tokens on the first prompt", [
        ("Answer Concisely", SESSION + REMINDER, True),
        ("caveman (as installed)", CAVE_SESSION + CAVE_TURN, False),
        ("No instruction", 0, False)]),
    ("Chat answer, Opus 5.5", "average reply, 10 new questions", [
        ("Answer Concisely", mean_tokens("opus", "ac_v4"), True),
        ("caveman (as installed)", mean_tokens("opus", "caveman"), False),
        ("No instruction", mean_tokens("opus", "none"), False)]),
    ("Chat answer, smaller models", "same questions, Sonnet and Haiku", [
        ("Sonnet · Answer Concisely", mean_tokens("sonnet", "ac_v4"), True),
        ("Sonnet · caveman", mean_tokens("sonnet", "caveman"), False),
        ("Haiku · Answer Concisely", mean_tokens("haiku", "ac_v4"), True),
        ("Haiku · caveman", mean_tokens("haiku", "caveman"), False)]),
]
THEMES = {
    "light": dict(bg="#fcfcfb", ink="#0b0b0b", ink2="#52514e", muted="#898781", axis="#c3c2b7", accent="#2a78d6", gray="#b8b6ae"),
    "dark": dict(bg="#1a1a19", ink="#f0efec", ink2="#c3c2b7", muted="#898781", axis="#383835", accent="#3987e5", gray="#5f5e5a"),
}
W, H, X0, COLW, BARMAX = 1600, 900, 96, 488, 380
SCALE = BARMAX / 1218  # one shared token scale across all panels


def bar(x, y, w, h, fill, r=4):
    if w <= 2 * r:
        return f'<rect x="{x}" y="{y}" width="{max(w, 1):.2f}" height="{h}" fill="{fill}"/>'
    return (f'<path d="M{x:.2f},{y:.2f} H{x + w - r:.2f} A{r},{r} 0 0 1 {x + w:.2f},{y + r:.2f} '
            f'V{y + h - r:.2f} A{r},{r} 0 0 1 {x + w - r:.2f},{y + h:.2f} H{x:.2f} Z" fill="{fill}"/>')


def svg(theme):
    t = THEMES[theme]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">',
         '<title id="t">Answer Concisely benchmark results</title>']
    desc = "; ".join(f"{p[0]}: " + ", ".join(f"{lab} {round(v):,}" for lab, v, _ in p[2]) for p in PANELS)
    o.append(f'<desc id="d">{desc}. Tokens counted with tiktoken o200k_base.</desc>')
    o.append(f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>')
    o.append('<g font-family="Inter, \'DM Sans\', system-ui, -apple-system, \'Segoe UI\', sans-serif">')
    o.append(f'<text x="{X0}" y="186" font-size="104" font-weight="650" letter-spacing="-3" fill="{t["ink"]}">'
             f'Answer concisely<tspan fill="{t["accent"]}">.</tspan></text>')
    o.append(f'<text x="{X0 + 4}" y="248" font-size="32" fill="{t["ink2"]}">'
             'Concise, not caveman. Plain sentences, and replies as short as caveman\'s or shorter.</text>')
    for i, (title, sub, items) in enumerate(PANELS):
        x = X0 + i * COLW
        o.append(f'<text x="{x}" y="358" font-size="24" font-weight="600" fill="{t["ink"]}">{title}</text>')
        o.append(f'<text x="{x}" y="388" font-size="18" fill="{t["muted"]}">{sub}</text>')
        step = 104 if len(items) == 3 else 78
        top = 432
        for j, (lab, v, hi) in enumerate(items):
            y = top + j * step
            o.append(f'<text x="{x}" y="{y}" font-size="19" font-weight="{600 if hi else 400}" fill="{t["ink"] if hi else t["ink2"]}">{lab}</text>')
            w = v * SCALE
            o.append(bar(x + 1, y + 16, w, 24, t["accent"] if hi else t["gray"]))
            o.append(f'<text x="{x + 1 + w + 12:.1f}" y="{y + 35}" font-size="20" font-weight="{650 if hi else 450}" '
                     f'fill="{t["ink"] if hi else t["ink2"]}">{round(v):,}</text>')
    o.append(f'<text x="{X0}" y="826" font-size="17" fill="{t["muted"]}">Tokens on one shared scale · 10 new chat questions, Dec 1 2026 · '
             'Opus: 2 runs per question (1 with no instruction); Sonnet, Haiku: 1 · tiktoken o200k_base</text>')
    o.append(f'<text x="{X0}" y="852" font-size="17" fill="{t["muted"]}">caveman v5.1.0 with its session rules and per-turn reminder · '
             'Full results, including where caveman wins: BENCHMARK.md</text>')
    o.append('</g></svg>')
    return "\n".join(o) + "\n"


for theme in THEMES:
    (ROOT / f"assets/hero-{theme}.svg").write_text(svg(theme))
print("\n".join(f"{p[0]}: " + ", ".join(f"{lab}={v:.1f}" for lab, v, _ in p[2]) for p in PANELS))
