# Kanti Hospital Management System

Academic NoSQL project for Kanti Hospital, Kanti Nagar, Bannimantap, Mysuru, Karnataka 570015. Built with Python, Streamlit, and MongoDB using Jet Black, Cerulean Blue, and Neon Rose.

The app source is in `HMS/`; Streamlit entrypoint: `HMS/app.py`.

## Staff roles

- Reception manages patient registration and appointments.
- Doctors see their assigned appointments and patients, write a clinical description with one or more medicines, and see pharmacy updates.
- Pharmacy views prescriptions and updates dispensing status.

Run `python setup_staff.py` from the `HMS/` folder to choose which logins to create. Each role is prompted separately; answering `n` skips it and moves on.

## Run locally

1. Open PowerShell in `HMS/`.
2. Install packages: `python -m pip install -r requirements.txt`.
3. Start MongoDB locally or provide your Atlas URI when prompted.
4. Seed fictional data: `python seed_data.py`. This leaves 10 sample doctors and relinks sample appointments, prescriptions, and doctor logins from removed IDs.
5. Create staff accounts: `python setup_staff.py`.
6. Run: `python -m streamlit run app.py`.

The seed script maintains 20 patients, appointments, and prescriptions with 10 doctors. Booking blocks dates before today. For Streamlit Cloud, set `MONGODB_URI` in app Secrets. Never commit database credentials or `.streamlit/secrets.toml`.
