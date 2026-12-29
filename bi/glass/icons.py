"""Original vector artwork for the Power BI page chrome."""
from pathlib import Path
import json

root = Path(__file__).parent
theme = json.loads((root/'AtlasGlass.json').read_text())
mint,blue,violet,gold,green,red = theme['dataColors']
muted = theme['secondLevelElements']
paths = {
    'sales':'M4 20v-4 M12 20V10 M20 20V4',
    'profit':'M2 19l7-8 5 5 8-12H14 M22 4v8',
    'ratio':'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M7 18L17 6 M8 8h1 M15 16h1',
    'invoice':'M5 2h14v20H5z M9 7h6 M9 12h6 M9 17h3',
    'grid':'M2 2h7v7H2z M15 2h7v7h-7z M2 15h7v7H2z M15 15h7v7h-7z',
    'table':'M2 3h20v18H2z M2 9h20 M2 15h20 M9 9v12 M16 9v12',
    'calendar':'M3 5h18v16H3z M7 2v6 M17 2v6 M3 11h18 M8 16h1',
    'insight':'M9 17C0 10 6 2 12 2s12 8 3 15z M10 21h4 M12 17v-6 M10 10l2 2 2-2',
    'reset':'M3 11a9 9 0 1 1 2 7 M3 4v7h7',
}
def svg(name,color):
    path=paths[name]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
            f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{3.5 if name=="sales" else 1.7}" '
            'stroke-linecap="round" stroke-linejoin="round"/></svg>').encode()

if __name__=='__main__':
    folder=root/'icons'
    folder.mkdir(exist_ok=True)
    for name,color in zip(paths,[mint,blue,violet,gold,mint,muted,mint,mint,muted]):
        (folder/f'{name}.svg').write_bytes(svg(name,color))
