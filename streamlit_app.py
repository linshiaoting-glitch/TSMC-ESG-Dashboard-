"""
streamlit_app.py
----------------
TSMC ESG Dashboard — Streamlit Cloud  (English)
SAM 503 ESG Analytics | Illinois Tech | Spring 2025

Run locally:
    streamlit run streamlit_app.py

Deploy free:
    https://share.streamlit.io
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd

# ── Page config ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="TSMC ESG Dashboard 2024",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Color palette ─────────────────────────────────────────────────────
TEAL     = "#0F6E56"
TEAL_DK  = "#004D40"
GREEN    = "#3B6D11"
BLUE     = "#185FA5"
BLUE_MID = "#85B7EB"
AMBER    = "#BA7517"
RED      = "#A32D2D"
PURPLE   = "#534AB7"
GRAY     = "#616161"

# ── TSMC data 2020-2024 ───────────────────────────────────────────────
# Source: TSMC 2022, 2023, 2024 Sustainability Reports (DNV assured)
YEARS      = [2020, 2021, 2022, 2023, 2024]
REVENUE    = [45.5, 56.8, 75.9, 69.3, 88.0]
SCOPE1     = [2.00, 2.15, 2.02, 1.60, 1.83]
SCOPE2     = [7.45, 8.15, 9.54, 10.19, 10.96]
SCOPE3     = [3.19, 4.30, 7.32, 7.38, 8.11]
YEARS6     = [2019, 2020, 2021, 2022, 2023, 2024]
ENERGY6    = [18890, 19830, 22000, 22400, 24700, 27456]
RENEW6     = [0.0, 3.0, 5.0, 10.4, 11.2, 14.1]
EMPLOYEES  = [56.8, 65.1, 73.7, 76.5, 84.5]
TRAIN_HRS  = [49.1, 63.1, 69.5, 85.4, 100.5]
WOMEN_MGMT = [13.0, 13.3, 13.3, 14.1, 14.6]

TOTAL_GHG = [round(s1+s2+s3, 2) for s1, s2, s3 in zip(SCOPE1, SCOPE2, SCOPE3)]
INTENSITY = [round(g*1e6/r)     for g, r in zip(TOTAL_GHG, REVENUE)]
REV_IDX   = [round(r/REVENUE[0]*100)   for r in REVENUE]
GHG_IDX   = [round(g/TOTAL_GHG[0]*100) for g in TOTAL_GHG]

# ── Custom CSS ────────────────────────────────────────────────────────
st.markdown("""
<style>
.stApp{background:#FAFAFA}
.masthead{background:#004D40;color:white;padding:1.5rem 2rem 1.2rem;
  border-radius:12px;margin-bottom:1.5rem}
.masthead h1{font-size:1.6rem;font-weight:700;margin:0}
.masthead p{font-size:.85rem;opacity:.75;margin:.3rem 0 0}
.yr-badge{background:white;color:#004D40;font-size:.8rem;font-weight:700;
  padding:4px 14px;border-radius:99px;display:inline-block;margin-top:.8rem}
.kpi-card{background:#F5F5F4;border-radius:10px;padding:1rem 1.1rem;text-align:center}
.kpi-label{font-size:.72rem;color:#757575;margin-bottom:4px}
.kpi-value{font-size:1.6rem;font-weight:700;line-height:1.1}
.kpi-sub{font-size:.7rem;color:#9E9E9E;margin-top:4px}
.story-box{border-left:3px solid #0F6E56;background:#E0F2F1;padding:.7rem 1rem;
  border-radius:0 8px 8px 0;margin-top:.6rem;font-size:.82rem;
  color:#424242;line-height:1.55}
.story-box h4{font-size:.72rem;font-weight:700;text-transform:uppercase;
  letter-spacing:.5px;margin-bottom:.3rem;color:#004D40}
.challenge{border-color:#A32D2D!important;background:#FCEBEB!important}
.challenge h4{color:#A32D2D!important}
.warn{border-color:#BA7517!important;background:#FAEEDA!important}
.warn h4{color:#BA7517!important}
.recommend{border-color:#3B6D11!important;background:#EAF3DE!important}
.recommend h4{color:#3B6D11!important}
.tl-tile{border-radius:8px;padding:8px 10px;font-size:.8rem}
.tl-g{background:#EAF3DE;color:#3B6D11}
.tl-a{background:#FAEEDA;color:#854F0B}
.tl-r{background:#FCEBEB;color:#A32D2D}
.mat-h{background:#FCEBEB;color:#A32D2D;border-radius:8px;padding:8px 10px}
.mat-m{background:#FAEEDA;color:#854F0B;border-radius:8px;padding:8px 10px}
.mat-l{background:#E0F2F1;color:#004D40;border-radius:8px;padding:8px 10px}
.mat-title{font-size:.82rem;font-weight:600}
.mat-desc{font-size:.72rem;margin-top:3px;opacity:.85;line-height:1.4}
div[data-testid="stMetric"]{background:#F5F5F4;border-radius:10px;padding:.8rem}
</style>
""", unsafe_allow_html=True)

# ── Masthead ──────────────────────────────────────────────────────────
st.markdown("""
<div class="masthead">
  <h1>🌱 TSMC ESG Dashboard</h1>
  <p>Taiwan Semiconductor Manufacturing Company &nbsp;&middot;&nbsp;
     SAM 503 ESG Analytics &nbsp;&middot;&nbsp;
     Illinois Tech Stuart Business School</p>
  <span class="yr-badge">📅 Reporting Year: 2024</span>
  &nbsp;&nbsp;
  <span style="font-size:.75rem;opacity:.8">
    Assurance: DNV Business Assurance Co. Ltd. &nbsp;|&nbsp;
    Frameworks: GHG Protocol / GRI / SASB / TCFD
  </span>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 Navigation")
    page = st.radio(
        "Select page",
        ["🏠 Overview", "🌍 Environmental", "👥 Social",
         "🏛️ Governance", "📈 GHG & Revenue", "⚠️ Materiality"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown("""
**📋 Data Sources**
- TSMC 2024 Sustainability Report
- TSMC 2023 Sustainability Report
- TSMC 2024 Annual Report (20-F)
- Assurance: DNV Business Assurance

**🎓 Course**
SAM 503 ESG Analytics
Illinois Tech · Spring 2025
    """)

# ── KPI strip (shared) ────────────────────────────────────────────────
st.markdown("### 📌 Key Metrics — 2024")
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown("""<div class="kpi-card">
<div class="kpi-label">Scope 2 GHG (market-based)</div>
<div class="kpi-value" style="color:#A32D2D">10.96 M</div>
<div class="kpi-sub">tCO&#8322;e &nbsp;&#9650; +8% vs 2023</div>
</div>""", unsafe_allow_html=True)
with k2:
    st.markdown("""<div class="kpi-card">
<div class="kpi-label">Renewable electricity share</div>
<div class="kpi-value" style="color:#BA7517">14.1%</div>
<div class="kpi-sub">Target 60% by 2030 &mdash; only 24% achieved</div>
</div>""", unsafe_allow_html=True)
with k3:
    st.markdown("""<div class="kpi-card">
<div class="kpi-label">Women in management</div>
<div class="kpi-value" style="color:#0F6E56">14.6%</div>
<div class="kpi-sub">&#9650; +0.5 pp vs 2023 &middot; target 18% by 2030</div>
</div>""", unsafe_allow_html=True)
with k4:
    st.markdown("""<div class="kpi-card">
<div class="kpi-label">Carbon intensity (S1+S2+S3)</div>
<div class="kpi-value" style="color:#3B6D11">237</div>
<div class="kpi-sub">tCO&#8322;e per $1M revenue &nbsp;&#9660; &minus;15% vs 2020</div>
</div>""", unsafe_allow_html=True)

st.markdown("---")


# ══════════════════════════════════════════════════════════════════════
# OVERVIEW
# ══════════════════════════════════════════════════════════════════════
if page == "🏠 Overview":
    st.markdown("## 🏠 Overview Dashboard")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**GHG emissions by scope · 2020–2024**")
        fig = go.Figure()
        fig.add_bar(x=YEARS, y=SCOPE1, name="Scope 1 — direct",    marker_color=GREEN)
        fig.add_bar(x=YEARS, y=SCOPE2, name="Scope 2 — market-based", marker_color=BLUE)
        fig.add_bar(x=YEARS, y=SCOPE3, name="Scope 3 — partial",   marker_color=AMBER)
        fig.update_layout(barmode="stack", height=320,
                          margin=dict(l=0,r=0,t=10,b=0),
                          yaxis_title="Million tCO\u2082e",
                          legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("""<div class="story-box challenge">
<h4>Challenge &mdash; absolute emissions rising</h4>
Scope 2 electricity grew +47% from 2020&ndash;2024, driven by 3nm and 2nm node fab
expansion. Total absolute GHG rose +65% &mdash; directly at odds with the &minus;30%
per-unit reduction target required by 2030.
</div>""", unsafe_allow_html=True)

    with col2:
        st.markdown("**Energy consumption & renewable share · 2019–2024**")
        fig2 = make_subplots(specs=[[{"secondary_y": True}]])
        fig2.add_trace(go.Scatter(x=YEARS6, y=ENERGY6, name="Total energy (GWh)",
                                  fill="tozeroy", fillcolor="rgba(24,95,165,0.08)",
                                  line=dict(color=BLUE, width=2)), secondary_y=False)
        fig2.add_trace(go.Scatter(x=YEARS6, y=RENEW6, name="Renewable %",
                                  line=dict(color=GREEN, width=2, dash="dash"),
                                  mode="lines+markers"), secondary_y=True)
        fig2.add_hline(y=60, line_dash="dot", line_color=GREEN,
                       annotation_text="2030 target: 60%", secondary_y=True)
        fig2.update_layout(height=320, margin=dict(l=0,r=0,t=10,b=0),
                           legend=dict(orientation="h", y=-0.2))
        fig2.update_yaxes(title_text="GWh", secondary_y=False)
        fig2.update_yaxes(title_text="Renewable %", secondary_y=True)
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown("""<div class="story-box warn">
<h4>Key insight &mdash; widening supply gap</h4>
Energy demand grew +45% over five years while renewable share reached only 14.1%.
TSMC has signed 2.9 GW of PPAs; analysts estimate 15 GW is required to meet
the 2030 RE100 target.
</div>""", unsafe_allow_html=True)

    st.markdown("### 🎯 2030 Target Progress")
    targets = [
        ("Renewable electricity  (target 60%)",        14.1/60,   "14.1% &mdash; 24% achieved",  BLUE),
        ("Unit GHG reduction  (target &minus;30%)",    0.02,      "+19% &mdash; wrong direction", RED),
        ("Supplier ISO 14064 verification  (100%)",    0.90,      "90% &mdash; in progress",      AMBER),
        ("Supplier energy reduction  (1,500 GWh)",     1026/1500, "1,026 GWh &mdash; 68%",        PURPLE),
        ("Waste recycling rate  (target 100%)",        0.97,      "97% &mdash; on track",         GREEN),
        ("Women in management  (target 18%)",          14.6/18,   "14.6% &mdash; 81% achieved",   TEAL),
    ]
    for label, pct, note, color in targets:
        c1, c2, c3 = st.columns([3, 6, 2])
        c1.markdown(f"<small>{label}</small>", unsafe_allow_html=True)
        c2.progress(min(pct, 1.0))
        c3.markdown(f"<small style='color:{color}'>{note}</small>", unsafe_allow_html=True)

    st.markdown("""<div class="story-box challenge" style="margin-top:1rem">
<h4>Critical miss &mdash; unit GHG target moving the wrong way</h4>
The per-unit GHG target (&minus;30% vs 2020 by 2030) moved <strong>in the wrong direction
in 2024 (+19%)</strong>. Advanced-node fabs (3nm, 2nm) consume disproportionately more
energy per wafer during ramp-up. Without accelerating renewable procurement, this target
is structurally unreachable.
</div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════
# ENVIRONMENTAL
# ══════════════════════════════════════════════════════════════════════
elif page == "🌍 Environmental":
    st.markdown("## 🌍 Environmental Metrics")
    tab1, tab2, tab3 = st.tabs(["🏭 GHG Emissions", "⚡ Energy", "📊 Carbon Intensity"])

    with tab1:
        st.markdown("### GHG Emissions by Scope · 2020–2024")
        df_ghg = pd.DataFrame({
            "Year": YEARS,
            "Scope 1": SCOPE1,
            "Scope 2 (MB)": SCOPE2,
            "Scope 3 (partial)": SCOPE3,
            "Total": TOTAL_GHG,
        })
        fig = px.bar(df_ghg, x="Year",
                     y=["Scope 1", "Scope 2 (MB)", "Scope 3 (partial)"],
                     color_discrete_sequence=[GREEN, BLUE, AMBER],
                     barmode="stack", height=400,
                     labels={"value": "Million tCO\u2082e", "variable": "Scope"})
        fig.update_layout(margin=dict(l=0,r=0,t=10,b=0))
        st.plotly_chart(fig, use_container_width=True)
        col1, col2, col3 = st.columns(3)
        col1.metric("2024 Scope 1",           "1.83 M tCO\u2082e",  "\u22121.0% vs 2023")
        col2.metric("2024 Scope 2 (MB)",      "10.96 M tCO\u2082e", "+7.6% vs 2023")
        col3.metric("2024 Scope 3 (partial)", "8.11 M tCO\u2082e",  "+9.9% vs 2023")
        st.markdown("""<div class="story-box challenge">
<h4>Challenge &mdash; Scope 2 electricity is the core problem</h4>
Scope 2 accounts for 52% of total GHG and is the fastest-growing source (+47% since 2020).
This single variable determines whether TSMC can meet any of its 2030 climate targets.
</div>""", unsafe_allow_html=True)

    with tab2:
        st.markdown("### Energy Consumption & Renewable Share · 2019–2024")
        fig2 = make_subplots(specs=[[{"secondary_y": True}]])
        fig2.add_trace(go.Bar(x=YEARS6, y=ENERGY6, name="Total energy (GWh)",
                              marker_color=BLUE_MID, opacity=0.7), secondary_y=False)
        fig2.add_trace(go.Scatter(x=YEARS6, y=RENEW6, name="Renewable %",
                                  line=dict(color=GREEN, width=3),
                                  mode="lines+markers+text",
                                  text=[f"{v}%" for v in RENEW6],
                                  textposition="top center"), secondary_y=True)
        fig2.add_hline(y=60, line_dash="dot", line_color=GREEN,
                       annotation_text="RE100 2030 target: 60%", secondary_y=True)
        fig2.update_layout(height=420, margin=dict(l=0,r=0,t=30,b=0))
        fig2.update_yaxes(title_text="GWh", secondary_y=False)
        fig2.update_yaxes(title_text="%", range=[0, 80], secondary_y=True)
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown("""<div class="story-box warn">
<h4>RE100 gap</h4>
Renewable share stands at 14.1% in 2024. Reaching 60% by 2030 requires adding
approximately 4 GW of new PPA capacity annually. TSMC has signed 2.9 GW;
the estimated requirement is 15 GW.
</div>""", unsafe_allow_html=True)

    with tab3:
        st.markdown("### Carbon Intensity · tCO\u2082e per USD 1M Revenue · 2020–2024")
        colors = [BLUE_MID]*4 + [BLUE]
        fig3 = go.Figure(go.Bar(x=YEARS, y=INTENSITY,
                                marker_color=colors,
                                text=INTENSITY, textposition="outside"))
        fig3.update_layout(height=380, yaxis_title="tCO\u2082e per USD 1M revenue",
                           margin=dict(l=0,r=0,t=10,b=0))
        st.plotly_chart(fig3, use_container_width=True)
        pct = round((INTENSITY[-1]-INTENSITY[0])/INTENSITY[0]*100, 1)
        st.markdown(f"""<div class="story-box recommend">
<h4>Partial decoupling confirmed</h4>
Carbon intensity fell from 278 (2020) to 237 tCO\u2082e/$1M (2024) &mdash; an improvement
of {abs(pct):.0f}%. Revenue CAGR +18% vs GHG CAGR +13%. Relative decoupling is real,
but absolute emissions still rose +65%.
</div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════
# SOCIAL
# ══════════════════════════════════════════════════════════════════════
elif page == "👥 Social":
    st.markdown("## 👥 Social Metrics · 2020–2024")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Employees (thousands)**")
        fig = go.Figure(go.Scatter(
            x=YEARS, y=EMPLOYEES, mode="lines+markers+text",
            text=[f"{v}k" for v in EMPLOYEES], textposition="top center",
            line=dict(color=PURPLE, width=3),
            fill="tozeroy", fillcolor="rgba(83,74,183,0.08)"))
        fig.update_layout(height=280, margin=dict(l=0,r=0,t=10,b=0),
                          yaxis_title="Thousands")
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("**Training hours per employee**")
        fig2 = go.Figure(go.Bar(x=YEARS, y=TRAIN_HRS,
                                marker_color=AMBER,
                                text=TRAIN_HRS, textposition="outside"))
        fig2.update_layout(height=280, margin=dict(l=0,r=0,t=10,b=0),
                           yaxis_title="Hours per employee")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("**Women in management (%)**")
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(x=YEARS, y=WOMEN_MGMT, mode="lines+markers",
                              line=dict(color=TEAL, width=3),
                              fill="tozeroy", fillcolor="rgba(15,110,86,0.08)"))
    fig3.add_hline(y=18, line_dash="dot", line_color=TEAL,
                   annotation_text="2030 target: 18%")
    fig3.add_hline(y=20, line_dash="dot", line_color=GREEN,
                   annotation_text="2035 target: 20%")
    fig3.update_layout(height=280, margin=dict(l=0,r=0,t=10,b=0),
                       yaxis=dict(range=[10, 24], title="%"))
    st.plotly_chart(fig3, use_container_width=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total employees",      "84,512",    "+10.5% vs 2023")
    c2.metric("Training hours",       "100.5 hrs", "+17.7% vs 2023")
    c3.metric("Women in management",  "14.6%",     "+0.5 pp vs 2023")
    c4.metric("TRIR safety rate",     "0.156",     "per 1,000 employees")

    st.markdown("""<div class="story-box recommend">
<h4>Positive signal &mdash; training investment doubling</h4>
Training hours doubled from 49 to 100.5 hrs per employee &mdash; a leading indicator of
talent retention quality. Headcount grew +49% to 84,512, supporting fab expansion
across the US, Japan, and Germany.
</div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════
# GOVERNANCE
# ══════════════════════════════════════════════════════════════════════
elif page == "🏛️ Governance":
    st.markdown("## 🏛️ Governance — Disclosure Quality Assessment")
    st.markdown("### 📋 ESG Disclosure Quality Traffic Light · 2024")
    st.markdown("*38 KPIs assessed · Assurance: DNV Business Assurance Co. Ltd.*")

    disclosure = [
        ("Scope 1 & 2 emissions", "green", "Disclosed + DNV assured"),
        ("Board structure",        "green", "Fully disclosed"),
        ("Customer trust score",   "green", "96% (2024)"),
        ("Water withdrawal",       "green", "Disclosed"),
        ("Supplier audits",        "green", "70 audited (100%)"),
        ("TRIR safety rate",       "green", "0.156 per 1,000"),
        ("Scope 3 emissions",      "amber", "Partial categories only"),
        ("Women in workforce",     "amber", "Management tier only"),
        ("Carbon intensity",       "amber", "Revenue-based only"),
        ("Gender pay gap",         "red",   "Not disclosed"),
        ("CEO pay ratio",          "red",   "Not disclosed"),
        ("Employee turnover rate", "red",   "Not disclosed"),
    ]

    cols = st.columns(3)
    for i, (name, status, detail) in enumerate(disclosure):
        css  = {"green":"tl-g","amber":"tl-a","red":"tl-r"}[status]
        icon = {"green":"✅","amber":"⚠️","red":"❌"}[status]
        with cols[i % 3]:
            st.markdown(f"""<div class="tl-tile {css}" style="margin-bottom:8px">
<strong>{icon} {name}</strong><br><small>{detail}</small>
</div>""", unsafe_allow_html=True)

    st.markdown("---")
    g = sum(1 for _,s,_ in disclosure if s=="green")
    a = sum(1 for _,s,_ in disclosure if s=="amber")
    r = sum(1 for _,s,_ in disclosure if s=="red")
    score = round((g*100 + a*60) / len(disclosure), 0)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("✅ Fully disclosed",    f"{g} KPIs")
    c2.metric("⚠️ Partial disclosure", f"{a} KPIs")
    c3.metric("❌ Not disclosed",       f"{r} KPIs")
    c4.metric("Overall score",          f"{score:.0f}/100", "Grade B")

    st.markdown("""<div class="story-box challenge">
<h4>Disclosure gap &mdash; DJSI &amp; MSCI risk</h4>
Three governance KPIs &mdash; gender pay gap, CEO pay ratio, and voluntary turnover &mdash;
remain undisclosed. All three are standard expectations for DJSI World Index members
and MSCI ESG AAA-rated companies, flagged as improvement-required for the 2025 cycle.
</div>""", unsafe_allow_html=True)

    st.markdown("### 🏢 Board Structure · 2024")
    bc1, bc2, bc3, bc4 = st.columns(4)
    bc1.metric("Board size",         "10 directors")
    bc2.metric("Board independence", "70% (7/10)")
    bc3.metric("Women on board",     "20% (2/10)")
    bc4.metric("ESG-linked pay",     "TSI mechanism")


# ══════════════════════════════════════════════════════════════════════
# GHG & REVENUE
# ══════════════════════════════════════════════════════════════════════
elif page == "📈 GHG & Revenue":
    st.markdown("## 📈 GHG Emissions vs Revenue — Decoupling Analysis")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Revenue vs total GHG — indexed · 2020 = 100**")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=YEARS, y=REV_IDX, name="Revenue",
                                 line=dict(color=BLUE, width=3), mode="lines+markers"))
        fig.add_trace(go.Scatter(x=YEARS, y=GHG_IDX, name="Total GHG",
                                 line=dict(color=AMBER, width=3, dash="dash"),
                                 mode="lines+markers"))
        fig.add_hline(y=100, line_dash="dot", line_color=GRAY,
                      annotation_text="Base year 2020 = 100")
        fig.update_layout(height=340, margin=dict(l=0,r=0,t=10,b=0),
                          yaxis_title="Index (2020 = 100)",
                          legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("""<div class="story-box warn">
<h4>Partial decoupling &mdash; the core narrative</h4>
Revenue CAGR +18% vs GHG CAGR +13% (2020&ndash;2024).
Carbon intensity fell 15%, but absolute emissions rose +65%.
The SBTi 1.5&deg;C pathway requires absolute reductions from 2025 onward.
</div>""", unsafe_allow_html=True)

    with col2:
        st.markdown("**Scope breakdown vs revenue · 2020–2024**")
        fig2 = make_subplots(specs=[[{"secondary_y": True}]])
        fig2.add_trace(go.Bar(x=YEARS, y=SCOPE1, name="Scope 1", marker_color=GREEN), secondary_y=False)
        fig2.add_trace(go.Bar(x=YEARS, y=SCOPE2, name="Scope 2", marker_color=BLUE),  secondary_y=False)
        fig2.add_trace(go.Bar(x=YEARS, y=SCOPE3, name="Scope 3", marker_color=AMBER), secondary_y=False)
        fig2.add_trace(go.Scatter(x=YEARS, y=REVENUE, name="Revenue $B",
                                  line=dict(color=PURPLE, width=3),
                                  mode="lines+markers"), secondary_y=True)
        fig2.update_layout(barmode="stack", height=340,
                           margin=dict(l=0,r=0,t=10,b=0),
                           legend=dict(orientation="h", y=-0.15))
        fig2.update_yaxes(title_text="Million tCO\u2082e", secondary_y=False)
        fig2.update_yaxes(title_text="USD billions",       secondary_y=True)
        st.plotly_chart(fig2, use_container_width=True)
        st.markdown("""<div class="story-box challenge">
<h4>The electricity problem</h4>
Scope 2 is 52% of total GHG and grew +47% since 2020, reaching 10.96 M tCO\u2082e.
TSMC has signed 2.9 GW of PPAs against an estimated 15 GW requirement to reach
60% renewable by 2030.
</div>""", unsafe_allow_html=True)

    st.markdown("### 📊 Historical Trend Data Table")
    df = pd.DataFrame({
        "Year"                        : YEARS,
        "Revenue (USD B)"             : REVENUE,
        "Scope 1 (M tCO\u2082e)"      : SCOPE1,
        "Scope 2 MB (M tCO\u2082e)"   : SCOPE2,
        "Scope 3 (M tCO\u2082e)"      : SCOPE3,
        "Total GHG (M tCO\u2082e)"    : TOTAL_GHG,
        "Intensity (tCO\u2082e/$M)"   : INTENSITY,
        "Revenue index"               : REV_IDX,
        "GHG index"                   : GHG_IDX,
    })
    st.dataframe(df.set_index("Year"), use_container_width=True)


# ══════════════════════════════════════════════════════════════════════
# MATERIALITY
# ══════════════════════════════════════════════════════════════════════
elif page == "⚠️ Materiality":
    st.markdown("## ⚠️ Materiality Analysis · TDDM 2024")
    st.markdown(
        "*Dynamic & Double Materiality Analysis &nbsp;·&nbsp; "
        "1,693 stakeholders surveyed &nbsp;·&nbsp; Reported to Board quarterly*")

    materiality = [
        ("Climate & Energy",          "high",
         "RE100 gap is existential for SBTi. 14.1% vs 60% target. Largest single risk."),
        ("Innovation Management",     "high",
         "Technology leadership drives revenue. 3nm/2nm roadmap is TSMC's moat."),
        ("Talent & Retention",        "high",
         "84,512 employees in 51 nationalities. Global expansion amplifies talent risk."),
        ("Sustainable Supply Chain",  "high",
         "Scope 3 Category 1 is the largest undisclosed emission source. 70 suppliers audited."),
        ("Water Stewardship",         "high",
         "Arizona and Kumamoto fabs face physical water availability risk before 2030."),
        ("Circular Resources",        "medium",
         "97% waste recycling rate. Zero Waste Mfg. Centre opened Taichung 2024."),
        ("Occupational Safety",       "medium",
         "TRIR 0.156 per 1,000 employees. Construction fatality review ongoing."),
        ("Inclusive Workplace",       "medium",
         "14.6% women in mgmt. Inclusion Champion Programme: 149,565 participants H2 2024."),
        ("Air Pollution Control",     "medium",
         "VOC \u221299%; NOx \u221240% with new low-temperature combustion technology."),
        ("Product Quality",           "lower",
         "Zero product recalls 2024. 292 new testing methods introduced."),
        ("Customer Relations",        "lower",
         "96% trust & satisfaction. 522 customers, 288 process technologies."),
        ("Social Impact",             "lower",
         "NT$2.44B invested. 1.39M beneficiaries. SDG 4, 7, 9 focus areas."),
    ]

    css_map   = {"high":"mat-h","medium":"mat-m","lower":"mat-l"}
    label_map = {
        "high":   "🔴 High Materiality",
        "medium": "🟡 Medium Materiality",
        "lower":  "🟢 Lower Materiality",
    }

    for level in ["high","medium","lower"]:
        items = [(n, d) for n, p, d in materiality if p == level]
        st.markdown(f"#### {label_map[level]}")
        cols = st.columns(3)
        for i, (name, desc) in enumerate(items):
            with cols[i % 3]:
                st.markdown(f"""<div class="{css_map[level]}"
style="margin-bottom:8px;min-height:80px">
<div class="mat-title">{name}</div>
<div class="mat-desc">{desc}</div>
</div>""", unsafe_allow_html=True)

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🚨 Strategic Challenges")
        for title, desc in [
            ("1 — Electricity decarbonisation speed",
             "Energy demand rising +8%/year. Closing the gap requires ~4 GW of new PPA "
             "annually. TSMC has signed 2.9 GW total against an estimated 15 GW requirement."),
            ("2 — Scope 3 opacity",
             "Partial categories only. Bloomberg/CDP estimate full-chain S3 ~15.1 M tCO\u2082e. "
             "SBTi requires full boundary reporting by 2026."),
            ("3 — Governance disclosure gaps",
             "Gender pay gap, CEO pay ratio, full turnover withheld. Both DJSI World and "
             "MSCI AAA flag these as improvement-required for the 2025 assessment cycle."),
            ("4 — Water risk at new fab locations",
             "Arizona and Kumamoto face physical water availability risk. TSMC restored "
             "5 M m\u00b3 in Kumamoto 2024 \u2014 positive but not yet systematic."),
        ]:
            st.markdown(f"""<div class="story-box challenge" style="margin-bottom:10px">
<h4>{title}</h4>{desc}</div>""", unsafe_allow_html=True)

    with col2:
        st.markdown("### ✅ Recommendations")
        for title, desc in [
            ("1 — Annual PPA addition target \u22654 GW/year",
             "Binding commitment + on-site solar maximisation across all Taiwan fabs by 2026. "
             "Current trajectory reaches ~22% renewable by 2030, not 60%."),
            ("2 — Full Scope 3 inventory by 2026",
             "Cover all 15 GHG Protocol categories. Anchor the S3 narrative on Category 11: "
             "\u20184.28 kWh saved per kWh produced\u2019 is a powerful differentiating disclosure."),
            ("3 — Close governance gaps in the 2025 report",
             "Gender pay gap, CEO-to-median ratio, voluntary turnover are already tracked "
             "internally \u2014 disclosure is a policy decision, not a data collection problem."),
            ("4 — Board-approved absolute GHG ceiling",
             "Set Scope 1+2 at 2024 levels (~11.1 M tCO\u2082e). Forces all new fabs to source "
             "renewables from commissioning day one. Sends a credible SBTi 1.5\u00b0C signal."),
        ]:
            st.markdown(f"""<div class="story-box recommend" style="margin-bottom:10px">
<h4>{title}</h4>{desc}</div>""", unsafe_allow_html=True)


# ── Footer ────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<small style="color:#9E9E9E">
Data sources: TSMC 2022, 2023 &amp; 2024 Sustainability Reports
(DNV Business Assurance Co. Ltd.) &nbsp;&middot;&nbsp;
Annual Reports (SEC Form 20-F) &nbsp;&middot;&nbsp;
SAM 503 ESG Analytics &nbsp;&middot;&nbsp;
Illinois Tech Stuart Business School &nbsp;&middot;&nbsp;
All monetary figures in USD &nbsp;&middot;&nbsp;
Scope 3 covers partial categories only as disclosed by TSMC
</small>
""", unsafe_allow_html=True)
