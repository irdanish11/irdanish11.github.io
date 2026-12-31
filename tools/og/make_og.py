"""Regenerate the 1200x630 share images.

Case studies: reads `title` and `results` from each content/work/<slug>/index.md
front matter and renders og.png next to it with rsvg-convert.
Home, About, Work and Writing: renders the PAGES cards below to static/images/og/.

Run from the site root:  python3 -I tools/og/make_og.py
"""
import base64
import html
import pathlib
import re
import subprocess
import textwrap

ROOT = pathlib.Path(__file__).resolve().parents[2]
FONT = "Inter, DejaVu Sans, Arial, sans-serif"
PHOTO = ROOT / "static" / "images" / "profile.jpg"

# name: (label, heading, lines). Keep lines under ~34 characters so they clear the photo.
PAGES = {
    "home": ("irfandanish.com", "Irfan Danish",
             ["AI & MLOps Engineer", "LLM agents and ML platforms", "in production"]),
    "about": ("About", "Irfan Danish",
              ["ML and AI platform engineer", "7+ years across AWS and Azure"]),
    "work": ("Irfan Danish · Work", "Case studies",
             ["LLM agent platforms and MLOps", "Cloud delivery", "Computer-vision serving"]),
    "writing": ("Irfan Danish · Writing", "Engineering notes",
                ["LLM systems and MLOps", "Cloud platforms"]),
}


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


def page_svg(label, heading, lines):
    size = 76 if len(heading) <= 13 else 64
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'width="1200" height="630" viewBox="0 0 1200 630">',
        '<rect width="1200" height="630" fill="#111827"/>',
        '<rect width="16" height="630" fill="#60a5fa"/>',
        f'<text x="80" y="110" font-family="{FONT}" font-size="30" fill="#9ca3af">{html.escape(label)}</text>',
        f'<text x="80" y="285" font-family="{FONT}" font-size="{size}" font-weight="700" '
        f'fill="#f9fafb">{html.escape(heading)}</text>',
    ]
    y = 365
    for ln in lines:
        parts.append(f'<text x="80" y="{y}" font-family="{FONT}" font-size="34" fill="#93c5fd">'
                     f'{html.escape(ln)}</text>')
        y += 52
    data = base64.b64encode(PHOTO.read_bytes()).decode()
    parts.append('<clipPath id="c"><circle cx="940" cy="315" r="170"/></clipPath>'
                 '<image x="770" y="145" width="340" height="340" clip-path="url(#c)" '
                 f'xlink:href="data:image/jpeg;base64,{data}"/>'
                 '<circle cx="940" cy="315" r="170" fill="none" stroke="#60a5fa" stroke-width="6"/>')
    if label != "irfandanish.com":
        parts.append(f'<text x="80" y="590" font-family="{FONT}" font-size="26" fill="#6b7280">irfandanish.com</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def make_pages():
    out = ROOT / "static" / "images" / "og"
    out.mkdir(parents=True, exist_ok=True)
    for name, card in PAGES.items():
        subprocess.run(["rsvg-convert", "-w", "1200", "-h", "630", "-o", str(out / f"{name}.png")],
                       input=page_svg(*card).encode(), check=True)
        print(f"{name}.png")


def main():
    make_pages()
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
