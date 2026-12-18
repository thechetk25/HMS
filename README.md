# Kanti Hospital Management System

Academic NoSQL project for Kanti Hospital, Kanti Nagar, Bannimantap, Mysuru, Karnataka. Built with Python, Streamlit, and MongoDB using Ice Silver (#DDE3E8), Deep Aubergine (#3A0F34), and Marigold (#EAAA00).

## Staff access

- Reception can register patients, book appointments, update appointment status, and view the doctor directory.
- The top header displays the signed-in staff member's name and username. New staff display names are entered during account setup; doctor names come from their linked doctor record when no account name is stored.
- Reception can correct a patient's name, age, gender, phone, address, pincode, or blood group; each correction records who updated it and when.
- Reception can filter appointments by patient, doctor, date, and status; booking rejects a time slot already assigned to that doctor unless the earlier appointment was cancelled.
- Reception reports use MongoDB aggregation pipelines to show appointment totals by status and day, busiest doctors, and pending prescriptions.
- Reception can open a patient visit timeline combining appointments, clinical descriptions, medicines, and pharmacy status.
- Doctors can view their assigned appointments and patient records, update visit status, and create prescriptions.
- Doctors can view a visit timeline for their assigned patients, restricted to appointments and prescriptions linked to that doctor.
- Pharmacy staff can view prescriptions and update dispensing status and notes.
- Prescriptions include a required clinical description and support up to 10 medicines.
- Appointment booking blocks dates before today.
- The General Medicine doctor is available Monday through Saturday. The booking calendar greys out past dates and weekdays when the selected doctor is unavailable.
- Booking times are selected from half-hour slots between 9:00 AM and 5:00 PM, and successful registration, booking, and update actions show confirmation messages with record IDs where applicable.
- Run `python setup_staff.py` and answer `y` or `n` for reception, doctor, and pharmacy in order. Skipping one role continues to the next. Passwords are entered without echo and stored as PBKDF2 hashes in MongoDB; credentials are not hard-coded.

## Run locally

1. Install dependencies: `python -m pip install -r requirements.txt`.
2. Start local MongoDB, or provide an Atlas URI when prompted by the scripts.
3. Seed fictional sample data: `python seed_data.py` (20 patients, 10 doctors, 20 appointments, and 20 prescriptions).
4. Create staff accounts: `python setup_staff.py`.
5. Start the app: `python -m streamlit run app.py`.

The hospital address is Kanti Nagar, Bannimantap, Mysuru, Karnataka 570015. The sample data has 10 doctors and 20 patients, appointments, and prescriptions. Running `seed_data.py` relinks sample records and staff logins from removed doctor IDs to the remaining 10. The app uses the `HMS` database and `patients`, `doctors`, `appointments`, `prescriptions`, and `staff_users` collections. For Streamlit Cloud, set `MONGODB_URI` in app Secrets. Never commit database credentials or `.streamlit/secrets.toml`.

The app uses the Kanti Hospital transparent logo in its header. Its responsive landing panel uses HTML, CSS, and JavaScript for the animated hero and Mysuru clock, with native Streamlit service buttons connected to the Python app.

