"""Demonstrate Create, Read, Update, and Delete with PyMongo."""

import os

from pymongo import MongoClient


client = MongoClient(os.getenv("MONGODB_URI", "mongodb://127.0.0.1:27017/"), serverSelectionTimeoutMS=5000)
patients = client["HMS"]["patients"]
demo_id = "PAT_DEMO_CRUD"

try:
    client.admin.command("ping")

    # Clean up a leftover demo document if a previous run stopped early.
    patients.delete_one({"patientId": demo_id})

    # CREATE
    demo_patient = {
        "patientId": demo_id,
        "name": "Demo Patient",
        "age": 25,
        "gender": "Female",
        "phone": "9000000999",
        "address": {
            "area": "Vijayanagar",
            "city": "Mysuru",
            "state": "Karnataka",
            "pinCode": "570017",
        },
        "bloodGroup": "O+",
        "recordType": "CRUD demonstration only",
    }
    patients.insert_one(demo_patient)
    print("CREATE: inserted", demo_id)

    # READ
    found = patients.find_one({"patientId": demo_id}, {"_id": 0})
    print("READ:", found)

    # UPDATE
    patients.update_one({"patientId": demo_id}, {"$set": {"age": 26}})
    updated = patients.find_one({"patientId": demo_id}, {"_id": 0})
    print("UPDATE: age is now", updated["age"])

    # DELETE only the dedicated demonstration record.
    result = patients.delete_one({"patientId": demo_id})
    print("DELETE: removed", result.deleted_count, "demo record")

except Exception as error:
    print("CRUD demo could not complete:", error)
finally:
    client.close()

