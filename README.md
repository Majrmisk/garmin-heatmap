# Garmin Heatmap

A Python tool that creates a heatmap of selected activities from your **Garmin data export** ZIP file.

This tool runs completely locally, your data does not leave your machine. GPS points are extracted in parallel and can be rendered in two ways:
- **HTML map** (Leaflet/Folium): open in a browser
- **Google Earth KMZ** (KML LineStrings): open in Google Earth

---

## Install
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e .
```
---

## How to use
```bash
# HTML heatmap
garmin-heatmap EXPORT.zip map.html

# Google Earth (KMZ)
garmin-heatmap EXPORT.zip map.kmz

# Only cycling activities
garmin-heatmap EXPORT.zip map.html --types "Bike"
```

### How to download your Garmin data
1. Go to [garmin.com/account/datamanagement/exportdata](https://www.garmin.com/en-US/account/datamanagement/exportdata) and sign in to your Garmin account
2. Request the export and eventually an email will arrive with a download link for the ZIP of your data.
3. Use that ZIP as `EXPORT.zip` for this tool.

### Configuration
Edit the **`config.py`** file to adjust map appearance

---
## Screenshots

### HTML
![HTML dark map](./screenshots/html_dark_map.png)

### Google Earth
![Google Earth](./screenshots/google_earth_map.png)

---

## Technologies Used
- fitparse
- Folium / Leaflet (HTML map)
- KML/KMZ (Google Earth map)

---

## License
This project is licensed under the [Apache License 2.0](./LICENSE).
