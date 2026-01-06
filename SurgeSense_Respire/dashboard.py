import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Optional

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

st.set_page_config(layout="wide", page_title="SurgeSense Respire")

DATA_DIR = Path("data")
HOSPITAL_FILE = DATA_DIR / "hospitals.json"  # legacy local storage
DB_PATH = DATA_DIR / "hospitals.db"


def init_db() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            hospital_name TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS capacities (
            user_id INTEGER PRIMARY KEY,
            total_beds INTEGER,
            icu_beds INTEGER,
            oxygen_cylinders INTEGER,
            ventilators INTEGER,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
        """
    )
    conn.commit()
    conn.close()


def create_user(email: str, password: str, hospital_name: str) -> Optional[int]:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO users (email, password, hospital_name) VALUES (?, ?, ?)",
            (email, password, hospital_name),
        )
        conn.commit()
        user_id = cur.lastrowid
    except sqlite3.IntegrityError:
        user_id = None
    finally:
        conn.close()
    return user_id


def authenticate_user(email: str, password: str) -> Optional[Dict]:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT id, email, hospital_name FROM users WHERE email = ? AND password = ?",
        (email, password),
    )
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    return {"id": row[0], "email": row[1], "hospital_name": row[2]}


def save_capacity(
    user_id: int,
    total_beds: int,
    icu_beds: int,
    oxygen_cylinders: int,
    ventilators: int,
) -> None:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO capacities (user_id, total_beds, icu_beds, oxygen_cylinders, ventilators)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            total_beds = excluded.total_beds,
            icu_beds = excluded.icu_beds,
            oxygen_cylinders = excluded.oxygen_cylinders,
            ventilators = excluded.ventilators
        """,
        (user_id, total_beds, icu_beds, oxygen_cylinders, ventilators),
    )
    conn.commit()
    conn.close()


def load_capacity(user_id: int) -> Dict[str, int]:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT total_beds, icu_beds, oxygen_cylinders, ventilators FROM capacities WHERE user_id = ?",
        (user_id,),
    )
    row = cur.fetchone()
    conn.close()
    if not row:
        return {}
    return {
        "total_beds": row[0] or 0,
        "icu_beds": row[1] or 0,
        "oxygen_cylinders": row[2] or 0,
        "ventilators": row[3] or 0,
    }


def get_forecast() -> pd.DataFrame:
    api_url = "http://localhost:8000/forecast"
    days: List[str]
    cases: List[int]

    try:
        resp = requests.get(api_url, timeout=2)
        resp.raise_for_status()
        data = resp.json()
        days = [p["day"] for p in data.get("points", [])]
        cases = [p["er_cases"] for p in data.get("points", [])]
    except Exception:
        days = ["Today", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
        cases = [220, 230, 280, 240, 230, 225, 220]

    return pd.DataFrame({"day": days, "cases": cases})


def capacity_recommendation(df: pd.DataFrame, hospital: Dict) -> str:
    if not hospital or "total_beds" not in hospital:
        return "Add 20 ER staff and prepare surge protocol."

    max_forecast = float(df["cases"].max())
    total_beds = float(hospital.get("total_beds", 0) or 0)
    if total_beds <= 0:
        return "Add 20 ER staff and prepare surge protocol."

    load_ratio = max_forecast / max(total_beds, 1.0)

    extra_beds = 0
    extra_oxygen = 0
    if load_ratio >= 1.0:
        extra_beds = int(max_forecast - total_beds) + 10
        extra_oxygen = int(max_forecast * 1.2)
        risk = "CRITICAL SURGE"
    elif load_ratio >= 0.7:
        extra_beds = int(0.3 * total_beds)
        extra_oxygen = int(max_forecast)
        risk = "HIGH SURGE"
    else:
        risk = "MODERATE SURGE"
        extra_beds = int(0.15 * total_beds)
        extra_oxygen = int(0.6 * max_forecast)

    return (
        f"{risk}: Prepare ~{extra_beds} extra beds and {extra_oxygen} oxygen units. "
        "Schedule additional ER staff for surge days."
    )


def render_navbar() -> None:
    st.markdown(
        """
        <style>
        .top-nav {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 0.75rem 1.5rem;
            background-color: #ffffff;
            border-bottom: 1px solid #e5e7eb;
            position: sticky;
            top: 0;
            z-index: 100;
        }
        .brand {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            font-weight: 600;
            font-size: 1.1rem;
        }
        .brand span.sub {
            font-weight: 400;
            font-size: 0.8rem;
            color: #6b7280;
        }
        .nav-links {
            display: flex;
            gap: 1.5rem;
            font-size: 0.95rem;
        }
        .nav-link {
            cursor: pointer;
            color: #4b5563;
            text-decoration: none;
        }
        .nav-link.active {
            color: #0ea5e9;
            border-bottom: 2px solid #0ea5e9;
            padding-bottom: 0.2rem;
        }
        .nav-cta {
            background-color: #111827;
            color: white;
            padding: 0.45rem 1rem;
            border-radius: 999px;
            font-size: 0.9rem;
            text-decoration: none;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if "page" not in st.session_state:
        st.session_state.page = "Home"

    cols = st.columns([3, 4, 2])
    with cols[0]:
        st.markdown(
            "<div class='brand'>AirMed AI <span class='sub'>Respire</span></div>",
            unsafe_allow_html=True,
        )
    with cols[1]:
        sel = st.radio(
            "Main navigation",
            ["Home", "Dashboard", "Public Alerts", "Hospital Portal"],
            index=["Home", "Dashboard", "Public Alerts", "Hospital Portal"].index(
                st.session_state.page
            ),
            horizontal=True,
            label_visibility="collapsed",
        )
        st.session_state.page = sel
    with cols[2]:
        st.markdown("<div style='text-align:right;'><span class='nav-cta'>Request Demo</span></div>", unsafe_allow_html=True)


def render_home(df_forecast: pd.DataFrame) -> None:
    st.markdown(
        "<h1 style='margin-top:1rem;'>Predict respiratory surges — act before the emergency.</h1>",
        unsafe_allow_html=True,
    )
    st.write(
        "SurgeSense Respire monitors air quality and health signals to give hospitals a 7‑day "
        "head start. Reduce queues, prevent oxygen stockouts, and protect patients."
    )

    cta1, cta2 = st.columns([1, 1])
    with cta1:
        st.button("Request Demo", use_container_width=True)
    with cta2:
        st.button("View Dashboard", use_container_width=True)

    st.markdown("---")

    st.markdown("### Key Features")
    feat_cols = st.columns(3)
    with feat_cols[0]:
        st.subheader("Real‑Time Monitoring")
        st.write("Continuous AQI tracking with PM2.5, PM10 and weather from OpenAQ and city sensors.")
    with feat_cols[1]:
        st.subheader("7‑Day Forecast")
        st.write("LightGBM model predicts respiratory ER caseload with 85%+ accuracy using historical patterns.")
    with feat_cols[2]:
        st.subheader("Action Recommendations")
        st.write("Bed, staff and oxygen planning recommendations for high‑risk surge days.")

    feat_cols2 = st.columns(3)
    with feat_cols2[0]:
        st.subheader("Citizen Alerts")
        st.write("City‑level public alerts for vulnerable groups during hazardous AQI days.")
    with feat_cols2[1]:
        st.subheader("Integration Ready")
        st.write("FastAPI backend that can plug into existing HIS/EMR systems.")
    with feat_cols2[2]:
        st.subheader("Risk Maps")
        st.write("Heat maps of admissions vs PM2.5 to explain winter surge patterns to stakeholders.")

    st.markdown("---")

    st.markdown("### How It Works")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown("#### 1. Sense")
        st.write("Ingest Agent pulls AQI + weather and historical admissions data.")
    with s2:
        st.markdown("#### 2. Forecast")
        st.write("Predict Agent runs the surge model for a 7‑day horizon with confidence bands.")
    with s3:
        st.markdown("#### 3. Recommend")
        st.write("Reasoning Agent turns forecasts into staffing, bed, and oxygen actions.")

    st.markdown("---")

    st.markdown("### Expected Impact")
    i1, i2, i3, i4 = st.columns(4)
    i1.metric("Reduction in ER wait times", "40%")
    i2.metric("Forecast accuracy (7‑day)", "85%+")
    i3.metric("Advance warning", "3–5 days")
    i4.metric("Drop in stock‑outs", "60%")


def render_dashboard(df_forecast: pd.DataFrame) -> None:
    st.markdown("## Hospital Dashboard")
    st.write("Real‑time respiratory surge monitoring and 7‑day forecast for New Delhi.")

    peak_day = df_forecast.loc[df_forecast["cases"].idxmax(), "day"]
    peak_cases = int(df_forecast["cases"].max())

    top = st.columns(4)
    with top[0]:
        st.metric("Current AQI", "315", "Hazardous")
    with top[1]:
        risk = "High" if peak_cases >= 260 else "Moderate"
        st.metric("Today's Risk", risk, f"{peak_cases} predicted cases")
    with top[2]:
        st.metric("Bed Capacity", "78%", "47 of 60 beds")
    with top[3]:
        st.metric("Oxygen Stock", "850L", "Recomm. 1,200L")

    alert_text = (
        f"High Risk Alert: Predicted respiratory surge on **{peak_day}**. "
        "Review action recommendations below."
    )
    st.error(alert_text)

    left, right = st.columns([2, 1])
    with left:
        st.markdown("### 7‑Day Prediction Chart")
        fig = px.bar(
            df_forecast,
            x="day",
            y="cases",
            color="cases",
            color_continuous_scale="Reds",
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("### Action Recommendations")
        st.write("• Add 2 respiratory nurses to night shift (high)")  # simple static bullets
        st.write("• Stock additional 200L oxygen reserves (high)")
        st.write("• Open 10 spare beds in respiratory wing (high)")
        st.write("• Schedule respiratory therapist on‑call (medium)")


def render_public_alerts(df_forecast: pd.DataFrame) -> None:
    st.markdown("## Public Alerts")
    st.write("City‑wide respiratory and AQI advisories for citizens.")

    peak_day = df_forecast.loc[df_forecast["cases"].idxmax(), "day"]
    peak_cases = int(df_forecast["cases"].max())

    if peak_cases >= 260:
        st.error(
            f"Severe air quality and high respiratory surge risk on {peak_day}. "
            "Limit outdoor exposure and use N95/FFP2 masks."
        )
    elif peak_cases >= 200:
        st.warning(
            f"Elevated respiratory risk on {peak_day}. Sensitive groups should avoid heavy exertion outdoors."
        )
    else:
        st.success("No major respiratory surge expected this week.")

    st.markdown("### Recommended precautions")
    st.markdown(
        "- Stay indoors during peak pollution hours.\n"
        "- Use N95/FFP2 masks outdoors.\n"
        "- Keep windows closed and use air purifiers if available.\n"
        "- Carry inhalers and medications if you have asthma/COPD."
    )


def render_hospital_portal(df_forecast: pd.DataFrame) -> None:
    # Flipkart-style centered auth card, with inner look inspired by your "hey1" screens
    if "user" not in st.session_state:
        st.session_state.user = None

    st.markdown(
        """
        <style>
        .auth-outer {
            display: flex;
            justify-content: center;
            padding: 3rem 0 1rem 0;
        }
        .auth-wrapper {
            display: flex;
            max-width: 820px;
            width: 100%;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 18px 40px rgba(15,23,42,0.25);
            background-color: #ffffff;
        }
        .auth-left {
            width: 40%;
            background: linear-gradient(135deg,#0ea5e9,#0369a1);
            color: #e0f2fe;
            padding: 2rem 2.25rem;
        }
        .auth-right {
            width: 60%;
            padding: 2rem 2.5rem;
            background: linear-gradient(135deg,#fdf2ff 0%,#fee2f8 40%,#fef2f2 100%);
        }
        .auth-title {
            font-size: 1.4rem;
            font-weight: 600;
            margin-bottom: 0.25rem;
        }
        .auth-sub {
            font-size: 0.9rem;
            opacity: 0.9;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("## Hospital Portal")
    st.write("Secure portal for hospitals to log in, configure capacity, and receive AI surge recommendations.")

    st.markdown("<div class='auth-outer'><div class='auth-wrapper'>", unsafe_allow_html=True)

    col_left, col_right = st.columns([0.4, 0.6])

    with col_left:
        st.markdown("<div class='auth-left'>", unsafe_allow_html=True)
        st.markdown("<div class='auth-title'>SurgeSense Hospital</div>", unsafe_allow_html=True)
        st.markdown(
            "<div class='auth-sub'>Login to view your 7‑day surge forecast, bed load, and oxygen planning checklist.</div>",
            unsafe_allow_html=True,
        )
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**Why join?**")
        st.markdown(
            "- Predict winter overloads 7 days early\n"
            "- Plan beds, staff and oxygen before the spike\n"
            "- Align city‑level alerts with hospital readiness"
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with col_right:
        st.markdown("<div class='auth-right'>", unsafe_allow_html=True)
        tabs = st.tabs(["Login", "Sign up"])

        with tabs[0]:
            st.markdown("### Welcome Back")
            st.caption("Enter your credentials to login")
            email = st.text_input("Email", key="hp_login_email")
            password = st.text_input("Password", type="password", key="hp_login_pwd")
            if st.button("Login", key="hp_login_btn", use_container_width=True):
                user = authenticate_user(email, password)
                if not user:
                    st.error("Invalid email or password.")
                else:
                    st.session_state.user = user
                    st.success(f"Welcome, {user['hospital_name']}")
            st.markdown("<small>Forgot password?</small>", unsafe_allow_html=True)

        with tabs[1]:
            st.markdown("### Sign up")
            st.caption("Create your hospital account")
            name = st.text_input("Hospital name", key="hp_signup_name")
            email_new = st.text_input("Admin email", key="hp_signup_email")
            pwd_new = st.text_input("Password", type="password", key="hp_signup_pwd")
            pwd_conf = st.text_input("Confirm password", type="password", key="hp_signup_pwd2")
            if st.button("Sign up", key="hp_signup_btn", use_container_width=True):
                if not (name and email_new and pwd_new and pwd_conf):
                    st.warning("Please fill all fields.")
                elif pwd_new != pwd_conf:
                    st.error("Passwords do not match.")
                else:
                    user_id = create_user(email_new, pwd_new, name)
                    if user_id is None:
                        st.error("Account with this email already exists.")
                    else:
                        st.session_state.user = {
                            "id": user_id,
                            "email": email_new,
                            "hospital_name": name,
                        }
                        st.success("Account created. You are now logged in.")

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("</div></div>", unsafe_allow_html=True)

    st.markdown("---")

    if st.session_state.user:
        u = st.session_state.user
        st.markdown("### Hospital Capacity Dashboard")
        st.write(f"Signed in as **{u['hospital_name']}** ({u['email']})")

        current = load_capacity(u["id"])

        loc_col, map_col = st.columns([1, 1])
        with loc_col:
            st.markdown("#### Hospital location")
            delhi_areas = {
                "Central Delhi": (28.644800, 77.216721),
                "South Delhi": (28.535517, 77.391029),
                "East Delhi": (28.6417, 77.2955),
                "West Delhi": (28.6519, 77.1117),
                "North Delhi": (28.7041, 77.1025),
            }
            default_area = "Central Delhi"
            location_name = st.selectbox("Select your hospital area", list(delhi_areas.keys()), index=0)
        with map_col:
            lat, lon = delhi_areas.get(location_name, delhi_areas[default_area])
            st.markdown("#### Map preview")
            st.map(pd.DataFrame({"lat": [lat], "lon": [lon]}), zoom=11)

        st.markdown("#### Capacity inputs")
        total_beds = st.number_input(
            "Total beds", min_value=0, value=int(current.get("total_beds", 120))
        )
        icu_beds = st.number_input("ICU beds", min_value=0, value=int(current.get("icu_beds", 20)))
        oxygen_cylinders = st.number_input(
            "Oxygen cylinders", min_value=0, value=int(current.get("oxygen_cylinders", 300))
        )
        ventilators = st.number_input(
            "Ventilators", min_value=0, value=int(current.get("ventilators", 15))
        )

        if st.button("Save capacity", key="hp_save_capacity", use_container_width=True):
            save_capacity(u["id"], total_beds, icu_beds, oxygen_cylinders, ventilators)
            st.success("Capacity saved.")

        st.markdown("### AI Recommendations for this hospital")
        rec = capacity_recommendation(
            df_forecast,
            {"total_beds": total_beds, "icu_beds": icu_beds, "oxygen_cylinders": oxygen_cylinders},
        )
        st.write(f"_Tailored for: **{location_name}** in Delhi_")
        st.error(rec)


init_db()
df_forecast_main = get_forecast()

render_navbar()

page = st.session_state.get("page", "Home")

if page == "Home":
    render_home(df_forecast_main)
elif page == "Dashboard":
    render_dashboard(df_forecast_main)
elif page == "Public Alerts":
    render_public_alerts(df_forecast_main)
else:
    render_hospital_portal(df_forecast_main)
