#!/usr/bin/env python3
"""Generate self-hosted SVG cards for the GitHub profile README."""
import json
import os
import urllib.error
import urllib.request
from collections import Counter
from html import escape
from pathlib import Path

USERNAME = "Yash08official"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = Path("assets")
OUT.mkdir(exist_ok=True)

def api(path):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Authorization": f"Bearer {TOKEN}" if TOKEN else "",
            "User-Agent": "profile-readme-stats-generator",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)

def svg_start(width, height, title):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1b1b2f"/><stop offset="1" stop-color="#161b22"/></linearGradient></defs>
<rect width="100%" height="100%" rx="14" fill="url(#bg)" stroke="#30363d"/>
<style>text{{font-family:Segoe UI,Arial,sans-serif}} .muted{{fill:#9ca3af}} .main{{fill:#c9d1d9}} .accent{{fill:#79c0ff}}</style>
'''

def write_svg(name, content):
    (OUT / name).write_text(content + "</svg>\n", encoding="utf-8")

user = api(f"/users/{USERNAME}")
repos = api(f"/users/{USERNAME}/repos?per_page=100&type=owner&sort=updated")
repos = [r for r in repos if not r.get("fork", False)]
stars = sum(r.get("stargazers_count", 0) for r in repos)
forks = sum(r.get("forks_count", 0) for r in repos)
languages = Counter()
for repo in repos:
    try:
        languages.update(api(f"/repos/{USERNAME}/{repo['name']}/languages"))
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
        continue

stats = [
    ("Public repositories", str(user.get("public_repos", 0))),
    ("Stars earned", str(stars)),
    ("Forks", str(forks)),
    ("Followers", str(user.get("followers", 0))),
]
svg = svg_start(495, 190, f"{USERNAME} GitHub statistics")
svg += f'<text x="28" y="38" font-size="20" font-weight="600" class="accent">{USERNAME}</text>'
svg += '<text x="28" y="61" font-size="11" class="muted">PUBLIC GITHUB PROFILE STATISTICS</text>'
for i, (label, value) in enumerate(stats):
    x = 28 + (i % 2) * 230
    y = 105 + (i // 2) * 55
    svg += f'<text x="{x}" y="{y}" font-size="22" font-weight="600" class="main">{escape(value)}</text>'
    svg += f'<text x="{x}" y="{y+19}" font-size="12" class="muted">{escape(label)}</text>'
svg += '<text x="28" y="177" font-size="10" class="muted">Updated automatically from GitHub public data</text>'
write_svg("github-stats.svg", svg)

total = sum(languages.values())
top = languages.most_common(6)
svg = svg_start(495, 190, f"{USERNAME} most used programming languages")
svg += '<text x="28" y="36" font-size="20" font-weight="600" class="accent">Most used languages</text>'
svg += '<text x="28" y="57" font-size="11" class="muted">BASED ON PUBLIC, NON-FORK REPOSITORIES</text>'
palette = ["#79c0ff", "#a5d6ff", "#d2a8ff", "#7ee787", "#ffa657", "#ff7b72"]
if total and top:
    x, y, bar_width = 28, 76, 439
    cursor = x
    for i, (lang, amount) in enumerate(top):
        segment = bar_width * amount / total
        svg += f'<rect x="{cursor:.1f}" y="{y}" width="{max(segment-2, 1):.1f}" height="10" rx="3" fill="{palette[i]}"/>'
        cursor += segment
    for i, (lang, amount) in enumerate(top):
        col = i % 2
        row = i // 2
        lx = 28 + col * 230
        ly = 111 + row * 23
        pct = amount / total * 100
        svg += f'<circle cx="{lx+5}" cy="{ly-4}" r="4" fill="{palette[i]}"/>'
        svg += f'<text x="{lx+17}" y="{ly}" font-size="12" class="main">{escape(lang)}</text>'
        svg += f'<text x="{lx+210}" y="{ly}" text-anchor="end" font-size="12" class="muted">{pct:.1f}%</text>'
else:
    svg += '<text x="28" y="105" font-size="13" class="muted">Language data is not available yet.</text>'
svg += '<text x="28" y="177" font-size="10" class="muted">Updated automatically from GitHub public data</text>'
write_svg("top-languages.svg", svg)
print("Generated assets/github-stats.svg and assets/top-languages.svg")
