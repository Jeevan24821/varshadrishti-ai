import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="VarshaDrishti AI",
    page_icon="🌧️",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_FOLDER = Path(__file__).parent / "data"

@st.cache_data
def load_data():
    forecasts = pd.read_csv(f"{DATA_FOLDER}/all_location_forecasts_2025.csv")
    verification = pd.read_csv(f"{DATA_FOLDER}/verification_metrics_2025.csv")
    regime_rmse = pd.read_csv(f"{DATA_FOLDER}/regime_wise_rmse_2025.csv")
    probability = pd.read_csv(f"{DATA_FOLDER}/probability_verification_2025.csv")
    forecasts["date"] = pd.to_datetime(forecasts["date"])
    return forecasts, verification, regime_rmse, probability

forecasts, verification, regime_rmse, probability = load_data()

# Floating glass / antigravity visual design
st.markdown("""
<style>
.stApp {
    background:
        radial-gradient(circle at 12% 12%, rgba(61, 220, 151, 0.18), transparent 24%),
        radial-gradient(circle at 88% 14%, rgba(47, 128, 237, 0.20), transparent 25%),
        radial-gradient(circle at 55% 82%, rgba(156, 89, 255, 0.16), transparent 28%),
        linear-gradient(135deg, #07121f 0%, #0b1c2c 45%, #10142a 100%);
    color: #f5f8ff;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #091b2d 0%, #10162d 100%);
    border-right: 1px solid rgba(150, 210, 255, 0.18);
}

.hero {
    position: relative;
    overflow: hidden;
    padding: 32px 38px;
    border-radius: 26px;
    background: linear-gradient(
        125deg,
        rgba(10, 36, 56, 0.88),
        rgba(31, 37, 92, 0.72)
    );
    border: 1px solid rgba(167, 229, 255, 0.25);
    box-shadow: 0 18px 55px rgba(0, 0, 0, 0.25);
    margin-bottom: 22px;
}

.hero::after {
    content: "";
    position: absolute;
    width: 240px;
    height: 240px;
    top: -95px;
    right: -55px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(91, 255, 196, 0.38), transparent 67%);
    animation: drift 7s ease-in-out infinite;
}

.hero-title {
    position: relative;
    z-index: 2;
    font-size: 2.35rem;
    font-weight: 800;
    letter-spacing: -1px;
    margin: 0;
    color: #ffffff;
}

.hero-subtitle {
    position: relative;
    z-index: 2;
    color: #b9d4e8;
    font-size: 1.02rem;
    margin-top: 8px;
}

.hero-badge {
    position: relative;
    z-index: 2;
    display: inline-block;
    margin-top: 15px;
    padding: 7px 12px;
    border-radius: 18px;
    color: #b9ffda;
    background: rgba(47, 214, 133, 0.13);
    border: 1px solid rgba(101, 255, 176, 0.30);
    font-size: 0.82rem;
    font-weight: 600;
}

.glass-card {
    min-height: 135px;
    padding: 20px;
    border-radius: 20px;
    background: rgba(15, 35, 54, 0.68);
    border: 1px solid rgba(165, 222, 255, 0.18);
    box-shadow: 0 13px 30px rgba(0, 0, 0, 0.18);
    backdrop-filter: blur(12px);
    animation: floatCard 5s ease-in-out infinite;
}

.glass-card:nth-child(2) { animation-delay: 0.7s; }
.glass-card:nth-child(3) { animation-delay: 1.4s; }
.glass-card:nth-child(4) { animation-delay: 2.1s; }

.card-label {
    color: #a9c4d6;
    font-size: 0.82rem;
    text-transform: uppercase;
    letter-spacing: 0.8px;
}

.card-value {
    font-size: 1.8rem;
    font-weight: 800;
    color: #ffffff;
    margin-top: 8px;
}

.card-note {
    color: #8ee8bd;
    margin-top: 7px;
    font-size: 0.88rem;
}

.section-title {
    color: #ffffff;
    font-size: 1.35rem;
    font-weight: 750;
    margin: 10px 0 5px 0;
}

.section-note {
    color: #aac5d8;
    margin-bottom: 16px;
}

@keyframes floatCard {
    0%, 100% { transform: translateY(0px); }
    50% { transform: translateY(-7px); }
}

@keyframes drift {
    0%, 100% { transform: translate(0, 0); }
    50% { transform: translate(-25px, 22px); }
}

div[data-testid="stTabs"] button {
    color: #bdd2e2;
    font-weight: 650;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #8ff5c6;
}

.stDataFrame {
    border-radius: 16px;
    overflow: hidden;
}

div[data-testid="stMetric"] {
    background: rgba(14, 35, 53, 0.60);
    border: 1px solid rgba(160, 220, 255, 0.16);
    border-radius: 16px;
    padding: 12px;
}
</style>
""", unsafe_allow_html=True)

# Sidebar controls
st.sidebar.markdown("## 🌦️ Forecast controls")
available_dates = sorted(forecasts["date"].dt.date.unique())

selected_date = st.sidebar.selectbox(
    "Forecast date",
    available_dates,
    index=len(available_dates) - 1
)

selected_zones = st.sidebar.multiselect(
    "Filter zones",
    options=sorted(forecasts["zone"].unique()),
    default=sorted(forecasts["zone"].unique())
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Alert legend")
st.sidebar.success("Green — no heavy-rain alert")
st.sidebar.warning("Yellow — very-heavy rain watch")
st.sidebar.error("Orange / Red — operational warning")

# Filter data
day_data = forecasts[
    (forecasts["date"].dt.date == selected_date) &
    (forecasts["zone"].isin(selected_zones))
].copy()

highest_risk = day_data.loc[day_data["regime_corrected_rain_mm"].idxmax()]
heavy_alerts = int(
    day_data["alert_level"].str.contains("Orange|Red", regex=True).sum()
)

# Hero area
st.markdown("""
<div class="hero">
    <div class="hero-title">🌧️ VarshaDrishti AI</div>
    <div class="hero-subtitle">
        Regime-aware post-processing for safer monsoon rainfall decisions
    </div>
    <div class="hero-badge">● LIVE PROTOTYPE • NWP → REGIME → CORRECTED ALERT</div>
</div>
""", unsafe_allow_html=True)

# Floating KPI cards
c1, c2, c3, c4 = st.columns(4)

with c1:
    st.markdown(f"""
    <div class="glass-card">
        <div class="card-label">Forecast date</div>
        <div class="card-value">{selected_date}</div>
        <div class="card-note">26 representative locations</div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div class="glass-card">
        <div class="card-label">Highest-risk location</div>
        <div class="card-value">{highest_risk["city"]}</div>
        <div class="card-note">{highest_risk["predicted_regime"]} regime detected</div>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown(f"""
    <div class="glass-card">
        <div class="card-label">Corrected rainfall</div>
        <div class="card-value">{highest_risk["regime_corrected_rain_mm"]:.1f} mm</div>
        <div class="card-note">Raw NWP: {highest_risk["raw_nwp_rain_mm"]:.1f} mm</div>
    </div>
    """, unsafe_allow_html=True)

with c4:
    st.markdown(f"""
    <div class="glass-card">
        <div class="card-label">Heavy-rain alerts</div>
        <div class="card-value">{heavy_alerts}</div>
        <div class="card-note">Warnings issued for this outlook</div>
    </div>
    """, unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs([
    "🗺️ Mission control",
    "📋 Forecast table",
    "📊 Skill verification",
    "🧠 Explainability"
])

with tab1:
    st.markdown('<div class="section-title">India rainfall mission control</div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="section-note">Bubble size represents corrected rainfall. '
        'Colour represents operational alert level.</div>',
        unsafe_allow_html=True
    )

    alert_colours = {
        "Green: No heavy-rain alert": "#38d996",
        "Yellow: Very heavy rain watch": "#ffd166",
        "Orange: Heavy rain warning": "#ff9f1c",
        "Red: Very heavy rain warning": "#ef476f"
    }

    map_chart = px.scatter_map(
        day_data,
        lat="latitude",
        lon="longitude",
        color="alert_level",
        size="regime_corrected_rain_mm",
        size_max=42,
        hover_name="city",
        hover_data={
            "zone": True,
            "predicted_regime": True,
            "raw_nwp_rain_mm": ":.1f",
            "regime_corrected_rain_mm": ":.1f",
            "heavy_rain_probability": ":.1%",
            "very_heavy_rain_probability": ":.1%",
            "latitude": False,
            "longitude": False
        },
        zoom=3.5,
        center={"lat": 22.5, "lon": 79},
        map_style="open-street-map",
        color_discrete_map=alert_colours
    )

    map_chart.update_layout(
        height=640,
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        legend_title_text="Alert level"
    )

    st.plotly_chart(map_chart, use_container_width=True)

with tab2:
    st.markdown('<div class="section-title">Decision-ready rainfall table</div>',
                unsafe_allow_html=True)

    table_data = day_data[
        [
            "city", "zone", "predicted_regime",
            "raw_nwp_rain_mm", "regime_corrected_rain_mm",
            "heavy_rain_probability", "very_heavy_rain_probability",
            "alert_level"
        ]
    ].sort_values("regime_corrected_rain_mm", ascending=False).copy()

    table_data.columns = [
        "Location", "Zone", "Detected regime",
        "Raw NWP (mm)", "Corrected forecast (mm)",
        "Heavy-rain probability", "Very-heavy-rain probability",
        "Alert"
    ]

    st.dataframe(
        table_data,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Heavy-rain probability": st.column_config.ProgressColumn(
                min_value=0, max_value=1, format="%.1%%"
            ),
            "Very-heavy-rain probability": st.column_config.ProgressColumn(
                min_value=0, max_value=1, format="%.1%%"
            )
        }
    )

    st.download_button(
        "⬇ Download this forecast as CSV",
        table_data.to_csv(index=False).encode("utf-8"),
        file_name=f"varshadrishti_forecast_{selected_date}.csv",
        mime="text/csv"
    )

with tab3:
    st.markdown('<div class="section-title">Independent 2025 verification</div>',
                unsafe_allow_html=True)

    overall_improvement = (
        (14.54 - 11.27) / 14.54 * 100
    )

    left, right = st.columns([1.1, 1])

    with left:
        st.metric(
            "Overall RMSE reduction from raw NWP",
            f"{overall_improvement:.1f}%",
            "14.54 mm → 11.27 mm"
        )

        st.dataframe(
            verification,
            use_container_width=True,
            hide_index=True
        )

    with right:
        rmse_chart = px.bar(
            regime_rmse,
            x="predicted_regime",
            y="RMSE improvement (%)",
            color="RMSE improvement (%)",
            color_continuous_scale=["#1b4965", "#38d996"],
            labels={
                "predicted_regime": "Detected weather regime",
                "RMSE improvement (%)": "Improvement (%)"
            },
            title="Improvement over raw NWP by regime"
        )

        rmse_chart.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(255,255,255,0.03)",
            font_color="#eaf6ff",
            xaxis_tickangle=-30
        )

        st.plotly_chart(rmse_chart, use_container_width=True)

    st.markdown("### Extreme-rain early watch")
    st.dataframe(probability, use_container_width=True, hide_index=True)

with tab4:
    st.markdown('<div class="section-title">Why VarshaDrishti is different</div>',
                unsafe_allow_html=True)

    st.markdown("""
**1. Detect the weather regime**  
Active monsoon, break monsoon, coastal, orographic, and depression/low
conditions create different rainfall forecast biases.

**2. Use regime-specific correction**  
Instead of applying one average correction everywhere, the system routes raw
NWP output through the appropriate specialist correction model.

**3. Make decisions operational**  
Each location receives corrected rainfall, heavy-rain probability,
very-heavy-rain watch probability, regime explanation and a clear alert.

**4. Verify on unseen 2025 data**  
The 2025 test period is not used during model training, making the reported
performance more credible.
    """)

    st.info(
        "Current scope: location-level prototype using 26 representative "
        "Indian locations. Production version: gridded IMD/GSMaP data, "
        "district boundaries and FSS spatial verification."
    )
