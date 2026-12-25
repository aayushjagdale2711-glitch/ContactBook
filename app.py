import os
import hmac
import time
from dotenv import load_dotenv

from flask import (
    Flask,
    request,
    jsonify,
    session,
    redirect,
    url_for,
    render_template,
    render_template_string,
    send_from_directory
)

from mom_server import mom_data
from Aai_server import aai_data
from Appa_Server import appa_data


# ==========================================
# 1. FLASK CONFIGURATION
# ==========================================

load_dotenv()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SECRET_KEY = os.environ.get("SECRET_KEY")

CONTACTBOOK_PASSWORD = os.environ.get("CONTACTBOOK_PASSWORD")

if not SECRET_KEY or not CONTACTBOOK_PASSWORD:
    raise RuntimeError(
        "SECRET_KEY and CONTACTBOOK_PASSWORD must be configured."
    )

app = Flask(
    __name__,
    template_folder=BASE_DIR,
    static_folder=None
)

app.secret_key = SECRET_KEY

app.config.update(

    SESSION_COOKIE_HTTPONLY=True,

    SESSION_COOKIE_SECURE=os.environ.get("VERCEL") == "1",

    SESSION_COOKIE_SAMESITE="Lax",

    SESSION_COOKIE_NAME="contactbook_session",

    SESSION_PERMANENT=False
)


# ==========================================
# 2. CONTACT FOLDERS
# ==========================================

folders = {
    "mom": mom_data,
    "aai": aai_data,
    "appa": appa_data
}


# ==========================================
# 3. LOGIN PAGE
# ==========================================

LOGIN_PAGE = """
<!DOCTYPE html>
<html lang="en">

<head>

    <meta charset="UTF-8">

    <meta name="viewport"
          content="width=device-width, initial-scale=1.0">

    <title>ContactBook | Secure Login</title>

    <style>

        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            background: linear-gradient(135deg, #101827, #1e3a5f);
            font-family: Arial, sans-serif;
            color: white;
            padding: 15px;
        }

        .login-box {
            width: 100%;
            max-width: 380px;
            padding: 35px;
            background: #1e293b;
            border-radius: 18px;
            text-align: center;
            box-shadow: 0 15px 40px rgba(0,0,0,0.3);
        }

        .icon {
            font-size: 48px;
            margin-bottom: 10px;
        }

        h1 {
            margin-bottom: 8px;
        }

        p {
            color: #cbd5e1;
            line-height: 1.5;
        }

        input {
            width: 100%;
            padding: 14px;
            margin-top: 20px;
            border: 1px solid #475569;
            border-radius: 9px;
            background: #0f172a;
            color: white;
            font-size: 15px;
        }

        button {
            width: 100%;
            padding: 14px;
            margin-top: 16px;
            border: none;
            border-radius: 9px;
            background: #3b82f6;
            color: white;
            font-size: 16px;
            font-weight: bold;
            cursor: pointer;
        }

        button:hover {
            background: #2563eb;
        }

        .error {
            color: #f87171;
            margin-top: 15px;
        }

    </style>

</head>

<body>

    <div class="login-box">

        <div class="icon">🔐</div>

        <h1>ContactBook</h1>

        <p>
            Your contacts are protected.
            Enter your password to continue.
        </p>

        <form method="POST" action="/login">

            <input
                type="password"
                name="password"
                placeholder="Enter your password"
                required
                autofocus
                autocomplete="current-password"
            >

            <button type="submit">
                Unlock ContactBook
            </button>

        </form>

        {% if error %}
            <div class="error">{{ error }}</div>
        {% endif %}

    </div>

</body>
</html>
"""


# ==========================================
# 4. SECURITY SETTINGS
# ==========================================

INACTIVITY_TIMEOUT = 5 * 60  # 5 minutes


# ==========================================
# 5. AUTHENTICATION MIDDLEWARE
# ==========================================

@app.before_request
def require_login():

    # Login page is publicly accessible.
    if request.endpoint == "login":
        return None

    # Check whether the user is authenticated.
    if not session.get("authenticated"):

        if request.path.startswith("/api/"):

            return jsonify({
                "error": "Authentication required."
            }), 401

        return redirect(url_for("login"))

    # Check the last activity timestamp.
    last_activity = session.get("last_activity")

    current_time = time.time()

    if (
        last_activity is None
        or current_time - last_activity > INACTIVITY_TIMEOUT
    ):

        session.clear()

        if request.path.startswith("/api/"):

            return jsonify({
                "error": "Session expired. Please login again."
            }), 401

        return redirect(url_for("login"))

    # Refresh activity timestamp.
    session["last_activity"] = current_time

    return None


# ==========================================
# 6. PREVENT PRIVATE PAGE CACHING
# ==========================================

@app.after_request
def security_headers(response):

    response.headers["Cache-Control"] = (
        "no-store, no-cache, must-revalidate, private"
    )

    response.headers["Pragma"] = "no-cache"

    response.headers["X-Content-Type-Options"] = "nosniff"

    response.headers["X-Frame-Options"] = "DENY"

    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    return response


# ==========================================
# 7. LOGIN ROUTE
# ==========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    # If already authenticated, check session validity.
    if session.get("authenticated"):

        last_activity = session.get("last_activity", 0)

        if time.time() - last_activity <= INACTIVITY_TIMEOUT:
            return redirect(url_for("home"))

        session.clear()

    if request.method == "POST":

        entered_password = request.form.get("password", "")

        if hmac.compare_digest(
            entered_password,
            CONTACTBOOK_PASSWORD
        ):

            # Clear any previous session data.
            session.clear()

            # Create a fresh authenticated session.
            session["authenticated"] = True

            session["last_activity"] = time.time()

            session.permanent = False

            return redirect(url_for("home"))

        return render_template_string(
            LOGIN_PAGE,
            error="Incorrect password. Please try again."
        ), 401

    return render_template_string(
        LOGIN_PAGE,
        error=""
    )


# ==========================================
# 8. LOGOUT ROUTE
# ==========================================

@app.route("/logout")
def logout():

    session.clear()

    response = redirect(url_for("login"))

    response.delete_cookie(
        app.config["SESSION_COOKIE_NAME"],
        path="/"
    )

    return response


# ==========================================
# 9. HOMEPAGE
# ==========================================

@app.route("/")
def home():

    return render_template("index.html")


# ==========================================
# 10. CSS FILE
# ==========================================

@app.route("/style.css")
def stylesheet():

    return send_from_directory(
        BASE_DIR,
        "style.css"
    )


# ==========================================
# 11. JAVASCRIPT FILE
# ==========================================

@app.route("/script.js")
def javascript():

    return send_from_directory(
        BASE_DIR,
        "script.js"
    )


# ==========================================
# 12. GET CONTACTS
# ==========================================

@app.route(
    "/api/contacts/<folder_name>",
    methods=["GET"]
)
def get_folder_contacts(folder_name):

    book = folders.get(folder_name.lower())

    if not book:

        return jsonify({
            "error": "Folder not found."
        }), 404

    return jsonify(book.get_contacts())


# ==========================================
# 13. ADD CONTACT
# ==========================================

@app.route(
    "/api/contacts/<folder_name>",
    methods=["POST"]
)
def add_folder_contact(folder_name):

    book = folders.get(folder_name.lower())

    if not book:

        return jsonify({
            "error": "Folder not found."
        }), 404

    data = request.get_json(silent=True) or {}

    name = data.get("name", "")

    number = data.get("number", "")

    if not isinstance(name, str) or not isinstance(number, str):

        return jsonify({
            "error": "Invalid contact details."
        }), 400

    name = name.strip()

    number = number.strip()

    if not name or not number:

        return jsonify({
            "error": "Name and number are required."
        }), 400

    updated_list = book.add_contact(
        name,
        number
    )

    return jsonify(updated_list)


# ==========================================
# 14. DELETE CONTACT
# ==========================================

@app.route(
    "/api/contacts/<folder_name>/<int:index>",
    methods=["DELETE"]
)
def delete_folder_contact(folder_name, index):

    book = folders.get(folder_name.lower())

    if not book:

        return jsonify({
            "error": "Folder not found."
        }), 404

    contacts = book.get_contacts()

    if index < 0 or index >= len(contacts):

        return jsonify({
            "error": "Contact not found."
        }), 404

    updated_list = book.delete_contact(index)

    return jsonify(updated_list)

#===========================================
# 15. /favicon.ico
#===========================================
@app.route("/favicon.ico")
def favicon():
    return "", 204

# ==========================================
# 16. LOCAL DEVELOPMENT
# ==========================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
