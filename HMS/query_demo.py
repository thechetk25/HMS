"""Demonstrate filtering, sorting, and aggregation with PyMongo."""

import os
from pprint import pprint

from pymongo import MongoClient


client = MongoClient(os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017/"), serverSelectionTimeoutMS=5000)
db = client["HMS"]

try:
    client.admin.command("ping")

    print("\n1. FILTER: Patients in Vijayanagar, Mysuru")
    patients = list(
        db["patients"].find(
            {"address.area": "Vijayanagar", "address.city": "Mysuru"},
            {"_id": 0, "patientId": 1, "name": 1, "age": 1, "address.area": 1},
        )
    )
    pprint(patients)

    print("\n2. SORT: Appointments by date, newest first (up to 10)")
    appointments = list(
        db["appointments"].find(
            {}, {"_id": 0, "appointmentId": 1, "patientId": 1, "doctorId": 1, "date": 1, "status": 1}
        ).sort("date", -1).limit(10)
    )
    pprint(appointments)

    print("\n3. AGGREGATION: Appointment count by status")
    status_summary = list(db["appointments"].aggregate([
        {"$group": {"_id": "$status", "totalAppointments": {"$sum": 1}}},
        {"$sort": {"totalAppointments": -1, "_id": 1}},
    ]))
    pprint(status_summary)

    print("\n4. AGGREGATION: Appointment count by doctor")
    doctor_summary = list(db["appointments"].aggregate([
        {"$group": {"_id": "$doctorId", "totalAppointments": {"$sum": 1}}},
        {"$sort": {"totalAppointments": -1, "_id": 1}},
    ]))
    pprint(doctor_summary)

except Exception as error:
    print("Query demo could not complete:", error)
finally:
    client.close()

