# Mysuru Hospital Management System

Academic NoSQL assignment built with Python, Streamlit, and MongoDB. The application source is in `HMS/`.

## Run locally

1. Open PowerShell in the `HMS` folder.
2. Install dependencies: `python -m pip install -r requirements.txt`.
3. Start MongoDB locally, or set `MONGODB_URI` to your MongoDB Atlas URI.
4. Seed 20 fictional sample records per collection: `python seed_data.py`.
5. Run the app: `python -m streamlit run app.py`.

The app uses the `HMS` database and the `patients`, `doctors`, `appointments`, and `prescriptions` collections. For Streamlit Cloud, set `MONGODB_URI` in the app's Secrets settings. Never commit database credentials or secrets.
