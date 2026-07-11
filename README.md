# 🗳️ Civic Engagement Analysis Dashboard

**A Big Data Analytics & Spatial Geospatial Project**<br>
*Architected & Engineered by **Kuldeep Singh***

Project Link: https://civic-engagement-analytics.streamlit.app/

---

## 📖 Overview
The **Civic Engagement Analysis Dashboard** is an advanced, interactive data science application built to dynamically fuse massive civic engagement datasets (voter turnouts, registrations, and metrics) with highly complex geographical polygon boundaries. 

Historically, raw polling data exists in siloed spreadsheets, completely disconnected from the physical geospatial maps that dictate those districts. This project solves that problem mathematically and visually by merging thousands of data rows dynamically at runtime with multi-layered Shapefiles, allowing data analysts and policymakers to instantly recognize spatial trends, political distributions, and civic participation anomalies across Canada.

## ✨ Core Features
- **Dynamic Geospatial Merging:** Seamlessly maps Excel-based valid voter and engagement data onto highly-detailed `.zip` Shapefiles spanning Federal, Provincial, and Municipal scales without geometric corruption.
- **Advanced Interactive Tooling:** Hover over any map district to instantly query localized metrics via Folium mapping tooltips (automatically scanning human-readable data domains like `Riding Name` or `ED_NAME`).
- **Comparative Dual-Analytics:** Includes a dedicated split-screen comparison mode allowing users to select contrasting historical election cycles side-by-side to track macroscopic regional civic movement.
- **Macro Distribution Graphs:** Summarizes entire electoral regions using dynamic Plotly Bubble Scatter formats, highlighting the top 10 most and least engaged spatial territories visually without data occlusion.
- **Premium Dark Aesthetics:** Fully customized UI layout running locally on Streamlit with a tuned professional Gold/Dark theme pipeline built for executive presentations.

---

## 🛠️ Technology Stack
- **Frontend & Engine**: `Streamlit`
- **Spatial Processing**: `GeoPandas`, `Fiona`, `PyProj`, `RTree`
- **Data Engineering**: `Pandas`, `OpenPyXL`
- **Mapping & Visualization**: `Folium` (Leaflet), `Plotly Express`, `streamlit-folium`

---

## 🚀 How to Run Locally

### 1. Standard Python Execution
Ensure you have Python 3.9+ installed natively.
```bash
# Install the required data and visualization libraries
pip install -r requirements.txt

# Boot up the interactive dashboard
streamlit run app.py
```
The application will launch immediately in your default web browser at `http://localhost:8501`.

### 2. Cloud Deployment (100% Free)
This dashboard is optimized to be permanently hosted online utilizing **Streamlit Community Cloud**.
1. Upload this entire directory securely to a public **GitHub repository**.
2. Navigate to [share.streamlit.io](https://share.streamlit.io/) and log in with GitHub.
3. Click **Create app**, select your newly uploaded repository, ensure the Main file path is set to `app.py`, and click Deploy! 

The server will automatically read the `.streamlit` configuration and `requirements.txt` to boot your dashboard live on the internet continuously.

---

## 📂 Project Architecture
To preserve the fidelity of the mapping system, the raw boundaries and numbers are kept decentralized safely in their core file states:
* `/app.py` - Main Streamlit Dashboard Interface & Logic.
* `/ShapeFiles/` - Contains raw `.zip` spatial boundaries natively tracking local CRS mapping projections.
* `/DataFiles/` - Contains standard `.xlsx` files carrying localized polling counts and metadata attributes.
* `/.streamlit/config.toml` - Governs the global theme, scaling, and precise UI styling choices.

---
*Created for advanced data analytics modeling and geospatial representation.*
