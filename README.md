# Kanti Hospital Management System

Academic NoSQL project for Kanti Hospital, Kanti Nagar, Bannimantap, Mysuru, Karnataka 570015. Built with Python, Streamlit, and MongoDB using Jet Black, Cerulean Blue, and Neon Rose.

The app source is in `HMS/`; the Streamlit entrypoint is `HMS/app.py`.

## Staff roles

- **Reception:** register patients, book appointments, update appointment status, and browse doctors.
- **Doctor:** view assigned appointments and patients, update visit status, create prescriptions, and see pharmacy updates.
- **Pharmacy:** review prescriptions and update dispensing status and notes.

Run `python setup_staff.py` from the `HMS/` folder. It asks separately whether to set up Reception, Doctor, and Pharmacy accounts; answering `n` skips that role and continues. Passwords are entered hidden and stored as salted PBKDF2 hashes. No demo credentials are hard-coded.

## Run locally

1. Open PowerShell in `HMS/`.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Start MongoDB locally or provide your Atlas URI when prompted.
4. Seed fictional records: `python seed_data.py`.
5. Create whichever staff accounts you need: `python setup_staff.py`.
6. Run the app: `python -m streamlit run app.py`.

The app uses the `HMS` database with `patients`, `doctors`, `appointments`, `prescriptions`, and `staff_users` collections. For Streamlit Cloud, set `MONGODB_URI` in app Secrets. Never commit MongoDB credentials or `.streamlit/secrets.toml`.

The welcome page uses illustrative CC0 Wikimedia Commons photos; they are not actual photos of Kanti Hospital.
