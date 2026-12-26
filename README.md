# LifeLink

A web app that registers organ donors and recipients and ranks compatible
recipients. Student demo, not for medical use.

## Features
- Donor and recipient registration with consent and input validation
- Password-protected admin dashboard
- ABO blood-group filtering
- Ranking with logistic regression, showing what raised each score
- CSRF protection and parameterised SQL queries
- Automated tests

## Tech
Python, Flask, SQLite, scikit-learn, HTML, CSS, pytest

## Run
Windows: double-click `run.bat`. Mac or Linux: `sh run.sh`.
Or run manually:
    pip install -r requirements.txt
    python app.py

Open http://127.0.0.1:5000. The admin password is printed in the terminal.
You can set your own with the ADMIN_PASSWORD environment variable.

## Test
    python -m pytest

## Limitations
- The model is trained on synthetic data with made-up weights.
- Real matching also needs tissue typing, crossmatching, organ size and
  medical review.
- Not ready for real patient data: no encryption, audit log or user accounts.
- In India, allocation is regulated under the Transplantation of Human Organs
  and Tissues Act and coordinated through NOTTO.
