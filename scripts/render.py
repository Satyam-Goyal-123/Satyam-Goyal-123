"""Render README artwork and the offline player from public GitHub day levels."""
from datetime import date, timedelta
from html.parser import HTMLParser
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
URL = "https://github.com/users/Satyam-Goyal-123/contributions"
COLORS = ["#23333e", "#268665", "#34b37c", "#55db92", "#9cffb7"]
BG = "#10191f"


class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs and "data-level" in attrs:
            day = date.fromisoformat(attrs["data-date"])
            level = int(attrs["data-level"])
            if day in self.days or level not in range(5):
                raise ValueError("Unexpected contribution data")
            self.days[day] = level


def read_days(html):
    parser = Calendar()
    parser.feed(html)
    days = sorted(parser.days.items())
    if not 365 <= len(days) <= 371 or not any(level for _, level in days):
        raise ValueError("Expected a complete nonempty GitHub calendar")
    if days[-1][0] - days[0][0] != timedelta(days=len(days) - 1):
        raise ValueError("Missing calendar dates")
    if days[0][0].weekday() != 6:
        raise ValueError("Expected a Sunday start")
    return days


def render(days, mode):
    active = [(i, level) for i, (_, level) in enumerate(days) if level]
    count = len(active)
    # Start on the first day, hold the completed board for two seconds.
    duration = max(10, min(45, count * .36)) + 2
    times = [i / count * (duration - 2) / duration for i in range(count)]
    label = {"snake": "Snake", "byte": "Byte", "outlines": "Outlines"}[mode]
    stamp = f"{days[0][0]:%d %b %Y} – {days[-1][0]:%d %b %Y}"
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="222" viewBox="0 0 960 222" role="img" aria-label="{label}, {count} active days, {stamp}">',
        '<style>text{font-family:Menlo,Consolas,monospace} @media(prefers-reduced-motion:reduce){.motion{display:none}}</style>',
        f'<rect width="960" height="222" rx="16" fill="{BG}"/>',
        f'<text x="31" y="34" fill="{"#ffb477" if mode=="byte" else "#77efb2"}" font-size="17" font-weight="bold" letter-spacing="2">{label.upper()}</text>',
        f'<text x="929" y="34" fill="#b3c5cf" font-size="15" text-anchor="end">{stamp}  ·  {count} active days</text>',
    ]
    blanks = []
    for i, (day, level) in enumerate(days):
        x, y = 32 + (i // 7) * 17, 54 + i % 7 * 17
        if not level:
            blanks.append(f"M{x} {y}h12v12h-12z")
        if day.day == 1 and i // 7 <= 50:
            lines.append(f'<text x="{x}" y="198" font-size="14" fill="#a6b9c4">{day:%b}</text>')
    lines.append(f'<path fill="{COLORS[0]}" d="{"".join(blanks)}"/>')
    points = []
    for j, (i, level) in enumerate(active):
        x, y = 32 + (i // 7) * 17, 54 + i % 7 * 17
        points.append(f"{x+6} {y+6}")
        color = COLORS[level]
        fill = BG if mode == "outlines" else color
        lines.append(f'<rect x="{x+1}" y="{y+1}" width="10" height="10" rx="2" stroke="{color}" stroke-width="2" fill="{fill}"/>')
    if mode != "outlines":
        lines.append('<g class="motion">')
        if mode == "byte":
            for j, (i, _) in enumerate(active):
                x, y = 34 + (i // 7) * 17, 56 + i % 7 * 17
                t = times[j] + .4 * times[1] if count > 1 else .1
                lines.append(f'<rect x="{x}" y="{y}" width="8" height="8" fill="{BG}" opacity="0"><animate attributeName="opacity" calcMode="discrete" values="0;1;0" keyTimes="0;{t:.6f};1" dur="{duration:g}s" repeatCount="indefinite"/></rect>')

        def moving(shape, delay=0):
            trail = [points[max(0, k-delay)] for k in range(count)]
            keys = ";".join(f"{t:.6f}" for t in times) + ";1"
            positions = ";".join(trail + [trail[-1]])
            kind = "discrete" if mode == "snake" else "linear"
            # Reveal the last collected outline during the end-of-loop hold.
            fade = ""
            if mode == "byte":
                end = (duration - 2) / duration
                fade = (f'<animate attributeName="opacity" values="1;1;0;0" '
                        f'keyTimes="0;{end:.6f};{end + .015:.6f};1" '
                        f'dur="{duration:g}s" repeatCount="indefinite"/>')
            lines.append(f'<g>{fade}<animateTransform attributeName="transform" type="translate" calcMode="{kind}" values="{positions}" keyTimes="{keys}" dur="{duration:g}s" repeatCount="indefinite"/>{shape}</g>')

        if mode == "snake":
            for lag, color in [(3, "#6bc5b7"), (2, "#8ae4da"), (1, "#b5fff1")]:
                moving(f'<rect x="-6" y="-6" width="12" height="12" rx="3" fill="{color}"/>', lag)
            moving('<rect x="-10" y="-10" width="20" height="20" rx="6" fill="#bdffca" stroke="#10261d" stroke-width="2"/><path fill="#10261d" d="M2-6h4v4H2zM2 2h4v4H2z"/><path stroke="#ffb477" stroke-width="2" d="M10 0h5l3-3m-3 3 3 3"/>')
        else:
            moving('<path fill="#ffad68" stroke="#10191f" stroke-width="1.5" d="M-11-7h8v-4h6v4h8V7H5v4H1V7h-2v4h-4V7h-6z"/><rect x="-8" y="-4" width="16" height="8" rx="3" fill="#382331"/><path fill="#fff3d6" d="M-5-2h3v4h-3zM2-2h3v4H2z"/>')
        lines.append('</g>')
    lines.append('</svg>')
    return "\n".join(lines) + "\n", duration, stamp


def main():
    if len(sys.argv) > 1:
        html = Path(sys.argv[1]).read_text()
    else:
        with urllib.request.urlopen(URL, timeout=20) as response:
            html = response.read().decode()
    days = read_days(html)
    player = (ROOT / "scripts/player.html").read_text()
    for mode in ("snake", "byte", "outlines"):
        svg, duration, stamp = render(days, mode)
        (ROOT / f"assets/{mode}.svg").write_text(svg)
        player = player.replace(f"@@{mode}@@", svg)
    player = player.replace("@@duration@@", f"{duration:g}").replace("@@dates@@", stamp)
    (ROOT / "arcade.html").write_text(player)


if __name__ == "__main__":
    main()
