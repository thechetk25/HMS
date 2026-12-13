"""Kanti Hospital staff portal: Streamlit + MongoDB."""

from datetime import date
import hashlib
import hmac
import os
from uuid import uuid4

import pandas as pd
import streamlit as st
from pymongo import MongoClient


st.set_page_config(page_title="Kanti Hospital | Staff Portal", page_icon="🏥", layout="wide")

JET_BLACK = "#0A0A0A"
CERULEAN_BLUE = "#007BA7"
NEON_ROSE = "#FF2D95"

st.markdown(
    f"""
    <style>
    :root {{
        --jet-black: {JET_BLACK}; --cerulean-blue: {CERULEAN_BLUE};
        --neon-rose: {NEON_ROSE}; --soft-white: #F4F7FA; --muted: #A7B2BC;
    }}
    .stApp {{ background: var(--jet-black); color: var(--soft-white); }}
    [data-testid="stHeader"] {{ background: rgba(10,10,10,.9); }}
    [data-testid="stSidebar"] {{ background: #101419; border-right: 1px solid rgba(0,123,167,.35); }}
    .block-container {{ max-width: 1450px; padding-top: 1.35rem; }}
    .kanti-banner {{
        position: relative; overflow: hidden; padding: 1.65rem 1.9rem;
        border: 1px solid rgba(0,123,167,.65); border-radius: 22px;
        background: linear-gradient(115deg, rgba(0,123,167,.24), #101419 50%, rgba(255,45,149,.13));
        box-shadow: 0 16px 46px rgba(0,0,0,.32);
    }}
    .kanti-kicker {{ color: #63D2F2; font-size: .76rem; font-weight: 800; letter-spacing: .22em; text-transform: uppercase; }}
    .kanti-title {{ color: var(--soft-white); font-size: clamp(2rem,4vw,3.1rem); font-weight: 850; letter-spacing: -.04em; margin: .3rem 0; }}
    .kanti-address {{ color: var(--muted); font-size: .98rem; margin-top: .55rem; }}
    .kanti-cross {{ color: var(--neon-rose); font-size: 1.35rem; margin-right: .45rem; }}
    .section-eyebrow {{ color: #63D2F2; font-size: .75rem; font-weight: 800; letter-spacing: .15em; text-transform: uppercase; }}
    .stButton > button, .stFormSubmitButton > button {{
        background: var(--cerulean-blue); color: white; border: 1px solid #23B4E2;
        border-radius: 10px; font-weight: 700; transition: .18s ease;
    }}
    .stButton > button:hover, .stFormSubmitButton > button:hover {{ background: var(--neon-rose); border-color: var(--neon-rose); color: white; }}
    [data-testid="stMetric"] {{ background: #111820; border: 1px solid rgba(0,123,167,.4); padding: 1rem; border-radius: 16px; }}
    [data-testid="stMetricLabel"] {{ color: var(--muted); }}
    [data-testid="stMetricValue"] {{ color: var(--soft-white); }}
    .stTabs [data-baseweb="tab-list"] {{ gap: .45rem; border-bottom: 1px solid rgba(0,123,167,.35); }}
    .stTabs [data-baseweb="tab"] {{ color: var(--muted); border-radius: 10px 10px 0 0; padding: .65rem 1rem; }}
    .stTabs [aria-selected="true"] {{ color: var(--soft-white) !important; border-bottom-color: var(--neon-rose) !important; }}
    div[data-baseweb="input"] > div, div[data-baseweb="select"] > div,
    div[data-baseweb="textarea"] > div {{ background: #111820; border-color: #344450; }}
    [data-testid="stDataFrame"] {{ border: 1px solid rgba(0,123,167,.38); border-radius: 12px; overflow: hidden; }}
    .login-card {{ background: #111820; border: 1px solid rgba(0,123,167,.45); border-radius: 16px; padding: 1rem; }}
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
    st.markdown(
        """
        <div class="kanti-banner">
            <div class="kanti-kicker"><span class="kanti-cross">✚</span>Care with confidence</div>
            <div class="kanti-title">Kanti Hospital</div>
            <div class="kanti-address">Kanti Nagar, Bannimantap, Mysuru, Karnataka</div>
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
            "role": record["role"],
            "doctorId": record.get("doctorId"),
        }
        st.rerun()
    st.error("Login failed. Check your username, password, and selected staff role.")


def show_collection(collection_name, query=None, limit=250):
    rows = list(db[collection_name].find(query or {}, {"_id": 0}).limit(limit))
    if rows:
        st.dataframe(pd.json_normalize(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No records found.")


def page_header(eyebrow, title, description):
    st.markdown(f'<div class="section-eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.subheader(title)
    st.caption(description)


show_brand()
st.caption("Hospital Management System · Fictional academic demonstration data")

if "staff_user" not in st.session_state:
    st.markdown("### Secure staff sign-in")
    st.caption("Choose your staff portal and sign in with the account created for you.")
    doctor_tab, reception_tab = st.tabs(["Doctor Login", "Reception Login"])

    with doctor_tab:
        with st.form("doctor_login_form"):
            doctor_username = st.text_input("Doctor username", key="doctor_username")
            doctor_password = st.text_input("Password", type="password", key="doctor_password")
            doctor_submit = st.form_submit_button("Sign in as doctor", use_container_width=True)
            if doctor_submit:
                attempt_login(doctor_username, doctor_password, "doctor")

    with reception_tab:
        with st.form("reception_login_form"):
            reception_username = st.text_input("Reception username", key="reception_username")
            reception_password = st.text_input("Password", type="password", key="reception_password")
            reception_submit = st.form_submit_button("Sign in at reception", use_container_width=True)
            if reception_submit:
                attempt_login(reception_username, reception_password, "reception")
    st.stop()


staff = st.session_state.staff_user
with st.sidebar:
    st.markdown("## Kanti Hospital")
    st.caption("Kanti Nagar · Bannimantap · Mysuru")
    st.divider()
    st.write(f"Signed in as **{staff['username']}**")
    st.caption("Doctor" if staff["role"] == "doctor" else "Reception")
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

    patients_tab, appointments_tab, doctors_tab = st.tabs(["Patients", "Appointments", "Doctors"])

    with patients_tab:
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
                        st.success(f"Patient registered: {patient_id}")
                        st.rerun()

    with appointments_tab:
        st.markdown("#### Appointment desk")
        show_collection("appointments", limit=500)

        with st.expander("＋ Book an appointment"):
            patients = list(db.patients.find({}, {"_id": 0, "patientId": 1, "name": 1}))
            doctors = list(db.doctors.find({}, {"_id": 0, "doctorId": 1, "name": 1, "specialty": 1}))
            if not patients or not doctors:
                st.warning("Add at least one patient and one doctor before booking.")
            else:
                patient_labels = {f"{p['name']} ({p['patientId']})": p["patientId"] for p in patients}
                doctor_labels = {f"{d['name']} · {d['specialty']}": d["doctorId"] for d in doctors}
                with st.form("appointment_form", clear_on_submit=True):
                    c1, c2 = st.columns(2)
                    patient_label = c1.selectbox("Patient", list(patient_labels))
                    doctor_label = c2.selectbox("Doctor", list(doctor_labels))
                    c3, c4 = st.columns(2)
                    appointment_date = c3.date_input("Date", value=date.today())
                    appointment_time = c4.time_input("Time")
                    reason = st.text_input("Reason for visit")
                    submitted = st.form_submit_button("Book appointment")
                    if submitted:
                        appointment_id = f"APTU{uuid4().hex[:8].upper()}"
                        db.appointments.insert_one({
                            "appointmentId": appointment_id,
                            "patientId": patient_labels[patient_label],
                            "doctorId": doctor_labels[doctor_label],
                            "date": appointment_date.isoformat(),
                            "time": appointment_time.strftime("%H:%M"),
                            "status": "Scheduled",
                            "reason": reason.strip() or "General consultation",
                        })
                        st.success(f"Appointment booked: {appointment_id}")
                        st.rerun()

        appointment_ids = db.appointments.distinct("appointmentId")
        if appointment_ids:
            st.markdown("#### Update appointment status")
            c1, c2, c3 = st.columns([2, 1, 1])
            selected_appointment = c1.selectbox("Appointment ID", sorted(appointment_ids))
            new_status = c2.selectbox("Status", ["Scheduled", "Completed", "Cancelled"], key="reception_status")
            if c3.button("Save status", use_container_width=True):
                db.appointments.update_one({"appointmentId": selected_appointment}, {"$set": {"status": new_status}})
                st.success("Appointment status updated.")
                st.rerun()

    with doctors_tab:
        st.markdown("#### Medical team")
        specialty = st.selectbox("Filter by specialty", ["All"] + sorted(db.doctors.distinct("specialty")))
        show_collection("doctors", {"specialty": specialty} if specialty != "All" else {})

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

    schedule_tab, my_patients_tab, prescriptions_tab = st.tabs(["My Schedule", "My Patients", "Prescriptions"])

    with schedule_tab:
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
                st.success("Visit status updated.")
                st.rerun()

    with my_patients_tab:
        st.markdown("#### Patients assigned to my appointments")
        if patient_ids:
            show_collection("patients", {"patientId": {"$in": patient_ids}})
        else:
            st.info("You have no assigned patients yet.")

    with prescriptions_tab:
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
                with st.form("prescription_form", clear_on_submit=True):
                    appointment_label = st.selectbox("Appointment", list(appointment_labels))
                    medicine_name = st.text_input("Medicine")
                    c1, c2 = st.columns(2)
                    dosage = c1.text_input("Dosage", placeholder="e.g. 1 tablet")
                    frequency = c2.text_input("Frequency", placeholder="e.g. twice daily")
                    duration_days = st.number_input("Duration in days", min_value=1, max_value=365, value=5)
                    notes = st.text_area("Instructions / notes")
                    submitted = st.form_submit_button("Save prescription")
                    if submitted:
                        if not medicine_name.strip() or not dosage.strip() or not frequency.strip():
                            st.error("Enter the medicine, dosage, and frequency.")
                        else:
                            selected = appointment_labels[appointment_label]
                            prescription_id = f"RXU{uuid4().hex[:8].upper()}"
                            db.prescriptions.insert_one({
                                "prescriptionId": prescription_id,
                                "appointmentId": selected["appointmentId"],
                                "patientId": selected["patientId"],
                                "doctorId": doctor_id,
                                "medicines": [{
                                    "name": medicine_name.strip(),
                                    "dosage": dosage.strip(),
                                    "frequency": frequency.strip(),
                                    "durationDays": int(duration_days),
                                }],
                                "notes": notes.strip(),
                            })
                            st.success(f"Prescription saved: {prescription_id}")
                            st.rerun()

else:
    st.error("This staff account has an unsupported role. Contact the system maintainer.")

