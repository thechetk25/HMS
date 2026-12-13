# Kanti Hospital Management System

Academic NoSQL project for Kanti Hospital, Kanti Nagar, Bannimantap, Mysuru, Karnataka 570015. Built with Python, Streamlit, and MongoDB using Jet Black, Cerulean Blue, and Neon Rose.

The app source is in `HMS/`; the Streamlit entrypoint is `HMS/app.py`.

## Staff roles

- Reception manages patient registration and appointments.
- Doctors see their assigned appointments and patients, write prescriptions, and see pharmacy status updates.
- Pharmacy views prescriptions and updates dispensing status and notes.

Use `python setup_staff.py` from the `HMS/` folder to create accounts. The script asks separately whether to set up Reception, Doctor, and Pharmacy; answering `n` skips that role and continues. Passwords are entered hidden and stored as salted PBKDF2 hashes.

## Run locally

1. Open PowerShell in `HMS/`.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Start MongoDB locally or provide your Atlas URI when prompted.
4. Seed fictional records: `python seed_data.py`.
5. Create the staff accounts you need: `python setup_staff.py`.
6. Run the app: `python -m streamlit run app.py`.

For Streamlit Cloud, set `MONGODB_URI` in app Secrets. Never commit database credentials or `.streamlit/secrets.toml`. The welcome page is text-based and contains no hospital photos.
