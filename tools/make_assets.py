#!/usr/bin/env python3
"""Deterministic generator for the profile banner.

No randomness, no webfonts, no external services: the same inputs always
produce the same bytes, so `git diff` stays empty on a re-run.

    python3 tools/make_assets.py

Output: assets/banner.svg (1200x360). The right panel is a normalised E-plane
pattern sketch of a rectangular patch, computed here rather than drawn by hand;
it is a sketch, not a simulated result, and is labelled as such.
"""
from __future__ import annotations

import math
import pathlib

W, H = 1200, 360
BG_TOP, BG_BOTTOM = "#0a0c10", "#141a22"
INK, MUTED, FAINT = "#eef2f6", "#9fabb9", "#8b95a1"
RULE, GRID, LABEL = "#22272e", "#202832", "#4a535f"
DOT = "#6a7480"
GOLD, GOLD_DARK = "#f0b45a", "#c98a2a"
MONO = "SFMono-Regular, Menlo, Consolas, monospace"

MONO_ADV = 0.6027  # advance width of the mono stack at 1px
TAGLINE = "electromagnetics \u2192 medical imaging \u2192 AI that can be checked"
TAGLINE_ADV = len(TAGLINE) * 15 * MONO_ADV + 6

PLOT_CX, PLOT_CY, PLOT_R = 956.0, 182.0, 150.0


def meta_row(x: float, y: float, size: float, items: list[str]) -> str:
    """One <text> with tspans: the renderer handles spacing, not us."""
    parts = []
    for i, item in enumerate(items):
        parts.append(f'<tspan fill="{FAINT}">{item.replace("&", "&amp;")}</tspan>')
        if i != len(items) - 1:
            parts.append(f'<tspan fill="{DOT}"> \u00b7 </tspan>')
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" letter-spacing="0.4">'
        + "".join(parts)
        + "</text>"
    )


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
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Hasan Yiğit — research assistant in software engineering, Muğla University; co-founder of QuevaTech">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{BG_TOP}"/>
      <stop offset="1" stop-color="{BG_BOTTOM}"/>
    </linearGradient>
    <linearGradient id="lobe" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{GOLD}" stop-opacity="0.30"/>
      <stop offset="1" stop-color="{GOLD_DARK}" stop-opacity="0.05"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{GOLD}" stop-opacity="0.95"/>
      <stop offset="1" stop-color="{GOLD_DARK}" stop-opacity="0.50"/>
    </linearGradient>
  </defs>

  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="none" stroke="#1a1f26" stroke-width="1"/>

  <!-- right panel: normalised E-plane sketch -->
  <g>
  {polar_grid(PLOT_CX, PLOT_CY, PLOT_R)}
  <path d="{pattern_path(PLOT_CX, PLOT_CY, PLOT_R)}" fill="url(#lobe)" stroke="url(#edge)" stroke-width="1.6"/>
  <line x1="{PLOT_CX}" y1="{PLOT_CY}" x2="{PLOT_CX}" y2="{PLOT_CY - PLOT_R - 10:.1f}" stroke="{GOLD}" stroke-width="1" stroke-dasharray="3 4" stroke-opacity="0.5"/>
  <circle cx="{PLOT_CX}" cy="{PLOT_CY}" r="2.6" fill="{GOLD}"/>
  <text x="{PLOT_CX + PLOT_R:.1f}" y="345" text-anchor="end" font-family="{MONO}" font-size="10" fill="#6c7784" letter-spacing="1.4">E-PLANE \u00b7 SKETCH, NOT A SIMULATION</text>
  </g>

  <!-- left: identity -->
  <g font-family="{MONO}">
    <text x="72" y="90" font-size="11" fill="{MUTED}" letter-spacing="3.1">RESEARCH ASSISTANT \u00b7 SOFTWARE ENGINEERING</text>
    <text x="70" y="157" font-family="Georgia, 'Times New Roman', serif" font-size="58" fill="{INK}" letter-spacing="-0.4">Hasan Yiğit</text>
    <text x="72" y="196" font-size="15" fill="{MUTED}">electromagnetics <tspan fill="{GOLD}">\u2192</tspan> medical imaging <tspan fill="{GOLD}">\u2192</tspan> AI that can be checked</text>
    <line x1="72" y1="225" x2="{72 + TAGLINE_ADV:.1f}" y2="225" stroke="{RULE}" stroke-width="1"/>
    {meta_row(72, 255, 12, ["Muğla Sıtkı Koçman University", "QuevaTech co-founder", "TA4FRM"])}
    {meta_row(72, 283, 12, ["PhD candidate", "37.2153° N, 28.3636° E"])}
  </g>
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