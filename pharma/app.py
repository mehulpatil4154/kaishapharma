import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from PIL import Image, ImageDraw
import io, datetime, math

st.set_page_config(page_title="Ampoule Inspection", layout="wide")

# ------------------------------------------------------------------
# ISO 9187-1:2010 DATA (Table 1 + Table 2) — key parameters per ml
# ------------------------------------------------------------------
ML_LIST = [1, 2, 3, 5, 10, 20, 25, 30]

ISO = {
  # d1 body, d2 constriction, d3 bulb, d4 stem, d5 funnel, d6 dome, d7 flared
  "d1": {1:10.75, 2:10.75, 3:12.75, 5:14.75, 10:17.75, 20:22.5, 25:22.5, 30:22.5},
  "d1_tol": {1:0.15, 2:0.15, 3:0.15, 5:0.15, 10:0.20, 20:0.25, 25:0.25, 30:0.25},
  "d2": {1:6.5, 2:6.5, 3:6.5, 5:7, 10:7.5, 20:8.5, 25:8.5, 30:8.5},
  "d2_tol": {1:0.5, 2:0.5, 3:0.5, 5:0.5, 10:0.5, 20:0.5, 25:0.5, 30:0.5},
  "d3": {1:8.5, 2:8.5, 3:8.5, 5:9, 10:9.5, 20:12, 25:12, 30:12},
  "d3_tol": {1:0.5, 2:0.5, 3:0.5, 5:0.5, 10:0.5, 20:1, 25:1, 30:1},
  "d4": {1:6, 2:6, 3:6, 5:7, 10:7.1, 20:7.8, 25:7.8, 30:7.8},
  "d4_tol": {1:0.35, 2:0.35, 3:0.35, 5:0.35, 10:0.35, 20:0.5, 25:0.5, 30:0.5},
  "h1": {1:60, 2:72, 3:75, 5:83, 10:102, 20:113, 25:128, 30:143},  # Form B
  "h1_tol": {1:1, 2:1, 3:1, 5:1, 10:1, 20:1, 25:1, 30:1},
  "h4": {1:25.5, 2:37.5, 3:39.5, 5:46.5, 10:62, 20:76, 25:91, 30:106},
  "h4_tol": {1:0.5, 2:0.5, 3:0.5, 5:0.5, 10:1, 20:1.3, 25:1.3, 30:1.3},
  "w1": {1:0.5, 2:0.5, 3:0.5, 5:0.55, 10:0.6, 20:0.7, 25:0.7, 30:0.7},
  "w1_tol": {1:0.03, 2:0.03, 3:0.03, 5:0.03, 10:0.04, 20:0.04, 25:0.04, 30:0.04},
  "radius": {1:1, 2:1, 3:1.5, 5:1.5, 10:1.5, 20:2.0, 25:2.0, 30:2.0},
  "radius_tol": {1:0.5, 2:0.5, 3:0.5, 5:0.5, 10:0.5, 20:0.5, 25:0.5, 30:0.5},
  # Table 2 Breaking force
  "Fmin": {1:30, 2:30, 3:30, 5:30, 10:30, 20:30, 25:30, 30:30},
  "Fmax": {1:80, 2:80, 3:80, 5:80, 10:90, 20:90, 25:90, 30:100},
  "length": {1:36, 2:36, 3:36, 5:36, 10:60, 20:60, 25:60, 30:60},
}

def params_for(ml):
    return [
        ("Body diameter d1 (mm)", ISO["d1"][ml], f"±{ISO['d1_tol'][ml]}", "External diameter"),
        ("Constriction d2 (mm)", ISO["d2"][ml], f"±{ISO['d2_tol'][ml]}", "External diameter"),
        ("Bulb d3 (mm)", ISO["d3"][ml], f"±{ISO['d3_tol'][ml]}", "External diameter"),
        ("Stem d4 (mm)", ISO["d4"][ml], f"±{ISO['d4_tol'][ml]}", "External diameter"),
        ("Overall height h1 (mm)", ISO["h1"][ml], f"±{ISO['h1_tol'][ml]}", "Overall height (Form B)"),
        ("Height to constriction h4 (mm)", ISO["h4"][ml], f"±{ISO['h4_tol'][ml]}", "Height"),
        ("Body wall thickness w1 (mm)", ISO["w1"][ml], f"±{ISO['w1_tol'][ml]}", "Wall thickness"),
        ("Base radius r (mm)", ISO["radius"][ml], f"±{ISO['radius_tol'][ml]}", "Base"),
    ]

# ------------------------------------------------------------------
# SESSION STATE
# ------------------------------------------------------------------
if "ml" not in st.session_state:
    st.session_state.ml = 1
if "records" not in st.session_state:
    st.session_state.records = {}   # key -> list of {value, ok}
if "photos" not in st.session_state:
    st.session_state.photos = []    # list of dict(name, img)

# ------------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------------
st.sidebar.title("Ampoule inspection")
st.sidebar.caption("Ampoule inspection dashboard")

ml = st.sidebar.selectbox("Nominal volume (ml)", ML_LIST, index=ML_LIST.index(st.session_state.ml))
st.session_state.ml = ml

inspector = st.sidebar.text_input("Engineer Name", "Inspector")
test_date = st.sidebar.date_input("Test date", datetime.date.today())
test_place = st.sidebar.text_input("Place of test", "Lab")

if st.sidebar.button("Reset all data for this ml"):
    for k in list(st.session_state.records.keys()):
        if k.startswith(f"{ml}__"):
            del st.session_state.records[k]
    st.sidebar.success("Cleared")

st.sidebar.markdown("---")
st.sidebar.info("Clause 6.2: Test speed 10 mm/min, force range 200 N.\nClause 6.3.2: 20 °C ± 5 °C.")

# ------------------------------------------------------------------
# HEADER
# ------------------------------------------------------------------
st.title("Ampoule Inspection Dashboard")
st.write(f"**Nominal volume:** {ml} ml  |  **Length l = l1+l2:** {ISO['length'][ml]} mm  |  "
         f"**Breaking force:** {ISO['Fmin'][ml]}–{ISO['Fmax'][ml]} N")

# ------------------------------------------------------------------
# PARAMETER TABLE with OK / Defect + measured values
# ------------------------------------------------------------------
st.subheader("1. Parameters — enter measured values, mark OK / Defect")

tabs = st.tabs(["Measurement & Result", "Graphic / Photo", "Summary & Report"])

with tabs[0]:
    p = params_for(ml)
    rows = []
    for idx, (name, nominal, tol, group) in enumerate(p):
        key = f"{ml}__{idx}"
        recs = st.session_state.records.get(key, [])

        cols = st.columns([3, 1.3, 1.3, 2.2, 1.1])
        cols[0].write(f"**{name}**")
        cols[1].write(str(nominal))
        cols[2].write(tol)

        # Measured values entry (multi-sample)
        val_str = cols[3].text_input(
            f"values_{key}", value=",".join(str(r["value"]) for r in recs if r.get("value") != ""),
            placeholder="e.g. 10.72,10.78", key=f"in_{key}", label_visibility="collapsed"
        )
        # parse values
        vals = []
        for part in val_str.split(","):
            part = part.strip()
            if part:
                try: vals.append(float(part))
                except: pass

        # auto OK logic based on tolerance when numeric
        status_auto = None
        if vals and isinstance(nominal, (int, float)) and tol.startswith("±"):
            t = float(tol.replace("±",""))
            status_auto = all(abs(v - nominal) <= t for v in vals)
        if vals and isinstance(nominal, str) and "–" in nominal:
            lo, hi = [float(x) for x in nominal.split("–")]
            status_auto = all(lo <= v <= hi for v in vals)

        # manual buttons
        ok_click = cols[4].button("OK", key=f"ok_{key}")
        defect_click = cols[4].button("Defect", key=f"df_{key}")

        if ok_click or defect_click or status_auto is not None:
            if ok_click:
                final_ok = True
            elif defect_click:
                final_ok = False
            else:
                final_ok = status_auto
            if vals:
                new_recs = [{"value": v, "ok": final_ok} for v in vals]
            else:
                new_recs = [{"value": "", "ok": final_ok}]
            st.session_state.records[key] = new_recs

        # show status
        recs_now = st.session_state.records.get(key, [])
        if recs_now:
            n_ok = sum(1 for r in recs_now if r["ok"])
            n_bad = len(recs_now) - n_ok
            cols[4].caption(f"OK: {n_ok} / Defect: {n_bad}")

        rows.append({
            "Parameter": name, "Group": group, "Nominal": nominal, "Tolerance": tol,
            "N samples": len(recs_now),
            "N OK": sum(1 for r in recs_now if r["ok"]),
            "N Defect": sum(1 for r in recs_now if not r["ok"]),
        })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True)

# ------------------------------------------------------------------
# GRAPHIC / PHOTO TAB
# ------------------------------------------------------------------
with tabs[1]:
    st.subheader("2. Graphic / Photo evidence")
    uploaded = st.file_uploader("Upload image (diagram or ampoule photo)", type=["png","jpg","jpeg"])
    if uploaded:
        img = Image.open(uploaded).convert("RGB")
        st.session_state.photos.append({"name": uploaded.name, "img": img})

    if st.session_state.photos:
        st.write("### Uploaded photos (annotate if needed)")
        for i, ph in enumerate(st.session_state.photos):
            st.image(ph["img"], caption=ph["name"], use_column_width=True)
            note = st.text_input(f"Annotation {i+1}", key=f"note_{i}")
            if note:
                ph["note"] = note
    else:
        st.info("No image uploaded yet. Upload an ISO Figure 1/4 diagram or a defect photo.")

# ------------------------------------------------------------------
# SUMMARY + CLAUSE 6.6(d) STATISTICS
# ------------------------------------------------------------------
with tabs[2]:
    st.subheader("3. Summary — Mean (x̄), SD (s), defects per ml")

    # collect all numeric measured values
    flat = []
    for k, recs in st.session_state.records.items():
        if k.startswith(f"{ml}__"):
            for r in recs:
                if isinstance(r.get("value"), (int,float)):
                    flat.append(r["value"])

    total_samples = sum(len(v) for k,v in st.session_state.records.items() if k.startswith(f"{ml}__"))
    total_ok = sum(1 for v in st.session_state.records.values() if True)  # placeholder
    # compute properly
    total_ok = sum(1 for k,recs in st.session_state.records.items() if k.startswith(f"{ml}__") for r in recs if r["ok"])
    total_def = total_samples - total_ok

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total checked", total_samples)
    c2.metric("OK", total_ok)
    c3.metric("Defect", total_def)
    c4.metric("Pass %", f"{(total_ok/total_samples*100 if total_samples else 0):.1f}%")

    if len(flat) > 0:
        mean = float(np.mean(flat))
        s = float(np.std(flat, ddof=1)) if len(flat) > 1 else 0.0
        st.write(f"**Clause 6.6(d):** Arithmetic mean x̄ = **{mean:.3f}** ; Standard deviation s = **{s:.3f}** (n={len(flat)})")
    else:
        st.info("Enter numeric measured values to compute x̄ and s.")

    # Defect bar chart per parameter
    if not df.empty:
        chart_df = df[df["N samples"]>0].copy()
        if not chart_df.empty:
            fig = px.bar(chart_df, x="Parameter", y="N Defect", color="N Defect",
                         color_continuous_scale="Reds", title=f"Defects per parameter — {ml} ml")
            st.plotly_chart(fig, use_container_width=True)

    # Clause 6.6 Test report preview
    st.subheader("Clause 6.6 — Test report preview")
    report = f"""
ISO 9187-1:2010 — Ampoule breaking force / dimension test report

Nominal volume: {ml} ml
Length l = {ISO['length'][ml]} mm
Breaking force: {ISO['Fmin'][ml]}–{ISO['Fmax'][ml]} N

Inspector: {inspector}
Place of test: {test_place}
Date: {test_date}

Total samples: {total_samples}
OK: {total_ok}
Defect: {total_def}
"""
    if len(flat) > 0:
        report += f"Mean x̄: {mean:.3f}\nStandard deviation s: {s:.3f}\n"
    st.text_area("Report", report, height=220)
    st.download_button("Download report (.txt)", report, file_name=f"iso9187_{ml}ml_report.txt")