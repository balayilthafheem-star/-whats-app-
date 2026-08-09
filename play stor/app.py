from flask import Flask, render_template, request, redirect, session, jsonify, send_from_directory
import os
import json
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "thafheem_secret_key"

UPLOAD_FOLDER = "uploads"
DATA_FILE = "apps.json"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# -----------------------------
# Load Apps
# -----------------------------
def load_apps():
    if not os.path.exists(DATA_FILE):
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


# -----------------------------
# Save Apps
# -----------------------------
def save_apps(apps):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(apps, f, indent=4, ensure_ascii=False)


# -----------------------------
# HOME
# -----------------------------
@app.route("/")
def home():
    apps = load_apps()
    return render_template("index.html", apps=apps)


# -----------------------------
# ADMIN LOGIN PAGE
# -----------------------------
@app.route("/admin")
def admin():
    return render_template("admin.html")


# -----------------------------
# ADMIN LOGIN
# -----------------------------
@app.route("/admin/login", methods=["POST"])
def admin_login():

    username = request.form.get("username")
    password = request.form.get("password")

    # CHANGE THESE
    if username == "admin" and password == "1234":

        session["admin"] = True

        return redirect("/")

    return """
    <h2>Wrong username or password</h2>
    <a href="/admin">Go Back</a>
    """


# -----------------------------
# ADMIN LOGOUT
# -----------------------------
@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect("/")


# -----------------------------
# ADD APP
# -----------------------------
@app.route("/add-app", methods=["POST"])
def add_app():

    if not session.get("admin"):
        return jsonify({
            "success": False,
            "message": "Admin login required"
        }), 401

    name = request.form.get("name")
    version = request.form.get("version")
    category = request.form.get("category")
    rating = request.form.get("rating")
    app_file = request.files.get("app_file")

    if not name or not app_file:
        return jsonify({
            "success": False,
            "message": "App name and file required"
        }), 400

    filename = secure_filename(app_file.filename)

    if not filename:
        return jsonify({
            "success": False,
            "message": "Invalid file"
        }), 400

    save_path = os.path.join(UPLOAD_FOLDER, filename)

    app_file.save(save_path)

    apps = load_apps()

    new_app = {
        "id": len(apps) + 1,
        "name": name,
        "version": version or "1.0",
        "category": category or "Tools",
        "rating": rating or "5.0",
        "filename": filename,
        "downloads": 0
    }

    apps.append(new_app)

    save_apps(apps)

    return jsonify({
        "success": True,
        "message": "App saved successfully",
        "app": new_app
    })


# -----------------------------
# DOWNLOAD APP
# -----------------------------
@app.route("/download/<filename>")
def download(filename):

    apps = load_apps()

    for item in apps:

        if item["filename"] == filename:

            item["downloads"] = item.get("downloads", 0) + 1

            save_apps(apps)

            break

    return send_from_directory(
        UPLOAD_FOLDER,
        filename,
        as_attachment=True
    )


# -----------------------------
# DELETE APP
# -----------------------------
@app.route("/delete-app/<int:app_id>", methods=["POST"])
def delete_app(app_id):

    if not session.get("admin"):
        return jsonify({
            "success": False,
            "message": "Admin login required"
        }), 401

    apps = load_apps()

    app_to_delete = None

    for item in apps:
        if item["id"] == app_id:
            app_to_delete = item
            break

    if not app_to_delete:
        return jsonify({
            "success": False,
            "message": "App not found"
        }), 404

    file_path = os.path.join(
        UPLOAD_FOLDER,
        app_to_delete["filename"]
    )

    if os.path.exists(file_path):
        os.remove(file_path)

    apps.remove(app_to_delete)

    save_apps(apps)

    return jsonify({
        "success": True,
        "message": "App deleted"
    })


# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )

app.run(host="0.0.0.0", port=5000, debug=True)