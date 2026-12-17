"""Insert 20 fictional sample documents into each HMS collection."""

from datetime import date, timedelta
from getpass import getpass
import os

from pymongo import MongoClient


mongo_uri = os.getenv("MONGODB_URI")
if not mongo_uri:
    mongo_uri = getpass("Atlas URI (input hidden; press Enter for local MongoDB): ").strip()
if not mongo_uri:
    mongo_uri = "mongodb://127.0.0.1:27017/"

client = MongoClient(mongo_uri, serverSelectionTimeoutMS=10000)
db = client["HMS"]

first_names = [
    "Chetan", "Shravani", "Asif", "Rekha", "Channappa", "Ganavi", "Mallu", "Deepa",
    "Mantu", "Paru", "Shiva", "Pinki", "Suraj", "Kanvi", "Akshay", "Laxmi",
    "Manoj", "Shweta", "Vikram", "Souju",
]
areas = [
    "Vijayanagar", "Hebbal", "Kuvempunagar", "Saraswathipuram", "Gokulam",
    "Jayalakshmipuram", "Nazarbad", "Bogadi", "VV Mohalla", "Bannimantap",
]
specialties = [
    "Cardiology", "General Medicine", "Pediatrics", "Orthopedics", "Dermatology",
    "Neurology", "ENT", "Ophthalmology", "Gynecology", "Dentistry",
]

patients = []
doctors = []
appointments = []
prescriptions = []
today = date.today()

for i in range(20):
    patient_id = f"PAT{i + 1:04d}"
    doctor_id = f"DOC{i % 10 + 1:04d}"
    appointment_id = f"APT{i + 1:04d}"
    prescription_id = f"RX{i + 1:04d}"
    patients.append({
        "patientId": patient_id,
        "name": first_names[i],
        "age": 18 + (i * 3) % 65,
        "gender": "Female" if i % 2 else "Male",
        "phone": f"900000{1000 + i:04d}",
        "address": {"area": areas[i % len(areas)], "city": "Mysuru", "state": "Karnataka", "pinCode": f"570{1 + i:03d}"},
        "bloodGroup": ["A+", "B+", "O+", "AB+", "A-", "O-"][i % 6],
    })
    visit_date = today + timedelta(days=(i % 9) - 4)
    status = ["Scheduled", "Completed", "Cancelled"][i % 3]
    appointments.append({
        "appointmentId": appointment_id,
        "patientId": patient_id,
        "doctorId": doctor_id,
        "date": visit_date.isoformat(),
        "time": f"{9 + i % 8:02d}:{(i * 15) % 60:02d}",
        "status": status,
        "reason": ["Routine check-up", "Headache", "Fever", "Follow-up", "Joint pain"][i % 5],
    })
    prescriptions.append({
        "prescriptionId": prescription_id,
        "appointmentId": appointment_id,
        "patientId": patient_id,
        "doctorId": doctor_id,
        "description": "Fictional sample treatment description for academic demonstration.",
        "medicines": [
            {"name": f"SampleMed-{i + 1}", "dosage": "1 tablet", "frequency": "twice daily", "durationDays": 5},
            {"name": f"SampleCare-{i + 1}", "dosage": "500 mg", "frequency": "once daily", "durationDays": 3},
        ],
        "notes": "Fictional sample prescription for academic demonstration.",
    })

for i in range(10):
    # The General Medicine doctor is available six days each week (Monday to Saturday).
    available_days = (
        ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        if i == 1
        else (["Monday", "Wednesday", "Friday"] if i % 2 == 0 else ["Tuesday", "Thursday", "Saturday"])
    )
    doctors.append({
        "doctorId": f"DOC{i + 1:04d}",
        "name": f"Dr. {first_names[(i + 5) % len(first_names)]} {['Rao', 'Shetty', 'Kumar', 'Murthy'][i % 4]}",
        "specialty": specialties[i % len(specialties)],
        "phone": f"910000{1000 + i:04d}",
        "availableDays": available_days,
    })

collections = {
    "patients": ("patientId", patients),
    "doctors": ("doctorId", doctors),
    "appointments": ("appointmentId", appointments),
    "prescriptions": ("prescriptionId", prescriptions),
}

try:
    client.admin.command("ping")
    # Reassign references from the removed sample doctors before deleting their documents.
    for old_index in range(10, 20):
        old_doctor_id = f"DOC{old_index + 1:04d}"
        replacement_doctor_id = f"DOC{old_index % 10 + 1:04d}"
        for collection_name in ("appointments", "prescriptions", "staff_users"):
            db[collection_name].update_many(
                {"doctorId": old_doctor_id},
                {"$set": {"doctorId": replacement_doctor_id}},
            )
    removed_doctor_ids = [f"DOC{i:04d}" for i in range(11, 21)]
    db.doctors.delete_many({"doctorId": {"$in": removed_doctor_ids}})

    for collection_name, (key, documents) in collections.items():
        collection = db[collection_name]
        for document in documents:
            collection.replace_one({key: document[key]}, document, upsert=True)
        print(f"{collection_name}: {collection.count_documents({})} total documents")
    print("Seeded doctor records: 10 (sample appointments and accounts were relinked).")
    print("Seed data is ready. The script can be run again without duplicating these sample IDs.")
except Exception as error:
    print("Could not seed MongoDB:", error)
finally:
    client.close()

