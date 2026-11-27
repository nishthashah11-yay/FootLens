
from io import BytesIO
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="FootLens | Football Injury Analytics",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# FOOTLENS — FOOTBALL INJURY MATHEMATICS / AI-II DASHBOARD
# ============================================================

# -----------------------------
# Styling
# -----------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: "DM Sans", sans-serif;
    }

    .stApp {
        background: #07181a;
        color: #f3fbf9;
    }

    [data-testid="stSidebar"] {
        background: #0a2224;
        border-right: 1px solid #17383a;
    }

    .hero {
        padding: 1.4rem 1.6rem;
        border: 1px solid #1d4546;
        border-radius: 18px;
        background: linear-gradient(135deg, #0c292b 0%, #0a1e20 60%, #102f2c 100%);
        margin-bottom: 1rem;
    }

    .hero h1 {
        font-family: "Space Grotesk", sans-serif;
        margin: 0;
        font-size: 2.3rem;
    }

    .hero p {
        color: #b9d2cf;
        margin: .45rem 0 0 0;
    }

    .metric-card {
        background: #0b2426;
        border: 1px solid #1a4142;
        border-radius: 14px;
        padding: 1rem;
        min-height: 108px;
    }

    .metric-label {
        color: #8fb0ad;
        font-size: .82rem;
        text-transform: uppercase;
        letter-spacing: .06em;
    }

    .metric-value {
        color: #f4fffc;
        font-family: "Space Grotesk", sans-serif;
        font-size: 1.75rem;
        font-weight: 700;
        margin-top: .3rem;
    }

    .metric-help {
        color: #8fb0ad;
        font-size: .75rem;
        margin-top: .2rem;
    }

    .section-title {
        font-family: "Space Grotesk", sans-serif;
        font-size: 1.35rem;
        font-weight: 700;
        margin: 1.2rem 0 .4rem;
    }

    .note {
        background: #0a2022;
        border-left: 4px solid #65d6b7;
        border-radius: 8px;
        padding: .75rem 1rem;
        color: #c7dcda;
        font-size: .9rem;
    }

    .formula {
        background: #061416;
        border: 1px solid #173638;
        border-radius: 10px;
        padding: .8rem 1rem;
        font-family: "Space Grotesk", monospace;
        color: #dff8f1;
        margin: .5rem 0;
    }

    .small {
        color: #9db8b5;
        font-size: .82rem;
    }

    div[data-testid="stMetric"] {
        background: #0b2426;
        border: 1px solid #1a4142;
        padding: .8rem;
        border-radius: 14px;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
    }

    .stTabs [data-baseweb="tab"] {
        background: #0b2426;
        border-radius: 9px 9px 0 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# Data source and flexible preprocessing
# -----------------------------
DEFAULT_FILE = Path(__file__).resolve().parent / "footlens_cleaned_injuries.csv"

ALIASES = {
    "Player_Name": ["Player_Name", "Player Name", "Name", "Player", "player_name"],
    "Club_Name": ["Club_Name", "Club Name", "Team Name", "Team", "Club", "club_name"],
    "Position": ["Position", "position", "Player_Position", "Position_Code"],
    "Age": ["Age", "age", "Player_Age"],
    "Season": ["Season", "season", "Year", "year"],
    "FIFA_Rating": ["FIFA_Rating", "FIFA Rating", "FIFA rating", "Overall_Rating", "Rating"],
    "Injury": ["Injury", "Injury_Type", "Injury Type", "injury", "injury_type"],
    "Date of Injury": ["Date of Injury", "Date_of_Injury", "Injury_Date", "Injury Date", "date_of_injury"],
    "Date of return": ["Date of return", "Date_of_return", "Return_Date", "Return Date", "date_of_return"],
    "Recovery_Duration_Days": ["Recovery_Duration_Days", "Recovery Duration Days", "Recovery_Days", "Recovery Duration", "Recovery_Duration", "Recovery days", "Recovery"],
    "Pre_Injury_Performance": ["Pre_Injury_Performance", "Pre Injury Performance", "Pre_Injury_Rating", "Pre Injury Rating"],
    "Post_Injury_Performance": ["Post_Injury_Performance", "Post Injury Performance", "Post_Injury_Rating", "Post Injury Rating"],
    "Performance_Delta": ["Performance_Delta", "Performance Delta", "Performance_Change", "Performance Change"],
    "Matches_Missed_Count": ["Matches_Missed_Count", "Matches Missed Count", "Matches_Missed", "Matches Missed", "Absence_Matches_Recorded"],
    "Team_Wins_During_Absence": ["Team_Wins_During_Absence", "Team Wins During Absence", "Wins_During_Absence", "Team_Wins"],
    "Team_Points_During_Absence": ["Team_Points_During_Absence", "Team Points During Absence", "Points_During_Absence", "Team_Points"],
    "Team_Avg_Goal_Difference": ["Team_Avg_Goal_Difference", "Team Avg Goal Difference", "Avg_GD_During_Absence", "Average_Goal_Difference"],
    "Position_Readable": ["Position_Readable", "Position Readable", "Readable_Position"],
}

RESULT_HINTS = ["missed_match_Result", "missed_match_result", "Missed_Match_Result", "Match_Result_During_Absence", "Result_During_Absence"]
GD_HINTS = ["missed_match_GD", "missed_match_gd", "Missed_Match_GD", "Goal_Difference_During_Absence", "Match_GD_During_Absence"]
PRE_RATING_HINTS = ["before_injury_Player_rating", "before_injury_player_rating", "Before_Injury_Player_Rating", "pre_injury_player_rating"]
POST_RATING_HINTS = ["after_injury_Player_rating", "after_injury_player_rating", "After_Injury_Player_Rating", "post_injury_player_rating"]


def find_existing_column(df, aliases):
    exact = {str(c).strip(): c for c in df.columns}
    for alias in aliases:
        if alias in exact:
            return exact[alias]
    lowered = {str(c).strip().lower(): c for c in df.columns}
    for alias in aliases:
        if alias.lower() in lowered:
            return lowered[alias.lower()]
    return None


def find_hint_columns(df, hints):
    found = []
    for col in df.columns:
        low = str(col).lower()
        if any(h.lower() in low for h in hints):
            found.append(col)
    return found


def numeric_series(series):
    if series is None:
        return pd.Series(dtype=float)
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    extracted = (
        series.astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("%", "", regex=False)
        .str.extract(r"(-?\d+(?:\.\d+)?)")[0]
    )
    return pd.to_numeric(extracted, errors="coerce")


def first_numeric_from_columns(df, columns):
    if not columns:
        return pd.Series(np.nan, index=df.index, dtype=float)
    values = pd.concat([numeric_series(df[c]) for c in columns], axis=1)
    return values.mean(axis=1, skipna=True)


def clean_position(value):
    if pd.isna(value):
        return "Unknown"
    text = str(value).strip()
    mapping = {
        "GK": "Goalkeeper", "G": "Goalkeeper",
        "DF": "Defender", "D": "Defender", "CB": "Defender", "LB": "Defender", "RB": "Defender", "LWB": "Defender", "RWB": "Defender",
        "MF": "Midfielder", "M": "Midfielder", "CM": "Midfielder", "CAM": "Midfielder", "CDM": "Midfielder", "LM": "Midfielder", "RM": "Midfielder",
        "FW": "Forward", "F": "Forward", "ST": "Forward", "CF": "Forward", "LW": "Forward", "RW": "Forward",
    }
    return mapping.get(text.upper(), text.title())


def injury_family(value):
    text = str(value).strip().lower()
    if text in {"", "nan", "none"}:
        return "Unknown"
    if "hamstring" in text: return "Hamstring"
    if "knee" in text: return "Knee"
    if "ankle" in text: return "Ankle"
    if "calf" in text: return "Calf"
    if "groin" in text: return "Groin"
    if "muscle" in text: return "Muscle"
    if "hip" in text: return "Hip"
    if "back" in text: return "Back"
    if "shoulder" in text: return "Shoulder"
    if "foot" in text: return "Foot"
    if "ill" in text or "coronavirus" in text or "flu" in text: return "Illness"
    if "knock" in text or "bruise" in text: return "Knock / Bruise"
    if "fracture" in text or "break" in text: return "Fracture"
    if "ligament" in text: return "Ligament"
    if "tendon" in text: return "Tendon"
    return str(value).strip().title()


def derive_results(df, result_cols):
    if not result_cols:
        nan = pd.Series(np.nan, index=df.index, dtype=float)
        return nan.copy(), nan.copy(), nan.copy()
    matrix = df[result_cols].astype(str).apply(lambda c: c.str.strip().str.lower())
    observed = matrix.replace({"nan": np.nan, "none": np.nan}).notna().sum(axis=1).astype(float)
    wins = matrix.eq("win").sum(axis=1).astype(float).where(observed > 0, np.nan)
    draws = matrix.eq("draw").sum(axis=1).astype(float)
    points = ((wins * 3) + draws).where(observed > 0, np.nan)
    matches = observed.where(observed > 0, np.nan)
    return wins, points, matches


def derive_goal_difference(df, gd_cols):
    if not gd_cols:
        return pd.Series(np.nan, index=df.index, dtype=float)
    values = pd.concat([numeric_series(df[c]) for c in gd_cols], axis=1)
    return values.mean(axis=1, skipna=True)


@st.cache_data(show_spinner=False)
def load_csv_data_v3(file_bytes=None):
    if file_bytes is not None:
        try:
            data = pd.read_csv(BytesIO(file_bytes))
        except Exception:
            try:
                data = pd.read_csv(BytesIO(file_bytes), encoding="latin-1")
            except Exception as exc:
                return None, f"Could not read the CSV: {exc}"
    elif DEFAULT_FILE.exists():
        try:
            data = pd.read_csv(DEFAULT_FILE)
        except Exception as exc:
            return None, f"Could not read the CSV in the repository: {exc}"
    else:
        return None, "CSV not found. Upload the football injury CSV from the sidebar."

    data = data.copy()
    data.columns = [str(c).strip() for c in data.columns]

    # Internally map alternate source names to the analytical names expected by the dashboard.
    for target, aliases in ALIASES.items():
        source = find_existing_column(data, aliases)
        if target not in data.columns and source is not None:
            data[target] = data[source]

    # Safe defaults allow the dashboard to open even when optional fields are absent.
    defaults = {
        "Player_Name": "Unknown Player", "Club_Name": "Unknown Club", "Position": "Unknown",
        "Age": np.nan, "Season": "Unknown", "FIFA_Rating": np.nan, "Injury": "Unknown injury",
        "Date of Injury": pd.NaT, "Date of return": pd.NaT, "Recovery_Duration_Days": np.nan,
        "Pre_Injury_Performance": np.nan, "Post_Injury_Performance": np.nan, "Performance_Delta": np.nan,
        "Matches_Missed_Count": np.nan, "Team_Wins_During_Absence": np.nan,
        "Team_Points_During_Absence": np.nan, "Team_Avg_Goal_Difference": np.nan,
        "Position_Readable": "Unknown",
    }
    for col, default in defaults.items():
        if col not in data.columns:
            data[col] = default

    data["Date of Injury"] = pd.to_datetime(data["Date of Injury"], errors="coerce")
    data["Date of return"] = pd.to_datetime(data["Date of return"], errors="coerce")

    for col in ["Age", "FIFA_Rating", "Pre_Injury_Performance", "Post_Injury_Performance", "Performance_Delta", "Matches_Missed_Count", "Team_Wins_During_Absence", "Team_Points_During_Absence", "Team_Avg_Goal_Difference"]:
        data[col] = numeric_series(data[col])

    pre_cols = find_hint_columns(data, PRE_RATING_HINTS)
    post_cols = find_hint_columns(data, POST_RATING_HINTS)
    calculated_pre = first_numeric_from_columns(data, pre_cols)
    calculated_post = first_numeric_from_columns(data, post_cols)

    data["Pre_Injury_Performance"] = data["Pre_Injury_Performance"].where(data["Pre_Injury_Performance"].notna(), calculated_pre)
    data["Post_Injury_Performance"] = data["Post_Injury_Performance"].where(data["Post_Injury_Performance"].notna(), calculated_post)

    calculated_delta = data["Post_Injury_Performance"] - data["Pre_Injury_Performance"]
    data["Performance_Delta"] = data["Performance_Delta"].where(data["Performance_Delta"].notna(), calculated_delta)

    recovery_field = numeric_series(data["Recovery_Duration_Days"])
    recovery_dates = (data["Date of return"] - data["Date of Injury"]).dt.days.astype(float)
    data["Recovery_Days"] = recovery_field.where(recovery_field.notna(), recovery_dates)
    data.loc[data["Recovery_Days"] < 0, "Recovery_Days"] = np.nan

    result_cols = find_hint_columns(data, RESULT_HINTS)
    gd_cols = find_hint_columns(data, GD_HINTS)
    wins, points, matches = derive_results(data, result_cols)

    data["Team_Wins_During_Absence"] = data["Team_Wins_During_Absence"].where(data["Team_Wins_During_Absence"].notna(), wins)
    data["Team_Points_During_Absence"] = data["Team_Points_During_Absence"].where(data["Team_Points_During_Absence"].notna(), points)
    data["Matches_Missed_Count"] = data["Matches_Missed_Count"].where(data["Matches_Missed_Count"].notna(), matches)
    data["Team_Avg_Goal_Difference"] = data["Team_Avg_Goal_Difference"].where(data["Team_Avg_Goal_Difference"].notna(), derive_goal_difference(data, gd_cols))

    # Preserve a real Position_Readable column if the source already contains one.
    if find_existing_column(data, ALIASES["Position_Readable"]) is not None:
        existing_readable = find_existing_column(data, ALIASES["Position_Readable"])
        data["Position_Readable"] = data[existing_readable].fillna(data["Position"].map(clean_position))
    else:
        data["Position_Readable"] = data["Position"].map(clean_position)

    data["Player_Name"] = data["Player_Name"].fillna("Unknown Player").astype(str).str.strip()
    data["Club_Name"] = data["Club_Name"].fillna("Unknown Club").astype(str).str.strip()
    data["Injury"] = data["Injury"].fillna("Unknown injury").astype(str).str.strip()
    data["Season"] = data["Season"].fillna("Unknown").astype(str).str.strip()

    data["Injury_Clean"] = data["Injury"].astype(str).str.strip().str.lower().str.replace(r"\s+", " ", regex=True)
    data["Injury_Family"] = data["Injury_Clean"].map(injury_family)

    data["Post_Pre_Change_%"] = np.where(
        data["Pre_Injury_Performance"].abs() > 0,
        data["Performance_Delta"] / data["Pre_Injury_Performance"] * 100,
        np.nan,
    )
    data["Performance_Outcome"] = np.select(
        [data["Performance_Delta"] > 0.05, data["Performance_Delta"] < -0.05],
        ["Improved", "Declined"],
        default="Little / no change",
    )
    data["Points_Per_Missed_Match"] = np.where(
        data["Matches_Missed_Count"] > 0,
        data["Team_Points_During_Absence"] / data["Matches_Missed_Count"],
        np.nan,
    )
    data["Injury_Month"] = data["Date of Injury"].dt.month
    data["Injury_Month_Name"] = data["Date of Injury"].dt.month_name()
    data["Injury_Year"] = data["Date of Injury"].dt.year

    # Remove rows that are entirely unusable for the dashboard.
    usable = data[["Player_Name", "Club_Name", "Injury", "Season"]].notna().any(axis=1)
    data = data.loc[usable].copy()

    return data, None

# -----------------------------
# Mathematical functions
# -----------------------------
def pearson_corr(a, b):
    """Pearson correlation that safely accepts Series, lists and NumPy arrays."""
    x = pd.to_numeric(a, errors="coerce").to_numpy(dtype=float)
    y = pd.to_numeric(b, errors="coerce").to_numpy(dtype=float)

    if x.shape != y.shape:
        return np.nan

    mask = np.isfinite(x) & np.isfinite(y)
    if int(mask.sum()) < 3:
        return np.nan

    x = x[mask]
    y = y[mask]

    if np.isclose(np.std(x), 0) or np.isclose(np.std(y), 0):
        return np.nan

    return float(np.corrcoef(x, y)[0, 1])

def simple_regression(x, y):
    """Least-squares simple linear regression: y = mx + c."""
    x = pd.to_numeric(x, errors="coerce")
    y = pd.to_numeric(y, errors="coerce")

    mask = x.notna() & y.notna()
    x = x[mask].to_numpy(dtype=float)
    y = y[mask].to_numpy(dtype=float)

    if len(x) < 3 or np.isclose(np.var(x), 0):
        return None

    m, c = np.polyfit(x, y, 1)
    y_hat = m * x + c

    ss_res = np.sum((y - y_hat) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)

    r2 = np.nan if np.isclose(ss_tot, 0) else 1 - ss_res / ss_tot
    r = pearson_corr(x, y)

    return {
        "slope": float(m),
        "intercept": float(c),
        "r": float(r),
        "r2": float(r2),
        "n": int(len(x)),
    }


def confidence_interval_mean(series):
    """
    Approximate 95% CI for a mean using 1.96 as the normal critical value.
    This is intentionally dependency-free.
    """
    values = pd.to_numeric(series, errors="coerce").dropna()
    n = len(values)

    if n < 2:
        return np.nan, np.nan

    mean = values.mean()
    standard_error = values.std(ddof=1) / np.sqrt(n)
    margin = 1.96 * standard_error

    return mean - margin, mean + margin


def make_corr_matrix(data):
    preferred = [
        "Age", "FIFA_Rating", "Recovery_Days", "Pre_Injury_Performance",
        "Post_Injury_Performance", "Performance_Delta", "Matches_Missed_Count",
        "Team_Wins_During_Absence", "Team_Points_During_Absence",
        "Team_Avg_Goal_Difference",
    ]
    cols = [c for c in preferred if c in data.columns and data[c].notna().sum() >= 3 and data[c].nunique(dropna=True) >= 2]
    return data[cols].corr(numeric_only=True) if len(cols) >= 2 else pd.DataFrame()

def metric_card(label, value, help_text=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-help">{help_text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def add_regression_line(fig, x, result, name="Least-squares line"):
    x_clean = pd.to_numeric(x, errors="coerce").dropna()

    if x_clean.empty:
        return fig

    x_line = np.linspace(x_clean.min(), x_clean.max(), 100)
    y_line = result["slope"] * x_line + result["intercept"]

    fig.add_trace(
        go.Scatter(
            x=x_line,
            y=y_line,
            mode="lines",
            name=name,
            line=dict(width=3),
        )
    )

    return fig


# -----------------------------
# Sidebar / data source
# -----------------------------
st.sidebar.markdown("## ⚽ FootLens")
st.sidebar.caption(
    "Football Injury Analytics — mathematical analysis, "
    "visualisation and evidence-based interpretation."
)

uploaded = st.sidebar.file_uploader(
    "Upload cleaned CSV",
    type=["csv"],
    help=(
        "Upload footlens_cleaned_injuries.csv, or keep the CSV "
        "in the same GitHub folder as app.py."
    ),
)

data, load_error = load_csv_data_v3(uploaded.getvalue() if uploaded is not None else None)

if load_error:
    st.error(load_error)
    st.stop()

st.sidebar.markdown("---")
st.sidebar.markdown("### Filters")

seasons = sorted(data["Season"].dropna().unique().tolist())
clubs = sorted(data["Club_Name"].dropna().unique().tolist())
positions = sorted(data["Position_Readable"].dropna().unique().tolist())
injuries = sorted(data["Injury_Family"].dropna().unique().tolist())

selected_seasons = st.sidebar.multiselect(
    "Season",
    seasons,
    default=seasons,
)

selected_clubs = st.sidebar.multiselect(
    "Club",
    clubs,
    default=clubs,
)

selected_positions = st.sidebar.multiselect(
    "Position",
    positions,
    default=positions,
)

selected_injuries = st.sidebar.multiselect(
    "Injury family",
    injuries,
    default=injuries,
)

valid_age = data["Age"].dropna()
if valid_age.empty:
    age_min, age_max = 0, 100
else:
    age_min = int(np.floor(valid_age.min()))
    age_max = int(np.ceil(valid_age.max()))

if age_min == age_max:
    age_range = (age_min, age_max)
else:
    age_range = st.sidebar.slider(
        "Age range",
        age_min,
        age_max,
        (age_min, age_max),
    )

valid_recovery = data["Recovery_Days"].dropna()
if valid_recovery.empty:
    recovery_min, recovery_max = 0, 365
else:
    recovery_min = int(np.floor(valid_recovery.min()))
    recovery_max = int(np.ceil(valid_recovery.max()))

if recovery_min == recovery_max:
    recovery_range = (recovery_min, recovery_max)
else:
    recovery_range = st.sidebar.slider(
        "Recovery duration (days)",
        recovery_min,
        recovery_max,
        (recovery_min, recovery_max),
    )

filtered = data[
    data["Season"].isin(selected_seasons)
    & data["Club_Name"].isin(selected_clubs)
    & data["Position_Readable"].isin(selected_positions)
    & data["Injury_Family"].isin(selected_injuries)
].copy()

filtered = filtered[
    filtered["Age"].isna()
    | filtered["Age"].between(age_range[0], age_range[1])
].copy()

filtered = filtered[
    filtered["Recovery_Days"].isna()
    | filtered["Recovery_Days"].between(recovery_range[0], recovery_range[1])
].copy()

st.sidebar.markdown("---")
st.sidebar.markdown("### Dataset")
st.sidebar.write(f"Rows loaded: **{len(data):,}**")
st.sidebar.write(f"Rows after filters: **{len(filtered):,}**")

# -----------------------------
# Header
# -----------------------------
st.markdown(
    """
    <div class="hero">
        <h1>FootLens</h1>
        <p>
        Football Injury Analytics Dashboard — data cleaning,
        descriptive statistics, probability, correlation,
        regression, performance comparison and conclusions.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

if filtered.empty:
    st.warning(
        "No records match the selected filters. "
        "Adjust the filters in the sidebar."
    )
    st.stop()

# -----------------------------
# KPI overview
# -----------------------------
c1, c2, c3, c4, c5 = st.columns(5)

with c1:
    metric_card(
        "Injury records",
        f"{len(filtered):,}",
        "Filtered observations",
    )

with c2:
    metric_card(
        "Players",
        f"{filtered['Player_Name'].nunique():,}",
        "Unique players",
    )

with c3:
    metric_card(
        "Mean recovery",
        f"{filtered['Recovery_Days'].mean():.1f} d",
        "Average recovery duration",
    )

with c4:
    metric_card(
        "Mean performance Δ",
        f"{filtered['Performance_Delta'].mean():+.2f}",
        "Post − pre injury rating",
    )

with c5:
    metric_card(
        "Matches missed",
        f"{filtered['Matches_Missed_Count'].mean():.2f}",
        "Mean matches missed",
    )

st.markdown(
    """
    <div class="note">
    Performance Δ = Post-Injury Performance − Pre-Injury Performance.
    Positive values indicate improvement; negative values indicate decline.
    </div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# TABS
# ============================================================
tabs = st.tabs(
    [
        "Overview",
        "Descriptive Statistics",
        "Probability",
        "Relationships",
        "Regression",
        "Performance",
        "Data & Method",
        "Conclusions",
    ]
)

# -----------------------------
# 1. Overview
# -----------------------------
with tabs[0]:
    st.markdown(
        '<div class="section-title">Where do injuries occur most?</div>',
        unsafe_allow_html=True,
    )

    col_a, col_b = st.columns(2)

    with col_a:
        injury_counts = (
            filtered["Injury_Family"]
            .value_counts()
            .rename_axis("Injury")
            .reset_index(name="Count")
        )

        fig = px.bar(
            injury_counts.sort_values("Count"),
            x="Count",
            y="Injury",
            orientation="h",
            title="Injury frequency",
            template="plotly_dark",
        )

        fig.update_layout(
            height=430,
            margin=dict(l=10, r=10, t=55, b=10),
        )

        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        position_counts = (
            filtered["Position_Readable"]
            .value_counts()
            .head(10)
            .rename_axis("Position")
            .reset_index(name="Count")
        )

        fig = px.bar(
            position_counts.sort_values("Count"),
            x="Count",
            y="Position",
            orientation="h",
            title="Most represented positions",
            template="plotly_dark",
        )

        fig.update_layout(
            height=430,
            margin=dict(l=10, r=10, t=55, b=10),
        )

        st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        '<div class="section-title">Recovery distribution</div>',
        unsafe_allow_html=True,
    )

    fig = px.histogram(
        filtered,
        x="Recovery_Days",
        nbins=30,
        marginal="box",
        title="Distribution of recovery duration",
        template="plotly_dark",
    )

    fig.update_layout(height=430)

    st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# 2. Descriptive statistics
# -----------------------------
with tabs[1]:
    st.markdown(
        '<div class="section-title">Descriptive statistics</div>',
        unsafe_allow_html=True,
    )

    st.write(
        "The table reports count, mean, standard deviation, minimum, "
        "quartiles and maximum for the main numerical variables."
    )

    desc_cols = [
        "Age",
        "FIFA_Rating",
        "Recovery_Days",
        "Pre_Injury_Performance",
        "Post_Injury_Performance",
        "Performance_Delta",
        "Matches_Missed_Count",
        "Team_Points_During_Absence",
        "Team_Avg_Goal_Difference",
    ]

    desc = filtered[desc_cols].describe().T

    desc = desc.rename(
        columns={
            "count": "Count",
            "mean": "Mean",
            "std": "Std. Dev.",
            "min": "Minimum",
            "25%": "Q1",
            "50%": "Median",
            "75%": "Q3",
            "max": "Maximum",
        }
    )

    st.dataframe(
        desc.round(3),
        use_container_width=True,
    )

    st.markdown("#### Mean recovery by injury family")

    summary = (
        filtered.groupby("Injury_Family", as_index=False)
        .agg(
            Injuries=("Injury_Family", "size"),
            Mean_Recovery_Days=("Recovery_Days", "mean"),
            Median_Recovery_Days=("Recovery_Days", "median"),
            Mean_Performance_Delta=("Performance_Delta", "mean"),
        )
        .sort_values(
            "Mean_Recovery_Days",
            ascending=False,
        )
    )

    st.dataframe(
        summary.round(2),
        use_container_width=True,
    )

    fig = px.box(
        filtered,
        x="Injury_Family",
        y="Recovery_Days",
        title="Recovery duration by injury family",
        template="plotly_dark",
        points="outliers",
    )

    fig.update_layout(
        height=480,
        xaxis_title="",
        yaxis_title="Recovery days",
    )

    st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# 3. Probability
# -----------------------------
with tabs[2]:
    st.markdown(
        '<div class="section-title">Probability analysis</div>',
        unsafe_allow_html=True,
    )

    st.write(
        "Empirical probability is estimated from observed frequencies:"
    )

    st.markdown(
        '<div class="formula">P(event) = favourable observations ÷ total observations</div>',
        unsafe_allow_html=True,
    )

    total_n = len(filtered)

    top_injury = filtered["Injury_Family"].value_counts().index[0]
    top_position = filtered["Position_Readable"].value_counts().index[0]

    median_recovery = filtered["Recovery_Days"].dropna().median()

    p_top_injury = (
        filtered["Injury_Family"] == top_injury
    ).mean()

    p_top_position = (
        filtered["Position_Readable"] == top_position
    ).mean()

    recovery_complete = filtered["Recovery_Days"].dropna()
    p_long = (
        (recovery_complete > median_recovery).mean()
        if not recovery_complete.empty and pd.notna(median_recovery)
        else np.nan
    )

    p1, p2, p3 = st.columns(3)

    with p1:
        metric_card(
            f"P({top_injury})",
            f"{p_top_injury:.1%}",
            f"{int(p_top_injury * total_n)} / {total_n}",
        )

    with p2:
        metric_card(
            f"P({top_position})",
            f"{p_top_position:.1%}",
            f"{int(p_top_position * total_n)} / {total_n}",
        )

    with p3:
        metric_card(
            "P(recovery > median)",
            f"{p_long:.1%}",
            f"Median = {median_recovery:.0f} days",
        )

    st.markdown(
        "#### Conditional probability: long recovery by injury family"
    )

    if pd.notna(median_recovery):
        family_prob = (
            filtered.dropna(subset=["Recovery_Days"])
            .assign(Long_Recovery=lambda d: d["Recovery_Days"] > median_recovery)
            .groupby("Injury_Family")["Long_Recovery"]
            .mean()
            .sort_values(ascending=False)
            .reset_index(name="Probability")
        )
        family_prob["Probability"] *= 100

        if not family_prob.empty:
            fig = px.bar(
                family_prob,
                x="Injury_Family",
                y="Probability",
                title="P(recovery > median | injury family)",
                template="plotly_dark",
                text=family_prob["Probability"].round(1).astype(str) + "%",
            )
            fig.update_layout(height=440, xaxis_title="", yaxis_title="Probability (%)")
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Recovery duration is unavailable for conditional probability.")

    st.markdown(
        '<div class="formula">P(A | B) = P(A ∩ B) / P(B)</div>',
        unsafe_allow_html=True,
    )

# -----------------------------
# 4. Relationships
# -----------------------------
with tabs[3]:
    st.markdown(
        '<div class="section-title">Relationships between variables</div>',
        unsafe_allow_html=True,
    )

    corr = make_corr_matrix(filtered)

    if not corr.empty:
        fig = px.imshow(
            corr,
            text_auto=".2f",
            aspect="auto",
            title="Pearson correlation matrix",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
        )
        fig.update_layout(height=650)
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough numerical variation is available for a correlation matrix.")

    st.markdown(
        '<div class="formula">r = covariance(X,Y) ÷ (σₓ σᵧ)</div>',
        unsafe_allow_html=True,
    )

    x_var = st.selectbox(
        "Choose X variable",
        [
            "Age",
            "FIFA_Rating",
            "Recovery_Days",
            "Matches_Missed_Count",
            "Team_Points_During_Absence",
            "Pre_Injury_Performance",
        ],
    )

    y_var = st.selectbox(
        "Choose Y variable",
        [
            "Performance_Delta",
            "Recovery_Days",
            "Post_Injury_Performance",
            "Team_Avg_Goal_Difference",
            "Team_Points_During_Absence",
        ],
        index=0,
    )

    result = simple_regression(
        filtered[x_var],
        filtered[y_var],
    )

    if result:
        st.write(
            f"**Pearson correlation r = {result['r']:.3f}** "
            f"using **n = {result['n']}** complete observations."
        )

        plot_df = filtered[
            [x_var, y_var, "Player_Name", "Club_Name", "Injury_Family"]
        ].dropna()

        fig = px.scatter(
            plot_df,
            x=x_var,
            y=y_var,
            title=f"{y_var} vs {x_var}",
            template="plotly_dark",
            hover_data=[
                "Player_Name",
                "Club_Name",
                "Injury_Family",
            ],
        )

        fig = add_regression_line(
            fig,
            plot_df[x_var],
            result,
        )

        fig.update_layout(height=500)

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.warning(
            "Not enough numerical variation to calculate the relationship."
        )

# -----------------------------
# 5. Regression
# -----------------------------
with tabs[4]:
    st.markdown(
        '<div class="section-title">Least-squares linear regression</div>',
        unsafe_allow_html=True,
    )

    st.write(
        "The model estimates a straight-line relationship between two "
        "numerical variables. It describes association, not causation."
    )

    rx = st.selectbox(
        "Predictor X",
        [
            "Age",
            "FIFA_Rating",
            "Recovery_Days",
            "Matches_Missed_Count",
            "Team_Points_During_Absence",
        ],
        key="reg_x",
    )

    ry = st.selectbox(
        "Response Y",
        [
            "Performance_Delta",
            "Post_Injury_Performance",
            "Recovery_Days",
        ],
        key="reg_y",
    )

    result = simple_regression(
        filtered[rx],
        filtered[ry],
    )

    if result:
        slope = result["slope"]
        intercept = result["intercept"]
        r = result["r"]
        r2 = result["r2"]

        r1, r2c, r3, r4 = st.columns(4)

        with r1:
            metric_card(
                "Slope",
                f"{slope:.4f}",
                "Change in Y per +1 X",
            )

        with r2c:
            metric_card(
                "Intercept",
                f"{intercept:.3f}",
                "Estimated Y at X = 0",
            )

        with r3:
            metric_card(
                "Correlation r",
                f"{r:.3f}",
                "Direction + strength",
            )

        with r4:
            metric_card(
                "R²",
                f"{r2:.3f}",
                "Variance explained",
            )

        st.markdown(
            f'<div class="formula">ŷ = {slope:.4f}x + {intercept:.3f}</div>',
            unsafe_allow_html=True,
        )

        model_df = filtered[
            [rx, ry, "Player_Name", "Injury_Family"]
        ].dropna().copy()

        model_df["Predicted"] = (
            slope * model_df[rx] + intercept
        )

        fig = px.scatter(
            model_df,
            x=rx,
            y=ry,
            title=f"Least-squares regression: {ry} on {rx}",
            template="plotly_dark",
            hover_data=[
                "Player_Name",
                "Injury_Family",
            ],
        )

        fig = add_regression_line(
            fig,
            model_df[rx],
            result,
        )

        fig.update_layout(height=500)

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("#### Example model predictions")

        st.dataframe(
            model_df[
                [
                    rx,
                    ry,
                    "Predicted",
                    "Player_Name",
                    "Injury_Family",
                ]
            ]
            .head(20)
            .round(3),
            use_container_width=True,
        )

        st.markdown(
            """
            <div class="note">
            R² measures the proportion of variation in the response explained
            by the linear model within this dataset. A low R² indicates that
            the selected X variable does not explain much of the variation in Y
            through a linear relationship.
            </div>
            """,
            unsafe_allow_html=True,
        )

    else:
        st.warning(
            "Regression cannot be calculated for the selected variables."
        )

# -----------------------------
# 6. Performance
# -----------------------------
with tabs[5]:
    st.markdown(
        '<div class="section-title">Before vs after injury performance</div>',
        unsafe_allow_html=True,
    )

    valid_perf = filtered.dropna(
        subset=[
            "Pre_Injury_Performance",
            "Post_Injury_Performance",
        ]
    ).copy()

    if valid_perf.empty:
        st.warning(
            "No complete pre/post performance records are available "
            "under these filters."
        )
    else:
        avg_pre = valid_perf["Pre_Injury_Performance"].mean()
        avg_post = valid_perf["Post_Injury_Performance"].mean()
        avg_change = valid_perf["Performance_Delta"].mean()

        ci_low, ci_high = confidence_interval_mean(
            valid_perf["Performance_Delta"]
        )

        p1, p2, p3, p4 = st.columns(4)

        with p1:
            metric_card(
                "Pre-injury mean",
                f"{avg_pre:.2f}",
                "Player rating",
            )

        with p2:
            metric_card(
                "Post-injury mean",
                f"{avg_post:.2f}",
                "Player rating",
            )

        with p3:
            metric_card(
                "Mean change",
                f"{avg_change:+.2f}",
                "Post − pre",
            )

        with p4:
            metric_card(
                "95% CI for Δ",
                f"[{ci_low:.2f}, {ci_high:.2f}]",
                "Approximate interval",
            )

        # Before/after distribution.
        perf_long = valid_perf[
            [
                "Player_Name",
                "Pre_Injury_Performance",
                "Post_Injury_Performance",
            ]
        ].melt(
            id_vars="Player_Name",
            var_name="Stage",
            value_name="Performance",
        )

        perf_long["Stage"] = perf_long["Stage"].map(
            {
                "Pre_Injury_Performance": "Before injury",
                "Post_Injury_Performance": "After injury",
            }
        )

        fig = px.box(
            perf_long,
            x="Stage",
            y="Performance",
            points=False,
            title="Performance rating distribution",
            template="plotly_dark",
        )

        fig.update_layout(height=420)

        st.plotly_chart(fig, use_container_width=True)

        outcome_counts = (
            valid_perf["Performance_Outcome"]
            .value_counts()
            .rename_axis("Outcome")
            .reset_index(name="Count")
        )

        fig = px.pie(
            outcome_counts,
            names="Outcome",
            values="Count",
            hole=0.55,
            title="Post-injury performance outcome",
            template="plotly_dark",
        )

        fig.update_layout(height=420)

        st.plotly_chart(fig, use_container_width=True)

        st.markdown("#### Performance change by position")

        by_position = (
            valid_perf.groupby(
                "Position_Readable",
                as_index=False,
            )
            .agg(
                Records=("Performance_Delta", "size"),
                Mean_Delta=("Performance_Delta", "mean"),
                Median_Delta=("Performance_Delta", "median"),
            )
            .sort_values("Mean_Delta")
        )

        fig = px.bar(
            by_position,
            x="Mean_Delta",
            y="Position_Readable",
            orientation="h",
            title="Mean performance change by position",
            template="plotly_dark",
        )

        fig.add_vline(
            x=0,
            line_dash="dash",
        )

        fig.update_layout(
            height=560,
            yaxis_title="",
            xaxis_title="Mean performance Δ",
        )

        st.plotly_chart(fig, use_container_width=True)

# -----------------------------
# 7. Data & Method
# -----------------------------
with tabs[6]:
    st.markdown(
        '<div class="section-title">Dataset and methodology</div>',
        unsafe_allow_html=True,
    )

    st.write(
        f"The supplied cleaned dataset contains **{len(data):,} injury records**, "
        f"**{data['Player_Name'].nunique():,} unique players**, "
        f"**{data['Club_Name'].nunique():,} clubs**, and seasons "
        f"**{', '.join(map(str, sorted(data['Season'].dropna().unique())))}**."
    )

    st.markdown("#### Variables used")

    variable_table = pd.DataFrame(
        {
            "Variable": [
                "Recovery_Days",
                "Pre_Injury_Performance",
                "Post_Injury_Performance",
                "Performance_Delta",
                "Matches_Missed_Count",
                "Team_Points_During_Absence",
                "FIFA_Rating",
                "Age",
            ],
            "Meaning": [
                "Numeric recovery duration extracted from the cleaned duration field.",
                "Average player rating across the three matches before injury.",
                "Average player rating across available matches after injury.",
                "Post-injury performance minus pre-injury performance.",
                "Number of matches missed during the injury absence.",
                "Team points collected during the player's absence.",
                "Player FIFA rating in the dataset.",
                "Player age in the record.",
            ],
        }
    )

    st.dataframe(
        variable_table,
        hide_index=True,
        use_container_width=True,
    )

    st.markdown("#### Mathematical methods")

    method_table = pd.DataFrame(
        {
            "Method": [
                "Mean / median / standard deviation",
                "Quartiles and IQR",
                "Empirical probability",
                "Conditional probability",
                "Pearson correlation",
                "Least-squares linear regression",
                "Coefficient of determination (R²)",
                "Approximate 95% confidence interval",
            ],
            "Purpose": [
                "Describe centre and spread.",
                "Describe the middle 50% and potential outliers.",
                "Estimate likelihood from observed frequencies.",
                "Compare likelihood within a subgroup.",
                "Measure direction and strength of linear association.",
                "Model a linear relationship between numerical variables.",
                "Measure variance explained by the linear model.",
                "Estimate a plausible interval for the mean change.",
            ],
        }
    )

    st.dataframe(
        method_table,
        hide_index=True,
        use_container_width=True,
    )

    st.markdown("#### Missing-data profile")

    missing_profile = (
        filtered.isna()
        .sum()
        .sort_values(ascending=False)
        .reset_index()
    )

    missing_profile.columns = [
        "Column",
        "Missing",
    ]

    missing_profile["Missing %"] = (
        missing_profile["Missing"] /
        len(filtered) * 100
    )

    st.dataframe(
        missing_profile[
            missing_profile["Missing"] > 0
        ].round(2),
        use_container_width=True,
        height=320,
    )

    st.markdown("#### Filtered data preview")

    st.dataframe(
        filtered.head(100),
        use_container_width=True,
        height=350,
    )

    download = filtered.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        "Download filtered dataset",
        data=download,
        file_name="footlens_filtered_data.csv",
        mime="text/csv",
    )

# -----------------------------
# 8. Conclusions
# -----------------------------
with tabs[7]:
    st.markdown(
        '<div class="section-title">Evidence-based conclusions</div>',
        unsafe_allow_html=True,
    )

    top_injury = (
        filtered["Injury_Family"]
        .value_counts()
        .idxmax()
    )

    top_injury_n = int(
        filtered["Injury_Family"]
        .value_counts()
        .max()
    )

    mean_recovery = filtered["Recovery_Days"].mean()
    median_recovery = filtered["Recovery_Days"].median()
    delta_mean = filtered["Performance_Delta"].mean()

    recovery_reg = simple_regression(
        filtered["Recovery_Days"],
        filtered["Performance_Delta"],
    )

    st.markdown(
        f"""
        **1. Most frequent injury:** {top_injury} is the most common injury
        family in the selected dataset, with **{top_injury_n} records**.

        **2. Recovery:** The mean recovery duration is **{mean_recovery:.1f} days**,
        while the median is **{median_recovery:.1f} days**.

        **3. Performance:** The mean performance change is
        **{delta_mean:+.2f} rating points**. Positive values represent
        improvement and negative values represent decline.
        """
    )

    if recovery_reg:
        st.write(
            f"**4. Recovery/performance relationship:** Pearson's "
            f"**r = {recovery_reg['r']:.3f}** and **R² = {recovery_reg['r2']:.3f}** "
            f"using **n = {recovery_reg['n']}** complete records."
        )
    else:
        st.write(
            "There are not enough complete records to calculate the "
            "recovery/performance regression."
        )

    st.markdown(
        """
        **5. Limitation:** These results describe associations in the supplied
        dataset. They should not be interpreted as proof that an injury type,
        age, rating or recovery duration directly causes a particular
        performance outcome.

        **6. Practical interpretation:** The dashboard can be used to identify
        patterns worth investigating further by coaches, analysts or
        sports-performance teams while keeping conclusions tied to the
        observed data.
        """
    )

    st.markdown(
        """
        <div class="note">
        For your assessment write-up, use the numerical result as evidence:
        state the value, explain what it means in the football context,
        and then discuss a limitation or possible explanation.
        Avoid claiming causation from correlation.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")
st.caption(
    "FootLens • Supplied cleaned injury dataset • Mathematics for AI-II"
)
