"""Deterministic generator for the profile banner.

No randomness, no webfonts, no external services: the same inputs always
produce the same bytes, so `git diff` stays empty on a re-run.

    python3 tools/make_assets.py

Output: assets/banner.svg (1200x300). The right panel is a normalised E-plane
pattern sketch of a rectangular patch, computed here rather than drawn by hand;
it is a sketch, not a simulated result, and is labelled as such.
"""
from __future__ import annotations

import math
import pathlib

W, H = 1200, 300
GRAPHITE, PANEL = "#101415", "#192122"
INK, MUTED = "#f4f2ea", "#c0c9c5"
RULE, GRID = "#394647", "#354342"
COPPER = "#f5ba87"
SANS = "system-ui, sans-serif"
PLOT_CX, PLOT_CY, PLOT_R = 936.0, 148.0, 104.0


def pattern_path(cx: float, cy: float, r_max: float, steps: int = 361) -> str:
    """Patch field pattern over the full circle: main lobe, two side lobes,
    small back radiation. Normalised to r_max."""
    pts = []
    for i in range(steps):
        phi = -math.pi + 2 * math.pi * i / (steps - 1)
        phi = (phi + math.pi) % (2 * math.pi) - math.pi  # wrap to (-pi, pi]
        main = math.exp(-((phi / 0.50) ** 2))
        side = 0.26 * math.exp(-(((abs(phi) - 1.12) / 0.26) ** 2))
        back = 0.13 * math.exp(-(((abs(phi) - math.pi) / 0.55) ** 2))
        r = r_max * min(1.0, main + side + back)
        pts.append((cx + r * math.sin(phi), cy - r * math.cos(phi)))
    body = " L ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    return f"M {body} Z"


def polar_grid(cx: float, cy: float, r_max: float) -> str:
    out = []
    for frac in (0.33, 0.66, 1.0):
        out.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r_max * frac:.1f}" fill="none" '
            f'stroke="{GRID}" stroke-width="1"/>'
        )
    for deg in range(-180, 180, 15):
        a = math.radians(deg)
        x2, y2 = cx + r_max * math.sin(a), cy - r_max * math.cos(a)
        out.append(
            f'<line x1="{cx}" y1="{cy}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{GRID}" stroke-width="1"/>'
        )
    return "\n  ".join(out)


def banner() -> str:
    pattern = pattern_path(PLOT_CX, PLOT_CY, PLOT_R)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <rect x="1" y="1" width="1198" height="298" rx="18" fill="{GRAPHITE}" stroke="{RULE}" stroke-width="2"/>
  <rect x="718" y="19" width="446" height="262" rx="10" fill="{PANEL}"/>
  {polar_grid(PLOT_CX, PLOT_CY, PLOT_R)}
  <path d="{pattern}" fill="{COPPER}" fill-opacity=".20" stroke="{COPPER}" stroke-width="3"/>
  <circle cx="{PLOT_CX}" cy="{PLOT_CY}" r="4" fill="{COPPER}"/>
  <text x="936" y="269" text-anchor="middle" font-family="{SANS}" font-size="19" fill="{MUTED}">E-plane sketch</text>
  <path d="M56 57h72" stroke="{COPPER}" stroke-width="4"/>
  <text x="55" y="135" font-family="Georgia, serif" font-size="78" fill="{INK}">Hasan Yiğit</text>
  <text x="59" y="197" font-family="{SANS}" font-size="34" fill="{MUTED}">Software engineering</text>
  <text x="59" y="243" font-family="{SANS}" font-size="34" fill="{MUTED}">Research &amp; open source</text>
</svg>
"""


def main() -> None:
    root = pathlib.Path(__file__).resolve().parent.parent
    out = root / "assets" / "banner.svg"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(banner(), encoding="utf-8")
    print(f"wrote {out.relative_to(root)} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()