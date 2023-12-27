"""Regenerate the 1200x630 share image (og.png) for every case study.

Reads `title` and `results` from each content/work/<slug>/index.md front matter
and renders og.png next to it with rsvg-convert.

Run from the site root:  python3 -I tools/og/make_og.py
"""
import html
import pathlib
import re
import subprocess
import textwrap

ROOT = pathlib.Path(__file__).resolve().parents[2]
FONT = "Inter, DejaVu Sans, Arial, sans-serif"


def front_matter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        raise ValueError("no front matter")
    fm = m.group(1)
    title = re.search(r'^title:\s*"(.*)"\s*$', fm, re.M).group(1)
    block = re.search(r"^results:\n((?:\s+-\s.*\n?)+)", fm, re.M)
    results = re.findall(r'^\s+-\s+"(.*)"\s*$', block.group(1), re.M) if block else []
    return title, results


def og_svg(title, results):
    lines = textwrap.wrap(title, 30, break_on_hyphens=False)
    if len(lines) > 3:
        raise ValueError(f"title too long for the card (>3 lines): {title}")
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">',
        '<rect width="1200" height="630" fill="#111827"/>',
        '<rect width="16" height="630" fill="#60a5fa"/>',
        f'<text x="80" y="110" font-family="{FONT}" font-size="30" fill="#9ca3af">Irfan Danish · Case study</text>',
    ]
    y = 210
    for ln in lines:
        parts.append(f'<text x="80" y="{y}" font-family="{FONT}" font-size="54" font-weight="700" '
                     f'fill="#f9fafb">{html.escape(ln)}</text>')
        y += 68
    y += 30
    for r in results[:2]:
        parts.append(f'<text x="80" y="{y}" font-family="{FONT}" font-size="30" fill="#93c5fd">'
                     f'→ {html.escape(r)}</text>')
        y += 46
    parts.append(f'<text x="80" y="590" font-family="{FONT}" font-size="26" fill="#6b7280">irfandanish.com</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def main():
    for page in sorted((ROOT / "content" / "work").glob("*/index.md")):
        title, results = front_matter(page.read_text(encoding="utf-8"))
        svg = page.parent / "og.svg"
        svg.write_text(og_svg(title, results), encoding="utf-8")
        subprocess.run(["rsvg-convert", "-w", "1200", "-h", "630", str(svg), "-o", str(page.parent / "og.png")],
                       check=True)
        svg.unlink()
        print("og.png ←", page.parent.name, "|", title)


if __name__ == "__main__":
    main()
