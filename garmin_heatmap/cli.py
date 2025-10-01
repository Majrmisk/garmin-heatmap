import argparse

from garmin_heatmap.fit_finder import discover_activity_fits
from garmin_heatmap.html_renderer import render_html
from garmin_heatmap.kmz_renderer import render_kmz


def _parse_types(types: str | None) -> list[str]:
    if types is None:
        return set()
    return {t.lower() for t in types.split()}


def _construct_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="garmin-heatmap",
        description="Create a heatmap of activities from a Garmin export file."
    )

    parser.add_argument(
        "zip",
        help="Path to Garmin export ZIP")

    parser.add_argument(
        "output_file",
        help="Name of the output heatmap file.",
    )

    parser.add_argument(
        "--format",
        choices=["html", "kmz"],
        help="Output format (default: html).",
        default="html"
    )

    parser.add_argument(
        "--types",
        help="Wanted activity types (e.g., 'Walk,Bike'). Omit for all.")

    return parser


def main() -> None:
    parser = _construct_parser()
    args = parser.parse_args()
    types = _parse_types(args.types)

    print(f"Discovering activities in {args.zip}...")
    activities_gps = discover_activity_fits(args.zip, types)

    if not any(activities_gps):
        print("No GPS data found")
        return

    print(f"\n{len(activities_gps)} activities found")

    if args.format == "kmz" or args.output_file.lower().endswith(".kmz"):
        render_kmz(activities_gps, args.output_file)
    elif args.format == "html":
        render_html(activities_gps, args.output_file)
    else:
        raise ValueError(f"Unsupported format: {args.format}")

    print(f"Heatmap written to {args.output_file}")


if __name__ == "__main__":
    main()
