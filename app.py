import streamlit as st
import pandas as pd
import numpy as np
import altair as alt

def fmt_usd(x):
    if pd.isna(x):
        return "—"
    return f"${x:,.0f}"

def trimmed_mean(series: pd.Series, trim=0.1):
    s = series.dropna().sort_values()
    if len(s) == 0:
        return np.nan
    k = int(len(s) * trim)
    if len(s) <= 2 * k:
        return s.mean()
    return s.iloc[k:-k].mean()

def freedman_diaconis_bins(x: pd.Series):
    """Reasonable automatic bin count for skewed data."""
    x = x.dropna()
    if len(x) < 2:
        return 10
    q75, q25 = np.percentile(x, [75, 25])
    iqr = q75 - q25
    if iqr <= 0:
        return 10
    bin_width = 2 * iqr / (len(x) ** (1/3))
    if bin_width <= 0:
        return 10
    bins = int(np.ceil((x.max() - x.min()) / bin_width))
    return int(np.clip(bins, 8, 30))

st.set_page_config(page_title="PSP Sponsorship Valuation Comps", layout="wide")

st.title("PSP Sponsorship Comparable Analysis Tool")
st.caption("Data set: 500 historical and estimated sponsorship assets across major leagues.")

@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    # Basic cleaning / typing
    num_cols = ["term_years", "impressions_m", "paid_media_equiv_usd", "rights_fee_usd", "activation_min_usd"]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["season"] = df["season"].astype(int)
    return df

df = load_data("sponsorship_assets_sample_500.csv")
# ---------- Derived fields ----------
df = df.copy()
df["annual_total_value_usd"] = (
    df["rights_fee_usd"].fillna(0)
    + df["activation_min_usd"].fillna(0)
)
df["contract_total_value_usd"] = (
    df["annual_total_value_usd"] * df["term_years"]
)

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")

league_opts = ["All"] + sorted(df["league"].dropna().unique().tolist())
asset_opts = ["All"] + sorted(df["asset_type"].dropna().unique().tolist())
market_opts = ["All"] + sorted(df["market_tier"].dropna().unique().tolist())

league = st.sidebar.selectbox("League", league_opts, index=0)
asset_type = st.sidebar.selectbox("Asset type", asset_opts, index=0)
market_tier = st.sidebar.selectbox("Market tier", market_opts, index=0)

min_season, max_season = int(df["season"].min()), int(df["season"].max())
season_range = st.sidebar.slider("Season range", min_value=min_season, max_value=max_season, value=(min_season, max_season))

min_imp, max_imp = float(df["impressions_m"].min()), float(df["impressions_m"].max())
imp_range = st.sidebar.slider("Impressions (millions)", min_value=min_imp, max_value=max_imp, value=(min_imp, max_imp))

min_term, max_term = int(df["term_years"].min()), int(df["term_years"].max())
term_range = st.sidebar.slider("Term length (years)", min_value=min_term, max_value=max_term, value=(min_term, max_term))

excl_opts = ["All"] + ["None", "Partial", "Full"]
excl = st.sidebar.selectbox("Exclusivity", excl_opts, index=0)

metric_labels = {
    "annual_total_value_usd": "Annual Partnership Value (USD)",
    "paid_media_equiv_usd": "Paid Media Equivalent (USD)",
    "valuation_usd": "Model Valuation (USD)",
    "rights_fee_usd": "Rights Fee (USD)",
    "activation_min_usd": "Activation Minimum (USD)",
    "contract_total_value_usd": "Contract Total Value (USD)",
}

metric_options = [m for m in metric_labels.keys() if m in df.columns]

default_metric = "annual_total_value_usd"

value_metric = st.selectbox(
    "Valuation metric",
    metric_options,
    format_func=lambda m: metric_labels.get(m, m),
    index=metric_options.index(default_metric) if default_metric in metric_options else 0,
)

# ---------- Apply filters ----------
f = df.copy()

if league != "All":
    f = f[f["league"] == league]
if asset_type != "All":
    f = f[f["asset_type"] == asset_type]
if market_tier != "All":
    f = f[f["market_tier"] == market_tier]
f = f[(f["season"] >= season_range[0]) & (f["season"] <= season_range[1])]
if excl != "All":
    f = f[f["exclusivity_level"] == excl]

# hard numeric filters
f_hard = f[(f["impressions_m"] >= imp_range[0]) & (f["impressions_m"] <= imp_range[1])]
f_hard = f_hard[(f_hard["term_years"] >= term_range[0]) & (f_hard["term_years"] <= term_range[1])]

# Expand comps logic (simple, transparent)
f_used = f_hard

# ---------- Summary stats ----------
vals = f_used[value_metric].dropna().astype(float)

def trimmed_mean(x: pd.Series, trim=0.10) -> float:
    if len(x) < 5:
        return float(x.mean()) if len(x) else np.nan
    x_sorted = np.sort(x.values)
    k = int(len(x_sorted) * trim)
    x_trim = x_sorted[k:len(x_sorted)-k] if len(x_sorted) - 2*k > 0 else x_sorted
    return float(np.mean(x_trim))

stats = {
    "n": int(vals.shape[0]),
    "min": float(vals.min()) if len(vals) else np.nan,
    "p25": float(np.percentile(vals, 25)) if len(vals) else np.nan,
    "median": float(np.median(vals)) if len(vals) else np.nan,
    "p75": float(np.percentile(vals, 75)) if len(vals) else np.nan,
    "max": float(vals.max()) if len(vals) else np.nan,
    "mean": float(vals.mean()) if len(vals) else np.nan,
    "trimmed_mean_10pct": trimmed_mean(vals, 0.10),
}

# ---------- Layout ----------
# ---------- Layout ----------
col1, col2 = st.columns([1.1, 1.4], gap="large")

def fmt_usd(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"

    abs_x = abs(x)

    if abs_x >= 1_000_000:
        return f"${x/1_000_000:,.1f}M"
    elif abs_x >= 1_000:
        return f"${x/1_000:,.0f}K"
    else:
        return f"${x:,.0f}"

with col1:
    st.subheader("Summary")

    if np.isnan(stats["median"]):
        st.warning("No comps found. Try widening filters or enabling 'Expand comps'.")
    else:
        iqr = stats["p75"] - stats["p25"]

        r1c1, r1c2, r1c3 = st.columns(3)
        r1c1.metric("Comps (n)", f"{stats['n']:,}")
        r1c2.metric("Median", fmt_usd(stats["median"]))
        r1c3.metric("IQR (p75–p25)", fmt_usd(iqr))

        r2c1, r2c2, r2c3 = st.columns(3)
        r2c1.metric("p25", fmt_usd(stats["p25"]))
        r2c2.metric("p75", fmt_usd(stats["p75"]))
        r2c3.metric("Trimmed mean (10%)", fmt_usd(stats["trimmed_mean_10pct"]))

        st.caption("Percentiles")
        pct_df = pd.DataFrame(
            {
                "Percentile": ["p25", "p50 (Median)", "p75", "Min", "Max"],
                "Value": [
                    stats["p25"],
                    stats["median"],
                    stats["p75"],
                    stats["min"],
                    stats["max"],
                ],
            }
        )
        pct_df["Value"] = pct_df["Value"].map(fmt_usd)
        st.dataframe(pct_df, hide_index=True, use_container_width=True)

with col2:
    st.subheader("Distribution")

    if len(vals):
        # Toggle helps a LOT because sponsorship values are skewed
        use_log = st.checkbox("Log scale (better for skewed data)", value=False)

        chart_df = pd.DataFrame({"value": vals})

        # Altair histogram with currency formatting + tooltips
        hist = (
            alt.Chart(chart_df)
            .mark_bar()
            .encode(
                x=alt.X(
                    "value:Q",
                    bin=alt.Bin(maxbins=25),
                    title="Value (USD)",
                    axis=alt.Axis(format="$~s", labelOverlap=True),
                    scale=alt.Scale(type="log") if use_log else alt.Undefined,
                ),
                y=alt.Y("count():Q", title="Count"),
                tooltip=[
                    alt.Tooltip("count():Q", title="Count"),
                    alt.Tooltip("min(value):Q", title="Bin min", format="$.0f"),
                    alt.Tooltip("max(value):Q", title="Bin max", format="$.0f"),
                ],
            )
            .properties(height=320)
        )

        # Median reference line
        med_line = (
            alt.Chart(pd.DataFrame({"median": [float(np.median(vals))]}))
            .mark_rule(strokeWidth=2)
            .encode(x="median:Q")
        )

        st.altair_chart(hist + med_line, use_container_width=True)

        # Optional: small boxplot underneath (quick “at a glance” read)
        box = (
            alt.Chart(chart_df)
            .mark_boxplot(size=40)
            .encode(
                x=alt.X(
                    "value:Q",
                    title="",
                    axis=alt.Axis(format="$~s"),
                    scale=alt.Scale(type="log") if use_log else alt.Undefined,
                )
            )
            .properties(height=90)
        )
        st.altair_chart(box, use_container_width=True)
    else:
        st.info("No values to chart.")

st.subheader("Comparable assets")

# Show every column
df_out = f_used.copy()
df_out = df_out.drop(columns=["total_value_usd"], errors="ignore")

# (Optional) Put the selected value metric first so it’s easy to scan
first_cols = [c for c in ["asset_id", "property", value_metric] if c in df_out.columns]
remaining_cols = [c for c in df_out.columns if c not in first_cols]
df_out = df_out[first_cols + remaining_cols]

st.dataframe(
    df_out.sort_values(value_metric, ascending=False),
    use_container_width=True
)

csv_out = df_out.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download comps as CSV",
    csv_out,
    file_name="psp_comps_export.csv",
    mime="text/csv"
)