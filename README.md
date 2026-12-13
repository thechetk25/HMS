# Kanti Hospital Management System

Academic NoSQL project for Kanti Hospital, Kanti Nagar, Bannimantap, Mysuru, Karnataka. Built with Python, Streamlit, and MongoDB using Jet Black, Cerulean Blue, and Neon Rose.

Application source is in the `HMS/` folder.

## Staff access

- Reception can register patients, book appointments, update appointment status, and view the doctor directory.
- Doctors can view their own appointments and assigned patient records, update visit status, and create prescriptions.
- Run `python setup_staff.py` from the `HMS/` folder to create one reception login and one doctor login. Passwords are entered hidden and stored as PBKDF2 hashes; none are hard-coded in the app.

## Run locally

1. Open PowerShell in `HMS/`.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Start local MongoDB, or provide your Atlas URI when prompted by the scripts.
4. Seed the fictional sample records: `python seed_data.py`.
5. Create staff accounts: `python setup_staff.py`.
6. Run the app: `python -m streamlit run app.py`.

The database is `HMS`; its collections are `patients`, `doctors`, `appointments`, `prescriptions`, and `staff_users`. For Streamlit Cloud, set `MONGODB_URI` in app Secrets. Never commit database credentials or `.streamlit/secrets.toml`.
