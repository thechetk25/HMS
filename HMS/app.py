"""Simple Streamlit interface for the Mysuru Hospital Management System."""

from datetime import date
import os
from uuid import uuid4

import pandas as pd
import streamlit as st
from pymongo import MongoClient


st.set_page_config(page_title="Mysuru Hospital Management", page_icon="🏥", layout="wide")
st.title("🏥 Mysuru Hospital Management System")
st.caption("Academic demo using Python, Streamlit, and MongoDB. All sample records are fictional.")


@st.cache_resource
def connect_db():
    # Streamlit Cloud can use an MONGODB_URI secret. Local runs default to MongoDB on this PC.
    try:
        mongo_uri = st.secrets["MONGODB_URI"]
    except Exception:
        mongo_uri = os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017/")
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    return client["HMS"]


try:
    db = connect_db()
except Exception:
    st.error(
        "MongoDB connection failed. For a local run, start MongoDB on this computer. "
        "For Streamlit Cloud, add an Atlas connection string as the MONGODB_URI secret "
        "in the app settings, then reboot the app."
    )
    st.stop()


def show_collection(collection_name, query=None):
    rows = list(db[collection_name].find(query or {}, {"_id": 0}))
    if rows:
        st.dataframe(pd.json_normalize(rows), use_container_width=True, hide_index=True)
    else:
        st.info("No records found.")


patients_tab, doctors_tab, appointments_tab, prescriptions_tab = st.tabs(
    ["Patients", "Doctors", "Appointments", "Prescriptions"]
)

with patients_tab:
    st.subheader("Patients")
    search = st.text_input("Filter by patient name", key="patient_search")
    patient_query = {"name": {"$regex": search, "$options": "i"}} if search else {}
    show_collection("patients", patient_query)

    with st.expander("Register a patient"):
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
            blood_group = st.selectbox("Blood group", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])
            pin_code = st.text_input("Pincode", max_chars=6)
            submitted = st.form_submit_button("Add patient")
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
                        "address": {
                            "area": area,
                            "city": "Mysuru",
                            "state": "Karnataka",
                            "pinCode": pin_code.strip(),
                        },
                        "bloodGroup": blood_group,
                    })
                    st.success(f"Patient added with ID {patient_id}. Refresh the page to see the updated list.")

with doctors_tab:
    st.subheader("Doctors")
    specialty = st.selectbox(
        "Filter by specialty",
        ["All"] + sorted(db.doctors.distinct("specialty")),
        key="specialty_filter",
    )
    show_collection("doctors", {"specialty": specialty} if specialty != "All" else {})

with appointments_tab:
    st.subheader("Appointments")
    show_collection("appointments")

    with st.expander("Book an appointment"):
        patients = list(db.patients.find({}, {"_id": 0, "patientId": 1, "name": 1}))
        doctors = list(db.doctors.find({}, {"_id": 0, "doctorId": 1, "name": 1, "specialty": 1}))
        if not patients or not doctors:
            st.warning("Add at least one patient and one doctor before booking.")
        else:
            patient_labels = {f"{p['name']} ({p['patientId']})": p["patientId"] for p in patients}
            doctor_labels = {f"{d['name']} — {d['specialty']} ({d['doctorId']})": d["doctorId"] for d in doctors}
            with st.form("appointment_form", clear_on_submit=True):
                patient_label = st.selectbox("Patient", list(patient_labels))
                doctor_label = st.selectbox("Doctor", list(doctor_labels))
                appointment_date = st.date_input("Date", value=date.today())
                appointment_time = st.time_input("Time")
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
                    st.success(f"Appointment booked with ID {appointment_id}. Refresh the page to see it.")

    appointment_ids = db.appointments.distinct("appointmentId")
    if appointment_ids:
        selected_appointment = st.selectbox("Appointment to update", sorted(appointment_ids))
        new_status = st.selectbox("New status", ["Scheduled", "Completed", "Cancelled"], key="new_status")
        if st.button("Update appointment status"):
            db.appointments.update_one(
                {"appointmentId": selected_appointment}, {"$set": {"status": new_status}}
            )
            st.success(f"{selected_appointment} updated to {new_status}. Refresh the page to see it.")

with prescriptions_tab:
    st.subheader("Prescriptions")
    show_collection("prescriptions")

