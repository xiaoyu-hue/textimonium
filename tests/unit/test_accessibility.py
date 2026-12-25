"""NFR-11 对比度自动化检查：正文配色达到 WCAG 2.1 AA（>=4.5:1）。"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOKENS = ROOT / "apps" / "web" / "src" / "styles" / "tokens.css"


def _parse_tokens() -> dict[str, str]:
    text = TOKENS.read_text(encoding="utf-8")
    return dict(re.findall(r"(--[a-z-]+):\s*(#[0-9a-fA-F]{6})\s*;", text))


def _luminance(hex_color: str) -> float:
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(fg: str, bg: str) -> float:
    a, b = sorted((_luminance(fg), _luminance(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def test_body_and_label_contrast_meet_wcag_aa():
    t = _parse_tokens()
    pairs = [
        ("--foreground", "--surface"),
        ("--foreground", "--surface-card"),
        ("--foreground", "--surface-muted"),
        ("--muted-foreground", "--surface"),
        ("--muted-foreground", "--surface-card"),
        ("--muted-foreground", "--surface-muted"),
        ("--accent-foreground", "--accent"),
        ("--original", "--surface-muted"),
        ("--translation", "--surface-muted"),
        ("--conflict", "--surface-card"),
    ]
    for fg, bg in pairs:
        ratio = contrast(t[fg], t[bg])
        assert ratio >= 4.5, f"{fg} on {bg} 对比度 {ratio:.2f}:1 低于 4.5:1"
