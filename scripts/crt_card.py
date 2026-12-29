"""CRT-terminal profile card: scanline portrait (OpenAI logo) + neofetch info."""
from html import escape

W, H = 880, 596

BEZEL = "#040a04"
SCREEN = "#071b07"
GREEN = "#8ed08a"
CREAM = "#eef0d5"
SHADOW = "#1d4a20"
TEXT = "#48dd52"
CURSOR = "#5fe065"

GRID_X, GRID_Y = 26, 22
GRID_W, GRID_H = 43, 40
PITCH_X, PITCH_Y = 11, 13
BAR_W, BAR_H = 8, 9

TEXT_X, TEXT_Y, LINE_H, FONT_SIZE = 536, 50, 21, 15.5

LINES = [
    "Name: RyanLin",
    "Work: PTC",
    "OS: Windows, Linux",
    "Editor: VS Code, Neovim",
    "Focus: FOC, MCU, Linux",
    "Languages: C, Python,",
    "           TypeScript, MATLAB",
    "Skills: Embedded, Motor Control,",
    "        RTOS, Embedded Linux",
]

PALETTE = ["#d9d84e", "#7bd88a", "#e9ef7c", "#d6e0c7", "#e8eea2", "#59d6c9", "#e59ac0", "#a3c957"]
PROMPT = "ryanlin@pc:~$"
ABOUT = [
    "嵌入式工程师，专注电机控制固件。",
    "BLDC/FOC · STM32/ESP32 · RTOS",
    "从原理图、PCB 到驱动和工具链，",
    "喜欢把硬件和软件连起来。",
]


LOGO_ROWS = [
    "...........................................",
    "...........................................",
    "...........................................",
    "................######.....................",
    "..............##########...................",
    ".............###.....#########.............",
    "............###.......##########...........",
    "...........###.......####.....###..........",
    "...........##......####.........##.........",
    "...........##....####............##........",
    ".........###....###.......##.....##........",
    ".......#####....##......#####.....##.......",
    "......###.##....#.....####.####...##.......",
    "......##..##....#...####.....####.##.......",
    ".....##...##....#..#####......######.......",
    ".....##...##....#####.####......####.......",
    ".....##...##....###.....####......###......",
    "....##....##....#........####......##......",
    "....###...##....#........######.....##.....",
    ".....##...###...#........##..###....##.....",
    ".....##....####.#........##...###...##.....",
    ".....###....#####........##....##...##.....",
    "......##......####.......##....##...##.....",
    ".......###......####...####....##...##.....",
    ".......####.......#########....##...##.....",
    ".......######......####..##....##..###.....",
    ".......##..####...####...##....##.###......",
    ".......##....#######.....##....#####.......",
    ".......##.....####.......##....####........",
    "........##.............####...###..........",
    "........###..........####.....##...........",
    ".........###.......####.......##...........",
    "..........####...#####.......##............",
    "...........#########........###............",
    "..............###.#####..#####.............",
    "....................########...............",
    "......................####.................",
    "...........................................",
    "...........................................",
    "...........................................",
]


def logo_mask():
    """Cells forming the OpenAI logo on the 43x40 scanline grid."""
    return {(c, r) for r, row in enumerate(LOGO_ROWS) for c, ch in enumerate(row) if ch == "#"}


def _bars():
    mask = logo_mask()
    shadow = {(c + 1, r + 1) for c, r in mask} - mask
    colors = {"m": CREAM, "s": SHADOW, "b": GREEN}
    out = []
    for r in range(GRID_H):
        run_start, run_kind = 0, None
        for c in range(GRID_W + 1):
            kind = None
            if c < GRID_W:
                kind = "m" if (c, r) in mask else ("s" if (c, r) in shadow else "b")
            if kind != run_kind:
                if run_kind is not None:
                    x = GRID_X + run_start * PITCH_X
                    w = (c - run_start) * PITCH_X - (PITCH_X - BAR_W)
                    y = GRID_Y + r * PITCH_Y
                    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{BAR_H}" rx="2.5" fill="{colors[run_kind]}"/>')
                run_start, run_kind = c, kind
    return "".join(out)


def _text():
    out = []
    y = TEXT_Y
    for line in LINES:
        indent = len(line) - len(line.lstrip(" "))
        body = "\u00a0" * indent + escape(line.lstrip(" "))
        out.append(f'<text x="{TEXT_X}" y="{y}" class="t">{body}</text>')
        y += LINE_H
    x0, y0, w, h, gap = 545, 246, 28, 40, 3
    for i, color in enumerate(PALETTE):
        out.append(f'<rect x="{x0 + i * (w + gap)}" y="{y0}" width="{w}" height="{h}" rx="2" fill="{color}"/>')
    about_y = 340
    out.append(f'<text x="{TEXT_X}" y="{about_y}" class="t"><tspan fill="{CURSOR}">$</tspan> cat about.txt</text>')
    for i, line in enumerate(ABOUT, 1):
        out.append(f'<text x="{TEXT_X}" y="{about_y + i * 22}" class="t">{escape(line)}</text>')
    return "".join(out)


def crt_card():
    css = (
        f".t{{font-family:ui-monospace,'SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace;"
        f"font-size:{FONT_SIZE}px;fill:{TEXT}}}"
        f".p{{font-family:ui-monospace,'SF Mono',Menlo,Consolas,'DejaVu Sans Mono',monospace;"
        f"font-size:{FONT_SIZE}px;fill:{CURSOR}}}"
        "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
        "@keyframes flicker{0%,100%{opacity:1}47%{opacity:.97}49%{opacity:.93}51%{opacity:.98}53%{opacity:.97}}"
        ".blink{animation:blink 1.06s steps(1) infinite}"
        ".tube{animation:flicker 7s linear infinite}"
    )
    prompt_y = H - 24
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="RyanLin's profile card in the style of a green CRT terminal, with an OpenAI logo portrait and a neofetch-style info block">
<style>{css}</style>
<defs>
<radialGradient id="vig" cx="50%" cy="50%" r="72%"><stop offset="0.55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity="0.55"/></radialGradient>
<filter id="glow" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="2.6"/></filter>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.6" fill="#000" opacity="0.16"/></pattern>
<clipPath id="scr"><rect x="16" y="16" width="{W - 32}" height="{H - 32}" rx="26"/></clipPath>
<g id="portrait">{_bars()}</g>
<g id="infotext">{_text()}</g>
</defs>
<rect width="{W}" height="{H}" rx="18" fill="{BEZEL}"/>
<g clip-path="url(#scr)">
<rect x="16" y="16" width="{W - 32}" height="{H - 32}" fill="{SCREEN}"/>
<g class="tube">
<use href="#portrait" filter="url(#glow)" opacity="0.55"/>
<use href="#infotext" filter="url(#glow)" opacity="0.5"/>
<use href="#portrait"/>
<use href="#infotext"/>
<rect x="16" y="16" width="{W - 32}" height="{H - 32}" fill="url(#scan)" opacity="0.5"/>
<rect x="16" y="16" width="{W - 32}" height="{H - 32}" fill="url(#vig)"/>
</g>
<text x="32" y="{prompt_y}" class="p">{escape(PROMPT)}</text>
<rect class="blink" x="157" y="{prompt_y - 13}" width="9" height="17" fill="{CURSOR}"/>
</g>
<rect x="16" y="16" width="{W - 32}" height="{H - 32}" rx="26" fill="none" stroke="#123012" stroke-width="2"/>
</svg>'''


if __name__ == "__main__":
    import sys
    from pathlib import Path
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "assets" / "hero-dark.svg"
    out.write_text(crt_card(), encoding="utf-8")
    print(f"wrote {out}")
