# HBRC Rainfall Explorer - User Documentation

## Overview

The **HBRC Rainfall Explorer** is a desktop application for accessing and visualizing rainfall data from the Hawke's Bay Regional Council (HBRC) monitoring network. It provides an interactive interface to compare rainfall data across multiple monitoring stations throughout the Hawke's Bay region.

---

## Background

### What is HBRC?

The **Hawke's Bay Regional Council** operates an extensive environmental monitoring network that collects real-time rainfall data from over 70 monitoring stations across the region. This data is publicly available through their [Hilltop environmental data system](https://data.hbrc.govt.nz/Envirodata/EMAR.hts).

### Why This Tool?

While the official HBRC website provides access to rainfall data, this tool offers several advantages:

- **Interactive map**: View station locations on a map with color-coded markers
- **Multi-site comparison**: Compare up to 10 stations simultaneously
- **Interactive charts**: Visualize daily, hourly, and high-resolution data
- **Data export**: Download data as CSV files for further analysis
- **Statistical summaries**: Quick overview of highest totals, peak daily rainfall, and peak hourly rainfall
- **Offline-capable**: Works locally without requiring a live internet connection to the browser

---

## How It Works

The application uses a **two-step architecture**:

```
┌─────────────────────┐     ┌─────────────────────┐     ┌─────────────────────┐
│   HTML Interface    │────▶│   Python Proxy      │────▶│   HBRC Data Server  │
│   (Your Browser)    │◀────│   (localhost:8765)  │◀────│   (data.hbrc.govt.nz)│
└─────────────────────┘     └─────────────────────┘     └─────────────────────┘
```

### Step 1: Python Proxy Server

The Python script (`HBRC_RainGauge.py`) runs a local HTTP proxy server that:

1. **Handles CORS restrictions**: Browsers block direct requests to external APIs (cross-origin security). The proxy acts as an intermediary
2. **Manages SSL certificates**: Some older systems may have certificate issues; the proxy handles these transparently
3. **Listens on port 8765**: Provides a local endpoint for the HTML interface

### Step 2: HTML Interface

The HTML file (`HBRC_RainGauge_Local.html`) provides:

1. **Interactive map**: View monitoring station locations with color-coded markers
2. **Site selection**: Search and select from 70+ monitoring stations
3. **Date range picker**: Choose your time period of interest (defaults to last 7 days)
4. **Data visualization**: Interactive line charts with multiple view modes
5. **Data export**: Download as CSV for Excel or other analysis tools

---

## Getting Started

### Prerequisites

- **Python 3.x** installed on your computer
- A modern web browser (Chrome, Edge, Firefox)

### Step-by-Step Instructions

#### Step 1: Start the Proxy Server

1. Locate the `HBRC_RainGauge.pyw` file
2. **Double-click** the file to run it
3. A terminal/command window will open showing:

```
==================================================
  HBRC Rainfall Explorer
==================================================
  App running at: http://localhost:8765

  Opening browser...
  Close this window to stop the server.
==================================================
```

> **Note**: Keep this window open while using the application. Closing it will stop the server.

#### Step 2: Open the HTML Interface

1. Locate the `HBRC_RainGauge_Local.html` file
2. **Double-click** to open it in your default browser, OR
3. **Right-click** → "Open with" → Choose your preferred browser

The interface will show a **green status indicator** in the top-right corner saying "✓ Local Proxy Online" when connected successfully.

---

## Using the Interface

### Selecting Monitoring Sites

1. In the **Configuration** panel on the left, find the **"Add Site"** search box
2. Start typing a site name (e.g., "Bridge", "Napier", or "River")
3. A dropdown will appear showing matching stations
4. Click on a station name to add it to your selection
5. Selected stations appear as colored tags below the search box

**Tips:**
- You can select up to **10 sites** for comparison
- Click the **X** on a tag to remove a site
- Each site has a unique color that matches both the chart lines and map markers

### Interactive Map

At the top of the dashboard, you'll see an **interactive map** showing the selected monitoring stations:

- **Color-coded markers**: Each marker matches the color of the corresponding line in the chart
- **Dynamic marker sizing**: After data loads, markers scale in size based on 24-hour rainfall accumulation (larger = more rain)
- **Smart labels**: Each marker shows the site name and 24hr rainfall depth
  - Labels automatically hide when they would overlap
  - Labels for sites with higher rainfall are prioritized
  - Zoom in to see more labels appear as they spread apart
- **Legend**: A legend below the map shows site names with their assigned colors
- **Zoom & pan**: Use mouse wheel to zoom, click and drag to pan
- **Popups**: Click a marker to see the full station name and 24hr rainfall total
- **Auto-fit**: The map automatically zooms to fit all selected stations
- **Dynamic title**: After data loads, the map title updates to indicate that labels show 24hr rainfall depth

### Available Sites Include:

| Location Type | Example Sites |
|--------------|---------------|
| Urban | Napier CBD, Hastings, Waipukurau Climate |
| Rivers | Ngaruroro River, Tukituki River, Wairoa River |
| Rural | Bridge Pa Climate, Crownthorpe Climate |
| Coastal | Waimarama Climate, Porangahau Climate |

### Setting Date Range

1. Use the **From** date picker to select the start date
2. Use the **To** date picker to select the end date
3. The default range is the past 7 days to 2 days ahead

> **Tip**: For large date ranges (e.g., months), data loading may take longer.

> **Note**: Queries now include specific times - from dates start at 00:00 (midnight) and to dates end at 23:59 for complete day coverage.

### Loading Data

1. After selecting sites and dates, click the **"Compare X Sites"** button
2. A loading spinner will appear while data is fetched
3. The chart and statistics will update once complete

---

## Understanding the Data Display

### Statistics Cards

Below the map, you'll see four summary cards:

| Card | Description |
|------|-------------|
| **Highest Total** | The site with the most rainfall in your selected period |
| **Peak Daily** | The highest single-day rainfall and which site recorded it |
| **Highest 1hr** | The highest **rolling 60-minute** rainfall total, showing the site name and exact time window (e.g., "21 Jan 10:15 - 11:15") |
| **Days Covered** | Number of days in your selected date range |

> **Note**: The "Highest 1hr" calculation uses a true rolling 60-minute window across all high-resolution data points, not just clock-hour totals. This provides a more accurate representation of peak rainfall intensity.

### Chart View Modes

Use the tabs above the chart to switch between views:

| Mode | Description |
|------|-------------|
| **Daily** | Total rainfall per day for each site |
| **Hourly** | Rainfall aggregated by hour |
| **High Res** | Raw measurement intervals (typically 5-15 minute readings) |
| **Cumulative** | Running total over time – shows accumulation patterns |

### Daily Summary Table

Below the chart, a table shows the daily rainfall values for each selected site. Use this for quick reference or scrolling through specific dates.

---

## Exporting Data (Download)

### To Download CSV:

1. Load your desired data using the steps above
2. Scroll down to the **Daily Summary Table** section
3. Click the **"Export CSV"** button in the top-right of the table
4. A CSV file will download with the naming format:
   - `hbrc_rainfall_daily.csv`
   - `hbrc_rainfall_hourly.csv`
   - `hbrc_rainfall_highres.csv`

### CSV Format

The exported file contains:
- First column: Timestamp (date or datetime depending on view mode)
- Subsequent columns: Rainfall values (in mm) for each selected site

**Example:**
```csv
Timestamp,Bridge Pa Climate,Napier CBD,Tutaekuri Waimate Stm
2025-01-14,0.00,2.50,1.20
2025-01-15,5.30,8.10,6.80
2025-01-16,0.50,0.00,0.20
```

---

## Troubleshooting

### "Proxy Offline" Error

**Symptom**: Red status indicator showing "✗ Proxy Offline"

**Solution**:
1. Ensure `HBRC_RainGauge.py` is running (the terminal window should be open)
2. Check that you're using `localhost:8765` (not a different port)
3. Restart the Python script if necessary

### No Data Displayed

**Possible causes**:
- The selected site may not have data for that date range
- Network connection issues to the HBRC server
- The selected stations may not record rainfall (some are climate-only stations)

**Solution**: Try different sites or a shorter date range

### Slow Loading

**Cause**: Large date ranges or many selected sites

**Solution**: 
- Reduce the date range
- Select fewer sites
- Try during off-peak hours

---

## Auto-Refresh Feature

The application automatically refreshes data every hour after the initial data fetch:

- **Automatic**: No action required - data refreshes 1 hour after the last successful fetch
- **Console logging**: Check the browser console to see when the next refresh is scheduled
- **Continuous**: While the page is open, data will keep refreshing hourly
- **Smart timing**: The refresh timer starts from when data was last received, not from when the page was opened

To manually refresh data at any time, click the "Compare X Sites" button again.

---

## Technical Details

### Files Included

| File | Purpose |
|------|---------|
| `HBRC_RainGauge.pyw` | Python proxy server (backend) |
| `HBRC_RainGauge_Local.html` | Browser interface (frontend) |

### Network Ports

- Proxy server runs on: `http://localhost:8765`
- HBRC data source: `https://data.hbrc.govt.nz/Envirodata/EMAR.hts`

### Data Source

All rainfall data is sourced from the official HBRC Hilltop environmental monitoring system. For official data or additional environmental information, visit: [www.hbrc.govt.nz/environment/rainfall/](https://www.hbrc.govt.nz/environment/rainfall/)

### API Query Format

Data requests include date and time parameters:
- **From**: `d/m/yy 00:00` (midnight start)
- **To**: `d/m/yy 23:59` (end of day)

---

## Quick Reference

| Action | How To |
|--------|--------|
| Start application | Double-click `HBRC_RainGauge.py`, then open `HBRC_RainGauge_Local.html` |
| Add a site | Type in search box → click site name |
| Remove a site | Click X on the site tag |
| Load data | Click "Compare X Sites" button |
| Switch view | Click Daily/Hourly/High Res/Cumulative tabs |
| Export data | Click "Export CSV" button |
| Stop application | Close the Python terminal window |

---

*Last updated: January 2026*
