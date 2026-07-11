import streamlit as st
import geopandas as gpd
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(page_title="Civic Analytics Dashboard", layout="wide")

# ============================================================================
# 1. FILE & MAP CONFIGURATION
#    These dictionaries store exactly where your data files are located.
# ============================================================================

SHAPEFILE_PATHS = {
    'municipal': {2008: "ShapeFiles/Municipal/municipal2008.zip", 2011: "ShapeFiles/Municipal/municipal2011.zip"},
    'federal': {2015: "ShapeFiles/Federal/fed2015.zip", 2019: "ShapeFiles/Federal/fed2019.zip", 2021: "ShapeFiles/Federal/fed2021.zip"},
    'provincial': {2013: "ShapeFiles/Provincial/pro2013.zip", 2017: "ShapeFiles/Provincial/pro2017.zip"}
}

DATA_PATHS = {
    'municipal': {2008: "DataFiles/Municipal/Municipal-2008.xlsx", 2011: "DataFiles/Municipal/Municipal-2011.xlsx"},
    'federal': {2015: "DataFiles/Federal/Federal_Data_2015.xlsx", 2019: "DataFiles/Federal/Federal_Data_2019.xlsx", 2021: "DataFiles/Federal/Federal_Data_2021.xlsx"},
    'provincial': {2013: None, 2017: "DataFiles/Provincial/Provincial_2017.xlsx"}
}

# ============================================================================
# 2. CORE BACKEND FUNCTIONS 
#    Your original data processing and mapping logic, completely maintained.
# ============================================================================

@st.cache_data
def load_geospatial_data(boundary_type: str, year: int) -> dict:
    """ Reads your ZIP maps and Excel files, then merges them together securely. """
    try:
        if DATA_PATHS[boundary_type][year] is None:
            return {'status': 'error', 'message': f'No data for {year}'}
            
        shapefile = gpd.read_file(SHAPEFILE_PATHS[boundary_type][year])
        data = pd.read_excel(DATA_PATHS[boundary_type][year])
        
        # Ensure ID codes are integers so they perfectly match and merge
        if boundary_type == 'provincial' and 'VA_CODE' in shapefile.columns:
            shapefile['VA_CODE'] = shapefile['VA_CODE'].astype(int)
            
        return {'status': 'success', 'data': pd.merge(data, shapefile)}
    except Exception as e:
        return {'status': 'error', 'message': str(e)}

def create_interactive_map(geo_data: pd.DataFrame, boundary_type: str):
    """ Plots the map borders beautifully on a Folium map utilizing your original styles. """
    m = folium.Map(location=[49.2674, -123.1066], zoom_start=11, scrollWheelZoom=True)
    
    # Identify which columns map to names vs votes based on the actual Excel column headers
    if boundary_type == 'municipal':
        name_col = 'division' 
    elif boundary_type == 'federal':
        name_col = 'Riding Name' if 'Riding Name' in geo_data.columns else 'PD_NUM'
    else:
        name_col = 'ED_NAME' if 'ED_NAME' in geo_data.columns else 'VA_CODE'
    
    fields = [f for f in [name_col, 'total votes', 'registered_votes', 'percentage'] if f in geo_data.columns]
    
    # Draw original boundary styles
    folium.GeoJson(
        geo_data,
        style_function=lambda x: {'color': 'black', 'fillColor': '#366370', 'opacity': 0.05, 'weight': 1.9, 'fillOpacity': 0.6},
        highlight_function=lambda x: {'fillColor': '#b08a3e', 'fillOpacity': 0.9},
        tooltip=folium.GeoJsonTooltip(fields=fields, localize=True)
    ).add_to(m)
    return m

def create_heatmap(geo_data: pd.DataFrame, boundary_type: str):
    """ Generates your interactive Plotly heatmaps based on area 'percentage'. """
    geo_data = geo_data.set_index(geo_data.index.astype(str))
    
    # Use your original 'color schema' or default back to 'percentage'
    color_c = 'color schema' if 'color schema' in geo_data.columns else ('Color Schema' if 'Color Schema' in geo_data.columns else 'percentage')
    
    fig = px.choropleth(geo_data, geojson=geo_data.geometry, locations=geo_data.index, color=color_c, color_continuous_scale="Viridis")
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(height=450, margin={"r":0,"t":0,"l":0,"b":0})
    return fig

# ============================================================================
# 3. DASHBOARD UI ENGINE 
#    This helper block draws the charts & stats quickly without repeated code.
# ============================================================================

def render_dashboard_for_year(boundary_type: str, year: int, map_style: str):
    """ Loads the data for a given year and displays the Map, Metrics, and Charts. """
    st.subheader(f"Results for {year}")
    
    result = load_geospatial_data(boundary_type, year)
    if result['status'] != 'success':
        st.error(result['message'])
        return
        
    gdf = gpd.GeoDataFrame(result['data'], geometry='geometry')
    
    # --- RENDER MAP ---
    if map_style == 'Standard Map':
        st_folium(create_interactive_map(gdf, boundary_type), use_container_width=True, height=450, returned_objects=[])
    else:
        st.plotly_chart(create_heatmap(gdf, boundary_type), use_container_width=True)

    # --- RENDER METRICS & KPIs ---
    st.markdown("**Engagement Metrics:**")
    m1, m2 = st.columns(2)
    m1.metric("Total Divisions", len(gdf))
    m2.metric("Average Engagement", f"{gdf['percentage'].mean():.1f}%" if 'percentage' in gdf.columns else "N/A")

    # --- RENDER ADVANCED REGIONAL GRAPH ---
    # Extract structural, human-readable Names instead of IDs wherever possible!
    if boundary_type == 'municipal':
        name_col = 'division' 
    elif boundary_type == 'federal':
        name_col = 'Riding Name' if 'Riding Name' in gdf.columns else 'PD_NUM'
    else:
        name_col = 'ED_NAME' if 'ED_NAME' in gdf.columns else 'VA_CODE'

    if 'percentage' in gdf.columns and name_col in gdf.columns:
        # Group by the actual region name so we plot macroscopic regions cleanly without duplicate ID overlaps
        agg_gdf = gdf.groupby(name_col, as_index=False)['percentage'].mean().dropna().sort_values('percentage')
        
        if not agg_gdf.empty:
            agg_gdf[name_col] = agg_gdf[name_col].astype(str)
            
            # Combine the lowest 10 and highest 10 into one clean categorical scatter plot
            bot_10 = agg_gdf.head(10)
            top_10 = agg_gdf.tail(10)
            chart_data = pd.concat([bot_10, top_10])
            
            # Replacing Bar Charts with a Bubble / Dot Plot as requested
            fig_graph = px.scatter(
                chart_data, 
                x='percentage', 
                y=name_col, 
                size='percentage', 
                color='percentage', 
                color_continuous_scale='sunset',
                title=f"Extremes: Most & Least Engaged {boundary_type.title()} Regions"
            )
            fig_graph.update_xaxes(range=[0, 100])
            fig_graph.update_layout(height=400, margin={"r":0,"t":40,"l":0,"b":0})
            st.plotly_chart(fig_graph, use_container_width=True)

# ============================================================================
# 4. MAIN APP EXECUTION 
#    Connects user Sidebar choices to the rendering engine above!
# ============================================================================

st.sidebar.title("🛠️ Configuration")
view_mode = st.sidebar.radio("Dashboard View Mode:", ["Single Year Overview", "Compare Two Years"])
boundary_type = st.sidebar.selectbox("Electoral Boundary Type:", ['federal', 'municipal', 'provincial']).lower()
map_type = st.sidebar.radio('Map Plot Style:', ['Standard Map', 'Heat Map'])
available_years = sorted(SHAPEFILE_PATHS[boundary_type].keys())

st.title("🗳️ Civic Data Analytics Dashboard")

# Execute matching view
with st.spinner('Loading spatial mappings...'):
    if view_mode == "Single Year Overview":
        year_sel = st.sidebar.selectbox('Election Year:', available_years)
        render_dashboard_for_year(boundary_type, year_sel, map_type)
        
    elif view_mode == "Compare Two Years":
        y1 = st.sidebar.selectbox('Year 1:', available_years, index=0)
        y2 = st.sidebar.selectbox('Year 2:', available_years, index=len(available_years)-1 if len(available_years)>1 else 0)
        
        col1, col2 = st.columns(2)
        with col1: render_dashboard_for_year(boundary_type, y1, map_type)
        with col2: render_dashboard_for_year(boundary_type, y2, map_type)

# Render credit strictly at the absolute bottom of the sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("<h3 style='text-align: center; color: #e5a93d;'>Architected & Engineered by<br><b>Kuldeep Singh</b></h3>", unsafe_allow_html=True)
st.sidebar.markdown("<p style='text-align: center; color: #aaaaaa; font-size: 0.85em;'><em>Big Data Analytics & Civic Engagement Project</em></p>", unsafe_allow_html=True)