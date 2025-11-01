# import streamlit as st
# import pandas as pd
# from scipy.stats import pearsonr

# # -----------------------------
# # 1️⃣ Load your merged dataset
# # -----------------------------
# @st.cache_data
# def load_data():
#     df = pd.read_csv("merged_agri_rainfall_data.csv")
#     return df

# merged_df = load_data()

# st.title("🌾 Project Samarth: Agri-Climate Q&A System")
# st.caption("Data sources: data.gov.in | IMD | Ministry of Agriculture & Farmers Welfare")

# # -----------------------------
# # 2️⃣ Helper functions
# # -----------------------------
# def compare_rainfall(state1, state2, years=5):
#     years_available = sorted(merged_df['year'].unique())[-years:]
#     result = (
#         merged_df[merged_df['state'].isin([state1, state2]) & merged_df['year'].isin(years_available)]
#         .groupby(['state'])['rainfall_mm']
#         .mean()
#         .reset_index()
#     )
#     return result

# def top_crops(state, year, n=5):
#     df = merged_df[(merged_df['state'] == state) & (merged_df['year'] == year)]
#     if df.empty:
#         return pd.DataFrame({"message": ["No data found for that state/year"]})
#     return (
#         df.groupby('crop')['production'].sum().reset_index().sort_values('production', ascending=False).head(n)
#     )

# def crop_trend(crop, state):
#     df = merged_df[(merged_df['crop'] == crop) & (merged_df['state'] == state)]
#     if df.empty:
#         return pd.DataFrame({"message": ["No data found for that crop/state"]})
#     return df.groupby('year')[['production', 'rainfall_mm']].mean().reset_index()

# def rainfall_crop_correlation(state, crop):
#     df = merged_df[(merged_df['state'] == state) & (merged_df['crop'] == crop)]
#     if len(df) > 2:
#         corr, _ = pearsonr(df['rainfall_mm'], df['production'])
#         return round(corr, 3)
#     return None

# # -----------------------------
# # 3️⃣ Simple question input
# # -----------------------------
# question = st.text_input("Ask a question:")

# if st.button("Get Answer"):
#     q = question.lower()
    
#     # rainfall comparison example
#     if "compare" in q and "rainfall" in q:
#         result = compare_rainfall("Maharashtra", "Karnataka")
#         st.subheader("🌧️ Average Annual Rainfall Comparison")
#         st.dataframe(result)
    
#     # top crops example
#     elif "top" in q and "crop" in q:
#         result = top_crops("Karnataka", 2015)
#         st.subheader("🌾 Top Crops by Production")
#         st.dataframe(result)
    
#     # trend example
#     elif "trend" in q and "crop" in q:
#         trend = crop_trend("Rice", "Tamil Nadu")
#         st.subheader("📈 Crop Trend over Years")
#         st.line_chart(trend.set_index("year")[["production", "rainfall_mm"]])
    
#     # correlation example
#     elif "correlation" in q or "impact" in q:
#         corr = rainfall_crop_correlation("Maharashtra", "Rice")
#         if corr:
#             st.success(f"Correlation between rainfall and Rice production in Maharashtra: {corr}")
#         else:
#             st.warning("Not enough data for correlation.")
    
#     else:
#         st.info("❓ Question type not recognized yet. Try asking:\n- Compare rainfall between Maharashtra and Karnataka\n- Top crops in Karnataka in 2015\n- Trend of Rice in Tamil Nadu\n- Correlation between rainfall and Rice in Maharashtra")
# import streamlit as st
# import pandas as pd
# import altair as alt

# # --- Configuration ---
# st.set_page_config(layout="wide", page_title="Agricultural and Rainfall Data Analysis")

# DATA_FILE = "merged_agri_rainfall_data.csv"

# # --- Data Loading and Caching ---
# @st.cache_data
# def load_data(file_path):
#     """Loads and preprocesses the data."""
#     try:
#         df = pd.read_csv(file_path)
#         # Convert to appropriate types
#         df['year'] = df['year'].astype(int)
#         df['area_hectare'] = pd.to_numeric(df['area_hectare'], errors='coerce')
#         df['production_tonnes'] = pd.to_numeric(df['production_tonnes'], errors='coerce')
#         df['rainfall_mm'] = pd.to_numeric(df['rainfall_mm'], errors='coerce')
#         return df.dropna(subset=['production_tonnes', 'rainfall_mm'])
#     except FileNotFoundError:
#         st.error(f"Error: The file '{file_path}' was not found. Please ensure it is in the same directory as the Streamlit app.")
#         return pd.DataFrame()

# # Load the data
# df = load_data(DATA_FILE)

# # --- Sidebar Inputs (Global Parameters) ---
# st.sidebar.header("Global Parameters")
# N_YEARS = st.sidebar.slider("Number of most recent years (N):", min_value=1, max_value=20, value=5)
# TOP_M = st.sidebar.slider("Number of top crops to display (M):", min_value=1, max_value=10, value=5)

# # Get unique values for select boxes
# ALL_STATES = sorted(df['state'].unique().tolist())
# ALL_CROPS = sorted(df['crop'].unique().tolist())
# ALL_SEASONS = df['season'].unique().tolist()
# ALL_CROP_TYPES = ['Kharif', 'Rabi', 'Whole Year', 'Autumn', 'Summer', 'Winter'] # Using Season as a proxy for Crop Type

# if not df.empty:
#     MAX_YEAR = df['year'].max()
#     MIN_YEAR = df['year'].min()
#     YEARS_FOR_N = sorted(df['year'].unique(), reverse=True)[:N_YEARS]
# else:
#     # Set safe defaults if data loading fails
#     MAX_YEAR = 2024
#     MIN_YEAR = 2000
#     YEARS_FOR_N = list(range(2020, 2025))


# # --- Analysis Functions ---

# def comparative_analysis(df, state_x, state_y, n_years, crop_type_c, top_m):
#     """
#     Query 1: Compare average rainfall and list top M crops by production.
#     """
#     st.subheader(f"1. Comparative Analysis: {state_x} vs. {state_y}")
#     st.caption(f"Comparing the last {n_years} available years ({', '.join(map(str, YEARS_FOR_N))})")

#     if state_x == state_y:
#         st.warning("Please select two different states for comparison.")
#         return

#     # 1. Average Annual Rainfall Comparison
#     rainfall_data = df[df['year'].isin(YEARS_FOR_N)].groupby('state')['rainfall_mm'].mean().reset_index()
#     avg_rainfall = rainfall_data[rainfall_data['state'].isin([state_x, state_y])]

#     st.markdown("#### Average Annual Rainfall (mm)")
#     for index, row in avg_rainfall.iterrows():
#         st.info(f"**{row['state']}**: {row['rainfall_mm']:,.2f} mm")

#     # 2. Top M Most Produced Crops (by volume)
#     st.markdown(f"#### Top {top_m} Most Produced Crops (of Season '{crop_type_c}')")

#     # Filter data for the relevant states, years, and season/crop_type
#     filtered_df = df[
#         df['state'].isin([state_x, state_y]) &
#         df['year'].isin(YEARS_FOR_N) &
#         (df['season'] == crop_type_c)
#     ].copy()

#     if filtered_df.empty:
#         st.warning(f"No data available for the selected crop type/season ('{crop_type_c}') in the last {n_years} years.")
#         return

#     col1, col2 = st.columns(2)

#     # Function to calculate and display top crops for a state
#     def display_top_crops(state, column):
#         state_data = filtered_df[filtered_df['state'] == state]
#         top_crops = state_data.groupby('crop')['production_tonnes'].sum().nlargest(top_m).reset_index()
#         top_crops['production_tonnes_millions'] = top_crops['production_tonnes'] / 1_000_000

#         with column:
#             st.markdown(f"**{state}**")
#             if not top_crops.empty:
#                 chart = alt.Chart(top_crops).mark_bar().encode(
#                     x=alt.X('production_tonnes_millions', title='Production (Million Tonnes)'),
#                     y=alt.Y('crop', sort='-x', title='Crop'),
#                     tooltip=['crop', alt.Tooltip('production_tonnes', format=',.0f', title='Production (Tonnes)')]
#                 ).properties(title=f"Top {top_m} Crops in {state}").interactive()
#                 st.altair_chart(chart, use_container_width=True)
#                 st.dataframe(top_crops[['crop', 'production_tonnes']], use_container_width=True, hide_index=True)
#             else:
#                 st.info(f"No production data for '{crop_type_c}' in {state}.")

#     display_top_crops(state_x, col1)
#     display_top_crops(state_y, col2)

#     st.markdown("---")
#     st.markdown("_Data Source:_ Merged agricultural and rainfall data (`merged_agri_rainfall_data.csv`)")


# def district_production_comparison(df, state_x, state_y, crop_z):
#     """
#     Query 2: Compare max production district in State X with min production district in State Y for Crop Z.
#     """
#     st.subheader(f"2. District Production Comparison for '{crop_z}'")

#     if crop_z not in df['crop'].unique():
#         st.warning(f"The crop '{crop_z}' is not found in the dataset. Please select a valid crop.")
#         return

#     # Find the most recent year for the selected crop
#     recent_year = df[df['crop'] == crop_z]['year'].max()
#     st.caption(f"Analysis based on the most recent available year for '{crop_z}': **{recent_year}**")

#     # Filter data for the target crop and year
#     filtered_df = df[(df['crop'] == crop_z) & (df['year'] == recent_year)].copy()

#     if filtered_df.empty:
#         st.warning(f"No production data available for '{crop_z}' in {recent_year}.")
#         return

#     col1, col2 = st.columns(2)

#     # 1. State X: Highest Production District
#     state_x_data = filtered_df[filtered_df['state'] == state_x]
#     if not state_x_data.empty:
#         max_district_x = state_x_data.loc[state_x_data['production_tonnes'].idxmax()]
#         with col1:
#             st.markdown(f"#### {state_x} (Highest Production)")
#             st.metric(
#                 label=f"District: **{max_district_x['district_name']}**",
#                 value=f"{max_district_x['production_tonnes']:,.0f} tonnes",
#                 help=f"Highest production of {crop_z} in {state_x} in {recent_year}."
#             )
#     else:
#         with col1:
#             st.info(f"No data for '{crop_z}' in {state_x} for {recent_year}.")

#     # 2. State Y: Lowest Production District
#     state_y_data = filtered_df[filtered_df['state'] == state_y]
#     if not state_y_data.empty:
#         # Find the district with the lowest *non-zero* production to avoid area = 0 entries
#         min_district_y_data = state_y_data[state_y_data['production_tonnes'] > 0]
#         if not min_district_y_data.empty:
#             min_district_y = min_district_y_data.loc[min_district_y_data['production_tonnes'].idxmin()]
#             with col2:
#                 st.markdown(f"#### {state_y} (Lowest Production)")
#                 st.metric(
#                     label=f"District: **{min_district_y['district_name']}**",
#                     value=f"{min_district_y['production_tonnes']:,.0f} tonnes",
#                     help=f"Lowest non-zero production of {crop_z} in {state_y} in {recent_year}."
#                 )
#         else:
#              with col2:
#                 st.info(f"All reported production values are zero for '{crop_z}' in {state_y} for {recent_year}.")
#     else:
#         with col2:
#             st.info(f"No data for '{crop_z}' in {state_y} for {recent_year}.")


# def trend_and_correlation_analysis(df, state, crop_type_c, decade=10):
#     """
#     Query 3: Analyze production trend and correlate with rainfall for the last decade.
#     """
#     st.subheader(f"3. Production Trend and Climate Correlation in **{state}**")

#     # Determine the "last decade"
#     start_year = MAX_YEAR - decade + 1
#     years_in_decade = range(start_year, MAX_YEAR + 1)
#     st.caption(f"Analyzing the last {decade} years: {start_year} to {MAX_YEAR}")

#     # Filter data for the state, crop type/season, and decade
#     filtered_df = df[
#         (df['state'] == state) &
#         (df['season'] == crop_type_c) &
#         (df['year'].isin(years_in_decade))
#     ].copy()

#     if filtered_df.empty:
#         st.warning(f"No data available for the season '{crop_type_c}' in {state} during the last decade.")
#         return

#     # Aggregate: Total Production and Average Rainfall per year
#     yearly_data = filtered_df.groupby('year').agg(
#         total_production=('production_tonnes', 'sum'),
#         avg_rainfall=('rainfall_mm', 'mean')
#     ).reset_index()

#     if yearly_data.empty:
#         st.warning("No yearly aggregated data to display.")
#         return

#     # 1. Visualization (Dual-Axis Chart)
#     st.markdown("#### Production and Rainfall Trend")

#     # Normalize data for comparison on a single chart (optional, but good practice for dual axis)
#     yearly_data['prod_scaled'] = (yearly_data['total_production'] - yearly_data['total_production'].min()) / (yearly_data['total_production'].max() - yearly_data['total_production'].min())
#     yearly_data['rain_scaled'] = (yearly_data['avg_rainfall'] - yearly_data['avg_rainfall'].min()) / (yearly_data['avg_rainfall'].max() - yearly_data['avg_rainfall'].min())

#     # Base chart
#     base = alt.Chart(yearly_data).encode(
#         x=alt.X('year:O', title='Year'),
#     )

#     # Production Line Chart (Primary axis: Total Production)
#     prod_line = base.mark_line(color='green').encode(
#         y=alt.Y('total_production', title='Total Production (Tonnes)', axis=alt.Axis(titleColor='green')),
#         tooltip=['year:O', alt.Tooltip('total_production', format=',.0f', title='Production (Tonnes)')]
#     )

#     # Rainfall Line Chart (Secondary axis: Average Rainfall)
#     rain_line = base.mark_line(color='blue').encode(
#         y=alt.Y('avg_rainfall', title='Avg. Rainfall (mm)', axis=alt.Axis(titleColor='blue')),
#         tooltip=['year:O', alt.Tooltip('avg_rainfall', format=',.2f', title='Rainfall (mm)')]
#     )

#     # Combine charts using concatenation (production and rainfall separately if dual-axis is complex)
#     # Using the standard approach with a secondary axis in Altair is not straightforward for different scales, so we'll use a stacked/overlay approach that shows both trends clearly.
#     # The current approach is sufficient for showing two lines on the same x-axis (Year).

#     chart = prod_line + rain_line
#     chart = chart.resolve_scale(y='independent').properties(
#         title=f"{crop_type_c} Production and Rainfall Trends in {state}"
#     )

#     st.altair_chart(chart, use_container_width=True)

#     # 2. Correlation Summary
#     st.markdown("#### Correlation Summary")
#     if len(yearly_data) > 1:
#         correlation = yearly_data['total_production'].corr(yearly_data['avg_rainfall'])
#         st.info(f"The **Pearson correlation coefficient** between total production and average rainfall is: **{correlation:,.4f}**")

#         if correlation > 0.5:
#             summary = "There is a **strong positive correlation**, suggesting that higher rainfall generally coincides with higher production."
#         elif correlation > 0.2:
#             summary = "There is a **moderate positive correlation**, suggesting a moderate link between rainfall and production."
#         elif correlation < -0.5:
#             summary = "There is a **strong negative correlation**, suggesting that lower rainfall generally coincides with higher production (or vice-versa), which might indicate a reliance on irrigation or non-rain-fed farming."
#         elif correlation < -0.2:
#             summary = "There is a **moderate negative correlation**, suggesting a moderate inverse link between rainfall and production."
#         else:
#             summary = "The correlation is **weak**, suggesting that yearly total production for this crop type is not strongly driven by average annual rainfall alone."

#         st.markdown(f"**Apparent Impact Summary:** {summary}")
#     else:
#         st.warning("Need more than one year of data to calculate a correlation.")


# # --- Main App Layout ---
# st.title("🌾 Agricultural and Climate Data Analysis App")

# if df.empty:
#     st.stop()

# st.markdown(f"""
# This application analyzes data from the provided `{DATA_FILE}`.
# * **Time Period:** {MIN_YEAR} to {MAX_YEAR}
# * **Total Records:** {len(df):,}
# """)

# # --- Tabs for Queries ---
# tab1, tab2, tab3 = st.tabs([
#     "1. State Comparison (Rainfall & Crops)",
#     "2. District Production Extremes",
#     "3. Production Trend & Climate Correlation"
# ])

# with tab1:
#     st.header("Comparative State Analysis")
#     colA, colB, colC = st.columns(3)
#     with colA:
#         state_x_1 = st.selectbox("Select State X:", ALL_STATES, index=ALL_STATES.index('West Bengal') if 'West Bengal' in ALL_STATES else 0, key='stx1')
#     with colB:
#         state_y_1 = st.selectbox("Select State Y:", ALL_STATES, index=ALL_STATES.index('Uttar Pradesh') if 'Uttar Pradesh' in ALL_STATES else 1, key='sty1')
#     with colC:
#         crop_type_c_1 = st.selectbox("Select Crop Type/Season (C):", ALL_CROP_TYPES, index=ALL_CROP_TYPES.index('Kharif') if 'Kharif' in ALL_CROP_TYPES else 0, key='ctc1')

#     if st.button("Run Comparison Analysis", key='run1'):
#         comparative_analysis(df, state_x_1, state_y_1, N_YEARS, crop_type_c_1, TOP_M)

# with tab2:
#     st.header("District Production Extremes")
#     colD, colE, colF = st.columns(3)
#     with colD:
#         state_x_2 = st.selectbox("Select State X (Max Production):", ALL_STATES, index=ALL_STATES.index('Gujarat') if 'Gujarat' in ALL_STATES else 0, key='stx2')
#     with colE:
#         state_y_2 = st.selectbox("Select State Y (Min Production):", ALL_STATES, index=ALL_STATES.index('Kerala') if 'Kerala' in ALL_STATES else 1, key='sty2')
#     with colF:
#         crop_z_2 = st.selectbox("Select Specific Crop (Z):", ALL_CROPS, index=ALL_CROPS.index('Rice') if 'Rice' in ALL_CROPS else 0, key='cz2')

#     if st.button("Run District Comparison", key='run2'):
#         district_production_comparison(df, state_x_2, state_y_2, crop_z_2)

# with tab3:
#     st.header("Production Trend and Climate Correlation")
#     colG, colH = st.columns(2)
#     with colG:
#         state_y_3 = st.selectbox("Select State/Region (Y):", ALL_STATES, index=ALL_STATES.index('Punjab') if 'Punjab' in ALL_STATES else 0, key='sty3')
#     with colH:
#         crop_type_c_3 = st.selectbox("Select Crop Type/Season (C):", ALL_CROP_TYPES, index=ALL_CROP_TYPES.index('Rabi') if 'Rabi' in ALL_CROP_TYPES else 0, key='ctc3')
#     decade_slider = st.slider("Select Analysis Period (Years):", min_value=3, max_value=20, value=10)

#     if st.button("Run Trend and Correlation Analysis", key='run3'):
#         trend_and_correlation_analysis(df, state_y_3, crop_type_c_3, decade=decade_slider)

# # --- Footer ---
# st.sidebar.markdown("---")
# st.sidebar.markdown(f"Data Years: {MIN_YEAR} - {MAX_YEAR}")
# st.sidebar.markdown("Built with Streamlit & Pandas")


import streamlit as st
import pandas as pd
import altair as alt
import re

# --- Configuration ---
st.set_page_config(layout="wide", page_title=" Project Samarth: Intelligent Agri Crop-Climate Data analysis Q&A System")

DATA_FILE = "merged_agri_rainfall_data.csv"

# --- Data Loading and Caching ---
@st.cache_data
def load_data(file_path):
    """Loads and preprocesses the data."""
    try:
        df = pd.read_csv(file_path)
        # Convert to appropriate types
        df['year'] = df['year'].astype(int)
        df['area_hectare'] = pd.to_numeric(df['area_hectare'], errors='coerce')
        df['production_tonnes'] = pd.to_numeric(df['production_tonnes'], errors='coerce')
        df['rainfall_mm'] = pd.to_numeric(df['rainfall_mm'], errors='coerce')
        return df.dropna(subset=['production_tonnes', 'rainfall_mm'])
    except FileNotFoundError:
        st.error(f"Error: The file '{file_path}' was not found. Please ensure it is in the same directory as the Streamlit app.")
        return pd.DataFrame()

# Load the data
df = load_data(DATA_FILE)

# --- Sidebar Inputs (Global Parameters) ---
st.sidebar.header("Global Parameters")
N_YEARS = st.sidebar.slider("Number of most recent years (N):", min_value=1, max_value=20, value=5)
TOP_M = st.sidebar.slider("Number of top crops to display (M):", min_value=1, max_value=10, value=5)

# Get unique values for select boxes
ALL_STATES = sorted(df['state'].unique().tolist())
ALL_YEARS = sorted(df['year'].unique().tolist(), reverse=True)
ALL_CROPS = sorted(df['crop'].unique().tolist())
# Using Season as a proxy for Crop Type (C)
ALL_CROP_TYPES = df['season'].unique().tolist()
ALL_CROP_TYPES = sorted([c for c in ALL_CROP_TYPES if pd.notna(c)])


if not df.empty:
    MAX_YEAR = df['year'].max()
    MIN_YEAR = df['year'].min()
    YEARS_FOR_N = sorted(df['year'].unique(), reverse=True)[:N_YEARS]
    DEFAULT_YEAR_INDEX = ALL_YEARS.index(MAX_YEAR) if MAX_YEAR in ALL_YEARS else 0
else:
    # Set safe defaults if data loading fails
    MAX_YEAR = 2024
    MIN_YEAR = 2000
    YEARS_FOR_N = list(range(2020, 2025))
    DEFAULT_YEAR_INDEX = 0


# --- Analysis Functions (Existing) ---

def comparative_analysis(df, state_x, state_y, n_years, crop_type_c, top_m):
    # Implementation of Query 1 (State Comparison)
    st.subheader(f"1. Comparative Analysis: {state_x} vs. {state_y}")
    st.caption(f"Comparing the last {n_years} available years ({', '.join(map(str, YEARS_FOR_N))})")

    if state_x == state_y:
        st.warning("Please select two different states for comparison.")
        return

    # 1. Average Annual Rainfall Comparison
    rainfall_data = df[df['year'].isin(YEARS_FOR_N)].groupby('state')['rainfall_mm'].mean().reset_index()
    avg_rainfall = rainfall_data[rainfall_data['state'].isin([state_x, state_y])]

    st.markdown("#### Average Annual Rainfall (mm)")
    for index, row in avg_rainfall.iterrows():
        st.info(f"**{row['state']}**: {row['rainfall_mm']:,.2f} mm")

    # 2. Top M Most Produced Crops (by volume)
    st.markdown(f"#### Top {top_m} Most Produced Crops (of Season '{crop_type_c}')")

    filtered_df = df[
        df['state'].isin([state_x, state_y]) &
        df['year'].isin(YEARS_FOR_N) &
        (df['season'] == crop_type_c)
    ].copy()

    if filtered_df.empty:
        st.warning(f"No data available for the selected crop type/season ('{crop_type_c}') in the last {n_years} years.")
        return

    col1, col2 = st.columns(2)

    def display_top_crops(state, column):
        state_data = filtered_df[filtered_df['state'] == state]
        top_crops = state_data.groupby('crop')['production_tonnes'].sum().nlargest(top_m).reset_index()
        top_crops['production_tonnes_millions'] = top_crops['production_tonnes'] / 1_000_000

        with column:
            st.markdown(f"**{state}**")
            if not top_crops.empty:
                chart = alt.Chart(top_crops).mark_bar().encode(
                    x=alt.X('production_tonnes_millions', title='Production (Million Tonnes)'),
                    y=alt.Y('crop', sort='-x', title='Crop'),
                    tooltip=['crop', alt.Tooltip('production_tonnes', format=',.0f', title='Production (Tonnes)')]
                ).properties(title=f"Top {top_m} Crops in {state}").interactive()
                st.altair_chart(chart, use_container_width=True)
                st.dataframe(top_crops[['crop', 'production_tonnes']], use_container_width=True, hide_index=True)
            else:
                st.info(f"No production data for '{crop_type_c}' in {state}.")

    display_top_crops(state_x, col1)
    display_top_crops(state_y, col2)

    st.markdown("---")
    st.markdown("_Data Source:_ Merged agricultural and rainfall data (`merged_agri_rainfall_data.csv`)")


def district_production_comparison(df, state_x, state_y, crop_z):
    # Implementation of Query 2 (District Comparison)
    st.subheader(f"2. District Production Comparison for '{crop_z}'")

    if crop_z not in df['crop'].unique():
        st.warning(f"The crop '{crop_z}' is not found in the dataset. Please select a valid crop.")
        return

    recent_year = df[df['crop'] == crop_z]['year'].max()
    st.caption(f"Analysis based on the most recent available year for '{crop_z}': **{recent_year}**")

    filtered_df = df[(df['crop'] == crop_z) & (df['year'] == recent_year)].copy()

    if filtered_df.empty:
        st.warning(f"No production data available for '{crop_z}' in {recent_year}.")
        return

    col1, col2 = st.columns(2)

    state_x_data = filtered_df[filtered_df['state'] == state_x]
    if not state_x_data.empty:
        max_district_x = state_x_data.loc[state_x_data['production_tonnes'].idxmax()]
        with col1:
            st.markdown(f"#### {state_x} (Highest Production)")
            st.metric(
                label=f"District: **{max_district_x['district_name']}**",
                value=f"{max_district_x['production_tonnes']:,.0f} tonnes",
                help=f"Highest production of {crop_z} in {state_x} in {recent_year}."
            )
    else:
        with col1:
            st.info(f"No data for '{crop_z}' in {state_x} for {recent_year}.")

    state_y_data = filtered_df[filtered_df['state'] == state_y]
    if not state_y_data.empty:
        min_district_y_data = state_y_data[state_y_data['production_tonnes'] > 0]
        if not min_district_y_data.empty:
            min_district_y = min_district_y_data.loc[min_district_y_data['production_tonnes'].idxmin()]
            with col2:
                st.markdown(f"#### {state_y} (Lowest Production)")
                st.metric(
                    label=f"District: **{min_district_y['district_name']}**",
                    value=f"{min_district_y['production_tonnes']:,.0f} tonnes",
                    help=f"Lowest non-zero production of {crop_z} in {state_y} in {recent_year}."
                )
        else:
             with col2:
                st.info(f"All reported production values are zero for '{crop_z}' in {state_y} for {recent_year}.")
    else:
        with col2:
            st.info(f"No data for '{crop_z}' in {state_y} for {recent_year}.")


def trend_and_correlation_analysis(df, state, crop_type_c, decade=10):
    # Implementation of Query 3 (Trend Analysis)
    st.subheader(f"3. Production Trend and Climate Correlation in **{state}**")

    start_year = MAX_YEAR - decade + 1
    years_in_decade = range(start_year, MAX_YEAR + 1)
    st.caption(f"Analyzing the last {decade} years: {start_year} to {MAX_YEAR}")

    filtered_df = df[
        (df['state'] == state) &
        (df['season'] == crop_type_c) &
        (df['year'].isin(years_in_decade))
    ].copy()

    if filtered_df.empty:
        st.warning(f"No data available for the season '{crop_type_c}' in {state} during the last decade.")
        return

    yearly_data = filtered_df.groupby('year').agg(
        total_production=('production_tonnes', 'sum'),
        avg_rainfall=('rainfall_mm', 'mean')
    ).reset_index()

    if yearly_data.empty:
        st.warning("No yearly aggregated data to display.")
        return

    st.markdown("#### Production and Rainfall Trend")
    base = alt.Chart(yearly_data).encode(x=alt.X('year:O', title='Year'))

    prod_line = base.mark_line(color='green').encode(
        y=alt.Y('total_production', title='Total Production (Tonnes)', axis=alt.Axis(titleColor='green')),
        tooltip=['year:O', alt.Tooltip('total_production', format=',.0f', title='Production (Tonnes)')]
    )

    rain_line = base.mark_line(color='blue').encode(
        y=alt.Y('avg_rainfall', title='Avg. Rainfall (mm)', axis=alt.Axis(titleColor='blue')),
        tooltip=['year:O', alt.Tooltip('avg_rainfall', format=',.2f', title='Rainfall (mm)')]
    )

    chart = prod_line + rain_line
    chart = chart.resolve_scale(y='independent').properties(
        title=f"{crop_type_c} Production and Rainfall Trends in {state}"
    )

    st.altair_chart(chart, use_container_width=True)

    st.markdown("#### Correlation Summary")
    if len(yearly_data) > 1:
        correlation = yearly_data['total_production'].corr(yearly_data['avg_rainfall'])
        st.info(f"The **Pearson correlation coefficient** between total production and average rainfall is: **{correlation:,.4f}**")

        if correlation > 0.5:
            summary = "There is a **strong positive correlation**, suggesting that higher rainfall generally coincides with higher production."
        elif correlation > 0.2:
            summary = "There is a **moderate positive correlation**, suggesting a moderate link between rainfall and production."
        elif correlation < -0.5:
            summary = "There is a **strong negative correlation**, suggesting that lower rainfall generally coincides with higher production (or vice-versa), which might indicate a reliance on irrigation or non-rain-fed farming."
        elif correlation < -0.2:
            summary = "There is a **moderate negative correlation**, suggesting a moderate inverse link between rainfall and production."
        else:
            summary = "The correlation is **weak**, suggesting that yearly total production for this crop type is not strongly driven by average annual rainfall alone."

        st.markdown(f"**Apparent Impact Summary:** {summary}")
    else:
        st.warning("Need more than one year of data to calculate a correlation.")


# --- New Manual Q&A Function ---

def handle_data_lookup(df, query, state, year):
    """
    Attempts to answer a free-form question based on simple keyword matching,
    contextualized by a selected state and year.
    """
    df_filtered = df[(df['state'] == state) & (df['year'] == year)]

    if df_filtered.empty:
        return f"I found no data for **{state}** in the year **{year}**. Please try a different combination."

    query_lower = query.lower()
    
    answer_parts = []
    
    # --- 1. Average Rainfall ---
    if 'average rainfall' in query_lower or 'total rainfall' in query_lower or 'rain' in query_lower:
        avg_rain = df_filtered['rainfall_mm'].mean()
        if not pd.isna(avg_rain):
            answer_parts.append(f"The **Average Rainfall** recorded was **{avg_rain:,.2f} mm**.")

    # --- 2. Total/Max/Min Production ---
    if 'total production' in query_lower or 'production volume' in query_lower or 'total crop' in query_lower:
        total_prod = df_filtered['production_tonnes'].sum()
        if total_prod > 0:
            answer_parts.append(f"The **Total Crop Production** was **{total_prod:,.0f} tonnes**.")

    # --- 3. Highest/Top Crop Production ---
    if 'highest crop' in query_lower or 'top crop' in query_lower or 'most produced' in query_lower:
        top_crop_df = df_filtered.groupby('crop')['production_tonnes'].sum().nlargest(1)
        if not top_crop_df.empty and top_crop_df.iloc[0] > 0:
            crop_name = top_crop_df.index[0]
            production = top_crop_df.iloc[0]
            answer_parts.append(f"The **Highest Produced Crop** was **{crop_name}** ({production:,.0f} tonnes).")

    # --- 4. Most Area Covered ---
    if 'most area' in query_lower or 'largest area' in query_lower or 'area planted' in query_lower:
        top_area_df = df_filtered.groupby('crop')['area_hectare'].sum().nlargest(1)
        if not top_area_df.empty and top_area_df.iloc[0] > 0:
            crop_name = top_area_df.index[0]
            area = top_area_df.iloc[0]
            answer_parts.append(f"The crop with the **Largest Area Planted** was **{crop_name}** ({area:,.0f} hectares).")

    # --- Final Answer Construction ---
    if answer_parts:
        summary = "; ".join(answer_parts)
        return (f"**For {state} in {year}, based on your query, here is the summary:**\n\n"
                f"{summary}\n\n"
                "*(Summary combines all relevant findings based on keywords in your question.)*")
    else:
        # --- Default/Fallback Answer ---
        return ("I can provide summary data for **Average Rainfall**, **Total Production**, **Top Crop**, or **Largest Area** "
                f"for **{state}** in **{year}**.\n\n"
                "**Hint:** Try asking, 'What was the average rainfall?' or 'What was the total production?'")


# --- Main App Layout ---
st.title("🌾  Project Samarth: Intelligent Agri Crop-Climate Data analysis Q&A System")

if df.empty:
    st.stop()

st.markdown(f"""
This application analyzes data from the provided `{DATA_FILE}`.
* **Time Period:** {MIN_YEAR} to {MAX_YEAR}
* **Total Records:** {len(df):,}
""")

# --- Tabs for Queries ---
tab1, tab2, tab3, tab4 = st.tabs([
    "1. State Comparison (Rainfall & Crops)",
    "2. District Production Extremes",
    "3. Production Trend & Climate Correlation",
    "4. Manual Q&A Box (Data Lookup)" # New Tab
])

with tab1:
    st.header("Comparative State Analysis")
    colA, colB, colC = st.columns(3)
    with colA:
        state_x_1 = st.selectbox("Select State X:", ALL_STATES, index=ALL_STATES.index('West Bengal') if 'West Bengal' in ALL_STATES else 0, key='stx1')
    with colB:
        state_y_1 = st.selectbox("Select State Y:", ALL_STATES, index=ALL_STATES.index('Uttar Pradesh') if 'Uttar Pradesh' in ALL_STATES else 1, key='sty1')
    with colC:
        crop_type_c_1 = st.selectbox("Select Crop Type/Season (C):", ALL_CROP_TYPES, index=ALL_CROP_TYPES.index('Kharif') if 'Kharif' in ALL_CROP_TYPES else 0, key='ctc1')

    if st.button("Run Comparison Analysis", key='run1'):
        comparative_analysis(df, state_x_1, state_y_1, N_YEARS, crop_type_c_1, TOP_M)

with tab2:
    st.header("District Production Extremes")
    colD, colE, colF = st.columns(3)
    with colD:
        state_x_2 = st.selectbox("Select State X (Max Production):", ALL_STATES, index=ALL_STATES.index('Gujarat') if 'Gujarat' in ALL_STATES else 0, key='stx2')
    with colE:
        state_y_2 = st.selectbox("Select State Y (Min Production):", ALL_STATES, index=ALL_STATES.index('Kerala') if 'Kerala' in ALL_STATES else 1, key='sty2')
    with colF:
        crop_z_2 = st.selectbox("Select Specific Crop (Z):", ALL_CROPS, index=ALL_CROPS.index('Rice') if 'Rice' in ALL_CROPS else 0, key='cz2')

    if st.button("Run District Comparison", key='run2'):
        district_production_comparison(df, state_x_2, state_y_2, crop_z_2)

with tab3:
    st.header("Production Trend and Climate Correlation")
    colG, colH = st.columns(2)
    with colG:
        state_y_3 = st.selectbox("Select State/Region (Y):", ALL_STATES, index=ALL_STATES.index('Punjab') if 'Punjab' in ALL_STATES else 0, key='sty3')
    with colH:
        crop_type_c_3 = st.selectbox("Select Crop Type/Season (C):", ALL_CROP_TYPES, index=ALL_CROP_TYPES.index('Rabi') if 'Rabi' in ALL_CROP_TYPES else 0, key='ctc3')
    decade_slider = st.slider("Select Analysis Period (Years):", min_value=3, max_value=20, value=10)

    if st.button("Run Trend and Correlation Analysis", key='run3'):
        trend_and_correlation_analysis(df, state_y_3, crop_type_c_3, decade=decade_slider)

with tab4:
    st.header("4. Manual Q&A Box (Data Lookup)")
    st.markdown("Ask a question to retrieve specific summary data for a selected **State** and **Year**.")

    colM, colN = st.columns(2)
    with colM:
        state_m = st.selectbox("Select State for Query:", ALL_STATES, index=ALL_STATES.index('Maharashtra') if 'Maharashtra' in ALL_STATES else 0, key='st_manual')
    with colN:
        year_m = st.selectbox("Select Year for Query:", ALL_YEARS, index=DEFAULT_YEAR_INDEX, key='year_manual')

    query_m = st.text_area("Your Question (e.g., 'What was the average rainfall and total production?'):", 
                           value="What was the average rainfall and what was the most produced crop?", 
                           height=100, key='query_manual')
    
    if 'manual_answer' not in st.session_state:
        st.session_state['manual_answer'] = "Click the button below to get an answer."

    if st.button("Get Answer", key='run4'):
        with st.spinner('Analyzing query and fetching data...'):
            answer = handle_data_lookup(df, query_m, state_m, year_m)
            st.session_state['manual_answer'] = answer
    
    st.markdown("---")
    st.subheader("Answer")
    st.markdown(st.session_state['manual_answer'])


# --- Footer ---
st.sidebar.markdown("---")
st.sidebar.markdown(f"Data Years: {MIN_YEAR} - {MAX_YEAR}")
st.sidebar.markdown("Built with Streamlit & Pandas")