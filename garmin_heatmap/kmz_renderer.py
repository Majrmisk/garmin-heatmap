import zipfile
from garmin_heatmap.config import (
    KMZ_LINE_COLOR,
    KMZ_LINE_WIDTH,
    KMZ_LINE_OPACITY,
)


def _kml_color(hex_rgb: str, opacity: float) -> str:
    r, g, b = bytes.fromhex(hex_rgb.lstrip('#'))
    a = max(0, min(255, round(opacity * 255)))
    return f'{a:02x}{b:02x}{g:02x}{r:02x}'


def render_kmz(
        activities_gps: list[list[tuple[float, float]]],
        out_path: str) -> None:

    color = _kml_color(KMZ_LINE_COLOR, KMZ_LINE_OPACITY)
    kml_header = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<kml xmlns="http://www.opengis.net/kml/2.2">\n'
        '  <Document>\n'
        '    <name>Activities</name>\n'
        '    <Style id="line">\n'
        f'      <LineStyle><color>{color}</color><width>{KMZ_LINE_WIDTH}</width></LineStyle>\n'
        '    </Style>\n'
    )

    parts = [kml_header]
    for pts in activities_gps:
        if len(pts) < 2:
            continue
        coords = " ".join(f"{lon:.6f},{lat:.6f}" for (lat, lon) in pts)
        parts.append(
            '    <Placemark>\n'
            '      <styleUrl>#line</styleUrl>\n'
            '      <LineString>\n'
            '        <tessellate>1</tessellate>\n'
            f'        <coordinates>{coords}</coordinates>\n'
            '      </LineString>\n'
            '    </Placemark>\n'
        )
    parts.append("  </Document>\n</kml>\n")
    kml = "".join(parts)

    path = out_path if out_path.endswith(".kmz") else f"{out_path}.kmz"

    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("doc.kml", kml)
