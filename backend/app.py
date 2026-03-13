from flask import Flask, render_template, request, redirect, url_for, session
import joblib
import os
import pandas as pd

app = Flask(__name__)
app.secret_key = "supersecretkey"

# -----------------------------
# Load ML Model Safely
# -----------------------------
model_path = "model/model.pkl"

if os.path.exists(model_path):
    model = joblib.load(model_path)
else:
    model = None
    print("⚠ Model file not found. Please train the model first.")

# -----------------------------
# Dummy Users (Later connect DB)
# -----------------------------
users = {
    "student@example.com": {"password": "123456", "role": "Student"},
    "teacher@example.com": {"password": "123456", "role": "Teacher"},
    "parent@example.com": {"password": "123456", "role": "Parent"},
}

# -----------------------------
# Home Page
# -----------------------------
@app.route("/")
def home():
    return render_template("index.html", page="home")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/features")
def features():
    return render_template("features.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

# -----------------------------
# Login Route
# -----------------------------
@app.route("/login/<role>", methods=["GET", "POST"])
def login(role):
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        if email in users and users[email]["password"] == password:
            if users[email]["role"].lower() == role.lower():
                session["user"] = email
                session["role"] = role
                return redirect(url_for("dashboard"))

        return render_template("login.html", role=role, error="Invalid Credentials!")

    return render_template("login.html", role=role)

# -----------------------------
# Dashboard Route (UNCHANGED CORE LOGIC)
# -----------------------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("home"))

    df = pd.read_csv("dataset/student_performance_cleaned.csv")

    total_students = len(df)
    safe_students = len(df[df["result"] == 1])
    at_risk_students = len(df[df["result"] == 0])
    average_performance = round(df["final_score"].mean(), 2)

    df["risk_level"] = df["result"].apply(
        lambda x: "Low" if x == 1 else "High"
    )

    students = df.head(10).to_dict(orient="records")

    # Chart Data
    pie_labels = ["Safe", "At Risk"]
    pie_values = [safe_students, at_risk_students]

    trend_labels = list(range(1, 11))
    trend_values = df["final_score"].head(10).tolist()

    # -----------------------------
    # AI Insights
    # -----------------------------
    high_risk_percentage = round((at_risk_students / total_students) * 100, 2)
    insights = []

    if high_risk_percentage > 40:
        insights.append("⚠ Large number of students are at high risk.")
    elif high_risk_percentage > 20:
        insights.append("⚠ Moderate academic risk detected.")
    else:
        insights.append("✅ Majority of students are performing well.")

    if average_performance < 60:
        insights.append("📉 Overall performance is below average.")
    elif average_performance < 75:
        insights.append("📊 Performance is stable but can be improved.")
    else:
        insights.append("🚀 Students are showing strong performance.")

    insights.append("🎯 High-risk students require personal guidance.")
    insights.append("🌟 Low-risk students can be encouraged for leadership.")

    return render_template(
        "dashboard.html",
        user=session["user"],
        role=session["role"],
        total_students=total_students,
        safe_students=safe_students,
        at_risk_students=at_risk_students,
        average_performance=average_performance,
        students=students,
        pie_labels=pie_labels,
        pie_values=pie_values,
        trend_labels=trend_labels,
        trend_values=trend_values,
        insights=insights
    )

# -----------------------------
# Career Readiness Form
# -----------------------------
@app.route("/career")
def career_form():
    if "user" not in session:
        return redirect(url_for("home"))
    return render_template("career_form.html")

# -----------------------------
# Career Prediction
# -----------------------------
@app.route("/career_predict", methods=["POST"])
def career_predict():

    if "user" not in session:
        return redirect(url_for("home"))

    cgpa = float(request.form["cgpa"])
    internships = int(request.form["internships"])
    certifications = int(request.form["certifications"])
    skills = [s.strip() for s in request.form["skills"].lower().split(",")]
    communication = int(request.form["communication"])
    projects = int(request.form["projects"])

    # Career Score
    score = 0

    if cgpa >= 8:
        score += 2
    if internships >= 1:
        score += 2
    if certifications >= 2:
        score += 2
    if len(skills) >= 3:
        score += 2
    if communication >= 7:
        score += 2

    # Readiness Level
    if score <= 3:
        level = "Low Job Readiness"
    elif score <= 7:
        level = "Moderate Job Readiness"
    else:
        level = "High Job Readiness"

    # Job Suggestions
    job_roles = []

    if "python" in skills and "machine learning" in skills:
        job_roles.append("Data Analyst / ML Intern")

    if "html" in skills and "css" in skills:
        job_roles.append("Frontend Developer")

    if "java" in skills and "sql" in skills:
        job_roles.append("Backend Developer")

    if "figma" in skills or "ui/ux" in skills:
        job_roles.append("UI/UX Designer")

    if not job_roles:
        job_roles.append("Skill Development Required")

    # Skill Gaps
    missing_skills = []

    if communication < 6:
        missing_skills.append("Improve Communication Skills")

    if internships == 0:
        missing_skills.append("Gain Internship Experience")

    if certifications < 1:
        missing_skills.append("Complete at least one Certification")

    if projects < 2:
        missing_skills.append("Work on More Projects")

    placement_probability = score * 10

    return render_template(
        "career_result.html",
        score=score,
        level=level,
        job_roles=job_roles,
        missing_skills=missing_skills,
        placement_probability=placement_probability
    )

# -----------------------------
# Logout
# -----------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# -----------------------------
# Run App
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)