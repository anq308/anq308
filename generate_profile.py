"""Build a monochrome GitHub profile SVG with Middle Full-Stack stack bars."""
import json
import os
from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

OWNER = "anq308"
ROOT = Path(__file__).resolve().parent

# Self-assessed Middle Full-Stack proficiency bars (realistic Middle range, 75-90%)
STACK_LEVELS = [
    ("HTML5 / CSS3 / Tailwind", 90, "Strong"),
    ("JavaScript / TypeScript", 86, "Middle+"),
    ("Vue 3 / React", 84, "Middle+"),
    ("PHP / Laravel", 82, "Middle"),
    ("REST API / SQL", 80, "Middle"),
    ("PHPUnit / Playwright", 78, "Middle"),
    ("Node.js / Git / CI", 76, "Middle"),
]


def api(path):
    headers = {"User-Agent": "anq308-profile", "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request("https://api.github.com" + path, headers=headers), timeout=30) as response:
        return json.load(response)


def collect():
    repos = []
    page = 1
    while True:
        batch = api(f"/users/{OWNER}/repos?per_page=100&page={page}")
        repos.extend(r for r in batch if not r["fork"] and r["name"] != OWNER)
        if len(batch) < 100:
            break
        page += 1
    languages = Counter()
    rows = []
    for repo in repos:
        data = api(f"/repos/{OWNER}/{repo['name']}/languages")
        languages.update(data)
        rows.append({"name": repo["name"], "languages": data, "url": repo["html_url"]})
    if not languages:
        raise RuntimeError("No language data; preserve previous charts")
    return languages, rows


def render(rows, dark):
    bg, fg, muted, line, track = (
        ("#0d1117", "#f0f0f0", "#999999", "#303030", "#242424")
        if dark
        else ("#ffffff", "#151515", "#737373", "#dedede", "#ededed")
    )
    height = 470 + 46 * len(STACK_LEVELS)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{height}" viewBox="0 0 1000 {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">anq308 / Middle Full-Stack Developer / Core Stack</title>',
        '<desc id="desc">Core Full-Stack technology stack and practical Middle-level proficiency bars.</desc>',
        f'<rect width="1000" height="{height}" fill="{bg}"/>',
    ]

    def text(x, y, value, size=20, color=fg, weight=400, spacing=0, anchor="start"):
        parts.append(
            f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial, Helvetica, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" letter-spacing="{spacing}" text-anchor="{anchor}">{escape(str(value))}</text>'
        )

    def rule(y):
        parts.append(f'<path d="M36 {y}H964" stroke="{line}"/>')

    text(36, 40, "ANQ / 308", 14, muted, spacing=3)
    text(964, 40, "MIDDLE FULL-STACK DEVELOPER", 13, muted, spacing=2, anchor="end")
    text(31, 144, "anq308", 94, weight=600, spacing=-5)
    text(36, 188, "Full-Stack Web Development · Vue 3 · TypeScript · PHP / Laravel · REST APIs · Testing", 20, muted)
    rule(222)
    text(36, 263, "01", 15, muted)
    text(92, 263, "Ключевой стек и уровень", 25, weight=600)
    text(964, 263, f"MIDDLE FULL-STACK · {len(rows):02d} REPOS", 13, muted, spacing=1, anchor="end")

    # Bar coordinates: label on left (36..300), track 310..850 (width 540), percent on right (964)
    text(310, 306, "Junior", 12, muted)
    text(580, 306, "Middle", 12, muted, anchor="middle")
    text(850, 306, "100%", 12, muted, anchor="end")

    for index, (name, pct, grade) in enumerate(STACK_LEVELS):
        y = 342 + index * 46
        text(36, y + 4, name, 19)
        parts.append(f'<rect x="310" y="{y - 12}" width="540" height="8" rx="4" fill="{track}"/>')
        parts.append(f'<rect x="310" y="{y - 12}" width="{540 * pct / 100:.2f}" height="8" rx="4" fill="{fg}"/>')
        text(964, y + 4, f"{pct}% · {grade}", 15, muted if grade == "Middle" else fg, anchor="end")

    bottom = 342 + len(STACK_LEVELS) * 46
    text(36, bottom + 18, "Практический стек full-stack разработки · интерфейсы, серверная логика, БД и автотесты", 16, muted)
    text(36, bottom + 44, "Уровень указан по практическому опыту в проектах (Middle Full-Stack).", 16, muted)
    rule(bottom + 76)
    text(36, bottom + 114, "TYPESCRIPT / JS / VUE 3 / REACT / PHP / LARAVEL / NODE.JS / SQL / PHPUNIT / PLAYWRIGHT", 13.5, muted, spacing=0.8)
    text(964, bottom + 114, datetime.now(timezone.utc).strftime("%d.%m.%Y"), 14, muted, anchor="end")
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    src_path = ROOT / "language-source.json"
    try:
        languages, rows = collect()
        src_path.write_text(
            json.dumps(
                {
                    "updated": datetime.now(timezone.utc).isoformat(),
                    "languages": dict(languages),
                    "repositories": rows,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
    except Exception:
        if not src_path.exists():
            raise
        cached = json.loads(src_path.read_text(encoding="utf-8"))
        languages = Counter(cached.get("languages", {}))
        rows = cached.get("repositories", [])
    for dark in (False, True):
        name = "profile-dark.svg" if dark else "profile-light.svg"
        (ROOT / name).write_text(render(rows, dark), encoding="utf-8")
    print(json.dumps({"repos": len(rows), "stack": [s[0] for s in STACK_LEVELS]}, ensure_ascii=False))
