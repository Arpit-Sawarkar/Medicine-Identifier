import os
import re
import secrets
import logging
import flask.cli
from pathlib import Path
from datetime import datetime, timedelta
from services.medicine_ai import get_additional_medicine_details
from services.ai_assistant import ask_ai
from services.medicine_api import search_medicine, search_by_salt
from services.photo_reader import read_medicine_pack
from services.translator import translate_texts
from flask import (Flask, render_template, request,session, redirect, url_for)
from dotenv import load_dotenv
from werkzeug.security import (generate_password_hash,check_password_hash)
from database import get_db_connection
from setup_tables import setup_tables
from services.email_service import send_otp_email
# Load .env file
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
# Initialize Flask
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing in .env file")
# Image Upload Settings
UPLOAD_FOLDER = BASE_DIR / "static" / "uploads"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 15 * 1024 * 1024
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
# Medicine Image Upload
@app.route("/upload-medicine-image", methods=["POST"])
def upload_medicine_image():
    def show_error(message):
        return render_template("index.html", ocr_error=message)
    file = request.files.get("medicine_image")
    if not file or file.filename == "":
        return show_error("Please select an image.")
    extension = file.filename.rsplit(".", 1)[-1].lower()
    if extension not in ALLOWED_EXTENSIONS:
        return show_error("Only JPG, PNG and WEBP images are allowed.")
    image_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        secrets.token_hex(8) + "." + extension)
    try:
        file.save(image_path)
        name, salt = read_medicine_pack(image_path)
    finally:
        if os.path.exists(image_path):
            os.remove(image_path)
    def clean(text):
        skip = {"tablet", "tablets", "capsule", "capsules", "mg", "ip"}
        return [w for w in re.findall(r"[a-z]+|\d+", text.lower()) if w not in skip]
    if not clean(name) and not salt:
        return show_error("Could not read the medicine name. Upload a clear photo.")
    numbers = re.findall(r"\d+", name)
    words = name.replace("-", " ").split()
    matches = []
    while words and clean(name) and not matches:
        found = search_medicine(" ".join(words))
        matches = [
            m for m in found.get("medicines", [])
            if clean(m["name"])[:1] == clean(name)[:1]
            and all(n in re.findall(r"\d+", m["name"] + " " + m["generic_name"])
                    for n in numbers)]
        words.pop()
    exact = [m for m in matches if clean(m["name"]) == clean(name)]
    result = {"success": True}
    if len(exact) == 1:
        ai = get_additional_medicine_details(exact[0])
        if ai.get("success"):
            exact[0].update(ai.get("details", {}))
        result.update(exact[0])
        result["medicines"] = exact
    elif matches:
        result.update(medicines=matches, choose=True,note=f"Photo reading: {name}. Check the name and strength on your pack.")
    else:
        similar = search_by_salt(salt)
        if not similar:
            return show_error("No matching medicine found. Please search by name.")
        result.update(medicines=similar, choose=True,note=f"'{name}' was not found. These have the same salt and "
                           "strength but are NOT the same brand. Ask a pharmacist.")
    save_search(exact[0]["name"] if len(exact) == 1 else name or salt, "Photo")
    return render_template("index.html", medicine_result=result, searched_name=name)
# run_insert_save
def run_insert(sql, values):
    connection = get_db_connection() if session.get("user_id") else None
    if not connection:
        return
    try:
        cursor = connection.cursor()
        cursor.execute(sql, (session["user_id"], *values))
        connection.commit()
    except Exception as error:
        print("History Save Error:", error)
    finally:
        connection.close()
def save_search(name, kind):
    run_insert("INSERT INTO search_history (user_id, medicine_name, search_type) "
               "VALUES (%s, %s, %s)", (name, kind))
# Home
@app.route("/")
def home():
    return render_template("index.html")
# suggestion
@app.route("/suggest")
def suggest():
    query = request.args.get("q", "").strip()
    if len(query) < 3:
        return {"names": []}
    result = search_medicine(query)
    return {"names": [m["name"] for m in result.get("medicines", [])]}
# Medicine Search
@app.route("/search-medicine", methods=["POST"])
def medicine_search():
    medicine_name = request.form.get("medicine_name", "").strip()
    if not medicine_name:
        return render_template(
            "index.html",
            medicine_result={
                "success": False,
                "message": "Please enter a medicine name."
            })
    result = search_medicine(medicine_name)
    exact = next((m for m in result.get("medicines", [])
                  if m["name"].lower() == medicine_name.lower()), None)
    if exact:
        ai = get_additional_medicine_details(exact)
        if ai.get("success"):
            exact.update(ai.get("details", {}))
        result.update(exact)
        result["medicines"] = [exact]
    save_search(medicine_name, "Search")
    return render_template(
        "index.html",
        medicine_result=result,
        searched_name=medicine_name)
# Select Medicine
@app.route("/select-medicine", methods=["POST"])
def select_medicine():
    medicine_name = request.form.get("medicine_name", "").strip()
    if not medicine_name:
        return redirect(url_for("home"))
    result = search_medicine(medicine_name)
    if result.get("success") and result.get("medicines"):
        # Find exact matching medicine
        selected = next(
            (
                medicine for medicine in result["medicines"]
                if medicine["name"].lower() == medicine_name.lower()
            ),
            None
        )
        if selected:
            # Fetch AI details for selected medicine
            ai_result = get_additional_medicine_details(selected)
            if ai_result.get("success"):
                # Add actual AI fields to selected medicine
                selected.update(ai_result.get("details", {}))
            else:
                print("AI Details Error:", ai_result.get("message"))
            result.update(selected)
            result["medicines"] = [selected]
    return render_template(
        "index.html",
        medicine_result=result,
        searched_name=medicine_name)
# Signup
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        age = request.form.get("age")
        mobile = request.form.get("mobile", "").strip()
        city = request.form.get("city", "").strip()
        country = request.form.get("country")
        if country == "India":
            state = request.form.get("state")
        else:
            state = request.form.get("other_state", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")
        if not password or len(password) < 8:
            return render_template(
                "signup.html",
                message="Password must contain at least 8 characters!")
        if password != confirm_password:
            return render_template(
                "signup.html",
                message="Passwords do not match!")
        hashed_password = generate_password_hash(password)
        connection = get_db_connection()
        if connection is None:
            return render_template(
                "signup.html",
                message="Database connection failed!")
        cursor = None
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT user_id FROM users WHERE email = %s",
                (email,))
            if cursor.fetchone():
                return render_template(
                    "signup.html",
                    message="Email already registered!")
            cursor.execute("""
                INSERT INTO users
                (full_name, age, mobile, city, state, country,
                 email, password_hash)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING user_id """, 
                ( full_name, age, mobile, city, state, country,
                 email, hashed_password ))
            # Get newly created user ID
            new_user_id = cursor.fetchone()[0]
            connection.commit()
            # Create login session
            session["user_id"] = new_user_id
            session["user_name"] = full_name
            session["user_email"] = email
            # Open Profile page
            return redirect(url_for("profile"))
        except Exception as error:
            connection.rollback()
            print("Signup Error:", error)
            return render_template(
                "signup.html",
                message="Something went wrong!")
        finally:
            if cursor:
                cursor.close()
            connection.close()
    return render_template("signup.html")
# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not email or not password:
            return render_template(
                "login.html",
                message="Please enter email and password!")
        connection = get_db_connection()
        if connection is None:
            return render_template(
                "login.html",
                message="Database connection failed!")
        cursor = None
        try:
            cursor = connection.cursor()
            cursor.execute("""
                SELECT user_id, full_name, email, password_hash
                FROM users
                WHERE email = %s""", (email,))
            user = cursor.fetchone()
            if user is None:
                return render_template(
                    "login.html",
                    message="Account not found. Please sign up first!")
            user_id, full_name, user_email, password_hash = user
            if not check_password_hash(password_hash, password):
                return render_template(
                    "login.html",
                    message="Incorrect password. Please try again!")
            # Store login session
            session["user_id"] = user_id
            session["user_name"] = full_name
            session["user_email"] = user_email
            return redirect(url_for("profile"))
        except Exception as error:
            print("Login Error:", error)
            return render_template(
                "login.html",
                message="Something went wrong. Please try again!")
        finally:
            if cursor:
                cursor.close()
            connection.close()
    return render_template("login.html")
# Profile
@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    connection = get_db_connection()
    if connection is None:
        return "Database connection failed!"
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT full_name, age, mobile, city,
                   state, country, email
            FROM users
            WHERE user_id = %s
        """, (session["user_id"],))
        user = cursor.fetchone()
        if user is None:
            session.clear()
            return redirect(url_for("login"))
        return render_template("profile.html", user=user)
    except Exception as error:
        print("Profile Error:", error)
        return "Unable to load profile!"
    finally:
        if cursor:
            cursor.close()
        connection.close()
# Search History
@app.route("/history")
def history():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    connection = get_db_connection()
    if connection is None:
        return "Database connection failed!"
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT medicine_name, DATE(searched_at), TIME(searched_at), search_type
            FROM search_history
            WHERE user_id = %s
            ORDER BY searched_at DESC
        """, (session["user_id"],))
        history_records = cursor.fetchall()
        cursor.execute("""
            SELECT question, answer, DATE(asked_at), TIME(asked_at)
            FROM ai_history
            WHERE user_id = %s
            ORDER BY asked_at DESC
        """, (session["user_id"],))
        ai_records = cursor.fetchall()
        return render_template(
            "history.html",
            history_records=history_records,
            ai_records=ai_records)
    except Exception as error:
        print("History Error:", error)
        return "Unable to load search history!"
    finally:
        if cursor:
            cursor.close()
        connection.close()
# About Page
@app.route("/about")
def about():
    if not session.get("user_id"):
        return redirect(url_for("login"))
    return render_template("about.html")
# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))
# Database Test
@app.route("/test_db")
def test_db():
    connection = get_db_connection()
    if connection:
        connection.close()
        return "Database connected successfully!"
    return "Database connection failed!"
# Forgot Password
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "GET":
        return render_template("forget_password.html")
    email = request.form.get("email", "").strip().lower()
    if not email:
        return render_template(
            "forget_password.html",
            message="Please enter your registered email!")
    connection = get_db_connection()
    if connection is None:
        return render_template(
            "forget_password.html",
            message="Database connection failed!")
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT user_id FROM users WHERE email = %s",
            (email,))
        user = cursor.fetchone()
        if user is None:
            return render_template(
                "forget_password.html",
                message="No account found with this email. Please sign up first!")
        user_id = user[0]
        # Clear previous reset session
        session.pop("otp_verified", None)
        session.pop("reset_email", None)
        # Generate 6-digit OTP
        otp = f"{secrets.randbelow(1000000):06d}"
        otp_hash = generate_password_hash(otp)
        expires_at = datetime.now() + timedelta(minutes=5)
        # Delete previous OTP
        cursor.execute(
            "DELETE FROM password_reset_otps WHERE user_id = %s",
            (user_id,))
        # Store new OTP
        cursor.execute("""
            INSERT INTO password_reset_otps
            (user_id, otp_hash, expires_at)
            VALUES (%s, %s, %s) """, (user_id, otp_hash, expires_at))
        connection.commit()
        # Send OTP email
        if send_otp_email(email, otp):
            session["reset_email"] = email
            return redirect(url_for("verify_otp"))
        else:
            cursor.execute(
                "DELETE FROM password_reset_otps WHERE user_id = %s",
                (user_id,))
            connection.commit()
            return render_template(
                "forget_password.html",
                message="Unable to send OTP. Please try again.")
    except Exception as error:
        connection.rollback()
        print("Forgot Password Error:", error)
        return render_template(
            "forget_password.html",
            message="Something went wrong. Please try again.")
    finally:
        if cursor:
            cursor.close()
        connection.close()
# OTP Verification
@app.route("/verify-otp", methods=["GET", "POST"])
def verify_otp():
    if not session.get("reset_email"):
        return redirect(url_for("forgot_password"))
    if request.method == "GET":
        return render_template("verify_otp.html")
    otp = request.form.get("otp", "").strip()
    email = session.get("reset_email")
    if not otp.isdigit() or len(otp) != 6:
        return render_template(
            "verify_otp.html",
            message="Please enter a valid 6-digit OTP!")
    connection = get_db_connection()
    if connection is None:
        return render_template(
            "verify_otp.html",
            message="Database connection failed!"
        )
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(
            "SELECT user_id FROM users WHERE email = %s",
            (email,))
        user = cursor.fetchone()
        if user is None:
            session.pop("reset_email", None)
            return redirect(url_for("forgot_password"))
        user_id = user[0]
        cursor.execute("""
            SELECT otp_hash, expires_at, attempts
            FROM password_reset_otps
            WHERE user_id = %s""", (user_id,))
        otp_record = cursor.fetchone()
        if otp_record is None:
            return render_template(
                "verify_otp.html",
                message="OTP not found. Please request a new OTP.")
        otp_hash, expires_at, attempts = otp_record
        # Maximum 5 attempts
        if attempts >= 5:
            cursor.execute(
                "DELETE FROM password_reset_otps WHERE user_id = %s",
                (user_id,))
            connection.commit()
            session.pop("reset_email", None)
            return render_template(
                "verify_otp.html",
                message="Maximum attempts reached. Please request a new OTP.")
        # Check OTP expiry
        if datetime.now() > expires_at:
            cursor.execute(
                "DELETE FROM password_reset_otps WHERE user_id = %s",
                (user_id,))
            connection.commit()
            session.pop("reset_email", None)
            return render_template(
                "verify_otp.html",
                message="OTP expired. Please request a new OTP.")
        # Verify OTP
        if not check_password_hash(otp_hash, otp):
            cursor.execute("""
                UPDATE password_reset_otps
                SET attempts = attempts + 1
                WHERE user_id = %s
            """, (user_id,))
            connection.commit()
            return render_template(
                "verify_otp.html",
                message="Incorrect OTP! Please try again.")
        # OTP verified successfully
        cursor.execute(
            "DELETE FROM password_reset_otps WHERE user_id = %s",
            (user_id,))
        connection.commit()
        session["otp_verified"] = True
        # Redirect to Reset Password page
        return redirect(url_for("reset_password"))
    except Exception as error:
        connection.rollback()
        print("OTP Verification Error:", error)
        return render_template(
            "verify_otp.html",
            message="Something went wrong. Please try again.")
    finally:
        if cursor:
            cursor.close()
        connection.close()
# Reset Password
@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    if not session.get("otp_verified") or not session.get("reset_email"):
        return redirect(url_for("forgot_password"))
    if request.method == "GET":
        return render_template("reset_password.html")
    new_password = request.form.get("new_password")
    confirm_password = request.form.get("confirm_password")
    if not new_password or len(new_password) < 8:
        return render_template(
            "reset_password.html",
            message="Password must contain at least 8 characters!"
        )
    if new_password != confirm_password:
        return render_template(
            "reset_password.html",
            message="Passwords do not match!"
        )
    connection = get_db_connection()
    if connection is None:
        return render_template(
            "reset_password.html",
            message="Database connection failed!" )
    cursor = None
    try:
        cursor = connection.cursor()
        hashed_password = generate_password_hash(new_password)
        cursor.execute("""
            UPDATE users
            SET password_hash = %s
            WHERE email = %s
        """, (hashed_password, session["reset_email"]))
        if cursor.rowcount != 1:
            connection.rollback()
            return render_template(
                "reset_password.html",
                message="Unable to update password. Please try again.")
        connection.commit()
        # Clear reset session
        session.pop("otp_verified", None)
        session.pop("reset_email", None)
        return render_template(
            "login.html",
            message="Password reset successfully! Please login with your new password.")
    except Exception as error:
        connection.rollback()
        print("Reset Password Error:", error)
        return render_template(
            "reset_password.html",
            message="Something went wrong. Please try again.")
    finally:
        if cursor:
            cursor.close()
        connection.close()
#Ai Assistant
@app.route("/ask-ai", methods=["POST"])
def ask_ai_route():
    if "user_id" not in session:
        return {
            "success": False,
            "answer": "Please login to use AI Health Assistant."
        }
    question = request.json.get("question", "").strip()
    if not question:
        return {
            "success": False,
            "answer": "Please enter your question."
        }
    answer = ask_ai(question)
    run_insert("INSERT INTO ai_history (user_id, question, answer) VALUES (%s, %s, %s)",
               (question.split("Current question: ")[-1], answer))
    return {
        "success": True,
        "answer": answer
    }
# Translator
@app.route("/translate", methods=["POST"])
def translate():
    data = request.get_json(silent=True) or {}
    texts = data.get("texts")
    language = data.get("language")
    if (language not in ("Hindi", "Marathi")
            or not isinstance(texts, list)
            or len(str(texts)) > 10000):
        return {"success": False}
    result = translate_texts(texts, language)
    return {"success": result is not None, "texts": result}
#Clear history
@app.route("/delete-history", methods=["POST"])
def delete_history():
    if not session.get("user_id"):
        return {"success": False}
    data = request.get_json(silent=True) or {}
    if data.get("kind") == "ai":
        table, column, stamp = "ai_history", "question", "asked_at"
    else:
        table, column, stamp = "search_history", "medicine_name", "searched_at"
    sql = f"DELETE FROM {table} WHERE user_id = %s"
    values = [session["user_id"]]
    if not data.get("all"):
        sql += f" AND {column} = %s AND DATE({stamp}) = %s AND TIME({stamp}) = %s"
        values += [data.get("name"), data.get("date"), data.get("time")]
    connection = get_db_connection()
    if not connection:
        return {"success": False}
    try:
        cursor = connection.cursor()
        cursor.execute(sql, values)
        connection.commit()
        return {"success": True}
    except Exception as error:
        print("Delete History Error:", error)
        return {"success": False}
    finally:
        connection.close()
# Setup PostgreSQL tables
setup_tables()
# Run Application
if __name__ == "__main__":
    flask.cli.show_server_banner = lambda *args: None
    logging.getLogger("werkzeug").disabled = True
    print("Medicine Identifier: http://127.0.0.1:5000")
    app.run(host="0.0.0.0", debug=False, use_reloader=False)
