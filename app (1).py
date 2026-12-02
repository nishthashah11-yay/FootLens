"""
FootLens — Football Injury Intelligence & Analytics
IBCP Mathematics for AI-II project dashboard (Streamlit).
"""
import calendar
import html
import logging
import re
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

logger = logging.getLogger("footlens")

st.set_page_config(
    page_title="FootLens | Football Injury Analytics",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ============================================================
# Styling
# ============================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    :root {
        --pitch: #06150f;
        --pitch-2: #0a2118;
        --panel: rgba(10, 31, 23, 0.90);
        --panel-2: rgba(13, 42, 30, 0.92);
        --line: rgba(90, 255, 168, 0.22);
        --green: #39ff88;
        --lime: #b7ff3c;
        --cyan: #38e8ff;
        --orange: #ff9f43;
        --pink: #ff4fd8;
        --text: #f4fff8;
        --muted: #a9c7b8;
    }

    html, body, [class*="css"] {
        font-family: "DM Sans", sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 8% 8%, rgba(57,255,136,.10), transparent 24%),
            radial-gradient(circle at 92% 14%, rgba(56,232,255,.08), transparent 22%),
            radial-gradient(circle at 50% 100%, rgba(183,255,60,.07), transparent 28%),
            linear-gradient(145deg, #03100b 0%, #061a12 48%, #03110c 100%);
        color: var(--text);
    }

    /* Subtle football-pitch markings across the entire page */
    .stApp::before {
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        z-index: 0;
        opacity: .15;
        background-image:
            linear-gradient(90deg, transparent 49.7%, rgba(255,255,255,.18) 49.8%, rgba(255,255,255,.18) 50.2%, transparent 50.3%),
            linear-gradient(0deg, transparent 49.7%, rgba(255,255,255,.10) 49.8%, rgba(255,255,255,.10) 50.2%, transparent 50.3%),
            radial-gradient(circle at 50% 50%, transparent 0 9%, rgba(255,255,255,.13) 9.2% 9.4%, transparent 9.6%),
            linear-gradient(90deg, transparent 10%, rgba(57,255,136,.08) 10.2% 10.4%, transparent 10.6% 89.4%, rgba(57,255,136,.08) 89.6% 89.8%, transparent 90%);
    }

    .stApp > * {
        position: relative;
        z-index: 1;
    }

    [data-testid="stHeader"] {
        background: rgba(0,0,0,0);
    }

    [data-testid="stSidebar"] {
        background:
            radial-gradient(circle at 20% 10%, rgba(57,255,136,.13), transparent 30%),
            linear-gradient(180deg, #061a11 0%, #04130d 100%);
        border-right: 1px solid rgba(57,255,136,.20);
        box-shadow: 8px 0 35px rgba(0,0,0,.30);
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 1.2rem;
    }

    /* Main hero */
    .hero {
        position: relative;
        overflow: hidden;
        padding: 2rem 2.1rem;
        border: 1px solid rgba(57,255,136,.34);
        border-radius: 26px;
        background:
            radial-gradient(circle at 88% 20%, rgba(56,232,255,.13), transparent 24%),
            radial-gradient(circle at 12% 90%, rgba(183,255,60,.10), transparent 30%),
            linear-gradient(135deg, rgba(8,42,27,.97), rgba(4,22,15,.97));
        margin-bottom: 1.15rem;
        box-shadow:
            0 0 0 1px rgba(57,255,136,.04),
            0 0 35px rgba(57,255,136,.10),
            inset 0 1px 0 rgba(255,255,255,.06);
    }

    .hero::after {
        content: "⚽";
        position: absolute;
        right: 2.5rem;
        top: 50%;
        transform: translateY(-50%);
        font-size: 5.2rem;
        opacity: .12;
        filter: drop-shadow(0 0 16px var(--green));
    }

    .hero h1 {
        font-family: "Space Grotesk", sans-serif;
        margin: 0;
        font-size: 2.65rem;
        letter-spacing: -.04em;
        background: linear-gradient(90deg, #ffffff, var(--green), var(--cyan));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero p {
        color: #b9d9c8;
        margin: .55rem 0 0 0;
        max-width: 850px;
        line-height: 1.55;
    }

    /* Glowing metric cards */
    .metric-card {
        position: relative;
        overflow: hidden;
        background:
            linear-gradient(145deg, rgba(15,50,34,.95), rgba(6,25,17,.95));
        border: 1px solid rgba(57,255,136,.22);
        border-radius: 18px;
        padding: 1rem 1.05rem;
        min-height: 112px;
        box-shadow:
            0 0 22px rgba(57,255,136,.07),
            inset 0 1px 0 rgba(255,255,255,.05);
        transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
    }

    .metric-card:hover {
        transform: translateY(-3px);
        border-color: rgba(57,255,136,.55);
        box-shadow:
            0 0 28px rgba(57,255,136,.18),
            0 12px 30px rgba(0,0,0,.25);
    }

    .metric-card::before {
        content: "";
        position: absolute;
        left: 0;
        top: 0;
        width: 4px;
        height: 100%;
        background: linear-gradient(180deg, var(--green), var(--cyan));
        box-shadow: 0 0 12px rgba(57,255,136,.75);
    }

    .metric-label {
        color: #91b8a3;
        font-size: .78rem;
        text-transform: uppercase;
        letter-spacing: .09em;
        font-weight: 700;
    }

    .metric-value {
        color: #f4fff8;
        font-family: "Space Grotesk", sans-serif;
        font-size: 1.65rem;
        font-weight: 700;
        margin-top: .32rem;
        text-shadow: 0 0 16px rgba(57,255,136,.22);
    }

    .metric-help {
        color: #7fa694;
        font-size: .74rem;
        margin-top: .18rem;
    }

    .section-title {
        font-family: "Space Grotesk", sans-serif;
        font-size: 1.45rem;
        font-weight: 700;
        margin: 1.35rem 0 .5rem;
        color: #f4fff8;
        letter-spacing: -.02em;
    }

    .section-title::before {
        content: "◈";
        color: var(--green);
        margin-right: .45rem;
        text-shadow: 0 0 12px rgba(57,255,136,.7);
    }

    .rq-title {
        font-family: "Space Grotesk", sans-serif;
        font-size: 1.04rem;
        font-weight: 700;
        color: var(--green);
        margin: 1.2rem 0 .45rem;
        text-shadow: 0 0 12px rgba(57,255,136,.18);
    }

    .note {
        background:
            linear-gradient(135deg, rgba(11,43,29,.95), rgba(6,27,18,.95));
        border: 1px solid rgba(57,255,136,.16);
        border-left: 4px solid var(--green);
        border-radius: 12px;
        padding: .82rem 1rem;
        color: #c7e2d3;
        font-size: .9rem;
        margin: .55rem 0;
        box-shadow: 0 0 18px rgba(57,255,136,.05);
    }

    .formula {
        background:
            linear-gradient(135deg, rgba(2,18,12,.98), rgba(8,34,22,.98));
        border: 1px solid rgba(56,232,255,.20);
        border-radius: 12px;
        padding: .82rem 1rem;
        font-family: "Space Grotesk", monospace;
        color: #dffef0;
        margin: .55rem 0;
        box-shadow: 0 0 20px rgba(56,232,255,.05);
    }

    /* Native metric widgets */
    div[data-testid="stMetric"] {
        background: rgba(10,37,25,.92);
        border: 1px solid rgba(57,255,136,.18);
        padding: .8rem;
        border-radius: 16px;
        box-shadow: 0 0 18px rgba(57,255,136,.06);
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 7px;
        background: rgba(3,17,11,.72);
        padding: .45rem;
        border: 1px solid rgba(57,255,136,.13);
        border-radius: 16px;
        overflow-x: auto;
    }

    .stTabs [data-baseweb="tab"] {
        background: rgba(12,39,26,.78);
        color: #91b8a3;
        border: 1px solid transparent;
        border-radius: 11px;
        padding: .55rem .9rem;
        font-weight: 700;
        transition: all .2s ease;
    }

    .stTabs [data-baseweb="tab"]:hover {
        color: #ffffff;
        border-color: rgba(57,255,136,.35);
        box-shadow: 0 0 14px rgba(57,255,136,.10);
    }

    .stTabs [aria-selected="true"] {
        color: #04120b !important;
        background: linear-gradient(135deg, var(--green), var(--lime)) !important;
        box-shadow: 0 0 20px rgba(57,255,136,.35);
    }

    /* Glowing Streamlit buttons */
    .stButton > button,
    .stDownloadButton > button {
        border: 1px solid rgba(57,255,136,.45) !important;
        border-radius: 12px !important;
        background: linear-gradient(135deg, rgba(15,75,45,.95), rgba(7,38,24,.95)) !important;
        color: #ecfff4 !important;
        font-weight: 700 !important;
        box-shadow: 0 0 16px rgba(57,255,136,.10) !important;
        transition: all .2s ease !important;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        transform: translateY(-2px);
        border-color: var(--green) !important;
        box-shadow:
            0 0 10px rgba(57,255,136,.45),
            0 0 28px rgba(57,255,136,.20) !important;
        color: #ffffff !important;
    }

    /* Inputs */
    .stTextInput input,
    .stNumberInput input,
    .stSelectbox div[data-baseweb="select"] > div,
    .stMultiSelect div[data-baseweb="select"] > div,
    .stDateInput input {
        background: rgba(5,25,16,.90) !important;
        border-color: rgba(57,255,136,.18) !important;
        border-radius: 10px !important;
    }

    .stSlider [data-baseweb="slider"] div[role="slider"] {
        background: var(--green) !important;
        box-shadow: 0 0 10px rgba(57,255,136,.65);
    }

    /* Dataframes */
    [data-testid="stDataFrame"] {
        border: 1px solid rgba(57,255,136,.16);
        border-radius: 14px;
        overflow: hidden;
        box-shadow: 0 0 20px rgba(0,0,0,.18);
    }

    /* File uploader */
    [data-testid="stFileUploader"] {
        background: rgba(7,30,20,.70);
        border: 1px dashed rgba(57,255,136,.30);
        border-radius: 14px;
        padding: .35rem;
    }

    /* Sidebar headings */
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        font-family: "Space Grotesk", sans-serif;
        color: #f4fff8;
    }

    /* Small football accent */
    .football-accent {
        display: inline-block;
        margin-left: .35rem;
        filter: drop-shadow(0 0 8px rgba(255,255,255,.28));
    }

    /* Plotly containers */
    .js-plotly-plot {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(57,255,136,.10);
        box-shadow: 0 0 22px rgba(0,0,0,.18);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# Constants
# ============================================================
NO_DATA = "Not enough valid data for this analysis."
MIN_OBS = 3            # minimum valid paired observations for r / regression
MIN_GROUP = 3          # default minimum records per group for group comparisons
NA_TOKENS = ["N/A", "n/a", "NA", "null", "NULL", "None", "-", "--", ""]
MISSING_TEXT = {"", "nan", "none", "null", "n/a", "na", "-", "--", "nat"}
UNKNOWN_LABELS = {"Unknown", "Unknown Club", "Unknown injury", "Unknown Player"}
DEFAULT_CSV_NAME = "footlens_cleaned_injuries.csv"
HOVER_COLS = ["Player_Name", "Club_Name", "Injury_Family"]

LABELS = {
    "Age": "Age (years)",
    "FIFA_Rating": "FIFA rating",
    "Recovery_Duration_Days": "Recovery duration (days)",
    "Pre_Injury_Performance": "Pre-injury performance",
    "Post_Injury_Performance": "Post-injury performance",
    "Performance_Delta": "Performance change (post − pre)",
    "Matches_Missed_Count": "Matches missed",
    "Team_Wins_During_Absence": "Team wins during absence",
    "Team_Points_During_Absence": "Team points during absence",
    "Team_Win_Pct": "Team win percentage (%)",
    "Team_Avg_Goal_Difference": "Team avg goal difference",
}

NUMERIC_VARS = [
    "Age", "FIFA_Rating", "Recovery_Duration_Days", "Pre_Injury_Performance",
    "Post_Injury_Performance", "Performance_Delta", "Matches_Missed_Count",
    "Team_Wins_During_Absence", "Team_Points_During_Absence", "Team_Win_Pct",
    "Team_Avg_Goal_Difference",
]

# Centralised column-name resolution table (matching ignores case, spaces, underscores).
ALIASES = {
    "Player_Name": ["Player_Name", "Player Name", "Player", "Name"],
    "Club_Name": ["Club_Name", "Club Name", "Club", "Team", "Team_Name", "Team Name"],
    "Position": ["Position", "Player_Position", "Position_Name", "Position_Code", "Pos"],
    "Position_Readable": ["Position_Readable", "Readable_Position"],
    "Age": ["Age", "Player_Age"],
    "Season": ["Season", "Season_Name", "Seasons"],
    "FIFA_Rating": ["FIFA_Rating", "FIFA Rating", "Rating", "Overall", "Overall_Rating", "FIFA_Overall"],
    "Injury": ["Injury", "Injury_Type", "Injury Type", "Injury_Name", "Type_of_Injury"],
    "Injury_Date": ["Date of Injury", "Date_of_Injury", "Injury_Date", "Injury Date", "Injured_On"],
    "Return_Date": ["Date of return", "Date_of_Return", "Return_Date", "Return Date", "Returned_On"],
    "Recovery_Duration_Days": ["Recovery_Duration_Days", "Recovery Duration Days", "Recovery_Days",
                               "Recovery Days", "Recovery Duration", "Recovery_Duration", "Recovery"],
    "Pre_Injury_Performance": ["Pre_Injury_Performance", "Pre Injury Performance", "Pre_Injury_Rating", "Pre Injury Rating"],
    "Post_Injury_Performance": ["Post_Injury_Performance", "Post Injury Performance", "Post_Injury_Rating", "Post Injury Rating"],
    "Performance_Delta": ["Performance_Delta", "Performance Delta", "Performance_Change", "Performance Change"],
    "Matches_Missed_Count": ["Matches_Missed_Count", "Matches Missed Count", "Matches_Missed", "Matches Missed",
                             "Absence_Matches_Recorded"],
    "Team_Wins_During_Absence": ["Team_Wins_During_Absence", "Team Wins During Absence", "Wins_During_Absence", "Team_Wins"],
    "Team_Points_During_Absence": ["Team_Points_During_Absence", "Team Points During Absence",
                                   "Points_During_Absence", "Team_Points"],
    "Team_Avg_Goal_Difference": ["Team_Avg_Goal_Difference", "Team Avg Goal Difference",
                                 "Avg_GD_During_Absence", "Average_Goal_Difference"],
}

WIN_TOKENS = ["win", "w", "won"]
DRAW_TOKENS = ["draw", "d", "drawn", "tie"]
LOSS_TOKENS = ["loss", "l", "lost", "lose", "defeat"]

POSITION_MAP = {
    "GK": "Goalkeeper", "G": "Goalkeeper", "GOALKEEPER": "Goalkeeper",
    "DF": "Defender", "DEF": "Defender", "D": "Defender", "CB": "Defender", "LB": "Defender",
    "RB": "Defender", "LWB": "Defender", "RWB": "Defender", "DEFENDER": "Defender",
    "MF": "Midfielder", "MID": "Midfielder", "M": "Midfielder", "CM": "Midfielder", "CAM": "Midfielder",
    "CDM": "Midfielder", "LM": "Midfielder", "RM": "Midfielder", "MIDFIELDER": "Midfielder",
    "FW": "Forward", "FWD": "Forward", "F": "Forward", "ST": "Forward", "CF": "Forward",
    "LW": "Forward", "RW": "Forward", "FORWARD": "Forward", "STRIKER": "Forward",
}


# ============================================================
# Safe numeric / statistics helpers
# ============================================================
def norm_name(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def label_of(col):
    return LABELS.get(col, str(col).replace("_", " "))


def safe_numeric(values):
    """Convert Series / array / list / scalar to a float Series. Invalid and infinite values become NaN.
    Series inputs keep their index."""
    if values is None:
        return pd.Series(dtype="float64")
    if isinstance(values, pd.DataFrame):
        if values.shape[1] == 0:
            return pd.Series(dtype="float64")
        values = values.iloc[:, 0]
    if isinstance(values, pd.Series):
        s = values
    else:
        try:
            s = pd.Series(np.asarray(values, dtype=object).ravel())
        except Exception:
            return pd.Series(dtype="float64")
    if s.empty:
        return pd.Series(dtype="float64", index=s.index)
    if pd.api.types.is_bool_dtype(s):
        out = s.astype("float64")
    elif pd.api.types.is_numeric_dtype(s):
        out = pd.to_numeric(s, errors="coerce").astype("float64")
    else:
        txt = (
            s.astype(str).str.strip()
            .str.replace(",", "", regex=False)
            .str.replace("%", "", regex=False)
        )
        direct = pd.to_numeric(txt, errors="coerce")
        extracted = pd.to_numeric(txt.str.extract(r"([-+]?\d+(?:\.\d+)?)", expand=False), errors="coerce")
        out = direct.where(direct.notna(), extracted).astype("float64")
    return out.replace([np.inf, -np.inf], np.nan)


def safe_datetime(series):
    if series is None:
        return None
    try:
        out = pd.to_datetime(series, errors="coerce", format="mixed")
    except (TypeError, ValueError):
        out = pd.to_datetime(series, errors="coerce")
    try:
        if getattr(out.dt, "tz", None) is not None:
            out = out.dt.tz_localize(None)
    except Exception:
        pass
    return out


def clean_pair(x, y):
    """Return two aligned float arrays containing only finite paired observations."""
    xs, ys = safe_numeric(x), safe_numeric(y)
    empty = np.array([], dtype=float)
    if xs.empty or ys.empty:
        return empty, empty
    if (
        isinstance(x, pd.Series) and isinstance(y, pd.Series)
        and xs.index.is_unique and ys.index.is_unique
    ):
        pair = pd.concat([xs.rename("x"), ys.rename("y")], axis=1, join="inner")
    elif len(xs) == len(ys):
        pair = pd.DataFrame({"x": xs.to_numpy(), "y": ys.to_numpy()})
    else:
        return empty, empty
    xa = pair["x"].to_numpy(dtype=float)
    ya = pair["y"].to_numpy(dtype=float)
    mask = np.isfinite(xa) & np.isfinite(ya)
    return xa[mask], ya[mask]


def has_variance(arr):
    return len(arr) >= 2 and not np.isclose(np.ptp(arr), 0.0, atol=1e-12)


def safe_correlation(x, y, min_obs=MIN_OBS):
    """Pearson r from valid paired observations; None if it cannot be computed."""
    xa, ya = clean_pair(x, y)
    if len(xa) < max(2, min_obs) or not has_variance(xa) or not has_variance(ya):
        return None
    dx, dy = xa - xa.mean(), ya - ya.mean()
    denom = np.sqrt(np.sum(dx ** 2) * np.sum(dy ** 2))
    if not np.isfinite(denom) or denom == 0:
        return None
    return float(np.clip(np.sum(dx * dy) / denom, -1.0, 1.0))


def safe_regression(x, y, min_obs=MIN_OBS):
    """Least-squares y = mx + c from valid pairs; None if not computable."""
    xa, ya = clean_pair(x, y)
    if len(xa) < max(2, min_obs) or not has_variance(xa) or not has_variance(ya):
        return None
    r = safe_correlation(xa, ya, min_obs=min_obs)
    if r is None:
        return None
    dx = xa - xa.mean()
    sxx = float(np.sum(dx ** 2))
    if sxx == 0:
        return None
    slope = float(np.sum(dx * (ya - ya.mean())) / sxx)
    intercept = float(ya.mean() - slope * xa.mean())
    return {"slope": slope, "intercept": intercept, "r": r, "r2": r * r,
            "n": int(len(xa)), "x": xa, "y": ya}


def confidence_interval_mean(values):
    """Approximate 95% CI for a mean (normal critical value 1.96)."""
    v = safe_numeric(values).dropna()
    if len(v) < 2:
        return np.nan, np.nan
    se = v.std(ddof=1) / np.sqrt(len(v))
    if not np.isfinite(se):
        return np.nan, np.nan
    return float(v.mean() - 1.96 * se), float(v.mean() + 1.96 * se)


def strength_word(r):
    a = abs(r)
    if a < 0.1:
        return "negligible"
    if a < 0.3:
        return "weak"
    if a < 0.5:
        return "moderate"
    if a < 0.7:
        return "strong"
    return "very strong"


def interpret(res, x_label, y_label):
    if res is None:
        return NO_DATA
    r = res["r"]
    if abs(r) < 0.1:
        return (f"r = {r:.3f}: there is a negligible linear association between {x_label.lower()} and "
                f"{y_label.lower()} in this data (association only, not causation).")
    direction = "positive" if r > 0 else "negative"
    return (f"r = {r:.3f}: a {strength_word(r)} {direction} linear association between {x_label.lower()} and "
            f"{y_label.lower()}; the model explains {res['r2']:.1%} of the variation in Y "
            f"(association only, not causation).")


def fmt(value, spec=".2f", suffix="", signed=False):
    try:
        if value is None or pd.isna(value):
            return "N/A"
        return format(float(value), ("+" if signed else "") + spec) + suffix
    except (TypeError, ValueError):
        return "N/A"


# ============================================================
# Data preparation (silent; original CSV is never modified)
# ============================================================
def resolve_column(df, aliases):
    mapping = {}
    for c in df.columns:
        mapping.setdefault(norm_name(c), c)
    for a in aliases:
        n = norm_name(a)
        if n in mapping:
            return mapping[n]
    return None


ALIAS_NORMS = {norm_name(a) for lst in ALIASES.values() for a in lst}


def hint_columns(df, phase_tokens, metric_tokens):
    cols = []
    for c in df.columns:
        n = norm_name(c)
        if n in ALIAS_NORMS:
            continue
        if any(t in n for t in phase_tokens) and any(t in n for t in metric_tokens):
            cols.append(c)
    return cols


def clean_text(series, default, index):
    if series is None:
        return pd.Series(default, index=index, dtype=object)
    t = series.astype(str).str.strip()
    bad = t.str.lower().isin(MISSING_TEXT) | series.isna()
    return t.where(~bad, default)


def clean_position(value):
    text = str(value).strip()
    if text.lower() in MISSING_TEXT or text == "Unknown":
        return "Unknown"
    parts = [p.strip() for p in re.split(r"[,/;]+", text) if p.strip()]
    mapped = [POSITION_MAP.get(p.upper(), p.title()) for p in parts]
    seen = []
    for m in mapped:
        if m not in seen:
            seen.append(m)
    return " / ".join(seen) if seen else "Unknown"


def injury_family(value):
    text = str(value).strip().lower()
    if text in {"", "nan", "none", "unknown", "unknown injury"}:
        return "Unknown"
    rules = [
        ("hamstring", "Hamstring"), ("knee", "Knee"), ("ankle", "Ankle"), ("calf", "Calf"),
        ("groin", "Groin"), ("thigh", "Thigh"), ("achilles", "Achilles"), ("hip", "Hip"),
        ("back", "Back"), ("shoulder", "Shoulder"), ("foot", "Foot"), ("concussion", "Concussion"),
        ("fracture", "Fracture"), ("break", "Fracture"), ("ligament", "Ligament"), ("tendon", "Tendon"),
        ("muscle", "Muscle"), ("knock", "Knock / Bruise"), ("bruise", "Knock / Bruise"),
    ]
    for key, name in rules:
        if key in text:
            return name
    if re.search(r"\bill|coronavirus|covid|\bflu\b|virus", text):
        return "Illness"
    return text.title()


def result_summary(df, cols):
    """Wins, points and number of recorded match results from result columns (NaN when none recorded)."""
    nan = pd.Series(np.nan, index=df.index, dtype="float64")
    if not cols:
        return nan.copy(), nan.copy(), nan.copy()
    vals = df[cols].apply(lambda c: c.astype(str).str.strip().str.lower())
    win = vals.isin(WIN_TOKENS)
    draw = vals.isin(DRAW_TOKENS)
    loss = vals.isin(LOSS_TOKENS)
    observed = (win | draw | loss).sum(axis=1).astype("float64")
    wins = win.sum(axis=1).astype("float64")
    draws = draw.sum(axis=1).astype("float64")
    valid = observed > 0
    return wins.where(valid), (3 * wins + draws).where(valid), observed.where(valid)


def mean_of_columns(df, cols):
    if not cols:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.concat([safe_numeric(df[c]) for c in cols], axis=1).mean(axis=1, skipna=True)


def count_of_columns(df, cols):
    if not cols:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    n = pd.concat([safe_numeric(df[c]) for c in cols], axis=1).notna().sum(axis=1).astype("float64")
    return n.where(n > 0)


def prepare_data(raw):
    raw = raw.copy()
    raw.columns = [str(c).strip() for c in raw.columns]
    raw = raw.loc[:, ~raw.columns.duplicated()]
    raw = raw.dropna(how="all").reset_index(drop=True)
    if raw.empty:
        return None
    idx = raw.index
    nan_series = pd.Series(np.nan, index=idx, dtype="float64")

    def source(key):
        col = resolve_column(raw, ALIASES[key])
        return raw[col] if col is not None else None

    def numeric(key):
        s = source(key)
        return safe_numeric(s) if s is not None else nan_series.copy()

    out = pd.DataFrame(index=idx)
    out["Player_Name"] = clean_text(source("Player_Name"), "Unknown Player", idx)
    out["Club_Name"] = clean_text(source("Club_Name"), "Unknown Club", idx)

    position = clean_text(source("Position"), "Unknown", idx)
    readable = position.map(clean_position)
    readable_src = source("Position_Readable")
    if readable_src is not None:
        rs = clean_text(readable_src, "", idx)
        readable = rs.where(rs != "", readable)
    out["Position"] = position
    out["Position_Readable"] = readable

    injury = clean_text(source("Injury"), "Unknown injury", idx)
    out["Injury"] = injury
    out["Injury_Family"] = injury.map(injury_family)

    out["Age"] = numeric("Age")
    out["FIFA_Rating"] = numeric("FIFA_Rating")

    # Dates and recovery duration.
    inj_src, ret_src = source("Injury_Date"), source("Return_Date")
    inj = safe_datetime(inj_src) if inj_src is not None else pd.Series(pd.NaT, index=idx, dtype="datetime64[ns]")
    ret = safe_datetime(ret_src) if ret_src is not None else pd.Series(pd.NaT, index=idx, dtype="datetime64[ns]")
    out["Injury_Date"] = inj
    out["Return_Date"] = ret
    from_dates = (ret - inj).dt.days.astype("float64")
    recovery = numeric("Recovery_Duration_Days")
    recovery = recovery.where(recovery.notna(), from_dates)
    out["Recovery_Duration_Days"] = recovery.where(recovery >= 0)

    # Season: use the dataset's season; otherwise derive from the injury date (July start).
    season = clean_text(source("Season"), "Unknown", idx)
    if (season == "Unknown").all() and inj.notna().any():
        labels = pd.Series("Unknown", index=idx, dtype=object)
        ok = inj.notna()
        start = inj.dt.year - (inj.dt.month < 7).astype("float64")
        labels[ok] = [f"{int(y)}/{(int(y) + 1) % 100:02d}" for y in start[ok]]
        season = labels
    out["Season"] = season
    out["Injury_Month"] = inj.dt.month
    out["Injury_Month_Name"] = inj.dt.month_name()
    out["Injury_Year"] = inj.dt.year

    # Performance.
    exclude_perf = []
    pre_cols = hint_columns(raw, ["beforeinjury", "preinjury"], ["rating", "performance"])
    post_cols = hint_columns(raw, ["afterinjury", "postinjury"], ["rating", "performance"])
    pre = numeric("Pre_Injury_Performance")
    post = numeric("Post_Injury_Performance")
    pre = pre.where(pre.notna(), mean_of_columns(raw, pre_cols))
    post = post.where(post.notna(), mean_of_columns(raw, post_cols))
    delta = post - pre
    delta = delta.where(delta.notna(), numeric("Performance_Delta"))
    out["Pre_Injury_Performance"] = pre
    out["Post_Injury_Performance"] = post
    out["Performance_Delta"] = delta
    out["Post_Pre_Change_%"] = (delta / pre * 100).where(pre.abs() > 0)
    outcome = pd.Series(
        np.select([delta > 0.05, delta < -0.05, delta.notna()], ["Improved", "Declined", "Little / no change"], default=""),
        index=idx, dtype=object,
    )
    out["Performance_Outcome"] = outcome.replace("", np.nan)

    # Team results during absence.
    result_cols = hint_columns(raw, ["missedmatch"], ["result"])
    gd_cols = hint_columns(raw, ["missedmatch"], ["gd", "goaldifference"])
    wins_d, points_d, matches_d = result_summary(raw, result_cols)
    if not result_cols:
        matches_d = count_of_columns(raw, gd_cols)

    wins = numeric("Team_Wins_During_Absence")
    points = numeric("Team_Points_During_Absence")
    matches = numeric("Matches_Missed_Count")
    gd = numeric("Team_Avg_Goal_Difference")
    wins = wins.where(wins.notna(), wins_d)
    points = points.where(points.notna(), points_d)
    matches = matches.where(matches.notna(), matches_d).where(lambda s: s >= 0)
    gd = gd.where(gd.notna(), mean_of_columns(raw, gd_cols))

    out["Matches_Missed_Count"] = matches
    out["Team_Wins_During_Absence"] = wins
    out["Team_Points_During_Absence"] = points
    out["Team_Avg_Goal_Difference"] = gd
    win_pct = (wins / matches * 100).where(matches > 0)
    out["Team_Win_Pct"] = win_pct.where((win_pct >= 0) & (win_pct <= 100))
    out["Points_Per_Missed_Match"] = (points / matches).where(matches > 0)

    return out


def read_csv_bytes(file_bytes):
    last = None
    for enc in ("utf-8-sig", "latin-1"):
        for kwargs in ({"low_memory": False}, {"sep": None, "engine": "python"}):
            try:
                return pd.read_csv(BytesIO(file_bytes), encoding=enc, na_values=NA_TOKENS, **kwargs), None
            except UnicodeDecodeError as exc:
                last = exc
                break
            except (pd.errors.ParserError, pd.errors.EmptyDataError, ValueError) as exc:
                last = exc
                continue
    return None, f"Could not read the CSV ({last})."


@st.cache_data(show_spinner=False)
def load_dataset(file_bytes):
    raw, err = read_csv_bytes(file_bytes)
    if err:
        return None, err
    prepared = prepare_data(raw)
    if prepared is None or prepared.empty:
        return None, "The CSV contains no usable rows."
    return prepared, None


def find_default_csv_bytes():
    try:
        base = Path(__file__).resolve().parent
    except NameError:
        base = Path(".")
    candidates = [base / DEFAULT_CSV_NAME] + sorted(base.glob("*.csv"))
    for p in candidates:
        try:
            if p.is_file():
                return p.read_bytes()
        except OSError:
            continue
    return None


# ============================================================
# UI helpers
# ============================================================
def metric_card(label, value, help_text=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{html.escape(str(label))}</div>
            <div class="metric-value">{html.escape(str(value))}</div>
            <div class="metric-help">{html.escape(str(help_text))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style(fig, height=430):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        margin=dict(l=10, r=10, t=55, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(3,18,12,0.72)",
        font=dict(family="DM Sans, sans-serif", color="#E8FFF1"),
        title_font=dict(family="Space Grotesk, sans-serif", size=17, color="#F4FFF8"),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#C7E2D3")),
        hoverlabel=dict(
            bgcolor="#0A2A1B",
            bordercolor="#39FF88",
            font=dict(color="#FFFFFF")
        ),
        xaxis=dict(
            gridcolor="rgba(57,255,136,0.09)",
            zerolinecolor="rgba(57,255,136,0.16)",
            linecolor="rgba(57,255,136,0.16)"
        ),
        yaxis=dict(
            gridcolor="rgba(57,255,136,0.09)",
            zerolinecolor="rgba(57,255,136,0.16)",
            linecolor="rgba(57,255,136,0.16)"
        )
    )
    return fig


def safe_plot(builder, key, message=NO_DATA):
    """Build and render a Plotly figure; show a friendly message instead of raising."""
    try:
        fig = builder()
        if fig is None:
            st.info(message)
            return False
        st.plotly_chart(fig, key=key)
        return True
    except Exception:
        logger.exception("Chart '%s' could not be drawn", key)
        st.info(message)
        return False


def numeric_frame(df, cols):
    data = {c: safe_numeric(df[c]) for c in cols if c in df.columns}
    if not data:
        return pd.DataFrame()
    return pd.DataFrame(data).dropna(axis=1, how="all")


def available_numeric(df, cols):
    nf = numeric_frame(df, cols)
    return [c for c in nf.columns if nf[c].count() >= MIN_OBS and nf[c].nunique() >= 2]


def valid_pairs(df, x, y, extra=()):
    if df is None or df.empty or x == y or x not in df.columns or y not in df.columns:
        return pd.DataFrame()
    cols = []
    for c in [x, y, *extra]:
        if c in df.columns and c not in cols:
            cols.append(c)
    d = df[cols].copy()
    d[x] = safe_numeric(d[x])
    d[y] = safe_numeric(d[y])
    return d.dropna(subset=[x, y])


def group_summary(df, group_col, value_col, min_n):
    if df is None or df.empty or group_col not in df.columns or value_col not in df.columns:
        return pd.DataFrame()
    d = pd.DataFrame({"Group": df[group_col].astype(str), "Value": safe_numeric(df[value_col])}).dropna()
    d = d[~d["Group"].isin(UNKNOWN_LABELS)]
    if d.empty:
        return pd.DataFrame()
    g = d.groupby("Group")["Value"].agg(["count", "mean", "median"]).reset_index()
    g.columns = [group_col, "Records", "Mean", "Median"]
    return g[g["Records"] >= min_n]


def bar_counts(df, col, title, top=None, horizontal=True, sort_index=False):
    if df is None or df.empty or col not in df.columns:
        return None
    counts = df[col].dropna().astype(str)
    counts = counts[~counts.isin(UNKNOWN_LABELS)].value_counts()
    if counts.empty:
        return None
    if sort_index:
        counts = counts.sort_index()
    elif top:
        counts = counts.head(top)
    cdf = counts.rename_axis("Label").reset_index(name="Count")
    if horizontal:
        fig = px.bar(cdf.sort_values("Count"), x="Count", y="Label", orientation="h", title=title)
        fig.update_layout(yaxis_title="", xaxis_title="Injury records")
    else:
        fig = px.bar(cdf, x="Label", y="Count", title=title)
        fig.update_xaxes(type="category")
        fig.update_layout(xaxis_title="", yaxis_title="Injury records")
    return style(fig)


def add_regression_line(fig, res, name="Least-squares line"):
    xa = res["x"]
    x_line = np.linspace(float(xa.min()), float(xa.max()), 100)
    fig.add_trace(go.Scatter(x=x_line, y=res["slope"] * x_line + res["intercept"],
                             mode="lines", name=name, line=dict(width=3)))
    return fig


def equation_text(res):
    sign = "+" if res["intercept"] >= 0 else "−"
    return f"ŷ = {res['slope']:.4f}x {sign} {abs(res['intercept']):.3f}"


def relationship_panel(df, x, y, key, detailed=False):
    """Scatter + least-squares line + statistics for two numeric variables. Never raises."""
    d = valid_pairs(df, x, y, HOVER_COLS)
    res = safe_regression(d[x], d[y]) if not d.empty else None
    if res is None:
        st.info(NO_DATA)
        return None
    xl, yl = label_of(x), label_of(y)

    if detailed:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            metric_card("Slope m", f"{res['slope']:.4f}", "Change in Y per +1 X")
        with c2:
            metric_card("Intercept c", f"{res['intercept']:.3f}", "Estimated Y at X = 0")
        with c3:
            metric_card("Correlation r", f"{res['r']:.3f}", "Direction + strength")
        with c4:
            metric_card("R²", f"{res['r2']:.3f}", f"n = {res['n']}")
        st.markdown(f'<div class="formula">{equation_text(res)}   (y = mx + c)</div>', unsafe_allow_html=True)
    else:
        st.write(f"**Pearson r = {res['r']:.3f}**, R² = {res['r2']:.3f}, n = {res['n']} valid pairs. "
                 f"Line: `{equation_text(res)}`")

    def build():
        hover = [c for c in HOVER_COLS if c in d.columns]
        fig = px.scatter(d, x=x, y=y, hover_data=hover, opacity=0.7,
                         labels={x: xl, y: yl}, title=f"{yl} vs {xl}")
        add_regression_line(fig, res)
        return style(fig, 480)

    safe_plot(build, key=f"{key}_scatter")
    st.markdown(f'<div class="note">{html.escape(interpret(res, xl, yl))}</div>', unsafe_allow_html=True)
    if res["n"] < 10:
        st.caption("Small sample: treat this result with caution.")

    if detailed:
        st.markdown("#### Example model predictions")
        table = d[[c for c in [x, y, "Player_Name", "Injury_Family"] if c in d.columns]].copy()
        table["Predicted"] = res["slope"] * table[x] + res["intercept"]
        table["Residual"] = table[y] - table["Predicted"]
        st.dataframe(table.head(20).round(3))
    return res


# ============================================================
# Header
# ============================================================
st.markdown(
    """
    <div class="hero">
        <h1>⚽ FootLens</h1>
        <p>Football Injury Intelligence &amp; Analytics — descriptive statistics, probability,
        correlation, regression, performance comparison and evidence-based conclusions.</p>
        <div style="margin-top:.9rem; display:inline-flex; gap:.55rem; align-items:center;
                    padding:.42rem .75rem; border-radius:999px;
                    background:rgba(57,255,136,.08); border:1px solid rgba(57,255,136,.20);
                    color:#B7FF3C; font-size:.78rem; font-weight:700;">
            <span class="football-accent">⚽</span> MATCH-DAY ANALYTICS MODE
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# Sidebar: data source + filters
# ============================================================
st.sidebar.markdown("## ⚽ FootLens")
st.sidebar.caption("Football Injury Analytics — mathematical analysis, visualisation and evidence-based interpretation.")

uploaded = st.sidebar.file_uploader(
    "Upload  File",
    type=["csv"],
    help="Upload footlens_cleaned_injuries.csv, or keep the CSV in the same folder as app.py.",
)

file_bytes = uploaded.getvalue() if uploaded is not None else find_default_csv_bytes()
if file_bytes is None:
    st.info("Upload the FootLens CSV from the sidebar to begin.")
    st.stop()

data, load_error = load_dataset(file_bytes)
if load_error or data is None:
    st.error(load_error or "The dataset could not be loaded.")
    st.stop()

st.sidebar.markdown("---")
st.sidebar.markdown("### Filters")


def multiselect_filter(label, col):
    options = sorted(data[col].dropna().astype(str).unique().tolist())
    return st.sidebar.multiselect(label, options, default=options)


sel_seasons = multiselect_filter("Season", "Season")
sel_clubs = multiselect_filter("Club", "Club_Name")
sel_positions = multiselect_filter("Position", "Position_Readable")
sel_injuries = multiselect_filter("Injury type", "Injury_Family")

age_valid = data["Age"].dropna()
if age_valid.empty:
    age_range = None
else:
    a_min, a_max = int(np.floor(age_valid.min())), int(np.ceil(age_valid.max()))
    age_range = (a_min, a_max) if a_min == a_max else st.sidebar.slider("Age range", a_min, a_max, (a_min, a_max))

rec_valid = data["Recovery_Duration_Days"].dropna()
if rec_valid.empty:
    rec_range = None
else:
    r_min, r_max = int(np.floor(rec_valid.min())), int(np.ceil(rec_valid.max()))
    rec_range = (r_min, r_max) if r_min == r_max else st.sidebar.slider(
        "Recovery duration (days)", r_min, r_max, (r_min, r_max))

mask = (
    data["Season"].isin(sel_seasons)
    & data["Club_Name"].isin(sel_clubs)
    & data["Position_Readable"].isin(sel_positions)
    & data["Injury_Family"].isin(sel_injuries)
)
if age_range is not None:
    mask &= data["Age"].isna() | data["Age"].between(age_range[0], age_range[1])
if rec_range is not None:
    mask &= data["Recovery_Duration_Days"].isna() | data["Recovery_Duration_Days"].between(rec_range[0], rec_range[1])
filtered = data.loc[mask].copy()

st.sidebar.markdown("---")
st.sidebar.markdown("### Dataset")
st.sidebar.write(f"Rows loaded: **{len(data):,}**")
st.sidebar.write(f"Rows after filters: **{len(filtered):,}**")

if filtered.empty:
    st.warning("No records match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

# ============================================================
# KPI row
# ============================================================
k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    metric_card("Injury records", f"{len(filtered):,}", "Filtered observations")
with k2:
    metric_card("Players", f"{filtered['Player_Name'].nunique():,}", "Unique players")
with k3:
    metric_card("Mean recovery", fmt(safe_numeric(filtered["Recovery_Duration_Days"]).mean(), ".1f", " d"),
                "Average recovery duration")
with k4:
    metric_card("Mean performance Δ", fmt(safe_numeric(filtered["Performance_Delta"]).mean(), ".2f", signed=True),
                "Post − pre injury rating")
with k5:
    metric_card("Matches missed", fmt(safe_numeric(filtered["Matches_Missed_Count"]).mean(), ".2f"),
                "Mean matches missed")

st.markdown(
    '<div class="note">Performance Δ = Post-Injury Performance − Pre-Injury Performance. '
    'Positive values indicate improvement; negative values indicate decline.</div>',
    unsafe_allow_html=True,
)

tabs = st.tabs(["Overview", "Descriptive Statistics", "Probability", "Relationships",
                "Regression", "Performance", "Data & Method", "Conclusions"])

# ============================================================
# 1. Overview
# ============================================================
with tabs[0]:
    st.markdown('<div class="section-title">Where and when do injuries occur?</div>', unsafe_allow_html=True)

    st.markdown('<div class="rq-title">RQ1 · Which clubs have the highest number of recorded injury incidents?</div>',
                unsafe_allow_html=True)
    safe_plot(lambda: bar_counts(filtered, "Club_Name", "Top 15 clubs by recorded injuries", top=15), "rq1")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown('<div class="rq-title">RQ2 · How does the number of recorded injuries change across seasons?</div>',
                    unsafe_allow_html=True)
        safe_plot(lambda: bar_counts(filtered, "Season", "Recorded injuries per season",
                                     horizontal=False, sort_index=True), "rq2")
    with col_b:
        st.markdown('<div class="rq-title">RQ4 · Which months show the highest frequency of recorded injuries?</div>',
                    unsafe_allow_html=True)

        def month_fig():
            months = filtered["Injury_Month"].dropna()
            if months.empty:
                return None
            counts = months.astype(int).value_counts().reindex(range(1, 13), fill_value=0)
            mdf = pd.DataFrame({"Month": [calendar.month_abbr[m] for m in counts.index], "Count": counts.to_numpy()})
            fig = px.bar(mdf, x="Month", y="Count", title="Recorded injuries by month of injury")
            fig.update_layout(xaxis_title="", yaxis_title="Injury records")
            return style(fig)

        safe_plot(month_fig, "rq4")

    col_c, col_d = st.columns(2)
    with col_c:
        safe_plot(lambda: bar_counts(filtered, "Injury_Family", "Injury frequency by type"), "ov_injury")
    with col_d:
        safe_plot(lambda: bar_counts(filtered, "Position_Readable", "Most represented positions", top=10), "ov_pos")

# ============================================================
# 2. Descriptive statistics
# ============================================================
with tabs[1]:
    st.markdown('<div class="section-title">Descriptive statistics</div>', unsafe_allow_html=True)
    st.write("Count, mean, standard deviation, minimum, quartiles and maximum for the main numerical variables "
             "(valid values only).")

    desc_cols = ["Age", "FIFA_Rating", "Recovery_Duration_Days", "Pre_Injury_Performance",
                 "Post_Injury_Performance", "Performance_Delta", "Matches_Missed_Count",
                 "Team_Points_During_Absence", "Team_Avg_Goal_Difference"]
    nf = numeric_frame(filtered, desc_cols)
    if nf.empty:
        st.info(NO_DATA)
    else:
        desc = nf.describe().T
        desc = desc.rename(columns={"count": "Count", "mean": "Mean", "std": "Std. Dev.", "min": "Minimum",
                                    "25%": "Q1", "50%": "Median", "75%": "Q3", "max": "Maximum"})
        desc.index = [label_of(c) for c in desc.index]
        st.dataframe(desc.round(3))

    st.markdown('<div class="rq-title">RQ3 · Which injury types are associated with the longest recovery periods?</div>',
                unsafe_allow_html=True)
    min_rec = st.slider("Minimum records per injury type", 1, 20, MIN_GROUP, key="min_rec_n")
    rec_summary = group_summary(filtered, "Injury_Family", "Recovery_Duration_Days", min_rec)

    def rec_fig():
        if rec_summary.empty:
            return None
        fig = px.bar(rec_summary.sort_values("Mean"), x="Mean", y="Injury_Family", orientation="h",
                     hover_data=["Records", "Median"], title="Mean recovery duration by injury type")
        fig.update_layout(yaxis_title="", xaxis_title="Mean recovery (days)")
        return style(fig, 480)

    safe_plot(rec_fig, "rq3")
    if not rec_summary.empty:
        st.dataframe(rec_summary.sort_values("Mean", ascending=False).round(2))

    def box_fig():
        d = pd.DataFrame({"Injury_Family": filtered["Injury_Family"],
                          "Recovery": safe_numeric(filtered["Recovery_Duration_Days"])}).dropna()
        d = d[~d["Injury_Family"].isin(UNKNOWN_LABELS)]
        if d.empty:
            return None
        fig = px.box(d, x="Injury_Family", y="Recovery", points="outliers", title="Recovery duration by injury type")
        fig.update_layout(xaxis_title="", yaxis_title="Recovery (days)")
        return style(fig, 480)

    safe_plot(box_fig, "desc_box")

    def hist_fig():
        v = safe_numeric(filtered["Recovery_Duration_Days"]).dropna()
        if v.empty:
            return None
        fig = px.histogram(v.to_frame("Recovery"), x="Recovery", nbins=30,
                           marginal="box" if len(v) >= 2 else None, title="Distribution of recovery duration")
        fig.update_layout(xaxis_title="Recovery (days)")
        return style(fig)

    safe_plot(hist_fig, "desc_hist")

# ============================================================
# 3. Probability
# ============================================================
with tabs[2]:
    st.markdown('<div class="section-title">Probability analysis</div>', unsafe_allow_html=True)
    st.write("Empirical probability is estimated from observed frequencies:")
    st.markdown('<div class="formula">P(event) = favourable observations ÷ total observations</div>',
                unsafe_allow_html=True)

    total_n = len(filtered)
    fam_counts = filtered["Injury_Family"].value_counts()
    pos_counts = filtered["Position_Readable"].value_counts()
    rec_all = safe_numeric(filtered["Recovery_Duration_Days"]).dropna()
    median_rec = rec_all.median() if not rec_all.empty else np.nan

    p1, p2, p3 = st.columns(3)
    with p1:
        if not fam_counts.empty:
            metric_card(f"P({fam_counts.index[0]})", f"{fam_counts.iloc[0] / total_n:.1%}",
                        f"{int(fam_counts.iloc[0])} / {total_n}")
    with p2:
        if not pos_counts.empty:
            metric_card(f"P({pos_counts.index[0]})", f"{pos_counts.iloc[0] / total_n:.1%}",
                        f"{int(pos_counts.iloc[0])} / {total_n}")
    with p3:
        if pd.notna(median_rec):
            p_long = float((rec_all > median_rec).mean())
            metric_card("P(recovery > median)", f"{p_long:.1%}", f"Median = {median_rec:.0f} days")
        else:
            metric_card("P(recovery > median)", "N/A", "Recovery duration unavailable")

    st.markdown("#### Conditional probability: long recovery by injury type")
    if pd.notna(median_rec):
        def prob_fig():
            d = pd.DataFrame({"Injury_Family": filtered["Injury_Family"],
                              "Recovery": safe_numeric(filtered["Recovery_Duration_Days"])}).dropna()
            d = d[~d["Injury_Family"].isin(UNKNOWN_LABELS)]
            if d.empty:
                return None
            d["Long"] = d["Recovery"] > median_rec
            g = d.groupby("Injury_Family")["Long"].agg(["mean", "size"]).reset_index()
            g = g[g["size"] >= MIN_GROUP].sort_values("mean", ascending=False)
            if g.empty:
                return None
            g["Probability"] = g["mean"] * 100
            fig = px.bar(g, x="Injury_Family", y="Probability", hover_data=["size"],
                         text=g["Probability"].round(1).astype(str) + "%",
                         title=f"P(recovery > {median_rec:.0f} days | injury type), types with ≥ {MIN_GROUP} records")
            fig.update_layout(xaxis_title="", yaxis_title="Probability (%)")
            return style(fig, 440)

        safe_plot(prob_fig, "prob_family")
    else:
        st.info(NO_DATA)

    st.markdown('<div class="formula">P(A | B) = P(A ∩ B) ÷ P(B)</div>', unsafe_allow_html=True)

    st.markdown("#### Conditional probability: performance decline given recovery length")
    pdf = pd.DataFrame({"Recovery": safe_numeric(filtered["Recovery_Duration_Days"]),
                        "Outcome": filtered["Performance_Outcome"]}).dropna()
    if len(pdf) >= MIN_OBS and pd.notna(median_rec):
        pdf["Group"] = np.where(pdf["Recovery"] > median_rec, "Long recovery (> median)", "Short recovery (≤ median)")
        table = pdf.groupby("Group")["Outcome"].agg(
            Records="size", Declined=lambda s: int((s == "Declined").sum())).reset_index()
        table["P(Declined | group)"] = (table["Declined"] / table["Records"]).map(lambda v: f"{v:.1%}")
        st.dataframe(table, hide_index=True)
    else:
        st.info(NO_DATA)

# ============================================================
# 4. Relationships
# ============================================================
with tabs[3]:
    st.markdown('<div class="section-title">Relationships between variables</div>', unsafe_allow_html=True)

    corr_df = numeric_frame(filtered, NUMERIC_VARS)
    keep = [c for c in corr_df.columns if corr_df[c].count() >= MIN_OBS and corr_df[c].nunique() >= 2]

    def corr_fig():
        if len(keep) < 2:
            return None
        corr = corr_df[keep].corr(method="pearson")
        if corr.isna().all().all():
            return None
        corr.index = [label_of(c) for c in corr.index]
        corr.columns = [label_of(c) for c in corr.columns]
        fig = px.imshow(corr, text_auto=".2f", aspect="auto", title="Pearson correlation matrix (numeric variables)",
                        color_continuous_scale="RdBu_r", zmin=-1, zmax=1)
        return style(fig, 650)

    safe_plot(corr_fig, "corr_matrix", "Not enough numerical variation is available for a correlation matrix.")
    st.markdown('<div class="formula">r = cov(X, Y) ÷ (σₓ σᵧ)</div>', unsafe_allow_html=True)
    st.caption("Correlation measures linear association between numeric variables only; it does not show causation.")

    st.markdown('<div class="rq-title">RQ5 · Is player age associated with recovery duration?</div>', unsafe_allow_html=True)
    relationship_panel(filtered, "Age", "Recovery_Duration_Days", "rq5")

    st.markdown('<div class="rq-title">RQ8 · Is the number of matches missed associated with team points earned during the '
                "player's absence?</div>", unsafe_allow_html=True)
    relationship_panel(filtered, "Matches_Missed_Count", "Team_Points_During_Absence", "rq8")

    st.markdown('<div class="rq-title">RQ9 · Is team win percentage associated with average goal difference during '
                "recorded absences?</div>", unsafe_allow_html=True)
    relationship_panel(filtered, "Team_Win_Pct", "Team_Avg_Goal_Difference", "rq9")

    st.markdown('<div class="rq-title">RQ10 · Is recovery duration associated with post-injury performance change?</div>',
                unsafe_allow_html=True)
    relationship_panel(filtered, "Recovery_Duration_Days", "Performance_Delta", "rq10")

    st.markdown('<div class="section-title">Explore any two variables</div>', unsafe_allow_html=True)
    options = available_numeric(filtered, NUMERIC_VARS)
    if len(options) < 2:
        st.info(NO_DATA)
    else:
        ex1, ex2 = st.columns(2)
        with ex1:
            x_var = st.selectbox("X variable", options, format_func=label_of, key="explore_x")
        with ex2:
            y_var = st.selectbox("Y variable", options, index=min(1, len(options) - 1),
                                 format_func=label_of, key="explore_y")
        if x_var == y_var:
            st.info("Choose two different variables.")
        else:
            relationship_panel(filtered, x_var, y_var, "explore")

# ============================================================
# 5. Regression
# ============================================================
with tabs[4]:
    st.markdown('<div class="section-title">Least-squares linear regression</div>', unsafe_allow_html=True)
    st.write("The model estimates a straight-line relationship between two numerical variables. "
             "It describes association, not causation.")
    reg_options = available_numeric(filtered, NUMERIC_VARS)
    if len(reg_options) < 2:
        st.info(NO_DATA)
    else:
        g1, g2 = st.columns(2)
        with g1:
            rx = st.selectbox("Predictor X", reg_options, format_func=label_of, key="reg_x")
        with g2:
            default_y = reg_options.index("Performance_Delta") if "Performance_Delta" in reg_options else min(1, len(reg_options) - 1)
            ry = st.selectbox("Response Y", reg_options, index=default_y, format_func=label_of, key="reg_y")
        if rx == ry:
            st.info("Choose two different variables.")
        else:
            reg_res = relationship_panel(filtered, rx, ry, "reg", detailed=True)
            if reg_res is None:
                st.warning("Regression cannot be calculated for the selected variables with the current filters.")
            else:
                st.markdown(
                    '<div class="note">R² is the proportion of variation in Y explained by the linear model within this '
                    'dataset. A low R² means X explains little of the variation in Y through a straight-line relationship.</div>',
                    unsafe_allow_html=True,
                )

# ============================================================
# 6. Performance
# ============================================================
with tabs[5]:
    st.markdown('<div class="section-title">Before vs after injury performance</div>', unsafe_allow_html=True)
    st.markdown('<div class="rq-title">RQ6 · How does player performance change between the pre-injury and post-injury '
                "periods?</div>", unsafe_allow_html=True)

    perf = filtered.copy()
    perf["Pre_Injury_Performance"] = safe_numeric(perf["Pre_Injury_Performance"])
    perf["Post_Injury_Performance"] = safe_numeric(perf["Post_Injury_Performance"])
    perf["Performance_Delta"] = safe_numeric(perf["Performance_Delta"])
    perf = perf.dropna(subset=["Pre_Injury_Performance", "Post_Injury_Performance"])

    if perf.empty:
        st.warning("No complete pre/post performance records are available under these filters.")
    else:
        delta = perf["Performance_Delta"].dropna()
        ci_low, ci_high = confidence_interval_mean(delta)
        q1, q2, q3, q4 = st.columns(4)
        with q1:
            metric_card("Pre-injury mean", fmt(perf["Pre_Injury_Performance"].mean()), "Player rating")
        with q2:
            metric_card("Post-injury mean", fmt(perf["Post_Injury_Performance"].mean()), "Player rating")
        with q3:
            metric_card("Mean change", fmt(delta.mean(), ".2f", signed=True), "Post − pre")
        with q4:
            ci_text = "N/A" if pd.isna(ci_low) or pd.isna(ci_high) else f"[{ci_low:.2f}, {ci_high:.2f}]"
            metric_card("95% CI for Δ", ci_text, "Approximate interval")

        def box_perf():
            long = perf[["Pre_Injury_Performance", "Post_Injury_Performance"]].rename(
                columns={"Pre_Injury_Performance": "Before injury", "Post_Injury_Performance": "After injury"}
            ).melt(var_name="Stage", value_name="Performance").dropna()
            if long.empty:
                return None
            fig = px.box(long, x="Stage", y="Performance", points=False, title="Performance rating distribution")
            return style(fig, 420)

        def paired_fig():
            d = perf[["Pre_Injury_Performance", "Post_Injury_Performance", "Player_Name", "Injury_Family"]].dropna()
            if d.empty:
                return None
            fig = px.scatter(d, x="Pre_Injury_Performance", y="Post_Injury_Performance",
                             hover_data=["Player_Name", "Injury_Family"], opacity=0.7,
                             labels={"Pre_Injury_Performance": "Pre-injury performance",
                                     "Post_Injury_Performance": "Post-injury performance"},
                             title="Post vs pre performance (points above the line improved)")
            lo = float(min(d["Pre_Injury_Performance"].min(), d["Post_Injury_Performance"].min()))
            hi = float(max(d["Pre_Injury_Performance"].max(), d["Post_Injury_Performance"].max()))
            fig.add_trace(go.Scatter(x=[lo, hi], y=[lo, hi], mode="lines", name="No change (y = x)",
                                     line=dict(dash="dash", width=2)))
            return style(fig, 420)

        pc1, pc2 = st.columns(2)
        with pc1:
            safe_plot(box_perf, "perf_box")
        with pc2:
            safe_plot(paired_fig, "perf_paired")

        def pie_fig():
            oc = perf["Performance_Outcome"].dropna().value_counts().rename_axis("Outcome").reset_index(name="Count")
            if oc.empty:
                return None
            fig = px.pie(oc, names="Outcome", values="Count", hole=0.55, title="Post-injury performance outcome")
            return style(fig, 420)

        safe_plot(pie_fig, "perf_pie")

    st.markdown('<div class="rq-title">RQ7 · Which injury types are associated with the greatest post-injury performance '
                "decline?</div>", unsafe_allow_html=True)
    min_perf = st.slider("Minimum records per injury type", 1, 20, MIN_GROUP, key="min_perf_n")
    inj_perf = group_summary(filtered, "Injury_Family", "Performance_Delta", min_perf)

    def inj_perf_fig():
        if inj_perf.empty:
            return None
        fig = px.bar(inj_perf.sort_values("Mean"), x="Mean", y="Injury_Family", orientation="h",
                     hover_data=["Records", "Median"], title="Mean performance change by injury type")
        fig.add_vline(x=0, line_dash="dash")
        fig.update_layout(yaxis_title="", xaxis_title="Mean performance Δ (negative = decline)")
        return style(fig, 480)

    safe_plot(inj_perf_fig, "rq7")
    if not inj_perf.empty:
        st.dataframe(inj_perf.sort_values("Mean").round(3), hide_index=True)

    st.markdown("#### Performance change by position")
    pos_perf = group_summary(filtered, "Position_Readable", "Performance_Delta", 1)

    def pos_perf_fig():
        if pos_perf.empty:
            return None
        fig = px.bar(pos_perf.sort_values("Mean"), x="Mean", y="Position_Readable", orientation="h",
                     hover_data=["Records", "Median"], title="Mean performance change by position")
        fig.add_vline(x=0, line_dash="dash")
        fig.update_layout(yaxis_title="", xaxis_title="Mean performance Δ")
        return style(fig, 480)

    safe_plot(pos_perf_fig, "perf_pos")

# ============================================================
# 7. Data & Method
# ============================================================
with tabs[6]:
    st.markdown('<div class="section-title">Dataset and methodology</div>', unsafe_allow_html=True)
    season_list = ", ".join(sorted(s for s in data["Season"].dropna().astype(str).unique() if s != "Unknown")) or "not recorded"
    st.write(
        f"The dataset contains **{len(data):,} injury records**, "
        f"**{data['Player_Name'].nunique():,} unique players**, "
        f"**{data['Club_Name'].nunique():,} clubs**, and seasons **{season_list}**."
    )

    st.markdown("#### Variables used")
    variable_rows = [
        ("Recovery_Duration_Days", "Days between injury and return (recorded duration, or return date − injury date)."),
        ("Pre_Injury_Performance", "Player rating before injury (mean of valid pre-injury ratings)."),
        ("Post_Injury_Performance", "Player rating after injury (mean of valid post-injury ratings)."),
        ("Performance_Delta", "Post-injury performance − pre-injury performance."),
        ("Matches_Missed_Count", "Number of team matches recorded during the injury absence."),
        ("Team_Wins_During_Absence", "Team wins in those matches."),
        ("Team_Points_During_Absence", "Team points in those matches (win = 3, draw = 1, loss = 0)."),
        ("Team_Win_Pct", "Team wins ÷ matches missed × 100."),
        ("Team_Avg_Goal_Difference", "Mean goal difference across the recorded matches."),
        ("FIFA_Rating", "Player FIFA rating."),
        ("Age", "Player age in the record."),
    ]
    availability = []
    for col, meaning in variable_rows:
        valid_n = int(safe_numeric(filtered[col]).notna().sum()) if col in filtered.columns else 0
        availability.append({"Variable": label_of(col), "Meaning": meaning, "Valid records": valid_n,
                             "Valid %": round(valid_n / len(filtered) * 100, 1)})
    st.dataframe(pd.DataFrame(availability), hide_index=True)
    st.caption("Values that are not recorded in the source data remain missing and are excluded from calculations, "
               "never replaced by zero.")

    st.markdown("#### Mathematical methods")
    methods = pd.DataFrame({
        "Method": ["Mean / median / standard deviation", "Quartiles and IQR", "Empirical probability",
                   "Conditional probability", "Pearson correlation", "Least-squares linear regression",
                   "Coefficient of determination (R²)", "Approximate 95% confidence interval"],
        "Purpose": ["Describe centre and spread.", "Describe the middle 50% and potential outliers.",
                    "Estimate likelihood from observed frequencies.", "Compare likelihood within a subgroup.",
                    "Measure direction and strength of linear association (valid pairs only, n ≥ 3, non-zero variance).",
                    "Model a linear relationship y = mx + c between numerical variables.",
                    "Measure variance explained by the linear model.",
                    "Estimate a plausible interval for the mean change (mean ± 1.96 × SE)."],
    })
    st.dataframe(methods, hide_index=True)

    st.markdown("#### Missing-data profile (filtered data)")
    missing = filtered.isna().sum().sort_values(ascending=False).reset_index()
    missing.columns = ["Column", "Missing"]
    missing["Missing %"] = missing["Missing"] / len(filtered) * 100
    missing = missing[missing["Missing"] > 0].round(2)
    if missing.empty:
        st.write("No missing values in the filtered data.")
    else:
        st.dataframe(missing, hide_index=True, height=320)

    st.markdown("#### Filtered data preview")
    st.dataframe(filtered.head(100), height=350)
    st.download_button("Download filtered dataset", data=filtered.to_csv(index=False).encode("utf-8"),
                       file_name="footlens_filtered_data.csv", mime="text/csv")

# ============================================================
# 8. Conclusions
# ============================================================
with tabs[7]:
    st.markdown('<div class="section-title">Evidence-based conclusions (research questions)</div>',
                unsafe_allow_html=True)
    st.caption("All statements below are recalculated from the currently filtered data.")


    def top_category(df, col):
        if col not in df.columns:
            return None
        c = df[col].dropna().astype(str)
        c = c[~c.isin(UNKNOWN_LABELS)].value_counts()
        return (c.index[0], int(c.iloc[0])) if len(c) else None


    def relation_line(tag, x, y):
        d = valid_pairs(filtered, x, y)
        res = safe_regression(d[x], d[y]) if not d.empty else None
        if res is None:
            return f"**{tag}:** not enough valid paired data to calculate a correlation."
        direction = "positive" if res["r"] > 0 else "negative"
        word = strength_word(res["r"])
        if word == "negligible":
            return (f"**{tag}:** r = {res['r']:.3f} (n = {res['n']}) — a negligible linear association "
                    f"between {label_of(x).lower()} and {label_of(y).lower()}; R² = {res['r2']:.3f}.")
        return (f"**{tag}:** r = {res['r']:.3f} (n = {res['n']}) — a {word} {direction} linear association "
                f"between {label_of(x).lower()} and {label_of(y).lower()}; R² = {res['r2']:.3f}.")


    lines = []
    club = top_category(filtered, "Club_Name")
    lines.append(f"**RQ1 – Clubs:** {club[0]} has the most recorded injuries ({club[1]} records)."
                 if club else "**RQ1 – Clubs:** club information is not available.")

    season_counts = filtered["Season"].astype(str)
    season_counts = season_counts[season_counts != "Unknown"].value_counts().sort_index()
    if len(season_counts):
        parts = ", ".join(f"{k}: {v}" for k, v in season_counts.items())
        lines.append(f"**RQ2 – Seasons:** recorded injuries per season — {parts}.")
    else:
        lines.append("**RQ2 – Seasons:** season information is not available.")

    rec_sum = group_summary(filtered, "Injury_Family", "Recovery_Duration_Days", MIN_GROUP)
    if not rec_sum.empty:
        row = rec_sum.sort_values("Mean", ascending=False).iloc[0]
        lines.append(f"**RQ3 – Recovery by injury:** among types with at least {MIN_GROUP} records, "
                     f"{row['Injury_Family']} has the longest mean recovery ({row['Mean']:.1f} days, "
                     f"n = {int(row['Records'])}).")
    else:
        lines.append("**RQ3 – Recovery by injury:** not enough valid data.")

    months = filtered["Injury_Month"].dropna()
    if not months.empty:
        mc = months.astype(int).value_counts()
        lines.append(f"**RQ4 – Months:** {calendar.month_name[int(mc.index[0])]} has the most recorded injuries "
                     f"({int(mc.iloc[0])} records).")
    else:
        lines.append("**RQ4 – Months:** injury dates are not available.")

    lines.append(relation_line("RQ5 – Age and recovery", "Age", "Recovery_Duration_Days"))

    pre_post = filtered.dropna(subset=["Performance_Delta"])
    if not pre_post.empty:
        d_vals = safe_numeric(pre_post["Performance_Delta"]).dropna()
        lo, hi = confidence_interval_mean(d_vals)
        ci_txt = "" if pd.isna(lo) else f" (approximate 95% CI [{lo:.2f}, {hi:.2f}])"
        lines.append(f"**RQ6 – Performance change:** the mean post − pre change is {d_vals.mean():+.2f} rating "
                     f"points{ci_txt}, n = {len(d_vals)}.")
    else:
        lines.append("**RQ6 – Performance change:** not enough valid pre/post data.")

    inj_delta = group_summary(filtered, "Injury_Family", "Performance_Delta", MIN_GROUP)
    if not inj_delta.empty:
        row = inj_delta.sort_values("Mean").iloc[0]
        lines.append(f"**RQ7 – Performance decline by injury:** among types with at least {MIN_GROUP} records, "
                     f"{row['Injury_Family']} has the lowest mean performance change ({row['Mean']:+.2f}, "
                     f"n = {int(row['Records'])}).")
    else:
        lines.append("**RQ7 – Performance decline by injury:** not enough valid data.")

    lines.append(relation_line("RQ8 – Matches missed and team points", "Matches_Missed_Count", "Team_Points_During_Absence"))
    lines.append(relation_line("RQ9 – Win percentage and goal difference", "Team_Win_Pct", "Team_Avg_Goal_Difference"))
    lines.append(relation_line("RQ10 – Recovery and performance change", "Recovery_Duration_Days", "Performance_Delta"))

    for line in lines:
        st.markdown(line)

    st.markdown(
        """
        <div class="note">
        <b>Limitations:</b> these results describe associations in the supplied dataset and do not prove that an injury
        type, age, rating or recovery duration causes a particular outcome. Small groups, missing records and outliers can
        strongly influence r and R². Check the sample size n before interpreting any result.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="note">
        For the written report: quote the numerical value, explain what it means in a football context, then discuss
        a limitation or alternative explanation, without claiming causation from correlation.
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown("---")
st.caption("FootLens • Football Injury Intelligence & Analytics • Mathematics for AI-II")
