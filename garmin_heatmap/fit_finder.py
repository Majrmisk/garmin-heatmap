from concurrent.futures import ProcessPoolExecutor
import io
import os
import zipfile
from fitparse import FitFile
from fitparse.utils import FitEOFError
from garmin_heatmap.config import CHUNK


GPS_CONV = 180.0 / 2147483648.0


def _is_activity_fit(fit: FitFile, allowed_types: set[str]) -> bool:
    try:
        msg = next(fit.get_messages("file_id"), None)
        if msg is None:
            return False
        type_val = msg.get_value("type")
        if type_val is None or str(type_val).lower() != "activity":
            return False

        if allowed_types:
            msg = next(fit.get_messages("sport"), None)
            if msg is None:
                return False
            sport = msg.get_value("name")
            if sport is None or str(sport).lower() not in allowed_types:
                return False
    except Exception:
        return False
    return True


def _extract_gps(fit: FitFile) -> list[tuple[float, float]]:
    points = []
    try:
        for msg in fit.get_messages("record"):
            lat = msg.get_value("position_lat")
            long = msg.get_value("position_long")
            if lat is None or long is None:
                continue
            points.append((lat * GPS_CONV, long * GPS_CONV))
    except FitEOFError:
        pass
    return points


def _process_fit_chunk(args) -> list[list[tuple[float, float]]]:
    outer_zip_path, inner_name, fit_chunk, allowed_types = args
    all_points = []
    with zipfile.ZipFile(outer_zip_path, "r") as outer:
        with outer.open(inner_name) as inner_fh:
            inner_buf = io.BytesIO(inner_fh.read())
        with zipfile.ZipFile(inner_buf, "r") as inner:
            for fit_name in fit_chunk:
                if not fit_name.lower().endswith(".fit"):
                    continue
                try:
                    with inner.open(fit_name) as fh:
                        fit = FitFile(fh, check_crc=False)
                        if not _is_activity_fit(fit, allowed_types):
                            continue
                    with inner.open(fit_name) as fh:
                        fit2 = FitFile(fh, check_crc=False)
                        points = _extract_gps(fit2)
                    if points:
                        all_points.append(points)
                except FitEOFError:
                    continue
                except Exception:
                    continue
    return all_points


def _chunked(seq, n):
    for i in range(0, len(seq), n):
        yield seq[i:i+n]


def discover_activity_fits(
    outer_zip_path: str,
    allowed_types: set[str]
) -> list[list[tuple[float, float]]]:

    inner_index: dict[str, list[str]] = {}
    with zipfile.ZipFile(outer_zip_path, "r") as outer:
        inner_zips = [
            n for n in outer.namelist()
            if "di_connect/di-connect-uploaded-files/" in n.lower()
            and n.lower().endswith(".zip")
        ]
        for inner_name in inner_zips:
            with outer.open(inner_name) as inner_fh:
                inner_buf = io.BytesIO(inner_fh.read())
            with zipfile.ZipFile(inner_buf, "r") as inner:
                fit_names = [
                    n for n in inner.namelist() if n.lower().endswith(".fit")
                ]
                if fit_names:
                    inner_index[inner_name] = fit_names

    if not inner_index:
        return []

    jobs = [
        (outer_zip_path, inner_name, chunk, allowed_types)
        for inner_name, fits in inner_index.items()
        for chunk in _chunked(fits, CHUNK)
    ]

    activities_gps: list[list[tuple[float, float]]] = []
    max_workers = min(os.cpu_count() or 4, len(jobs))

    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        for i, res in enumerate(
            ex.map(_process_fit_chunk, jobs, chunksize=1),
            1
        ):
            if res:
                activities_gps.extend(res)
            if i % 5 == 0:
                percent = round((i / len(jobs)) * 100)
                print(f"\rProcessed {percent}% of files...", end="")

    return activities_gps
