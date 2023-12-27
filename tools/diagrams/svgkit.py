"""Tiny SVG toolkit for clean, readable article diagrams.

Design language:
- 960-unit-wide canvas, transparent background (the page draws the light panel)
- white cards with soft borders; blue accent for the new/important path;
  grey dashed for retired parts; green for data stores; red for problems
- 18-20 px titles, 15 px secondary text; layouts flow top to bottom
"""
import re
from html import escape

FONT = "Inter, ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, Arial, sans-serif"

STYLES = {
    "default": dict(fill="#ffffff", stroke="#d5d9e0", sw=1.5, dash=None, title="#111827", sub="#6b7280"),
    "accent":  dict(fill="#eef4ff", stroke="#2563eb", sw=2.0, dash=None, title="#1d4ed8", sub="#3b5bab"),
    "muted":   dict(fill="#f3f4f6", stroke="#b8bec9", sw=1.5, dash="6 5", title="#6b7280", sub="#9ca3af"),
    "store":   dict(fill="#ecfdf5", stroke="#10b981", sw=1.5, dash=None, title="#065f46", sub="#3f7d68"),
    "bad":     dict(fill="#fef2f2", stroke="#ef4444", sw=1.5, dash=None, title="#b91c1c", sub="#b45353"),
    "good":    dict(fill="#eff6ff", stroke="#3b82f6", sw=1.5, dash=None, title="#1d4ed8", sub="#3b5bab"),
    "ghost":   dict(fill="none", stroke="#93c5fd", sw=1.5, dash="5 4", title="#3b82f6", sub="#3b82f6"),
}

ARROWS = {"default": "#6b7280", "accent": "#2563eb", "muted": "#a3aab5", "bad": "#ef4444"}


class SVG:
    def __init__(self, width, height, title, desc=""):
        self.w, self.h = width, height
        self.title, self.desc = title, desc
        self.items = []

    # ---------- primitives ----------
    def text(self, x, y, s, size=15, color="#4b5563", weight=400, anchor="start", italic=False):
        style = ' font-style="italic"' if italic else ""
        self.items.append(
            f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{color}" '
            f'text-anchor="{anchor}"{style}>{escape(s)}</text>')

    def rect(self, x, y, w, h, kind="default", rx=12):
        st = STYLES[kind]
        dash = f' stroke-dasharray="{st["dash"]}"' if st["dash"] else ""
        self.items.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{st["fill"]}" '
            f'stroke="{st["stroke"]}" stroke-width="{st["sw"]}"{dash}/>')

    def line(self, pts, kind="default", dashed=False, width=1.75, head=False):
        color = ARROWS[kind]
        d = " ".join(f"{x},{y}" for x, y in pts)
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        marker = f' marker-end="url(#ah-{kind})"' if head else ""
        self.items.append(
            f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}" '
            f'stroke-linejoin="round" stroke-linecap="round"{dash}{marker}/>')

    def arrow(self, pts, kind="default", dashed=False, label=None, label_at=None, label_anchor="start"):
        self.line(pts, kind=kind, dashed=dashed, head=True)
        if label:
            lx, ly = label_at
            self.text(lx, ly, label, size=14, color=ARROWS[kind] if kind != "default" else "#6b7280",
                      anchor=label_anchor)

    def dot(self, x, y, r=7, color="#2563eb"):
        self.items.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

    # ---------- composites ----------
    def box(self, x, y, w, h, title, sub=None, kind="default", size=19):
        """Card with a centred title and optional sub-lines (\\n separated)."""
        self.rect(x, y, w, h, kind)
        st = STYLES[kind]
        subs = sub.split("\n") if sub else []
        block = size + len(subs) * 21
        ty = y + (h - block) / 2 + size * 0.82
        self.text(x + w / 2, ty, title, size=size, color=st["title"], weight=600, anchor="middle")
        for i, s in enumerate(subs):
            self.text(x + w / 2, ty + 24 + i * 21, s, size=15, color=st["sub"], anchor="middle")

    def heading(self, x, y, s, size=18):
        self.text(x, y, s, size=size, color="#111827", weight=700)

    # ---------- output ----------
    def render(self):
        markers = "".join(
            f'<marker id="ah-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
            for k, c in ARROWS.items())
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" font-family="{FONT}">'
            f'<title>{escape(self.title)}</title><desc>{escape(self.desc)}</desc>'
            f'<defs>{markers}</defs>' + "".join(self.items) + "</svg>\n")

    def save(self, path):
        """Write the SVG. Marker IDs are prefixed with the file stem so several
        figures can be inlined on one page without clashing IDs."""
        import pathlib
        uid = re.sub(r"[^a-z0-9]+", "-", pathlib.Path(path).stem.lower())
        svg = self.render().replace('id="ah-', f'id="{uid}-ah-').replace("url(#ah-", f"url(#{uid}-ah-")
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
