from utils.chatbot import get_response
from flask import send_file
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import os

from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
import joblib
import pandas as pd
import os

app = Flask(__name__)
app.secret_key = "telemedicine123"

# -----------------------
# Load ML Model
# -----------------------
model = joblib.load("model/model.pkl")
gender_encoder = joblib.load("model/gender_encoder.pkl")
risk_encoder = joblib.load("model/risk_encoder.pkl")

DATABASE = "telemedicine.db"


# -----------------------
# Create Database
# -----------------------
def create_database():

    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()

    # Patient Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS patients(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        age INTEGER,
        gender TEXT,
        mobile TEXT
    )
    """)

    # Prediction Table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS predictions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_name TEXT,
        symptom TEXT,
        heart_rate REAL,
        respiratory_rate REAL,
        temperature REAL,
        oxygen REAL,
        systolic REAL,
        diastolic REAL,
        weight REAL,
        height REAL,
        bmi REAL,
        prediction TEXT
    )
    """)

    conn.commit()
    conn.close()


create_database()

def create_pdf(patient, prediction, advice):

    filename = "Health_Report.pdf"

    doc = SimpleDocTemplate(filename)

    styles = getSampleStyleSheet()

    story = []

    story.append(Paragraph("<b>AI Assisted Telemedicine Kiosk</b>", styles['Title']))

    story.append(Paragraph("<br/>", styles['Normal']))

    story.append(Paragraph(f"<b>Patient Name :</b> {patient}", styles['Heading2']))

    story.append(Paragraph(f"<b>Prediction :</b> {prediction}", styles['Heading2']))

    story.append(Paragraph("<br/>", styles['Normal']))

    story.append(Paragraph("<b>Health Recommendation</b>", styles['Heading2']))

    story.append(Paragraph(advice.replace("\n","<br/>"), styles['BodyText']))

    story.append(Paragraph("<br/><br/>", styles['Normal']))

    story.append(Paragraph("Generated using AI Assisted Telemedicine Kiosk", styles['Italic']))

    doc.build(story)

    return filename


# -----------------------
# Home
# -----------------------
@app.route("/")
def index():
    return render_template("index.html")


# -----------------------
# Register
# -----------------------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        age = request.form["age"]
        gender = request.form["gender"]
        mobile = request.form["mobile"]

        conn = sqlite3.connect(DATABASE)
        cur = conn.cursor()

        cur.execute(
            "INSERT INTO patients(name,age,gender,mobile) VALUES(?,?,?,?)",
            (name, age, gender, mobile)
        )

        conn.commit()
        conn.close()

        flash("Registration Successful")
        return redirect("/predict")

    return render_template("register.html")


# -----------------------
# Predict
# -----------------------

@app.route("/predict", methods=["GET", "POST"])
def predict():

    if request.method == "POST":

        patient = request.form["patient"]

        age = int(request.form["age"])
        gender = request.form["gender"]

        heart = float(request.form["heart"])
        resp = float(request.form["resp"])
        temp = float(request.form["temp"])
        oxygen = float(request.form["oxygen"])
        systolic = float(request.form["sys"])
        diastolic = float(request.form["dia"])
        weight = float(request.form["weight"])
        height = float(request.form["height"])

        gender = gender_encoder.transform([gender])[0]

        # Derived Values
        bmi = weight / (height * height)
        pulse_pressure = systolic - diastolic
        map_value = diastolic + pulse_pressure / 3
        hrv = abs(heart - resp)

        data = pd.DataFrame([[

            heart,
            resp,
            temp,
            oxygen,
            systolic,
            diastolic,
            age,
            gender,
            weight,
            height,
            hrv,
            pulse_pressure,
            bmi,
            map_value

        ]], columns=[

            "Heart Rate",
            "Respiratory Rate",
            "Body Temperature",
            "Oxygen Saturation",
            "Systolic Blood Pressure",
            "Diastolic Blood Pressure",
            "Age",
            "Gender",
            "Weight (kg)",
            "Height (m)",
            "Derived_HRV",
            "Derived_Pulse_Pressure",
            "Derived_BMI",
            "Derived_MAP"

        ])

        prediction = model.predict(data)[0]
        result = risk_encoder.inverse_transform([prediction])[0]

        conn = sqlite3.connect(DATABASE)
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO predictions(
        patient_name,
        heart_rate,
        respiratory_rate,
        temperature,
        oxygen,
        systolic,
        diastolic,
        weight,
        height,
        bmi,
        prediction)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)
        """,
        (
            patient,
            heart,
            resp,
            temp,
            oxygen,
            systolic,
            diastolic,
            weight,
            height,
            bmi,
            result
        ))

        conn.commit()
        conn.close()

        if result == "High Risk":

            advice = """
Immediate Medical Attention Required.

Visit nearest hospital.

Keep patient under observation.

Monitor Oxygen Saturation.

Consult Doctor Immediately.
"""

        elif result == "Medium Risk":

            advice = """
Monitor health.

Drink water.

Take sufficient rest.

Consult doctor if symptoms continue.
"""

        else:

            advice = """
Healthy.

Maintain balanced diet.

Exercise daily.

Stay hydrated.
"""

        create_pdf(patient, result, advice)

        return render_template(
            "result.html",
            prediction=result,
            advice=advice,
            patient=patient
        )

    return render_template("predict.html")

        

# -----------------------
# Dashboard
# -----------------------
@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect(DATABASE)
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM patients")
    total_patients = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM predictions")
    total_predictions = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM predictions WHERE prediction='High Risk'")
    high = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM predictions WHERE prediction='Low Risk'")
    low = cur.fetchone()[0]

    cur.execute("SELECT * FROM predictions")
    rows = cur.fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        patients=total_patients,
        predictions=total_predictions,
        high=high,
        low=low,
        rows=rows
    )


# -----------------------
# Login
# -----------------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":

            session["admin"] = username
            return redirect("/dashboard")

        flash("Invalid Login")

    return render_template("login.html")


# -----------------------
# Logout
# -----------------------
@app.route("/logout")
def logout():

    session.clear()
    return redirect("/")

@app.route("/download_report")
def download_report():

    return send_file(
        "Health_Report.pdf",
        as_attachment=True
    )


@app.route("/chatbot", methods=["GET", "POST"])
def chatbot():

    reply = ""

    if request.method == "POST":

        question = request.form["question"]

        reply = get_response(question)

    return render_template(
        "chatbot.html",
        reply=reply
    )

@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/healthtips")
def healthtips():
    return render_template("healthtips.html")

if __name__ == "__main__":
    app.run(debug=True)