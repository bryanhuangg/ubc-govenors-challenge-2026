"""Small colour helpers (hex strings in, hex strings out)."""
from __future__ import annotations


def rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def to_hex(c):
    return "#%02X%02X%02X" % tuple(int(round(max(0, min(255, v)))) for v in c)


def tint(color: str, amount: float) -> str:
    """Blend toward white: 0 = unchanged, 1 = white."""
    return to_hex([v + (255 - v) * amount for v in rgb(color)])


def shade(color: str, amount: float) -> str:
    """Blend toward black: 0 = unchanged, 1 = black."""
    return to_hex([v * (1 - amount) for v in rgb(color)])


def luminance(color: str) -> float:
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(v) for v in rgb(color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(c1: str, c2: str) -> float:
    """WCAG contrast ratio: 4.5+ for body text, 3+ for large text and graphics."""
    a, b = sorted((luminance(c1), luminance(c2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def is_hex(s) -> bool:
    return isinstance(s, str) and len(s) == 7 and s[0] == "#" and all(c in "0123456789abcdefABCDEF" for c in s[1:])
