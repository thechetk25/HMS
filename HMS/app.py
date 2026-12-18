"""Kanti Hospital staff portal: Streamlit + MongoDB."""

import calendar
from datetime import date, datetime, timedelta, timezone
import hashlib
import hmac
import os
from uuid import uuid4

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from pymongo import MongoClient


st.set_page_config(page_title="Kanti Hospital | Staff Portal", page_icon="🏥", layout="wide")

ICE_SILVER = "#DDE3E8"
DEEP_AUBERGINE = "#3A0F34"
MARIGOLD = "#EAAA00"

st.markdown(
    f"""
    <style>
    :root {{
        --ice-silver: {ICE_SILVER}; --deep-aubergine: {DEEP_AUBERGINE};
        --marigold: {MARIGOLD}; --soft-white: #3A0F34; --muted: #59636B;
        --text-color: #3A0F34; --background-color: #DDE3E8;
        --secondary-background-color: #F8FAFB;
    }}
    .stApp {{ background: var(--ice-silver); color: var(--soft-white); }}
    .stApp [data-testid="stMarkdownContainer"] p,
    .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp li {{ color: var(--deep-aubergine); }}
    [data-testid="stCaptionContainer"] {{ color: var(--muted); }}
    [data-testid="stHeader"] {{ background: rgba(221,227,232,.96); }}
    [data-testid="stSidebar"] {{ background: #CBD4DC; border-right: 1px solid rgba(58,15,52,.18); }}
    .block-container {{ max-width: 1450px; padding-top: 3rem; }}
    .kanti-banner {{
        position: relative; overflow: hidden; padding: 1.65rem 1.9rem;
        border: 1px solid rgba(58,15,52,.18); border-radius: 22px;
        background: linear-gradient(115deg, rgba(58,15,52,.08), #F8FAFB 52%, rgba(234,170,0,.16));
        box-shadow: 0 16px 42px rgba(58,15,52,.1);
    }}
    .kanti-kicker {{ color: var(--deep-aubergine); font-size: .76rem; font-weight: 800; letter-spacing: .22em; text-transform: uppercase; }}
    .kanti-title {{ color: var(--soft-white); font-size: clamp(2rem,4vw,3.1rem); font-weight: 850; letter-spacing: -.04em; margin: .3rem 0; }}
    .kanti-tagline {{ color: var(--soft-white); font-size: 1.05rem; font-weight: 700; margin-top: .25rem; }}
    .kanti-address {{ color: var(--muted); font-size: .98rem; margin-top: .55rem; }}
    .kanti-cross {{ color: var(--marigold); font-size: 1.35rem; margin-right: .45rem; }}
    .section-eyebrow {{ color: var(--deep-aubergine); font-size: .75rem; font-weight: 800; letter-spacing: .15em; text-transform: uppercase; }}
    .stButton > button, .stFormSubmitButton > button {{
        background: var(--deep-aubergine); color: #FFFFFF !important; border: 1px solid var(--marigold);
        border-radius: 10px; font-weight: 700; transition: .18s ease;
    }}
    .stButton > button *, .stFormSubmitButton > button *,
    [data-testid="stFormSubmitButton"] button * {{ color: #FFFFFF !important; opacity: 1 !important; }}
    [class*="st-key-explore_"] button:not([data-testid="stBaseButton-primary"]),
    [class*="st-key-explore_"] button:not([data-testid="stBaseButton-primary"]) * {{ color: var(--deep-aubergine) !important; }}
    [class*="st-key-explore_"] button[data-testid="stBaseButton-primary"],
    [class*="st-key-explore_"] button[data-testid="stBaseButton-primary"] * {{ color: #FFFFFF !important; }}
    [class*="st-key-explore_"] button:not([data-testid="stBaseButton-primary"]):hover,
    [class*="st-key-explore_"] button:not([data-testid="stBaseButton-primary"]):hover * {{ color: var(--deep-aubergine) !important; }}
    [class*="st-key-booking_day_"] button {{ display: block; width: 40px; max-width: 100%; min-height: 34px; margin: 0 auto; padding: 0; border-radius: 8px; font-size: .9rem; }}
    [class*="st-key-booking_day_"] button:not(:disabled):not([data-testid="stBaseButton-primary"]),
    [class*="st-key-booking_day_"] button:not(:disabled):not([data-testid="stBaseButton-primary"]) * {{ background: #F8FAFB !important; color: var(--deep-aubergine) !important; border-color: rgba(58,15,52,.18) !important; }}
    [class*="st-key-booking_day_"] button:not(:disabled):not([data-testid="stBaseButton-primary"]):hover,
    [class*="st-key-booking_day_"] button:not(:disabled):not([data-testid="stBaseButton-primary"]):hover * {{ background: rgba(234,170,0,.2) !important; color: var(--deep-aubergine) !important; border-color: var(--marigold) !important; }}
    [class*="st-key-booking_day_"] button:disabled {{ background: #C5CDD4 !important; color: #69747D !important; border-color: #B7C0C8 !important; opacity: .78 !important; cursor: not-allowed !important; }}
    [class*="st-key-booking_day_"] button:disabled * {{ color: #69747D !important; }}
    [class*="st-key-booking_day_"] button[data-testid="stBaseButton-primary"],
    [class*="st-key-booking_day_"] button[data-testid="stBaseButton-primary"] * {{ background: var(--deep-aubergine) !important; color: #FFFFFF !important; border-color: var(--marigold) !important; }}
    .booking-date-chip {{ margin: .55rem 0 .8rem; padding: .55rem .8rem; color: #3A0F34; background: #F8FAFB; border: 1px solid rgba(58,15,52,.16); border-left: 3px solid #EAAA00; border-radius: 9px; font-weight: 700; }}
    .home-service-detail {{ padding: 1rem 1.1rem; background: #F8FAFB; color: #3A0F34; border: 1px solid rgba(58,15,52,.18); border-left: 4px solid #EAAA00; border-radius: 12px; line-height: 1.55; }}
    .stButton > button:hover, .stFormSubmitButton > button:hover {{ background: var(--marigold); border-color: var(--deep-aubergine); color: var(--deep-aubergine); }}
    .stButton > button:hover *, .stFormSubmitButton > button:hover *,
    [data-testid="stFormSubmitButton"] button:hover * {{ color: var(--deep-aubergine) !important; }}
    [class*="st-key-explore_"] button {{ min-height: 68px; text-align: left; padding: .8rem 1rem; background: #F8FAFB; color: var(--deep-aubergine); border: 1px solid rgba(58,15,52,.2); border-radius: 14px; }}
    [class*="st-key-explore_"] button:hover {{ transform: translateY(-2px); background: rgba(234,170,0,.18); border-color: var(--marigold); color: var(--deep-aubergine); }}
    [class*="st-key-explore_"] button[data-testid="stBaseButton-primary"] {{ background: var(--deep-aubergine); color: white; border-color: var(--marigold); box-shadow: inset 0 0 0 1px rgba(234,170,0,.22); }}
    [data-testid="stMetric"] {{ background: #F8FAFB; border: 1px solid rgba(58,15,52,.16); padding: 1rem; border-radius: 16px; }}
    [data-testid="stMetricLabel"] {{ color: var(--muted); }}
    [data-testid="stMetricValue"] {{ color: var(--soft-white); }}
    .stTabs [data-baseweb="tab-list"] {{ gap: .45rem; border-bottom: 1px solid rgba(58,15,52,.2); }}
    .stTabs [data-baseweb="tab"] {{ color: var(--muted); border-radius: 10px 10px 0 0; padding: .65rem 1rem; }}
    .stTabs [aria-selected="true"] {{ color: var(--deep-aubergine) !important; border-bottom-color: var(--marigold) !important; }}
    div[data-baseweb="input"] > div, div[data-baseweb="select"] > div,
    div[data-baseweb="textarea"] > div {{ background: #FFFFFF; border-color: #AAB4BD; }}
    input, textarea, [data-baseweb="select"] *, [data-baseweb="input"] * {{ color: var(--deep-aubergine); }}
    [data-testid="stDataFrame"] {{ border: 1px solid rgba(58,15,52,.2); border-radius: 12px; overflow: hidden; }}
    [data-testid="stImage"] {{
        display: flex; justify-content: center; align-items: center;
        background: transparent; border: 0; border-radius: 0;
        padding: 0; box-shadow: none;
    }}
    [data-testid="stImage"] img {{ object-fit: contain; }}
    .login-card {{ background: #F8FAFB; border: 1px solid rgba(58,15,52,.18); border-radius: 16px; padding: 1rem; }}
    .welcome-panel {{ background: linear-gradient(135deg, #F8FAFB, #DDE3E8); border: 1px solid rgba(58,15,52,.18); border-radius: 18px; padding: 1.5rem; min-height: 210px; }}
    .welcome-panel h2 {{ color: var(--deep-aubergine); margin: .2rem 0 .65rem; }}
    .welcome-accent {{ color: var(--deep-aubergine); font-weight: 800; }}
    .service-tile {{ background: #F8FAFB; border: 1px solid rgba(58,15,52,.18); border-radius: 14px; padding: 1rem; min-height: 112px; }}
    [data-testid="stForm"] {{ background: #F8FAFB; border: 1px solid rgba(58,15,52,.16); border-radius: 16px; padding: 1.1rem; }}
    [data-testid="stExpander"] {{ background: #F8FAFB; border: 1px solid rgba(58,15,52,.18); border-radius: 14px; }}
    [data-testid="stTabs"] {{ margin-top: .6rem; }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def connect_db():
    """Use Streamlit Cloud secret, environment variable, or local MongoDB in that order."""
    mongo_uri = os.getenv("MONGODB_URI")
    if not mongo_uri:
        try:
            mongo_uri = st.secrets["MONGODB_URI"]
        except Exception:
            mongo_uri = "mongodb://127.0.0.1:27017/"
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=8000)
    client.admin.command("ping")
    return client["HMS"]


try:
    db = connect_db()
except Exception:
    st.error(
        "Could not connect to MongoDB. Start your local MongoDB server, or configure "
        "MONGODB_URI in Streamlit Cloud → Manage app → Settings → Secrets, then reboot."
    )
    st.stop()


def show_brand():
    logo_col, details_col = st.columns([0.16, 0.84], vertical_alignment="center")
    with logo_col:
        logo_path = os.path.join(os.path.dirname(__file__), "assets", "kanti-hospital-mark.png")
        st.image(logo_path, width=110, caption=None)
    with details_col:
        st.markdown(
            """
            <div class="kanti-banner">
                <div class="kanti-kicker">Mysuru · Karnataka</div>
                <div class="kanti-title">Kanti Hospital</div>
                <div class="kanti-tagline">Care with confidence</div>
                <div class="kanti-address">Kanti Nagar, Bannimantap, Mysuru, Karnataka · 570015</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def password_matches(password, staff_record):
    try:
        calculated = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(staff_record["salt"]),
            int(staff_record["iterations"]),
        ).hex()
        return hmac.compare_digest(calculated, staff_record["passwordHash"])
    except (KeyError, TypeError, ValueError):
        return False


def attempt_login(username, password, role):
    normalized_username = username.strip().lower()
    record = db.staff_users.find_one({"username": normalized_username, "role": role})
    if record and password_matches(password, record):
        st.session_state.staff_user = {
            "username": record["username"],
            "name": record.get("name", ""),
            "role": record["role"],
            "doctorId": record.get("doctorId"),
        }
        st.rerun()
    st.error("Login failed. Check your username, password, and selected staff role.")


def show_collection(collection_name, query=None, limit=250):
    rows = list(db[collection_name].find(query or {}, {"_id": 0}).limit(limit))
    if rows:
        if collection_name == "patients":
            # Normalize older duplicate pincode fields for display. New patient documents
            # store the pincode once, under address.pinCode.
            for row in rows:
                address = dict(row.get("address") or {})
                legacy_lower_pin = row.pop("pincode", None)
                legacy_camel_pin = row.pop("pinCode", None)
                legacy_pin = legacy_lower_pin or legacy_camel_pin
                lower_pin = address.pop("pincode", None)
                if not address.get("pinCode"):
                    pin = lower_pin or legacy_pin
                    if pin:
                        address["pinCode"] = pin
                row["address"] = address
        st.dataframe(pd.json_normalize(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No records found.")


def page_header(eyebrow, title, description):
    st.markdown(f'<div class="section-eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.subheader(title)
    st.caption(description)


def queue_success(message, section):
    """Keep an action confirmation visible across Streamlit's rerun."""
    st.session_state.pending_success_message = {"message": message, "section": section}


def show_pending_success(section):
    pending = st.session_state.get("pending_success_message")
    if pending and pending.get("section") == section:
        st.session_state.pop("pending_success_message", None)
        st.success(pending["message"])
        components.html(
            """
            <script>
              try {
                window.parent.scrollTo({ top: 0, behavior: "smooth" });
                window.parent.document.documentElement.scrollTo({ top: 0, behavior: "smooth" });
              } catch (error) {
                window.scrollTo({ top: 0, behavior: "smooth" });
              }
            </script>
            """,
            height=0,
            scrolling=False,
        )


def show_interactive_home():
    """Small HTML/CSS/JS landing experience; staff workflows remain native Streamlit/Python."""
    components.html(
        """
        <!doctype html>
        <html lang="en">
        <head>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width, initial-scale=1">
          <style>
            * { box-sizing: border-box; }
            body { margin: 0; background: transparent; color: #3A0F34; font-family: Inter, ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif; }
            .home { position: relative; overflow: hidden; padding: 26px; border: 1px solid rgba(58,15,52,.2); border-radius: 24px; background: radial-gradient(ellipse at 85% 0%, rgba(234,170,0,.18), transparent 36%), radial-gradient(ellipse at 10% 100%, rgba(58,15,52,.1), transparent 42%), linear-gradient(135deg,#F8FAFB,#DDE3E8 72%); box-shadow: 0 18px 48px rgba(58,15,52,.12); }
            .topline { display:flex; align-items:center; justify-content:space-between; gap:16px; margin-bottom:18px; }
            .pill { display:inline-flex; align-items:center; gap:8px; padding:7px 11px; border:1px solid rgba(58,15,52,.24); border-radius:999px; color:#3A0F34; background:rgba(234,170,0,.2); font-size:11px; font-weight:800; letter-spacing:.13em; text-transform:uppercase; }
            .pulse { width:7px; height:7px; border-radius:50%; background:#EAAA00; box-shadow:0 0 0 0 rgba(234,170,0,.55); animation:pulse 1.8s infinite; }
            #clock { color:#59636B; font-size:12px; }
            .hero { display:grid; grid-template-columns:1.05fr .95fr; gap:24px; align-items:center; }
            h1 { max-width:620px; margin:0; font-size:clamp(30px,5vw,54px); line-height:1.02; letter-spacing:-.045em; }
            h1 span { color:#3A0F34; }
            .lead { max-width:600px; margin:14px 0 18px; color:#59636B; font-size:15px; line-height:1.65; }
            .hint { color:#3A0F34; font-size:12px; font-weight:750; letter-spacing:.04em; }
            .visual { position:relative; min-height:190px; display:grid; place-items:center; }
            .orbit { position:absolute; width:180px; height:180px; border:1px solid rgba(58,15,52,.22); border-radius:50%; animation:spin 22s linear infinite; }
            .orbit:before,.orbit:after { content:""; position:absolute; width:10px; height:10px; border-radius:50%; background:#EAAA00; box-shadow:0 0 20px rgba(234,170,0,.75); }
            .orbit:before { top:18px; left:27px; } .orbit:after { bottom:23px; right:22px; background:#3A0F34; box-shadow:0 0 20px rgba(58,15,52,.35); }
            .core { width:122px; height:122px; display:grid; place-items:center; border:1px solid rgba(58,15,52,.24); border-radius:34px; color:#EAAA00; background:linear-gradient(145deg,#3A0F34,#5A2854); box-shadow:0 0 55px rgba(58,15,52,.18); font-size:53px; transform:rotate(-5deg); }
            @keyframes pulse { 70% { box-shadow:0 0 0 7px rgba(234,170,0,0); } 100% { box-shadow:0 0 0 0 rgba(234,170,0,0); } }
            @keyframes spin { to { transform:rotate(360deg); } }
            @media(max-width:700px) { .home{padding:18px}.hero{grid-template-columns:1fr;gap:2px}.visual{min-height:145px}.orbit{width:140px;height:140px}.core{width:96px;height:96px;font-size:42px} }
            @media(prefers-reduced-motion:reduce) { *,*:before,*:after{animation-duration:.01ms!important;animation-iteration-count:1!important;scroll-behavior:auto!important;transition:none!important} }
          </style>
        </head>
        <body>
          <main class="home">
            <div class="topline"><span class="pill"><i class="pulse"></i> Kanti care network</span><span id="clock">Mysuru · IST</span></div>
            <section class="hero">
              <div><h1>Care that stays <span>connected.</span></h1><p class="lead">A focused workspace for hospital teams to coordinate appointments, clinical visits, patient records, and pharmacy handoffs.</p><div class="hint">Choose a service below, then sign in to your staff portal.</div></div>
              <div class="visual" aria-hidden="true"><div class="orbit"></div><div class="core">✚</div></div>
            </section>
          </main>
          <script>
            const clock = document.getElementById('clock');
            const updateClock = () => { clock.textContent = `Mysuru · ${new Intl.DateTimeFormat('en-IN',{timeZone:'Asia/Kolkata',hour:'2-digit',minute:'2-digit',hour12:true}).format(new Date())} IST`; };
            updateClock(); setInterval(updateClock, 30000);
          </script>
        </body>
        </html>
        """,
        height=300,
        scrolling=False,
    )
    services = {
        "appointments": ("◷  Appointments", "Reception can register patients, schedule visits, filter the calendar, and avoid conflicting doctor time slots."),
        "clinical": ("✚  Clinical care", "Doctors see their own schedule and patient history, then write a clinical description with one or more medicines."),
        "pharmacy": ("＋  Pharmacy handoff", "Pharmacy staff review prescriptions and update dispensing progress for the care team."),
        "reports": ("▥  Hospital reports", "Reception reports summarize appointments by day and status, busiest doctors, and pending prescriptions."),
    }
    st.markdown("#### What can staff do in this system?")
    st.caption("Choose a task to see how Reception, Doctors, and Pharmacy use the hospital system.")
    service_columns = st.columns(4)
    active_service = st.session_state.get("active_home_service", "appointments")
    for (service_key, (label, description)), column in zip(services.items(), service_columns):
        if column.button(
            label,
            key=f"explore_{service_key}",
            type="primary" if active_service == service_key else "secondary",
            use_container_width=True,
        ):
            st.session_state.active_home_service = service_key
            st.rerun()
    selected_key = st.session_state.get("active_home_service", "appointments")
    selected_label, selected_description = services[selected_key]
    st.markdown(
        f'<div class="home-service-detail"><strong>{selected_label.split("  ", 1)[-1]}:</strong> {selected_description}</div>',
        unsafe_allow_html=True,
    )


def render_patient_history(patient_id, doctor_id=None):
    """Render a patient timeline, optionally limited to one doctor's own care."""
    appointment_query = {"patientId": patient_id}
    prescription_query = {"patientId": patient_id}
    if doctor_id:
        appointment_query["doctorId"] = doctor_id
        prescription_query["doctorId"] = doctor_id

    appointments = list(db.appointments.find(appointment_query, {"_id": 0}))
    prescriptions = list(db.prescriptions.find(prescription_query, {"_id": 0}))
    doctors = {
        item["doctorId"]: item.get("name", item["doctorId"])
        for item in db.doctors.find({}, {"_id": 0, "doctorId": 1, "name": 1})
    }
    timeline = []
    appointment_dates = {}
    for item in appointments:
        appointment_dates[item.get("appointmentId")] = item.get("date", "")
        timeline.append({
            "Date": item.get("date", ""), "Time": item.get("time", ""),
            "Type": "Appointment", "Doctor": doctors.get(item.get("doctorId"), item.get("doctorId", "")),
            "Status": item.get("status", ""), "Details": item.get("reason", ""),
            "Medicines": "",
        })
    for item in prescriptions:
        medicine_text = "; ".join(
            f"{med.get('name', '')} — {med.get('dosage', '')}, {med.get('frequency', '')}, {med.get('durationDays', '')} days"
            for med in item.get("medicines", [])
        )
        created = item.get("createdAt", "")
        event_date = appointment_dates.get(item.get("appointmentId"), created[:10])
        timeline.append({
            "Date": event_date, "Time": "", "Type": "Prescription",
            "Doctor": doctors.get(item.get("doctorId"), item.get("doctorId", "")),
            "Status": item.get("status", "Pending"),
            "Details": item.get("description", item.get("notes", "")), "Medicines": medicine_text,
        })
    timeline.sort(key=lambda row: (row["Date"], row["Time"]), reverse=True)
    if timeline:
        st.dataframe(pd.DataFrame(timeline), use_container_width=True, hide_index=True)
    else:
        st.info("No visits or prescriptions found for this patient.")


show_brand()
st.caption("Hospital Management System · Fictional academic demonstration data")

if "staff_user" not in st.session_state:
    show_interactive_home()
    st.markdown("### Secure staff sign-in")
    st.caption("Choose your staff portal and sign in with the account created for you. The sign-in forms remain connected to the Python and MongoDB backend.")
    doctor_tab, reception_tab, pharmacy_tab = st.tabs(["Doctor Login", "Reception Login", "Pharmacy Login"])

    with doctor_tab:
        with st.form("doctor_login_form"):
            doctor_username = st.text_input("Doctor username", key="doctor_username")
            doctor_password = st.text_input("Password", type="password", key="doctor_password")
            doctor_submit = st.form_submit_button("Submit", use_container_width=True)
            if doctor_submit:
                attempt_login(doctor_username, doctor_password, "doctor")

    with reception_tab:
        with st.form("reception_login_form"):
            reception_username = st.text_input("Reception username", key="reception_username")
            reception_password = st.text_input("Password", type="password", key="reception_password")
            reception_submit = st.form_submit_button("Submit", use_container_width=True)
            if reception_submit:
                attempt_login(reception_username, reception_password, "reception")

    with pharmacy_tab:
        with st.form("pharmacy_login_form"):
            pharmacy_username = st.text_input("Pharmacy username", key="pharmacy_username")
            pharmacy_password = st.text_input("Password", type="password", key="pharmacy_password")
            pharmacy_submit = st.form_submit_button("Submit", use_container_width=True)
            if pharmacy_submit:
                attempt_login(pharmacy_username, pharmacy_password, "pharmacy")
    st.stop()


staff = st.session_state.staff_user
display_name = str(staff.get("name") or "").strip()
if not display_name and staff.get("doctorId"):
    linked_doctor = db.doctors.find_one({"doctorId": staff["doctorId"]}, {"_id": 0, "name": 1})
    display_name = (linked_doctor or {}).get("name", "")
if not display_name:
    display_name = {"reception": "Reception Staff", "pharmacy": "Pharmacy Staff", "doctor": "Doctor"}.get(staff["role"], "Staff Member")

with st.sidebar:
    st.markdown("## Kanti Hospital")
    st.caption("Kanti Nagar · Bannimantap · Mysuru 570015")
    st.divider()
    st.markdown(f"**Name:** {display_name}")
    st.caption(f"Username: {staff['username']}")
    st.caption({"doctor": "Doctor", "reception": "Reception", "pharmacy": "Pharmacy"}.get(staff["role"], "Staff"))
    show_pending_success("profile")
    with st.expander("Set or edit display name"):
        with st.form("staff_display_name_form"):
            updated_display_name = st.text_input("Name", value=staff.get("name", "") or (display_name if staff["role"] == "doctor" else ""))
            save_display_name = st.form_submit_button("Save name", use_container_width=True)
            if save_display_name:
                if not updated_display_name.strip():
                    st.error("Enter a name to display.")
                else:
                    db.staff_users.update_one(
                        {"username": staff["username"], "role": staff["role"]},
                        {"$set": {"name": updated_display_name.strip()}},
                    )
                    st.session_state.staff_user["name"] = updated_display_name.strip()
                    queue_success("Display name saved.", "profile")
                    st.rerun()
    if st.button("Log out", use_container_width=True):
        del st.session_state.staff_user
        st.rerun()


if staff["role"] == "reception":
    page_header("Reception desk", "Front office dashboard", "Register patients and coordinate the hospital schedule.")
    today_string = date.today().isoformat()
    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("Patients", db.patients.count_documents({}))
    metric2.metric("Appointments today", db.appointments.count_documents({"date": today_string}))
    metric3.metric("Doctors", db.doctors.count_documents({}))

    reception_section = st.radio(
        "Reception workspace",
        ["Patients", "Appointments", "Doctors", "Visit History", "Reports"],
        horizontal=True,
        key="reception_section",
        label_visibility="collapsed",
    )

    if reception_section == "Patients":
        show_pending_success("patients")
        st.markdown("#### Patient directory")
        search = st.text_input("Search patients by name", key="reception_patient_search")
        query = {"name": {"$regex": search, "$options": "i"}} if search else {}
        show_collection("patients", query)

        with st.expander("＋ Register a patient"):
            with st.form("patient_form", clear_on_submit=True):
                name = st.text_input("Full name")
                col1, col2 = st.columns(2)
                age = col1.number_input("Age", min_value=0, max_value=120, value=25)
                gender = col2.selectbox("Gender", ["Female", "Male", "Other"])
                phone = st.text_input("Phone number")
                area = st.selectbox("Mysuru area", [
                    "Vijayanagar", "Hebbal", "Kuvempunagar", "Saraswathipuram", "Gokulam",
                    "Jayalakshmipuram", "Nazarbad", "Bogadi", "VV Mohalla", "Bannimantap",
                    "NR Mohalla", "RS Naidu Nagar", "Dattagalli", "Satagalli",
                ])
                pin_code = st.text_input("Pincode", max_chars=6)
                blood_group = st.selectbox("Blood group", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])
                submitted = st.form_submit_button("Save patient")
                if submitted:
                    if not name.strip() or not phone.strip():
                        st.error("Enter the patient's name and phone number.")
                    else:
                        patient_id = f"PATU{uuid4().hex[:8].upper()}"
                        db.patients.insert_one({
                            "patientId": patient_id,
                            "name": name.strip(),
                            "age": int(age),
                            "gender": gender,
                            "phone": phone.strip(),
                            "address": {"area": area, "city": "Mysuru", "state": "Karnataka", "pinCode": pin_code.strip()},
                            "bloodGroup": blood_group,
                        })
                        queue_success(f"Patient registered successfully. Patient ID: {patient_id}", "patients")
                        st.rerun()

        with st.expander("✎ Correct patient information"):
            editable_patients = list(db.patients.find({}, {"_id": 0, "patientId": 1, "name": 1}))
            if not editable_patients:
                st.info("Register a patient before editing their information.")
            else:
                edit_labels = {
                    f"{patient.get('name', 'Patient')} ({patient['patientId']})": patient["patientId"]
                    for patient in editable_patients
                }
                edit_label = st.selectbox("Select patient to correct", list(edit_labels), key="patient_edit_choice")
                edit_patient = db.patients.find_one({"patientId": edit_labels[edit_label]}, {"_id": 0})
                current_address = edit_patient.get("address") or {}
                area_options = [
                    "Vijayanagar", "Hebbal", "Kuvempunagar", "Saraswathipuram", "Gokulam",
                    "Jayalakshmipuram", "Nazarbad", "Bogadi", "VV Mohalla", "Bannimantap",
                    "NR Mohalla", "RS Naidu Nagar", "Dattagalli", "Satagalli",
                ]
                current_area = str(current_address.get("area") or "Bannimantap")
                if current_area not in area_options:
                    area_options.insert(0, current_area)
                gender_options = ["Female", "Male", "Other"]
                current_gender = str(edit_patient.get("gender") or "Other")
                if current_gender not in gender_options:
                    gender_options.append(current_gender)
                blood_options = ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
                current_blood = str(edit_patient.get("bloodGroup") or "O+")
                if current_blood not in blood_options:
                    blood_options.append(current_blood)
                try:
                    current_age = max(0, min(120, int(edit_patient.get("age", 25))))
                except (TypeError, ValueError):
                    current_age = 25

                with st.form("patient_edit_form"):
                    corrected_name = st.text_input("Full name", value=str(edit_patient.get("name") or ""))
                    edit_col1, edit_col2 = st.columns(2)
                    corrected_age = edit_col1.number_input("Age", min_value=0, max_value=120, value=current_age)
                    corrected_gender = edit_col2.selectbox("Gender", gender_options, index=gender_options.index(current_gender))
                    corrected_phone = st.text_input("Phone number", value=str(edit_patient.get("phone") or ""))
                    edit_col3, edit_col4 = st.columns(2)
                    corrected_area = edit_col3.selectbox("Mysuru area", area_options, index=area_options.index(current_area))
                    corrected_pin = edit_col4.text_input("Pincode", value=str(current_address.get("pinCode") or current_address.get("pincode") or ""), max_chars=6)
                    corrected_blood = st.selectbox("Blood group", blood_options, index=blood_options.index(current_blood))
                    save_correction = st.form_submit_button("Save corrected patient information")
                    if save_correction:
                        pin = corrected_pin.strip()
                        if not corrected_name.strip() or not corrected_phone.strip():
                            st.error("Patient name and phone number are required.")
                        elif pin and (len(pin) != 6 or not pin.isdigit()):
                            st.error("Enter a valid six-digit pincode, or leave it empty.")
                        else:
                            db.patients.update_one(
                                {"patientId": edit_patient["patientId"]},
                                {
                                    "$set": {
                                        "name": corrected_name.strip(),
                                        "age": int(corrected_age),
                                        "gender": corrected_gender,
                                        "phone": corrected_phone.strip(),
                                        "address.area": corrected_area,
                                        "address.city": current_address.get("city", "Mysuru"),
                                        "address.state": current_address.get("state", "Karnataka"),
                                        "address.pinCode": pin,
                                        "bloodGroup": corrected_blood,
                                        "updatedAt": datetime.now(timezone.utc).isoformat(),
                                        "updatedBy": staff["username"],
                                    },
                                    "$unset": {"pincode": "", "pinCode": "", "address.pincode": ""},
                                },
                            )
                            queue_success(f"Patient information updated successfully for ID: {edit_patient['patientId']}.", "patients")
                            st.rerun()

    if reception_section == "Appointments":
        show_pending_success("appointments")
        st.markdown("#### Appointment desk")
        all_patients = list(db.patients.find({}, {"_id": 0, "patientId": 1, "name": 1}))
        all_doctors = list(db.doctors.find({}, {"_id": 0, "doctorId": 1, "name": 1, "specialty": 1}))
        patient_filter_labels = {"All patients": None}
        patient_filter_labels.update({f"{p.get('name', 'Patient')} ({p['patientId']})": p["patientId"] for p in all_patients})
        doctor_filter_labels = {"All doctors": None}
        doctor_filter_labels.update({f"{d.get('name', d['doctorId'])} · {d.get('specialty', '')}": d["doctorId"] for d in all_doctors})
        f1, f2, f3, f4 = st.columns(4)
        patient_filter = f1.selectbox("Filter by patient", list(patient_filter_labels), key="appt_filter_patient")
        doctor_filter = f2.selectbox("Filter by doctor", list(doctor_filter_labels), key="appt_filter_doctor")
        status_filter = f3.selectbox("Filter by status", ["All", "Scheduled", "Completed", "Cancelled"], key="appt_filter_status")
        filter_by_date = f4.checkbox("Filter by date", key="appt_filter_date_toggle")
        selected_filter_date = st.date_input("Appointment date", value=date.today(), key="appt_filter_date") if filter_by_date else None
        appointment_query = {}
        if patient_filter_labels[patient_filter]:
            appointment_query["patientId"] = patient_filter_labels[patient_filter]
        if doctor_filter_labels[doctor_filter]:
            appointment_query["doctorId"] = doctor_filter_labels[doctor_filter]
        if status_filter != "All":
            appointment_query["status"] = status_filter
        if selected_filter_date:
            appointment_query["date"] = selected_filter_date.isoformat()
        filtered_appointments = list(db.appointments.find(appointment_query, {"_id": 0}).sort([("date", -1), ("time", -1)]).limit(500))
        if filtered_appointments:
            patient_names = {p["patientId"]: p.get("name", "") for p in all_patients}
            doctor_names = {d["doctorId"]: d.get("name", "") for d in all_doctors}
            for item in filtered_appointments:
                item["patientName"] = patient_names.get(item.get("patientId"), "")
                item["doctorName"] = doctor_names.get(item.get("doctorId"), "")
            st.dataframe(pd.json_normalize(filtered_appointments), use_container_width=True, hide_index=True)
        else:
            st.info("No appointments match these filters.")

        with st.expander("＋ Book an appointment"):
            patients = list(db.patients.find({}, {"_id": 0, "patientId": 1, "name": 1}))
            doctors = list(db.doctors.find({}, {"_id": 0, "doctorId": 1, "name": 1, "specialty": 1, "availableDays": 1}))
            if not patients or not doctors:
                st.warning("Add at least one patient and one doctor before booking.")
            else:
                patient_labels = {f"{p['name']} ({p['patientId']})": p["patientId"] for p in patients}
                doctor_labels = {
                    f"{d['name']} · {d['specialty']} · {', '.join(day[:3] for day in d.get('availableDays', [])) or 'days not specified'}": d["doctorId"]
                    for d in doctors
                }
                doctor_days = {d["doctorId"]: d.get("availableDays", []) for d in doctors}
                doctor_label = st.selectbox("Choose a doctor", list(doctor_labels), key="booking_doctor_choice")
                doctor_id_selected = doctor_labels[doctor_label]
                available_days = doctor_days[doctor_id_selected] or [
                    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"
                ]

                # Reset the selected date when staff switch doctors so an old date
                # cannot remain selected when that date is unavailable for the new doctor.
                if st.session_state.get("calendar_doctor_id") != doctor_id_selected:
                    st.session_state.calendar_doctor_id = doctor_id_selected
                    st.session_state.booking_selected_date = None
                    st.session_state.booking_calendar_month = date.today().replace(day=1)

                if "booking_calendar_month" not in st.session_state:
                    st.session_state.booking_calendar_month = date.today().replace(day=1)

                st.caption("Available: " + ", ".join(day[:3] for day in available_days))
                calendar_left, calendar_center, calendar_right = st.columns([1, 1.8, 1])
                with calendar_center:
                    month_start = st.session_state.booking_calendar_month
                    previous_month, month_title, next_month = st.columns([1, 3, 1])
                    previous_disabled = month_start.year == date.today().year and month_start.month == date.today().month
                    if previous_month.button("‹", key="booking_previous_month", disabled=previous_disabled, use_container_width=True):
                        if month_start.month == 1:
                            st.session_state.booking_calendar_month = date(month_start.year - 1, 12, 1)
                        else:
                            st.session_state.booking_calendar_month = date(month_start.year, month_start.month - 1, 1)
                        st.rerun()
                    month_title.markdown(f"<div style='text-align:center;padding:.4rem;font-weight:800;color:#3A0F34'>{month_start.strftime('%B %Y')}</div>", unsafe_allow_html=True)
                    if next_month.button("›", key="booking_next_month", use_container_width=True):
                        if month_start.month == 12:
                            st.session_state.booking_calendar_month = date(month_start.year + 1, 1, 1)
                        else:
                            st.session_state.booking_calendar_month = date(month_start.year, month_start.month + 1, 1)
                        st.rerun()

                    weekday_columns = st.columns(7)
                    for column, weekday in zip(weekday_columns, ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
                        column.markdown(f"<div style='text-align:center;font-size:.65rem;font-weight:700;color:#59636B'>{weekday}</div>", unsafe_allow_html=True)

                    for week_index, week in enumerate(calendar.monthcalendar(month_start.year, month_start.month)):
                        day_columns = st.columns(7)
                        for weekday_index, day_number in enumerate(week):
                            if not day_number:
                                day_columns[weekday_index].markdown("&nbsp;")
                                continue
                            calendar_date = date(month_start.year, month_start.month, day_number)
                            weekday_name = calendar_date.strftime("%A")
                            date_available = calendar_date >= date.today() and weekday_name in available_days
                            is_selected = st.session_state.get("booking_selected_date") == calendar_date
                            if day_columns[weekday_index].button(
                                str(day_number),
                                key=f"booking_day_{month_start:%Y%m}_{week_index}_{weekday_index}",
                                disabled=not date_available,
                                type="primary" if is_selected else "secondary",
                                use_container_width=True,
                            ):
                                st.session_state.booking_selected_date = calendar_date
                                st.rerun()

                appointment_date = st.session_state.get("booking_selected_date")
                if appointment_date:
                    st.markdown(f'<div class="booking-date-chip">Selected: {appointment_date.strftime("%a, %d %b %Y")}</div>', unsafe_allow_html=True)
                    with st.form("appointment_form", clear_on_submit=True):
                        form_patient, form_time = st.columns([1.5, 1])
                        patient_label = form_patient.selectbox("Patient", list(patient_labels))
                        time_slots = [
                            f"{hour:02d}:{minute:02d}"
                            for hour in range(9, 17)
                            for minute in (0, 30)
                        ] + ["17:00"]
                        appointment_time_text = form_time.selectbox(
                            "Appointment time",
                            time_slots,
                            format_func=lambda value: datetime.strptime(value, "%H:%M").strftime("%I:%M %p"),
                        )
                        reason = st.text_input("Reason for visit")
                        st.caption("Choose a half-hour slot between 9:00 AM and 5:00 PM.")
                        submitted = st.form_submit_button("Book appointment")
                        if submitted:
                            collision = db.appointments.find_one({
                                "doctorId": doctor_id_selected,
                                "date": appointment_date.isoformat(),
                                "time": appointment_time_text,
                                "status": {"$ne": "Cancelled"},
                            }, {"_id": 0, "appointmentId": 1})
                            if collision:
                                st.error("That doctor already has an active appointment at this date and time. Choose another slot.")
                            else:
                                appointment_id = f"APTU{uuid4().hex[:8].upper()}"
                                db.appointments.insert_one({
                                    "appointmentId": appointment_id,
                                    "patientId": patient_labels[patient_label],
                                    "doctorId": doctor_id_selected,
                                    "date": appointment_date.isoformat(),
                                    "time": appointment_time_text,
                                    "status": "Scheduled",
                                    "reason": reason.strip() or "General consultation",
                                })
                                queue_success(f"Appointment booked successfully. Appointment ID: {appointment_id}", "appointments")
                                st.session_state.booking_selected_date = None
                                st.rerun()
                else:
                    st.caption("Choose an available date. Grey dates are unavailable for this doctor or have already passed.")

        appointment_ids = db.appointments.distinct("appointmentId")
        if appointment_ids:
            st.markdown("#### Update appointment status")
            c1, c2, c3 = st.columns([2, 1, 1], vertical_alignment="bottom")
            selected_appointment = c1.selectbox("Appointment ID", sorted(appointment_ids))
            new_status = c2.selectbox("Status", ["Scheduled", "Completed", "Cancelled"], key="reception_status")
            if c3.button("Save status", use_container_width=True):
                db.appointments.update_one({"appointmentId": selected_appointment}, {"$set": {"status": new_status}})
                queue_success(f"Appointment {selected_appointment} status updated to {new_status}.", "appointments")
                st.rerun()

    if reception_section == "Doctors":
        st.markdown("#### Medical team")
        specialty = st.selectbox("Filter by specialty", ["All"] + sorted(db.doctors.distinct("specialty")))
        show_collection("doctors", {"specialty": specialty} if specialty != "All" else {})

    if reception_section == "Visit History":
        st.markdown("#### Patient visit history")
        history_patients = list(db.patients.find({}, {"_id": 0, "patientId": 1, "name": 1}))
        if history_patients:
            history_labels = {f"{p.get('name', 'Patient')} ({p['patientId']})": p["patientId"] for p in history_patients}
            history_choice = st.selectbox("Select patient", list(history_labels), key="reception_history_patient")
            render_patient_history(history_labels[history_choice])
        else:
            st.info("Register a patient to view visit history.")

    if reception_section == "Reports":
        st.markdown("#### Hospital activity reports")
        report_col1, report_col2 = st.columns(2)
        with report_col1:
            st.markdown("**Appointments by status**")
            status_rows = list(db.appointments.aggregate([
                {"$group": {"_id": {"$ifNull": ["$status", "Unspecified"]}, "Appointments": {"$sum": 1}}},
                {"$sort": {"Appointments": -1}},
            ]))
            if status_rows:
                status_df = pd.DataFrame([{"Status": row["_id"], "Appointments": row["Appointments"]} for row in status_rows])
                st.bar_chart(status_df.set_index("Status"))
            else:
                st.info("No appointment data yet.")
        with report_col2:
            st.markdown("**Appointments by day (last 7 days)**")
            start_day = (date.today() - timedelta(days=6)).isoformat()
            daily_rows = list(db.appointments.aggregate([
                {"$match": {"date": {"$gte": start_day, "$lte": today_string}}},
                {"$group": {"_id": "$date", "Appointments": {"$sum": 1}}},
                {"$sort": {"_id": 1}},
            ]))
            if daily_rows:
                daily_df = pd.DataFrame([{"Date": row["_id"], "Appointments": row["Appointments"]} for row in daily_rows])
                st.bar_chart(daily_df.set_index("Date"))
            else:
                st.info("No appointments in the last 7 days.")

        st.markdown("**Busiest doctors**")
        busiest_rows = list(db.appointments.aggregate([
            {"$group": {"_id": "$doctorId", "Appointments": {"$sum": 1}}},
            {"$lookup": {"from": "doctors", "localField": "_id", "foreignField": "doctorId", "as": "doctor"}},
            {"$unwind": {"path": "$doctor", "preserveNullAndEmptyArrays": True}},
            {"$project": {"_id": 0, "Doctor": {"$ifNull": ["$doctor.name", "$_id"]}, "Specialty": {"$ifNull": ["$doctor.specialty", ""]}, "Appointments": 1}},
            {"$sort": {"Appointments": -1}},
        ]))
        if busiest_rows:
            st.dataframe(pd.DataFrame(busiest_rows), use_container_width=True, hide_index=True)
        else:
            st.info("No appointment data yet.")
        pending_rows = list(db.prescriptions.aggregate([
            {"$match": {"$or": [{"status": "Pending"}, {"status": {"$exists": False}}]}},
            {"$count": "Pending prescriptions"},
        ]))
        pending_rx = pending_rows[0]["Pending prescriptions"] if pending_rows else 0
        st.metric("Pending prescriptions", pending_rx)

elif staff["role"] == "doctor":
    doctor_id = staff.get("doctorId")
    doctor = db.doctors.find_one({"doctorId": doctor_id}, {"_id": 0})
    if not doctor:
        st.error("This login is not linked to an active doctor record. Ask the system maintainer to update the account.")
        st.stop()

    page_header("Doctor portal", f"Welcome, {doctor['name']}", f"{doctor['specialty']} · Your appointments and prescriptions")
    my_appointments = list(db.appointments.find({"doctorId": doctor_id}, {"_id": 0}).sort([("date", 1), ("time", 1)]))
    patient_ids = sorted({item["patientId"] for item in my_appointments if item.get("patientId")})
    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("My appointments", len(my_appointments))
    metric2.metric("My patients", len(patient_ids))
    metric3.metric("My prescriptions", db.prescriptions.count_documents({"doctorId": doctor_id}))

    doctor_section = st.radio(
        "Doctor workspace",
        ["My Schedule", "My Patients", "Visit History", "Prescriptions"],
        horizontal=True,
        key="doctor_section",
        label_visibility="collapsed",
    )

    if doctor_section == "My Schedule":
        show_pending_success("doctor_schedule")
        st.markdown("#### Assigned appointments")
        show_collection("appointments", {"doctorId": doctor_id}, limit=500)
        if my_appointments:
            st.markdown("#### Update visit status")
            appointment_choices = [a["appointmentId"] for a in my_appointments]
            c1, c2, c3 = st.columns([2, 1, 1])
            selected_appointment = c1.selectbox("Appointment ID", appointment_choices, key="doctor_appointment")
            new_status = c2.selectbox("Status", ["Scheduled", "Completed", "Cancelled"], key="doctor_status")
            if c3.button("Save status", use_container_width=True, key="doctor_save_status"):
                db.appointments.update_one(
                    {"appointmentId": selected_appointment, "doctorId": doctor_id},
                    {"$set": {"status": new_status}},
                )
                queue_success(f"Appointment {selected_appointment} status updated to {new_status}.", "doctor_schedule")
                st.rerun()

    if doctor_section == "My Patients":
        st.markdown("#### Patients assigned to my appointments")
        if patient_ids:
            show_collection("patients", {"patientId": {"$in": patient_ids}})
        else:
            st.info("You have no assigned patients yet.")

    if doctor_section == "Visit History":
        st.markdown("#### Visit history for my patients")
        if patient_ids:
            patients = list(db.patients.find({"patientId": {"$in": patient_ids}}, {"_id": 0, "patientId": 1, "name": 1}))
            patient_labels = {f"{p.get('name', 'Patient')} ({p['patientId']})": p["patientId"] for p in patients}
            selected_patient_label = st.selectbox("Select patient", list(patient_labels), key=f"doctor_history_{doctor_id}")
            render_patient_history(patient_labels[selected_patient_label], doctor_id=doctor_id)
        else:
            st.info("You have no assigned patients yet.")

    if doctor_section == "Prescriptions":
        show_pending_success("doctor_prescriptions")
        st.markdown("#### My prescriptions")
        show_collection("prescriptions", {"doctorId": doctor_id}, limit=500)
        eligible_appointments = [
            a for a in my_appointments if a.get("status") != "Cancelled"
        ]
        if eligible_appointments:
            appointment_labels = {
                f"{a['appointmentId']} · {a.get('date', '')} · {a['patientId']}": a
                for a in eligible_appointments
            }
            with st.expander("＋ Write a prescription"):
                medicine_count = st.number_input(
                    "Number of medicines",
                    min_value=1,
                    max_value=10,
                    value=1,
                    step=1,
                    key=f"medicine_count_{doctor_id}",
                )
                with st.form("prescription_form", clear_on_submit=True):
                    appointment_label = st.selectbox("Appointment", list(appointment_labels))
                    description = st.text_area("Clinical description / diagnosis", key=f"rx_description_{doctor_id}")
                    medicines = []
                    for medicine_index in range(int(medicine_count)):
                        st.markdown(f"**Medicine {medicine_index + 1}**")
                        c1, c2, c3, c4 = st.columns([1.4, 1, 1, 1])
                        medicine_name = c1.text_input("Medicine", key=f"rx_name_{doctor_id}_{medicine_index}")
                        dosage = c2.text_input("Dosage", placeholder="1 tablet", key=f"rx_dosage_{doctor_id}_{medicine_index}")
                        frequency = c3.text_input("Frequency", placeholder="Twice daily", key=f"rx_frequency_{doctor_id}_{medicine_index}")
                        duration_days = c4.number_input(
                            "Days", min_value=1, max_value=365, value=5,
                            key=f"rx_days_{doctor_id}_{medicine_index}",
                        )
                        medicines.append({
                            "name": medicine_name.strip(),
                            "dosage": dosage.strip(),
                            "frequency": frequency.strip(),
                            "durationDays": int(duration_days),
                        })
                    notes = st.text_area("Instructions / notes")
                    submitted = st.form_submit_button("Save prescription")
                    if submitted:
                        if not description.strip():
                            st.error("Write a clinical description or diagnosis before saving.")
                        elif any(not medicine["name"] or not medicine["dosage"] or not medicine["frequency"] for medicine in medicines):
                            st.error("Complete the medicine, dosage, and frequency for every medicine.")
                        else:
                            selected = appointment_labels[appointment_label]
                            prescription_id = f"RXU{uuid4().hex[:8].upper()}"
                            db.prescriptions.insert_one({
                                "prescriptionId": prescription_id,
                                "appointmentId": selected["appointmentId"],
                                "patientId": selected["patientId"],
                                "doctorId": doctor_id,
                                "status": "Pending",
                                "createdAt": datetime.now(timezone.utc).isoformat(),
                                "description": description.strip(),
                                "medicines": medicines,
                                "notes": notes.strip(),
                            })
                            queue_success(f"Prescription saved successfully. Prescription ID: {prescription_id}", "doctor_prescriptions")
                            st.rerun()

elif staff["role"] == "pharmacy":
    show_pending_success("pharmacy")
    page_header("Pharmacy portal", "Prescription queue", "Review doctors' prescriptions and record dispensing updates.")
    pending_query = {"$or": [{"status": "Pending"}, {"status": {"$exists": False}}]}
    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("Pending", db.prescriptions.count_documents(pending_query))
    metric2.metric("Dispensed", db.prescriptions.count_documents({"status": "Dispensed"}))
    metric3.metric("Unavailable", db.prescriptions.count_documents({"status": "Unavailable"}))

    filter_status = st.selectbox("Filter prescriptions", ["All", "Pending", "Dispensed", "Partially dispensed", "Unavailable"])
    if filter_status == "Pending":
        prescription_query = pending_query
    elif filter_status == "All":
        prescription_query = {}
    else:
        prescription_query = {"status": filter_status}

    prescriptions = list(db.prescriptions.find(prescription_query, {"_id": 0}).sort("createdAt", -1).limit(500))
    if prescriptions:
        patient_names = {
            patient["patientId"]: patient.get("name", "")
            for patient in db.patients.find(
                {"patientId": {"$in": list({p.get("patientId") for p in prescriptions if p.get("patientId")})}},
                {"_id": 0, "patientId": 1, "name": 1},
            )
        }
        for prescription in prescriptions:
            prescription["patientName"] = patient_names.get(prescription.get("patientId"), "")
            prescription.setdefault("status", "Pending")
        st.dataframe(pd.json_normalize(prescriptions), use_container_width=True, hide_index=True)
    else:
        st.info("No prescriptions match this filter.")

    prescription_ids = [p["prescriptionId"] for p in prescriptions if p.get("prescriptionId")]
    if prescription_ids:
        st.markdown("#### Update dispensing status")
        prescription_labels = {
            f"{p['prescriptionId']} · {patient_names.get(p.get('patientId'), p.get('patientId', ''))}": p
            for p in prescriptions if p.get("prescriptionId")
        }
        with st.form("pharmacy_update_form"):
            selected_label = st.selectbox("Prescription", list(prescription_labels))
            dispensing_status = st.selectbox(
                "Dispensing status", ["Pending", "Dispensed", "Partially dispensed", "Unavailable"]
            )
            pharmacy_note = st.text_area("Pharmacy note", placeholder="Optional note for the care team")
            updated = st.form_submit_button("Save pharmacy update")
            if updated:
                selected = prescription_labels[selected_label]
                update_fields = {
                    "status": dispensing_status,
                    "pharmacyNote": pharmacy_note.strip(),
                    "pharmacyUpdatedBy": staff["username"],
                    "pharmacyUpdatedAt": datetime.now(timezone.utc).isoformat(),
                }
                if dispensing_status == "Dispensed":
                    update_fields["dispensedAt"] = datetime.now(timezone.utc).isoformat()
                db.prescriptions.update_one(
                    {"prescriptionId": selected["prescriptionId"]},
                    {"$set": update_fields},
                )
                queue_success(f"Prescription {selected['prescriptionId']} updated to {dispensing_status}.", "pharmacy")
                st.rerun()

else:
    st.error("This staff account has an unsupported role. Contact the system maintainer.")

