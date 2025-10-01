import folium
from garmin_heatmap.config import (
    HTML_MAP_THEME,
    HTML_LINE_COLOR,
    HTML_LINE_OPACITY,
    HTML_LINE_WEIGHT
)


def _median_center(
        activities: list[list[tuple[float, float]]]) -> tuple[float, float]:

    points = [pt for act in activities for pt in act]

    lats = sorted(p[0] for p in points)
    lons = sorted(p[1] for p in points)
    i = len(points) // 2

    return (lats[i], lons[i]) if points else (0.0, 0.0)


def render_html(
        activities_gps: list[list[tuple[float, float]]],
        out_path: str) -> None:

    map = folium.Map(
        location=_median_center(activities_gps),
        zoom_start=12,
        control_scale=True,
        tiles=HTML_MAP_THEME
    )

    for activity in activities_gps:
        if len(activity) >= 2:
            folium.PolyLine(
                activity,
                color=HTML_LINE_COLOR,
                weight=HTML_LINE_WEIGHT,
                opacity=HTML_LINE_OPACITY
            ).add_to(map)

    path = out_path if out_path.endswith(".html") else f"{out_path}.html"
    map.save(path)
