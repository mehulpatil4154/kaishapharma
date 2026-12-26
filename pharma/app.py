import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from PIL import Image
import datetime

st.set_page_config(
    page_title="ISO 9187-1:2010 | Ampoule Quality Inspection",
    page_icon="🧪",
    layout="wide",
)

st.markdown("""
<style>
    .main { background-color: #EEF2F6; }
    .block-container { padding-top: 1.2rem; padding-bottom: 2rem; }
    .company-header {
        background: linear-gradient(90deg, #1E3A5F, #2B5B84);
        padding: 18px 26px; border-radius: 10px; color: #F8FAFC; margin-bottom: 18px;
    }
    .company-header h1 { color: #F8FAFC; font-size: 26px; margin: 0; }
    .company-header p { color: #CBD5E1; margin: 4px 0 0 0; font-size: 14px; }
    .kpi-card {
        background: #FFFFFF; padding: 16px; border-radius: 10px;
        border-left: 6px solid #1E3A5F; box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08);
    }
    .kpi-card h4 { margin: 0; font-size: 13px; color: #475569; text-transform: uppercase; }
    .kpi-card h2 { margin: 4px 0 0 0; font-size: 28px; color: #1E3A5F; }
    .badge-ok { background:#DCFCE7; color:#166534; padding:3px 10px; border-radius:12px; font-weight:600; font-size:12px; }
    .badge-def { background:#FEE2E2; color:#991B1B; padding:3px 10px; border-radius:12px; font-weight:600; font-size:12px; }
    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        background-color: #FFFFFF; border-radius: 8px; padding: 8px 18px;
        border: 1px solid #CBD5E1; font-weight: 600; color: #1F2937;
    }
    .stTabs [aria-selected="true"] { background-color: #1E3A5F !important; color: #F8FAFC !important; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="company-header">
    <h1>💊 Ampoule Quality Inspection Dashboard</h1>
    <p>Compliance: ISO 9187-1:2010 (E) — Injection Ampoules | Complete Dimensional & Breaking Force Verification</p>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------
# COMPLETE ISO 9187-1:2010 TABLE 1 & 2 DATA (all 8 volumes)
# ------------------------------------------------------------------
ML_LIST = [1, 2, 3, 5, 10, 20, 25, 30]

ISO = {
  # External diameters (d1 to d7)
  "d1": {1:10.75, 2:10.75, 3:12.75, 5:14.75, 10:17.75, 20:22.5, 25:22.5, 30:22.5},
  "d1_tol": {1:0.15, 2:0.15, 3:0.15, 5:0.15, 10:0.20, 20:0.25, 25:0.25, 30:0.25},
  "d2": {1:6.5, 2:6.5, 3:6.5, 5:7, 10:7.5, 20:8.5, 25:8.5, 30:8.5},
  "d2_tol": {1:0.5, 2:0.5, 3:0.5, 5:0.5, 10:0.5, 20:0.5, 25:0.5, 30:0.5},
  "d3": {1:8.5, 2:8.5, 3:8.5, 5:9, 10:9.5, 20:12, 25:12, 30:12},
  "d3_tol": {1:0.5, 2:0.5, 3:0.5, 5:0.5, 10:0.5, 20:1, 25:1, 30:1},
  "d4": {1:6, 2:6, 3:6, 5:7, 10:7.1, 20:7.8, 25:7.8, 30:7.8},
  "d4_tol": {1:0.35, 2:0.35, 3:0.35, 5:0.35, 10:0.35, 20:0.5, 25:0.5, 30:0.5},
  "d5": {1:9, 2:9, 3:10.7, 5:12.2, 10:13, 20:14, 25:14, 30:14},
  "d5_tol": {1:0.8, 2:0.8, 3:0.8, 5:1, 10:1, 20:1, 25:1, 30:1},
  "d6": {1:10, 2:10, 3:10.5, 5:12, 10:13.5, 20:13.5, 25:13.5, 30:13.5},
  "d6_tol": {1:1, 2:1, 3:1, 5:1, 10:1, 20:1, 25:1, 30:1},
  "d7": {1:8, 2:8, 3:8, 5:9, 10:9.5, 20:11, 25:11, 30:11},
  "d7_tol": {1:1, 2:1, 3:1, 5:1, 10:1, 20:1, 25:1, 30:1},

  # Overall heights (h1, h2, h3)
  "h1": {1:60, 2:72, 3:75, 5:83, 10:102, 20:113, 25:128, 30:143},
  "h1_tol": {1:1, 2:1, 3:1, 5:1, 10:1, 20:1, 25:1, 30:1},
  "h2": {1:67, 2:79, 3:82, 5:90, 10:109, 20:120, 25:135, 30:150},
  "h2_tol": {1:1, 2:1, 3:1, 5:1, 10:1, 20:1.5, 25:1.5, 30:1.5},
  "h3": {1:70, 2:83, 3:89, 5:95, 10:112, 20:126, 25:141, 30:156},
  "h3_tol": {1:1, 2:1, 3:1, 5:1, 10:1, 20:1, 25:1, 30:1},

  # Other heights (h4 to h7)
  "h4": {1:25.5, 2:37.5, 3:39.5, 5:46.5, 10:62, 20:76, 25:91, 30:106},
  "h4_tol": {1:0.5, 2:0.5, 3:0.5, 5:0.5, 10:1, 20:1.3, 25:1.3, 30:1.3},
  "h5": {1:47, 2:57, 3:62, 5:68, 10:87, 20:100, 25:115, 30:130},
  "h5_tol": {1:2, 2:2, 3:2, 5:2, 10:2, 20:2, 25:2, 30:2},
  "h6": {1:21, 2:33, 3:35, 5:41, 10:55, 20:65, 25:80, 30:95},
  "h7": {1:4.5, 2:4.5, 3:5, 5:5.5, 10:6, 20:6.5, 25:6.5, 30:6.5},

  # Base
  "radius": {1:1, 2:1, 3:1.5, 5:1.5, 10:1.5, 20:2.0, 25:2.0, 30:2.0},
  "radius_tol": {1:0.5, 2:0.5, 3:0.5, 5:0.5, 10:0.5, 20:0.5, 25:0.5, 30:0.5},
  "depth": {1:1, 2:1, 3:1, 5:1, 10:1.25, 20:1.5, 25:1.5, 30:1.5},
  "depth_tol": {1:0.5, 2:0.5, 3:0.5, 5:0.5, 10:0.75, 20:1, 25:1, 30:1},

  # Wall thicknesses (w1 to w5)
  "w1": {1:0.5, 2:0.5, 3:0.5, 5:0.55, 10:0.6, 20:0.7, 25:0.7, 30:0.7},
  "w1_tol": {1:0.03, 2:0.03, 3:0.03, 5:0.03, 10:0.04, 20:0.04, 25:0.04, 30:0.04},
  "w2": {1:0.37, 2:0.37, 3:0.37, 5:0.40, 10:0.47, 20:0.50, 25:0.50, 30:0.50},
  "w2_tol": {1:0.05, 2:0.05, 3:0.05, 5:0.05, 10:0.05, 20:0.05, 25:0.05, 30:0.05},
  "w3": {1:0.3, 2:0.3, 3:0.3, 5:0.4, 10:0.4, 20:0.5, 25:0.5, 30:0.5},
  "w4": {1:0.7, 2:0.7, 3:0.7, 5:0.7, 10:0.8, 20:1.0, 25:1.0, 30:1.0},
  "w4_tol": {1:0.1, 2:0.1, 3:0.1, 5:0.15, 10:0.15, 20:0.2, 25:0.2, 30:0.2},
  "w5": "0.1 to 0.25",

  # Run-out, volume
  "runout": {1:0.6, 2:0.6, 3:0.8, 5:1, 10:1, 20:1.2, 25:1.2, 30:1.2},
  "vol_constriction": {1:1.5, 2:2.3, 3:3.5, 5:5.5, 10:11.5, 20:23.5, 25:28.5, 30:33.5},

  # Table 2 Breaking force
  "Fmin": {1:30, 2:30, 3:30, 5:30, 10:30, 20:30, 25:30, 30:30},
  "Fmax": {1:80, 2:80, 3:80, 5:80, 10:90, 20:90, 25:90, 30:100},
  "length": {1:36, 2:36, 3:36, 5:36, 10:60, 20:60, 25:60, 30:60},
}

def params_for(ml):
    return [
        # External diameters
        ("Body d₁ (mm)", ISO["d1"][ml], f"±{ISO['d1_tol'][ml]}", "External Diameter"),
        ("Constriction d₂ (mm)", ISO["d2"][ml], f"±{ISO['d2_tol'][ml]}", "External Diameter"),
        ("Bulb d₃ (mm)", ISO["d3"][ml], f"±{ISO['d3_tol'][ml]}", "External Diameter"),
        ("Stem d₄ (mm)", ISO["d4"][ml], f"±{ISO['d4_tol'][ml]}", "External Diameter"),
        ("Funnel d₅ (mm)", ISO["d5"][ml], f"±{ISO['d5_tol'][ml]}", "External Diameter"),
        ("Dome d₆ (mm)", ISO["d6"][ml], f"±{ISO['d6_tol'][ml]}", "External Diameter"),
        ("Flared end d₇ (mm)", ISO["d7"][ml], f"±{ISO['d7_tol'][ml]}", "External Diameter"),
        # Overall heights
        ("Overall Height Form B h₁ (mm)", ISO["h1"][ml], f"±{ISO['h1_tol'][ml]}", "Overall Height"),
        ("Overall Height Form C h₂ (mm)", ISO["h2"][ml], f"±{ISO['h2_tol'][ml]}", "Overall Height"),
        ("Overall Height Form D h₃ (mm)", ISO["h3"][ml], f"±{ISO['h3_tol'][ml]}", "Overall Height"),
        # Other heights
        ("Height to Constriction h₄ (mm)", ISO["h4"][ml], f"±{ISO['h4_tol'][ml]}", "Height"),
        ("Height to Gauging Point h₅ (mm)", ISO["h5"][ml], f"±{ISO['h5_tol'][ml]}", "Height"),
        ("Body Height h₆ min (mm)", ISO["h6"][ml], "min.", "Height"),
        ("Height Constriction to Bulb h₇ max (mm)", ISO["h7"][ml], "max.", "Height"),
        # Base
        ("Base Radius r (mm)", ISO["radius"][ml], f"±{ISO['radius_tol'][ml]}", "Base"),
        ("Depth of Base e (mm)", ISO["depth"][ml], f"±{ISO['depth_tol'][ml]}", "Base"),
        # Wall thickness
        ("Glass Thickness Body w₁ (mm)", ISO["w1"][ml], f"±{ISO['w1_tol'][ml]}", "Wall Thickness"),
        ("Glass Thickness Stem at Gauging w₂ (mm)", ISO["w2"][ml], f"±{ISO['w2_tol'][ml]}", "Wall Thickness"),
        ("Glass Thickness at Base w₃ min (mm)", ISO["w3"][ml], "min.", "Wall Thickness"),
        ("Glass Thickness at Constriction w₄ (mm)", ISO["w4"][ml], f"±{ISO['w4_tol'][ml]}", "Wall Thickness"),
        ("Glass Thickness of Dome w₅ (mm)", ISO["w5"], "0.1 to 0.25", "Wall Thickness"),
        # Others
        ("Circular Run-out Tolerance (mm)", ISO["runout"][ml], "max.", "Tolerance"),
        ("Volume to Centre of Constriction (ml)", ISO["vol_constriction"][ml], "Nominal", "Volume"),
        # Table 2
        ("Breaking Force F (N)", f"{ISO['Fmin'][ml]}–{ISO['Fmax'][ml]}", "Table 2 Limit", "Breaking Force"),
        ("Clean Break (Visual)", "No splinters", "Visual", "Clause 6.1"),
    ]

if "ml" not in st.session_state: st.session_state.ml = 1
if "records" not in st.session_state: st.session_state.records = {}
if "photos" not in st.session_state: st.session_state.photos = []

with st.sidebar:
    st.markdown("### 🔧 Inspection Controls")
    ml = st.selectbox("Nominal Volume (ml)", ML_LIST, index=ML_LIST.index(st.session_state.ml))
    st.session_state.ml = ml
    st.markdown("---")
    st.markdown("### 📋 Test Metadata")
    inspector = st.text_input("Inspector Name", "Quality Engineer")
    test_date = st.date_input("Test Date", datetime.date.today())
    test_place = st.text_input("Place / Lab", "QC Laboratory")
    batch_no = st.text_input("Batch / Lot No.", "LOT-2026-001")
    st.markdown("---")
    if st.button("🗑️ Reset Current ML Data", use_container_width=True):
        for k in list(st.session_state.records.keys()):
            if k.startswith(f"{ml}__"):
                del st.session_state.records[k]
        st.success("Data cleared for selected ml.")

st.info(
    f"**Selected Nominal Volume:** {ml} ml  |  "
    f"**Test Length l = l₁ + l₂:** {ISO['length'][ml]} mm  |  "
    f"**Breaking Force Limit:** {ISO['Fmin'][ml]}–{ISO['Fmax'][ml]} N  |  "
    f"**Test Speed (Clause 6.2):** 10 mm/min"
)

tabs = st.tabs(["📏 1. All ISO Parameters & Inspection", "📷 2. Graphic / Photo Evidence", "📊 3. Summary & Clause 6.6 Report"])

with tabs[0]:
    p = params_for(ml)
    rows = []
    for idx, (name, nominal, tol, group) in enumerate(p):
        key = f"{ml}__{idx}"
        recs = st.session_state.records.get(key, [])

        cols = st.columns([3.4, 1.2, 1.1, 2.3, 1.5])
        cols[0].markdown(f"**{name}**  \n<small style='color:#6b7280'>{group}</small>", unsafe_allow_html=True)
        cols[1].markdown(f"**{nominal}**")
        cols[2].markdown(f"{tol}")

        val_str = cols[3].text_input(
            f"values_{key}",
            value=",".join(str(r["value"]) for r in recs if r.get("value") != ""),
            placeholder="e.g. 10.72,10.78",
            key=f"in_{key}",
            label_visibility="collapsed"
        )

        vals = []
        for part in val_str.split(","):
            part = part.strip()
            if part:
                try: vals.append(float(part))
                except: pass

        status_auto = None
        if vals and isinstance(nominal, (int, float)) and tol.startswith("±"):
            t = float(tol.replace("±", ""))
            status_auto = all(abs(v - nominal) <= t for v in vals)
        if vals and isinstance(nominal, str) and "–" in nominal:
            lo, hi = [float(x) for x in nominal.split("–")]
            status_auto = all(lo <= v <= hi for v in vals)

        c_ok, c_def = cols[4].columns(2)
        ok_click = c_ok.button("OK", key=f"ok_{key}", use_container_width=True)
        df_click = c_def.button("Defect", key=f"df_{key}", use_container_width=True)

        if ok_click or df_click or status_auto is not None:
            final_ok = True if ok_click else (False if df_click else status_auto)
            new_recs = [{"value": v, "ok": final_ok} for v in vals] if vals else [{"value": "", "ok": final_ok}]
            st.session_state.records[key] = new_recs

        recs_now = st.session_state.records.get(key, [])
        if recs_now:
            n_ok = sum(1 for r in recs_now if r["ok"])
            n_bad = len(recs_now) - n_ok
            badge = f"<span class='badge-ok'>OK: {n_ok}</span> &nbsp; <span class='badge-def'>Defect: {n_bad}</span>"
            cols[4].markdown(badge, unsafe_allow_html=True)

        rows.append({
            "Parameter": name, "Group": group, "Nominal": nominal, "Tolerance": tol,
            "N Samples": len(recs_now),
            "OK Qty": sum(1 for r in recs_now if r["ok"]),
            "Defect Qty": sum(1 for r in recs_now if not r["ok"]),
        })

    df = pd.DataFrame(rows)
    st.markdown("---")
    st.dataframe(df, use_container_width=True, hide_index=True)

with tabs[1]:
    st.subheader("Graphic & Photographic Evidence")
    uploaded = st.file_uploader("Upload ISO Diagram (Figure 1/4) or Defect Photo", type=["png", "jpg", "jpeg"])
    if uploaded:
        img = Image.open(uploaded).convert("RGB")
        st.session_state.photos.append({"name": uploaded.name, "img": img})
    if st.session_state.photos:
        for i, ph in enumerate(st.session_state.photos):
            c1, c2 = st.columns([2, 1])
            c1.image(ph["img"], caption=ph["name"], use_column_width=True)
            c2.text_area(f"Annotation / Observation {i+1}", key=f"note_{i}", placeholder="e.g. Jagged break — Defect")
    else:
        st.info("Upload ISO Figure 1/Figure 4 diagram or defect photo.")

with tabs[2]:
    st.subheader("Inspection Summary & Statistical Evaluation")
    flat = []
    for k, recs in st.session_state.records.items():
        if k.startswith(f"{ml}__"):
            for r in recs:
                if isinstance(r.get("value"), (int, float)):
                    flat.append(r["value"])

    total_samples = sum(len(v) for k, v in st.session_state.records.items() if k.startswith(f"{ml}__"))
    total_ok = sum(1 for k, recs in st.session_state.records.items() if k.startswith(f"{ml}__") for r in recs if r["ok"])
    total_def = total_samples - total_ok
    pass_pct = (total_ok / total_samples * 100) if total_samples else 0

    k1, k2, k3, k4 = st.columns(4)
    with k1: st.markdown(f"<div class='kpi-card'><h4>Total Checked</h4><h2>{total_samples}</h2></div>", unsafe_allow_html=True)
    with k2: st.markdown(f"<div class='kpi-card' style='border-left-color:#16a34a'><h4>OK (Pass)</h4><h2 style='color:#16a34a'>{total_ok}</h2></div>", unsafe_allow_html=True)
    with k3: st.markdown(f"<div class='kpi-card' style='border-left-color:#dc2626'><h4>Defect (Fail)</h4><h2 style='color:#dc2626'>{total_def}</h2></div>", unsafe_allow_html=True)
    with k4: st.markdown(f"<div class='kpi-card' style='border-left-color:#1E3A5F'><h4>Pass Rate</h4><h2>{pass_pct:.1f}%</h2></div>", unsafe_allow_html=True)

    st.markdown("")
    if flat:
        mean = float(np.mean(flat))
        s = float(np.std(flat, ddof=1)) if len(flat) > 1 else 0.0
        st.success(f"**Clause 6.6(d) Statistics:** Arithmetic Mean (x̄) = **{mean:.3f}** | Standard Deviation (s) = **{s:.3f}** | n = {len(flat)}")
    else:
        st.warning("Enter numeric values in Tab 1 to calculate Mean (x̄) and SD (s).")

    chart_df = df[df["N Samples"] > 0].copy()
    if not chart_df.empty:
        fig = px.bar(chart_df, x="Parameter", y="Defect Qty", color="Defect Qty",
                     color_continuous_scale=["#93c5fd", "#dc2626"],
                     title=f"Defects by Parameter — {ml} ml")
        fig.update_layout(plot_bgcolor="white", paper_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Clause 6.6 — Test Report Preview")
    report = f"""ISO 9187-1:2010 (E) — AMPOULE INSPECTION REPORT
------------------------------------------------
Batch / Lot No.: {batch_no}
Nominal Volume: {ml} ml
Test Length l: {ISO['length'][ml]} mm
Breaking Force: {ISO['Fmin'][ml]}–{ISO['Fmax'][ml]} N
Inspector: {inspector}
Place of Test: {test_place}
Date: {test_date}
Total Samples Checked: {total_samples}
OK (Pass): {total_ok}
Defect (Fail): {total_def}
Pass Rate: {pass_pct:.1f}%
"""
    if flat:
        report += f"Mean (x̄): {mean:.3f}\nStandard Deviation (s): {s:.3f}\n"
    st.text_area("Generated Report", report, height=260)
    st.download_button("📥 Download Report (.txt)", report, file_name=f"ISO9187_{ml}ml_{batch_no}.txt")
