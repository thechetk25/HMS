"""Create hashed reception and doctor demo accounts for Kanti Hospital."""

import getpass
import hashlib
import os
import secrets

from pymongo import MongoClient


ITERATIONS = 310_000


def read_connection_uri():
    uri = os.getenv("MONGODB_URI")
    if not uri:
        uri = getpass.getpass("MongoDB URI (input hidden; press Enter for local MongoDB): ").strip()
    return uri or "mongodb://127.0.0.1:27017/"


def read_new_password():
    while True:
        password = getpass.getpass("New password (minimum 10 characters; input hidden): ")
        confirmation = getpass.getpass("Confirm password: ")
        if password != confirmation:
            print("Passwords do not match. Try again.")
        elif len(password) < 10:
            print("Use at least 10 characters.")
        else:
            return password


def create_account(users, doctors, role):
    print(f"\nCreate the {role} login")
    username = input(f"{role.title()} username: ").strip().lower()
    if not username:
        print("Skipped: username cannot be empty.")
        return
    name = input(f"{role.title()} staff member's display name: ").strip()
    if not name:
        print("Skipped: display name cannot be empty.")
        return

    doctor_id = None
    if role == "doctor":
        doctor_records = list(doctors.find({}, {"_id": 0, "doctorId": 1, "name": 1, "specialty": 1}))
        if not doctor_records:
            print("Skipped: add at least one doctor to the doctors collection first.")
            return
        print("Available doctor records:")
        for doctor in doctor_records:
            print(f"  {doctor['doctorId']} — {doctor.get('name', 'Doctor')} ({doctor.get('specialty', 'Unspecified')})")
        doctor_id = input("Doctor ID to link to this login: ").strip()
        if not any(record["doctorId"] == doctor_id for record in doctor_records):
            print("Skipped: that doctor ID was not found.")
            return

    existing = users.find_one({"username": username})
    if existing and input("This username exists. Replace its password and role? (y/N): ").strip().lower() != "y":
        print("Skipped existing account.")
        return

    password = read_new_password()
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS).hex()
    account = {
        "username": username,
        "name": name,
        "role": role,
        "salt": salt.hex(),
        "passwordHash": password_hash,
        "iterations": ITERATIONS,
    }
    if doctor_id:
        account["doctorId"] = doctor_id
    users.replace_one({"username": username}, account, upsert=True)
    print(f"Created {role} login: {username}")


def ask_to_set_up(role):
    answer = input(f"Set up a {role} login now? [y/N]: ").strip().lower()
    if answer in {"y", "yes"}:
        return True
    print(f"Skipped {role} setup; continuing to the next role.")
    return False


def main():
    client = MongoClient(read_connection_uri(), serverSelectionTimeoutMS=8000)
    try:
        client.admin.command("ping")
        db = client["HMS"]
        users = db["staff_users"]
        users.create_index("username", unique=True)
        for role in ("reception", "doctor", "pharmacy"):
            if ask_to_set_up(role):
                create_account(users, db["doctors"], role)
        print("\nStaff account setup finished. Passwords are stored as PBKDF2 hashes.")
    except Exception as error:
        print("Could not set up staff accounts:", error)
    finally:
        client.close()


if __name__ == "__main__":
    main()

