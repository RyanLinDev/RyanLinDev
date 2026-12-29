"""Render the profile hero card in light and dark themes."""
from html import escape

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

THEMES = {
    "dark": dict(bg="#0d1117", card="#11161f", border="#222b38", text="#e6edf3",
                 muted="#8b97a8", faint="#4b5566", accent="#38bdf8", accent2="#a78bfa",
                 chip="#161d29"),
    "light": dict(bg="#ffffff", card="#f8fafc", border="#e2e8f0", text="#0f172a",
                  muted="#64748b", faint="#cbd5e1", accent="#0284c7", accent2="#7c3aed",
                  chip="#f1f5f9"),
}

CHIPS = ["C", "STM32", "ESP32", "FreeRTOS", "Python", "MATLAB"]


def svg(width, height, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">\n{body}\n</svg>\n')


def chips(x, y, labels, t, size=11):
    out, cx = [], x
    for label in labels:
        w = len(label) * size * 0.62 + 18
        out.append(f'<rect x="{cx:.1f}" y="{y}" width="{w:.1f}" height="22" rx="11" fill="{t["chip"]}" stroke="{t["border"]}"/>'
                   f'<text x="{cx + w / 2:.1f}" y="{y + 15}" text-anchor="middle" font-family="{MONO}" font-size="{size}" fill="{t["muted"]}">{escape(label)}</text>')
        cx += w + 8
    return "".join(out)


def hero(t):
    w, h = 880, 280
    lines = [
        ("$", "whoami", t["text"]),
        ("", "embedded firmware engineer", t["muted"]),
        ("$", "cat focus.txt", t["text"]),
        ("", "motor control: bldc / pmsm", t["muted"]),
        ("", "rtos · can · embedded linux", t["muted"]),
        ("$", "status", t["text"]),
    ]
    term = []
    y = 98
    for prompt, text, color in lines:
        if prompt:
            term.append(f'<text x="534" y="{y}" font-family="{MONO}" font-size="13" fill="{t["accent"]}">$</text>')
            term.append(f'<text x="550" y="{y}" font-family="{MONO}" font-size="13" fill="{color}">{escape(text)}</text>')
        else:
            term.append(f'<text x="550" y="{y}" font-family="{MONO}" font-size="13" fill="{color}">{escape(text)}</text>')
        y += 20
    term.append(f'<text x="550" y="{y}" font-family="{MONO}" font-size="13" fill="{t["muted"]}">shipping firmware</text>'
                f'<rect x="688" y="{y - 11}" width="8" height="14" fill="{t["accent"]}"><animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    body = f'''<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["accent"]}"/><stop offset="1" stop-color="{t["accent2"]}"/></linearGradient>
<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="{t["border"]}"/></pattern>
</defs>
<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="16" fill="{t["bg"]}" stroke="{t["border"]}"/>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="url(#dots)" opacity="0.6"/>
<text x="44" y="70" font-family="{MONO}" font-size="13" fill="{t["muted"]}">hi there, I'm</text>
<text x="42" y="122" font-family="{FONT}" font-size="50" font-weight="700" letter-spacing="-1.5" fill="{t["text"]}">RyanLin</text>
<rect x="44" y="140" width="64" height="3" rx="1.5" fill="url(#g)"/>
<text x="44" y="178" font-family="{FONT}" font-size="18" font-weight="600" fill="{t["text"]}">Embedded Engineer <tspan fill="url(#g)">→ Motor Control &amp; Firmware</tspan></text>
<text x="44" y="206" font-family="{FONT}" font-size="14" fill="{t["muted"]}">Motor-control firmware, RTOS and embedded Linux.</text>
{chips(44, 228, CHIPS, t)}
<rect x="510" y="44" width="330" height="192" rx="12" fill="{t["card"]}" stroke="{t["border"]}"/>
<circle cx="530" cy="64" r="4.5" fill="#ff5f57"/><circle cx="545" cy="64" r="4.5" fill="#febc2e"/><circle cx="560" cy="64" r="4.5" fill="#28c840"/>
<text x="824" y="68" text-anchor="end" font-family="{MONO}" font-size="11" fill="{t["faint"]}">~/ryanlin</text>
{"".join(term)}'''
    return svg(w, h, body, "RyanLin, Embedded Engineer building motor control and firmware")
