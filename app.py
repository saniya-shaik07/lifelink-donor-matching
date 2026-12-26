"""LifeLink: organ donation matching demo (not for medical use)."""
import os
import secrets
from functools import wraps
from pathlib import Path

from flask import (Flask, abort, flash, redirect, render_template, request,
                   session, url_for)

from db import init_db, query
from matcher import rank

ORGANS = ["Kidney", "Liver", "Heart", "Cornea"]
BLOOD_GROUPS = ["O", "A", "B", "AB"]


def number(form, field, low, high):
    """Read a whole number from the form and check its range."""
    try:
        value = int(form.get(field, ""))
    except ValueError:
        raise ValueError(f"{field.title()} must be a whole number.")
    if not low <= value <= high:
        raise ValueError(f"{field.title()} must be between {low} and {high}.")
    return value


def read_person(form, min_age):
    """Validate the fields that donors and recipients share."""
    name = form.get("name", "").strip()
    city = form.get("city", "").strip()
    if not (0 < len(name) <= 60 and 0 < len(city) <= 60):
        raise ValueError("Name and city are required (up to 60 characters).")
    if form.get("blood") not in BLOOD_GROUPS or form.get("organ") not in ORGANS:
        raise ValueError("Choose a valid blood group and organ.")
    return (name, number(form, "age", min_age, 100), form["blood"],
            form["organ"], city)


def create_app(db_path=None, admin_password=None):
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(32)
    db_path = db_path or Path(__file__).with_name("lifelink.db")
    password = admin_password or os.environ.get("ADMIN_PASSWORD")
    if not password:
        password = secrets.token_urlsafe(8)
        print(f"Admin password for this run: {password}")
    init_db(db_path)

    def csrf_token():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(16)
        return session["csrf"]

    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            sent = request.form.get("csrf", "")
            if not secrets.compare_digest(sent.encode(), csrf_token().encode()):
                abort(400, "Form expired. Go back and refresh the page.")

    def admin_only(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("admin"):
                return redirect(url_for("login"))
            return view(*args, **kwargs)
        return wrapped

    @app.get("/")
    def home():
        return render_template("register.html", organs=ORGANS, blood=BLOOD_GROUPS)

    @app.post("/register/<role>")
    def register(role):
        if role not in ("donor", "recipient"):
            abort(404)
        form = request.form
        try:
            if role == "donor":
                person = read_person(form, min_age=18)
                if form.get("consent") != "yes":
                    raise ValueError("Donor consent is required.")
                query(db_path, "INSERT INTO donors (name, age, blood, organ, city)"
                               " VALUES (?,?,?,?,?)", person)
            else:
                person = read_person(form, min_age=0)
                extra = (number(form, "urgency", 1, 5),
                         number(form, "waiting", 0, 10000))
                query(db_path, "INSERT INTO recipients (name, age, blood, organ,"
                               " city, urgency, waiting_days)"
                               " VALUES (?,?,?,?,?,?,?)", person + extra)
            flash(f"{role.title()} registered successfully.")
        except ValueError as error:
            flash(str(error))
        return redirect(url_for("home"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            sent = request.form.get("password", "")
            if secrets.compare_digest(sent.encode(), password.encode()):
                session["admin"] = True
                return redirect(url_for("dashboard"))
            flash("Wrong password.")
        return render_template("login.html")

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("home"))

    @app.get("/dashboard")
    @admin_only
    def dashboard():
        return render_template(
            "dashboard.html",
            donors=query(db_path, "SELECT * FROM donors ORDER BY id DESC"),
            recipients=query(db_path, "SELECT * FROM recipients"
                                      " ORDER BY urgency DESC, waiting_days DESC"))

    @app.get("/match/<int:donor_id>")
    @admin_only
    def match(donor_id):
        rows = query(db_path, "SELECT * FROM donors WHERE id = ?", (donor_id,))
        if not rows:
            abort(404)
        donor = rows[0]
        same_organ = query(db_path, "SELECT * FROM recipients WHERE organ = ?",
                           (donor["organ"],))
        return render_template("matches.html", donor=donor,
                               matches=rank(donor, same_organ))

    @app.post("/delete/<role>/<int:person_id>")
    @admin_only
    def delete(role, person_id):
        statements = {"donor": "DELETE FROM donors WHERE id = ?",
                      "recipient": "DELETE FROM recipients WHERE id = ?"}
        if role not in statements:
            abort(404)
        query(db_path, statements[role], (person_id,))
        flash("Record deleted.")
        return redirect(url_for("dashboard"))

    return app


if __name__ == "__main__":
    create_app().run()
