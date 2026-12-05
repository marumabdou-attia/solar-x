import csv
import random
import time

import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from sklearn.tree import DecisionTreeClassifier

APP_NAME = "SOLAR X"
TAGLINE = "SOLAR CAR INTELLIGENCE"

st.set_page_config(page_title=APP_NAME, page_icon="☀", layout="wide")

MODE_CHAR = {0: "M", 1: "S", 2: "C"}
MODE_NAME = {0: "MOVE", 1: "SEEK SUN", 2: "CHARGE"}
LIGHT_TOLERANCE = 40

# Theme (follows the Streamlit theme: menu > Settings > Theme)
try:
    DARK = st.context.theme.type == "dark"
except Exception:
    DARK = True
C = (
    dict(bg1="#0b1020", bg2="#16204a", card="#151d36", line="#2a3558", mute="#9aa6c8", a1="#fbbf24", a2="#fb923c",
         glow="rgba(251,191,36,.22)", sq="rgba(251,191,36,.45)", sqbg="rgba(251,191,36,.07)", road="#2b3350")
    if DARK else
    dict(bg1="#fff6e0", bg2="#ffffff", card="#ffffff", line="#f1dba6", mute="#6b7280", a1="#f59e0b", a2="#ea580c",
         glow="rgba(245,158,11,.25)", sq="rgba(245,158,11,.5)", sqbg="rgba(245,158,11,.08)", road="#4b5563")
)
PAL = [C["a1"], C["a2"], "#38bdf8", "#34d399"]
MODE_COLORS = {"MOVE": C["a2"], "SEEK SUN": C["a1"], "CHARGE": "#38bdf8"}
MODE_LEVEL = {"MOVE": 0, "SEEK SUN": 1, "CHARGE": 2}

CSS_T = """<style>
.stApp{background:radial-gradient(ellipse at 50% 115%,__bg2__ 0%,__bg1__ 65%);}
header[data-testid="stHeader"]{background:transparent;}
[data-testid="stSidebar"]{border-right:1px solid __line__;}
.block-container{position:relative;z-index:2;padding-top:2rem;}
[data-testid="stMetric"]{background:__card__;border:1px solid __line__;border-radius:16px;padding:14px 18px;box-shadow:0 6px 22px __glow__;}
[data-testid="stMetricValue"]{color:__a2__;font-weight:800;}
.hero-title{font-size:3.2rem;font-weight:900;letter-spacing:.35em;background:linear-gradient(90deg,__a2__,__a1__,__a2__);-webkit-background-clip:text;background-clip:text;color:transparent;line-height:1.1;}
.hero-sub{color:__mute__;letter-spacing:.45em;font-size:.85rem;margin-top:.3rem;margin-bottom:1rem;}
.badge-label{color:__mute__;font-size:.85rem;letter-spacing:.08em;text-transform:uppercase;margin-bottom:.35rem;}
.badge{padding:.9rem 1rem;border-radius:14px;font-weight:900;letter-spacing:.2em;text-align:center;border:1px solid;background:__card__;}
.b-move{color:__a2__;border-color:__a2__;box-shadow:0 0 20px __glow__;}
.b-seek{color:__a1__;border-color:__a1__;box-shadow:0 0 20px __glow__;}
.b-charge{color:#38bdf8;border-color:#38bdf8;box-shadow:0 0 20px rgba(56,189,248,.3);}
.sq{position:fixed;bottom:-80px;border:1px solid __sq__;background:__sqbg__;pointer-events:none;z-index:1;animation-name:rise;animation-timing-function:linear;animation-iteration-count:infinite;}
@keyframes rise{0%{transform:translateY(0) rotate(0deg);opacity:0;}10%{opacity:.9;}85%{opacity:.5;}100%{transform:translateY(-125vh) rotate(200deg);opacity:0;}}
.waves{position:fixed;left:0;bottom:0;width:200%;height:150px;display:flex;pointer-events:none;z-index:0;animation:drift 22s linear infinite;}
.waves.w2{height:110px;opacity:.7;animation-duration:14s;animation-direction:reverse;}
.waves svg{width:50%;height:100%;}
@keyframes drift{to{transform:translateX(-50%);}}
.pill{display:inline-block;padding:.45rem 1.3rem;border-radius:999px;border:1px solid __line__;background:__card__;letter-spacing:.3em;font-size:.72rem;font-weight:700;color:__mute__;box-shadow:0 6px 20px __glow__;}
.icons{display:flex;gap:18px;justify-content:center;margin:1.4rem 0;}
.icon{width:64px;height:64px;border-radius:18px;background:__card__;border:1px solid __line__;display:flex;align-items:center;justify-content:center;font-size:1.7rem;box-shadow:0 8px 22px __glow__;animation:bob 3s ease-in-out infinite;}
.icon:nth-child(2){animation-delay:.4s;}
.icon:nth-child(3){animation-delay:.8s;}
@keyframes bob{50%{transform:translateY(-8px);}}
.land{text-align:center;padding-top:3vh;}
.land-title{font-size:3.6rem;font-weight:900;line-height:1.1;margin:.4rem 0;}
.land-title b{background:linear-gradient(90deg,__a2__,__a1__);-webkit-background-clip:text;background-clip:text;color:transparent;}
.land-sub{color:__mute__;max-width:560px;margin:0 auto 1.6rem auto;}
button[kind="primary"],[data-testid="stBaseButton-primary"]{background:linear-gradient(90deg,__a2__,__a1__)!important;border:none!important;border-radius:999px!important;padding:.6rem 1.4rem!important;box-shadow:0 8px 24px __glow__;}
button[kind="primary"] p,[data-testid="stBaseButton-primary"] p{color:#1a1205!important;font-weight:800;}
.intro{position:fixed;inset:0;z-index:999999;background:radial-gradient(ellipse at 50% 100%,__bg2__,__bg1__);overflow:hidden;}
.intro-title{position:absolute;top:20%;width:100%;text-align:center;font-size:3.2rem;font-weight:900;letter-spacing:.4em;color:__a1__;}
.intro-sun{position:absolute;top:7%;right:10%;width:90px;height:90px;border-radius:50%;background:radial-gradient(circle,__a1__,__a2__);box-shadow:0 0 80px 30px __glow__;animation:pulse 2s ease-in-out infinite;}
@keyframes pulse{50%{transform:scale(1.12);}}
.intro-road{position:absolute;left:0;right:0;top:62%;height:90px;background:__road__;border-top:3px solid __a1__;}
.intro-road::after{content:"";position:absolute;left:0;right:0;top:42px;height:6px;background:repeating-linear-gradient(90deg,#fde68a 0 40px,transparent 40px 80px);animation:dash .45s linear infinite;}
@keyframes dash{to{background-position:-80px 0;}}
.intro-car{position:absolute;top:calc(62% - 82px);left:-260px;animation:drive 3.3s ease-in-out forwards;}
@keyframes drive{to{left:105%;}}
.wheel{transform-box:fill-box;transform-origin:center;animation:spin .4s linear infinite;}
@keyframes spin{to{transform:rotate(360deg);}}
.intro-strip{position:absolute;left:22%;right:22%;bottom:14%;height:6px;border-radius:6px;background:__line__;}
.intro-strip i{display:block;height:100%;width:0;border-radius:6px;background:linear-gradient(90deg,__a1__,__a2__);animation:fill 3.3s ease-in-out forwards;}
@keyframes fill{to{width:100%;}}
.intro-text{position:absolute;left:0;right:0;bottom:8%;text-align:center;color:__mute__;letter-spacing:.3em;font-size:.8rem;}
</style>"""

WAVE = ('<svg viewBox="0 0 1200 120" preserveAspectRatio="none"><path d="M0 60 C150 0 300 120 450 60 S750 0 900 60 S1050 120 1200 60 V120 H0Z" fill="__a1__" opacity=".14"/></svg>')
WAVES = ('<div class="waves">' + WAVE * 2 + '</div><div class="waves w2">' + WAVE * 2 + '</div>')

CAR = ('<svg viewBox="0 0 240 92" width="240">'
       '<ellipse cx="120" cy="86" rx="100" ry="4" fill="rgba(0,0,0,.3)"/>'
       '<path d="M62 36 L84 14 L204 14 L218 36 Z" fill="#1e3a8a" stroke="#fbbf24" stroke-width="1.5"/>'
       '<path d="M92 14 L84 36 M122 14 L116 36 M152 14 L150 36 M182 14 L184 36 M70 25 H211" stroke="#60a5fa" stroke-width="1"/>'
       '<path d="M90 36 V46 M190 36 V46" stroke="#9ca3af" stroke-width="3"/>'
       '<path d="M8 68 C20 54 60 46 100 44 L170 44 C205 46 228 56 234 68 Z" fill="__a2__"/>'
       '<path d="M104 44 L120 30 L156 30 L170 44 Z" fill="#7dd3fc" opacity=".9"/>'
       '<g class="wheel"><circle cx="55" cy="70" r="14" fill="#111827" stroke="#9ca3af" stroke-width="3"/><path d="M55 58 V82 M43 70 H67" stroke="#9ca3af" stroke-width="2"/></g>'
       '<g class="wheel"><circle cx="190" cy="70" r="14" fill="#111827" stroke="#9ca3af" stroke-width="3"/><path d="M190 58 V82 M178 70 H202" stroke="#9ca3af" stroke-width="2"/></g>'
       '</svg>')

INTRO_HTML = ('<div class="intro"><div class="intro-sun"></div><div class="intro-title">' + APP_NAME + '</div>'
              '<div class="intro-road"></div><div class="intro-car">' + CAR + '</div>'
              '<div class="intro-strip"><i></i></div><div class="intro-text">STARTING ENGINE</div></div>')


def themed_css(text):
    for k, val in C.items():
        text = text.replace(f"__{k}__", val)
    return text


def squares_html(n=30):
    rnd = random.Random(7)  # fixed seed so the pattern is stable
    out = []
    for _ in range(n):
        size = rnd.randint(14, 70)
        out.append(
            f'<div class="sq" style="left:{rnd.randint(0, 97)}%;width:{size}px;height:{size}px;'
            f'animation-duration:{rnd.randint(12, 32)}s;animation-delay:-{rnd.randint(0, 30)}s"></div>'
        )
    return "".join(out)


def themed(fig, h=300):
    """Make a Plotly figure match the current theme."""
    fig.update_layout(
        template="plotly_dark" if DARK else "plotly_white",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=45, b=10), height=h, legend_title_text="",
    )
    return fig


def cm_fig(cm, labels, title):
    fig = px.imshow(cm, x=labels, y=labels, text_auto=True, color_continuous_scale="YlOrBr",
                    labels=dict(x="Predicted", y="Actual"), title=title)
    fig.update_coloraxes(showscale=False)
    return themed(fig, 320)


BG = themed_css(CSS_T + WAVES) + squares_html()
st.session_state.setdefault("page", "landing")

# Landing page
if st.session_state.page == "landing":
    st.markdown(BG, unsafe_allow_html=True)
    st.markdown(
        '<div class="land"><span class="pill">SOLAR INTELLIGENCE PLATFORM</span>'
        '<div class="icons"><div class="icon">🔋</div><div class="icon">☀️</div><div class="icon">🍃</div></div>'
        '<div class="land-title">Drive on Sun.<br><b>Decide with AI.</b></div>'
        '<div class="land-sub">Turn your solar car\'s sensor readings into smart driving decisions and early fault warnings.</div></div>',
        unsafe_allow_html=True,
    )
    _, mid, _ = st.columns([2, 1.2, 2])
    if mid.button("Get Started  →", type="primary", use_container_width=True):
        st.session_state.page = "transition"
        st.rerun()
    st.stop()

# Full-screen intro, then the dashboard
if st.session_state.page == "transition":
    st.markdown(themed_css(CSS_T + INTRO_HTML), unsafe_allow_html=True)
    time.sleep(3.6)
    st.session_state.page = "dash"
    st.rerun()

st.markdown(
    BG + f'<div class="hero"><div class="hero-title">{APP_NAME}</div><div class="hero-sub">{TAGLINE}</div></div>',
    unsafe_allow_html=True,
)

# Sidebar settings
if st.sidebar.button("Back to start"):
    st.session_state.page = "landing"
    st.rerun()
st.sidebar.header("Arduino")
port_setting = st.sidebar.text_input("Port (Auto = detect by itself)", "Auto")
paused = st.sidebar.toggle("Pause", value=False)
refresh = st.sidebar.slider("Refresh speed (seconds per reading)", 0.1, 2.0, 0.6, 0.1)
st.sidebar.header("Battery")
V_EMPTY = st.sidebar.number_input("Empty voltage (V)", 2.5, 4.0, 3.3, 0.1)
V_FULL = st.sidebar.number_input("Full voltage (V)", 3.5, 5.0, 4.2, 0.1)
st.sidebar.header("Display")
WINDOW = st.sidebar.slider("Regression window (last N readings)", 5, 100, 30)
chart_points = st.sidebar.slider("Points shown in charts", 20, 500, 120)

if st.sidebar.button("Reset history"):
    st.session_state.rows = []
    st.session_state.gen = None
    st.session_state.last = None

for key in ("rows", "gen", "last"):
    if key not in st.session_state:
        st.session_state[key] = [] if key == "rows" else None


# Algorithms
def predict_remaining(times, volts):
    """Linear Regression: v = slope*t + intercept -> time when v reaches V_EMPTY."""
    if len(times) < 5:
        return None
    t = np.array(times[-WINDOW:])
    v = np.array(volts[-WINDOW:])
    slope, intercept = np.polyfit(t, v, 1)
    if slope >= 0:
        return None  # voltage not dropping (charging)
    t_empty = (V_EMPTY - intercept) / slope
    return max(t_empty - t[-1], 0)


@st.cache_resource
def build_tree():
    """Decision Tree. Features: [voltage, average light]. Labels: 0 move, 1 seek, 2 charge.
    Replace this table with your own logged data later."""
    X = [
        [4.1, 700], [4.0, 300], [3.9, 800], [3.8, 200],
        [3.7, 700], [3.6, 800], [3.6, 150], [3.5, 100],
        [3.4, 800], [3.4, 600], [3.4, 100], [3.3, 900],
    ]
    y = [0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 1, 2]
    tree = DecisionTreeClassifier(max_depth=3, random_state=0)
    tree.fit(X, y)
    return tree


# Arduino connection
def find_port():
    """Look for an Arduino-like USB serial device."""
    try:
        from serial.tools import list_ports
    except Exception:
        return None
    keys = ("arduino", "ch340", "usb serial", "usb-serial", "ftdi", "cp210")
    for p in list_ports.comports():
        text = f"{p.description} {p.manufacturer or ''}".lower()
        if any(k in text for k in keys):
            return p.device
    return None


@st.cache_resource
def open_serial(port_name):
    import serial
    ser = serial.Serial(port_name, 9600, timeout=6)
    time.sleep(2)  # let the Arduino reset
    return ser


def read_arduino(ser):
    line = ser.readline().decode(errors="ignore").strip()
    parts = line.split(",")
    if len(parts) != 4:
        return None
    try:
        return float(parts[0]), float(parts[1]), int(parts[2]), int(parts[3])
    except ValueError:
        return None


def read_sample(last_mode):
    """Built-in sample readings used when no board is plugged in."""
    s = st.session_state.gen
    if s is None:
        s = {"t": 0.0, "v": 4.1, "sun": 0.0}
        st.session_state.gen = s
    s["t"] += 5
    s["sun"] = max(-1.0, min(1.0, s["sun"] + random.uniform(-0.3, 0.3)))
    base = 550 + 250 * np.sin(s["t"] / 300)
    left = int(max(0, base * (1 + s["sun"] * 0.3) + random.uniform(-20, 20)))
    right = int(max(0, base * (1 - s["sun"] * 0.3) + random.uniform(-20, 20)))
    drain = 0.012 if last_mode == 0 else 0.002
    gain = 0.00001 * (left + right) / 2
    s["v"] = max(3.0, min(4.2, s["v"] - drain + gain))
    if last_mode == 1:
        s["sun"] *= 0.5
    time.sleep(refresh)
    return s["t"], round(s["v"], 2), left, right


# Extra sidebar settings
st.sidebar.header("Smart features")
SMOOTH = st.sidebar.slider("Smoothing (EMA)", 0.05, 1.0, 0.3, 0.05)
Z_LIMIT = st.sidebar.slider("Anomaly sensitivity (z-score)", 1.5, 4.0, 2.5, 0.1)

# Extra algorithms
FEATURES = ["voltage", "light"]
DEFAULT_TRAIN = pd.DataFrame({
    "voltage": [4.1, 4.0, 3.9, 3.8, 3.7, 3.6, 3.6, 3.5, 3.4, 3.4, 3.4, 3.3],
    "light":   [700, 300, 800, 200, 700, 800, 150, 100, 800, 600, 100, 900],
    "mode":    [0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 1, 2],
})


def ema(vals, a):
    """Exponential moving average: smooths noisy sensor readings."""
    out = []
    for x in vals:
        out.append(x if not out else a * x + (1 - a) * out[-1])
    return out


def slope_of(times, volts):
    if len(times) < 5:
        return None
    return np.polyfit(times[-WINDOW:], volts[-WINDOW:], 1)[0]  # volts per second


def find_anomalies(times, volts, z):
    """Z-score on the voltage change rate: flags sudden drops/jumps (loose wire, motor stall...)."""
    if len(volts) < 10:
        return []
    dv = np.diff(volts) / np.maximum(np.diff(times), 1e-9)
    if dv.std() == 0:
        return []
    zs = (dv - dv.mean()) / dv.std()
    return [i + 1 for i, s in enumerate(zs) if abs(s) > z]


def tracking_score(df):
    """Percent of readings where the car faced the sun."""
    if df.empty:
        return None
    return 100 * (abs(df["left"] - df["right"]) <= LIGHT_TOLERANCE).mean()


def light_trend(df):
    """Is the light getting stronger or weaker? (slope of average light)"""
    if len(df) < 5:
        return "collecting..."
    d = df.tail(WINDOW)
    s = np.polyfit(d["time"], (d["left"] + d["right"]) / 2, 1)[0]
    return "Getting brighter" if s > 0.05 else "Getting darker" if s < -0.05 else "Stable"


def fit_tree(df):
    return DecisionTreeClassifier(max_depth=3, random_state=0).fit(df[FEATURES].values, df["mode"].astype(int))



# SVM (fault detection) + KNN (weather recognition)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import confusion_matrix


def balance_of(left, right):
    """min/max of the two light sensors: ~1 = balanced, ~0 = one sensor dead/blocked."""
    hi = max(left, right)
    return 1.0 if hi == 0 else min(left, right) / hi


@st.cache_resource
def build_ml():
    """Generated training data (replace with real logs later).
    Classes overlap and ~5% of labels are noisy, like real sensor data, so accuracy is not 100%.
    Scaling is needed for SVM and KNN."""
    rng = np.random.default_rng(3)

    def flip(y, frac=0.05):
        y = y.copy()
        idx = rng.choice(len(y), max(1, int(len(y) * frac)), replace=False)
        y[idx] = 1 - y[idx] if y.dtype.kind in "iu" else y[idx]
        return y

    # SVM: features [voltage change, average light, sensor balance]; label 0 = OK, 1 = FAULT
    n, m = 100, 40
    ok = np.c_[rng.normal(-0.012, 0.035, n), rng.uniform(150, 900, n), rng.uniform(0.35, 1.0, n)]
    f1 = np.c_[rng.uniform(-0.55, -0.06, m // 3), rng.uniform(150, 900, m // 3), rng.uniform(0.35, 1.0, m // 3)]  # voltage drop
    f2 = np.c_[rng.normal(-0.012, 0.035, m // 3), rng.uniform(150, 900, m // 3), rng.uniform(0.0, 0.45, m // 3)]   # sensor dead
    f3 = np.c_[rng.uniform(0.05, 0.5, m - 2 * (m // 3)), rng.uniform(150, 900, m - 2 * (m // 3)), rng.uniform(0.35, 1.0, m - 2 * (m // 3))]  # jump
    Xf = np.vstack([ok, f1, f2, f3])
    yf = np.array([0] * n + [1] * m)
    yf = flip(yf)
    fault_df = pd.DataFrame(Xf, columns=["volt_change", "avg_light", "balance"]).assign(fault=yf).round(3)
    # KNN: features [average light, light change per reading]; label = weather
    k = 30
    parts = {
        "Sunny":         np.c_[rng.uniform(450, 950, k), rng.normal(0, 25, k)],
        "Cloudy":        np.c_[rng.uniform(200, 560, k), rng.normal(0, 25, k)],
        "Sunset":        np.c_[rng.uniform(30, 320, k), rng.uniform(-60, 0, k)],
        "Passing cloud": np.c_[rng.uniform(80, 450, k), rng.uniform(-250, -35, k)],
    }
    Xw = np.vstack(list(parts.values()))
    yw = np.repeat(list(parts.keys()), k)
    names = list(parts.keys())
    for i in rng.choice(len(yw), 6, replace=False):  # label noise: a few mislabelled examples
        yw[i] = rng.choice([x for x in names if x != yw[i]])
    weather_df = pd.DataFrame(Xw, columns=["avg_light", "light_change"]).assign(weather=yw).round(1)

    svm = make_pipeline(StandardScaler(), SVC(kernel="rbf", C=5, gamma="scale"))
    knn = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5))
    a, b, c, d = train_test_split(Xf, yf, test_size=0.25, stratify=yf, random_state=0)
    svm.fit(a, c)
    acc_svm = svm.score(b, d)
    cm_svm = confusion_matrix(d, svm.predict(b))
    a, b, c, d = train_test_split(Xw, yw, test_size=0.25, stratify=yw, random_state=0)
    knn.fit(a, c)
    acc_knn = knn.score(b, d)
    knn_labels = sorted(set(yw))
    cm_knn = confusion_matrix(d, knn.predict(b), labels=knn_labels)
    return svm, knn, acc_svm, acc_knn, fault_df, weather_df, cm_svm, cm_knn, knn_labels


svm_model, knn_model, acc_svm, acc_knn, fault_df, weather_df, cm_svm, cm_knn, knn_labels = build_ml()

# Layout: tabs
t_live, t_batt, t_sun, t_ai, t_ml, t_data = st.tabs(["Live", "Battery", "Sun & Light", "AI Brain", "Fault & Weather", "Data"])

with t_ai:
    from sklearn.tree import export_text
    st.subheader("Training table (edit it and the tree retrains)")
    train_df = st.data_editor(
        DEFAULT_TRAIN, num_rows="dynamic", key="train", width="stretch",
        column_config={"mode": st.column_config.NumberColumn("mode (0 move, 1 seek, 2 charge)", min_value=0, max_value=2, step=1)},
    ).dropna()
    tree = fit_tree(train_df) if len(train_df) >= 3 else build_tree()
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Tree rules")
        st.code(export_text(tree, feature_names=FEATURES))
    with c2:
        st.subheader("Feature importance")
        st.bar_chart(pd.Series(tree.feature_importances_, index=FEATURES))
    import matplotlib.pyplot as plt
    from sklearn.tree import plot_tree
    st.subheader("Decision tree")
    fig, ax = plt.subplots(figsize=(9, 4))
    plot_tree(tree, feature_names=FEATURES, class_names=[MODE_NAME[int(c)] for c in tree.classes_], filled=True, rounded=True, fontsize=8, ax=ax)
    fig.patch.set_facecolor(C["card"])
    for ann in ax.texts:
        if getattr(ann, "arrow_patch", None) is not None:
            ann.arrow_patch.set_edgecolor(C["mute"])
    st.pyplot(fig)
    plt.close(fig)
    st.subheader("What-if simulator")
    w1, w2 = st.columns(2)
    sim_v = w1.slider("Voltage (V)", 3.0, 4.2, 3.7, 0.05, key="sim_v")
    sim_l = w2.slider("Average light", 0, 1023, 500, key="sim_l")
    probs = tree.predict_proba([[sim_v, sim_l]])[0]
    best = int(tree.classes_[int(np.argmax(probs))])
    st.success(f"The car would: {MODE_NAME[best]}")
    st.dataframe(pd.DataFrame({"mode": [MODE_NAME[int(c)] for c in tree.classes_], "probability": probs.round(2)}), hide_index=True)

with t_live:
    status_box = st.empty()
    alert_box = st.empty()
    row1 = st.columns(4)
    row2 = st.columns(3)
    m_volt, m_pct, m_rem, m_mode = (c.empty() for c in row1)
    m_left, m_right, m_dir = (c.empty() for c in row2)
    battery_bar = st.empty()
    chart_cols = st.columns(2)
    voltage_chart = chart_cols[0].empty()
    light_chart = chart_cols[1].empty()
    timeline_ph = st.empty()

with t_batt:
    bm = st.columns(4)
    b_rate, b_rem, b_eta, b_anom = (c.empty() for c in bm)
    batt_chart = st.empty()
    anom_table = st.expander("Detected anomalies", expanded=False).empty()
    hist_ph = st.empty()

with t_sun:
    sm = st.columns(3)
    s_score, s_trend, s_best = (c.empty() for c in sm)
    diff_chart = st.empty()
    sc1, sc2 = st.columns(2)
    donut_ph = sc1.empty()
    scat_ph = sc2.empty()

with t_data:
    st.download_button("Download history (CSV)", pd.DataFrame(st.session_state.rows).to_csv(index=False), "history.csv")
    mode_chart = st.empty()
    heat_ph = st.empty()
    table_ph = st.empty()

with t_ml:
    st.subheader("SVM: fault detection  |  KNN: weather recognition")
    a1, a2 = st.columns(2)
    a1.metric("SVM test accuracy", f"{acc_svm * 100:.0f}%")
    a2.metric("KNN test accuracy", f"{acc_knn * 100:.0f}%")
    lv = st.columns(3)
    ml_fault, ml_weather, ml_faults = (c.empty() for c in lv)
    with st.expander("Training data"):
        st.write("Fault data (fault: 0 = OK, 1 = FAULT)")
        st.dataframe(fault_df, width="stretch")
        st.write("Weather data")
        st.dataframe(weather_df, width="stretch")
    p1, p2 = st.columns(2)
    fig = px.scatter(fault_df, x="volt_change", y="balance", color=fault_df["fault"].map({0: "OK", 1: "Fault"}),
                     color_discrete_map={"OK": C["a1"], "Fault": C["a2"]}, title="SVM data: OK vs fault")
    p1.plotly_chart(themed(fig), key="svm_scatter", use_container_width=True)
    fig = px.scatter(weather_df, x="avg_light", y="light_change", color="weather", color_discrete_sequence=PAL, title="KNN data: weather classes")
    p2.plotly_chart(themed(fig), key="knn_scatter", use_container_width=True)
    q1, q2 = st.columns(2)
    q1.plotly_chart(cm_fig(cm_svm, ["OK", "Fault"], "SVM confusion matrix"), key="cm_svm", use_container_width=True)
    q2.plotly_chart(cm_fig(cm_knn, knn_labels, "KNN confusion matrix"), key="cm_knn", use_container_width=True)

# Connect to the board if there is one
ser = None
note = "No board detected"
port_used = find_port() if port_setting.strip().lower() == "auto" else port_setting.strip()
if port_used:
    try:
        ser = open_serial(port_used)
    except Exception:
        note = f"Could not open {port_used} (close the Serial Monitor?)"
if ser is None:
    note += " - showing sample data"

csv_file = open("data.csv", "a", newline="") if ser else None
writer = csv.writer(csv_file) if csv_file else None

last_mode = 2
times = [r["time"] for r in st.session_state.rows]
volts = [r["voltage"] for r in st.session_state.rows]
peak_light, peak_time = 0, None
fault_count = 0
it = 0

# Main loop
while True:
    if paused and st.session_state.last is not None:
        reading, fresh = st.session_state.last, False
        status_box.info("Paused")
    else:
        reading = read_arduino(ser) if ser else read_sample(last_mode)
        fresh = True
        if reading is None:
            status_box.warning("Waiting for data from the car...")
            continue
        st.session_state.last = reading
        status_box.success(f"Connected - {port_used}" if ser else "Monitoring active")

    t, v, left, right = reading
    fresh_sample = fresh and ser is None
    if fresh_sample and random.random() < 0.03:
        v = max(3.0, round(v - 0.4, 2))  # demo only: simulated fault (sudden voltage drop)
    avg_light = (left + right) / 2
    rows_now = st.session_state.rows
    prev = rows_now[-1] if (fresh and rows_now) else (rows_now[-2] if len(rows_now) >= 2 else None)
    dv = v - prev["voltage"] if prev else 0.0
    rate = avg_light - (prev["left"] + prev["right"]) / 2 if prev else 0.0
    bal = balance_of(left, right)
    is_fault = int(svm_model.predict([[dv, avg_light, bal]])[0]) == 1      # SVM
    weather = str(knn_model.predict([[avg_light, rate]])[0])               # KNN
    mode = int(tree.predict([[v, avg_light]])[0])                          # Decision Tree
    if is_fault or (weather == "Passing cloud" and mode == 1):
        mode = 2  # fault: stop. passing cloud: do not waste energy seeking the sun, wait.
    last_mode = mode
    if fresh and is_fault:
        fault_count += 1

    if fresh:
        times.append(t)
        volts.append(v)
        if ser:
            ser.write(MODE_CHAR[mode].encode())
        if writer:
            writer.writerow([t, v, left, right, mode])
            csv_file.flush()

    remaining = predict_remaining(times, volts)
    pct = max(0.0, min(1.0, (v - V_EMPTY) / (V_FULL - V_EMPTY)))
    diff = left - right
    if abs(diff) <= LIGHT_TOLERANCE:
        sun_dir = "Facing the sun"
    else:
        sun_dir = "Sun on the LEFT" if diff > 0 else "Sun on the RIGHT"
    if fresh:
        st.session_state.rows.append({
            "time": t, "voltage": v, "left": left, "right": right,
            "mode": MODE_NAME[mode], "battery_pct": round(pct * 100),
        })
        if avg_light > peak_light:
            peak_light, peak_time = avg_light, t
    df = pd.DataFrame(st.session_state.rows)

    # Live tab
    m_volt.metric("Battery voltage (V)", f"{v:.2f}")
    m_pct.metric("Battery level", f"{pct * 100:.0f}%")
    m_rem.metric("Remaining (min)", f"{remaining / 60:.1f}" if remaining else "collecting...")
    cls = {0: "b-move", 1: "b-seek", 2: "b-charge"}[mode]
    m_mode.markdown(f'<div class="badge-label">Car mode</div><div class="badge {cls}">{MODE_NAME[mode]}</div>', unsafe_allow_html=True)
    m_left.metric("Light left", left)
    m_right.metric("Light right", right)
    m_dir.metric("Sun direction", sun_dir)
    battery_bar.progress(pct, text=f"Battery {pct * 100:.0f}%")
    if pct < 0.2:
        alert_box.error("Battery low: the car should charge.")
    elif avg_light < 150:
        alert_box.warning("Light is weak: little charging available.")
    else:
        alert_box.empty()
    if is_fault:
        alert_box.error("Fault detected by SVM: the car stops.")
    ml_fault.metric("SVM status", "FAULT" if is_fault else "Normal")
    ml_weather.metric("KNN weather", weather)
    ml_faults.metric("Faults detected", fault_count)
    recent = df.tail(chart_points)
    voltage_chart.line_chart(recent.set_index("time")[["voltage"]], color=[C["a2"]])
    light_chart.line_chart(recent.set_index("time")[["left", "right"]], color=[C["a2"], C["mute"]])

    # Battery tab
    slope = slope_of(times, volts)
    b_rate.metric("Net rate (mV/min)", f"{slope * 60000:+.1f}" if slope is not None else "collecting...")
    b_rem.metric("Time to empty (min)", f"{remaining / 60:.1f}" if remaining else "-")
    eta = (V_FULL - v) / slope if slope and slope > 0 else None
    b_eta.metric("Time to full (min)", f"{eta / 60:.1f}" if eta else "-")
    anoms = find_anomalies(times, volts, Z_LIMIT)
    b_anom.metric("Anomalies (z-score)", len(anoms))
    trend = [np.nan] * len(volts)
    if len(volts) >= 5:
        a, b = np.polyfit(times[-WINDOW:], volts[-WINDOW:], 1)
        for i in range(max(0, len(volts) - WINDOW), len(volts)):
            trend[i] = a * times[i] + b
    bdf = pd.DataFrame({"time": times, "Measured": volts, "Smoothed": ema(volts, SMOOTH), "Regression": trend})
    batt_chart.line_chart(bdf.tail(chart_points).set_index("time"), color=[C["a2"], C["a1"], C["mute"]])
    anom_table.dataframe(df.iloc[anoms] if anoms else pd.DataFrame({"info": ["No anomalies"]}), width="stretch")

    # Sun & Light tab
    sc = tracking_score(df)
    s_score.metric("Sun tracking score", f"{sc:.0f}%" if sc is not None else "-")
    s_trend.metric("Light trend", light_trend(df))
    s_best.metric("Brightest moment (s)", f"{peak_time:.0f}" if peak_time is not None else "-")
    ddf = pd.DataFrame({"time": df["time"], "Left - Right": df["left"] - df["right"], "+tolerance": LIGHT_TOLERANCE, "-tolerance": -LIGHT_TOLERANCE})
    diff_chart.line_chart(ddf.tail(chart_points).set_index("time"), color=[C["a2"], C["mute"], C["mute"]])

    # Extra charts
    it += 1
    tdf = df.tail(chart_points).assign(level=lambda d: d["mode"].map(MODE_LEVEL))
    fig = px.line(tdf, x="time", y="level", line_shape="hv", title="Car mode over time", color_discrete_sequence=[C["a2"]])
    fig.update_yaxes(tickvals=[0, 1, 2], ticktext=["MOVE", "SEEK SUN", "CHARGE"], title="")
    timeline_ph.plotly_chart(themed(fig, 240), key=f"tl{it}", use_container_width=True)
    if len(volts) > 3:
        fig = px.histogram(x=np.diff(volts), nbins=20, title="Voltage change per reading", color_discrete_sequence=[C["a2"]])
        hist_ph.plotly_chart(themed(fig, 260), key=f"hi{it}", use_container_width=True)
    fig = px.pie(values=[sc, 100 - sc], names=["Facing the sun", "Turning"], hole=0.6, title="Sun tracking", color_discrete_sequence=[C["a1"], C["line"]])
    donut_ph.plotly_chart(themed(fig), key=f"do{it}", use_container_width=True)
    sdf = df.tail(300).assign(light=(df["left"] + df["right"]) / 2)
    fig = px.scatter(sdf, x="light", y="voltage", color="mode", color_discrete_map=MODE_COLORS, title="Light vs voltage")
    scat_ph.plotly_chart(themed(fig), key=f"sc{it}", use_container_width=True)
    if len(df) > 5:
        fig = px.imshow(df[["voltage", "left", "right", "battery_pct"]].corr(), text_auto=".2f", color_continuous_scale="YlOrBr", title="Correlation between readings")
        heat_ph.plotly_chart(themed(fig, 340), key=f"he{it}", use_container_width=True)

    # Data tab
    mode_chart.bar_chart(df["mode"].value_counts(), color=C["a2"])
    table_ph.dataframe(df.tail(20).iloc[::-1], width="stretch")

    if not fresh:
        st.stop()  # paused: keep the last frame until Pause is turned off
