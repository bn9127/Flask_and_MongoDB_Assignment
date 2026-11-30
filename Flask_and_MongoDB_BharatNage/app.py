import json
import os
from pathlib import Path
from flask import Flask, jsonify, render_template, request, redirect, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# Resolve backend data.json relative to this file
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data.json"

# MongoDB Atlas connection setup
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb+srv://<username>:<password>@cluster0.mongodb.net/?retryWrites=true&w=majority"
)
DB_NAME = os.getenv("MONGO_DB_NAME", "devops_assignment")
COLLECTION_NAME = os.getenv("MONGO_COLLECTION_NAME", "submissions")


def get_mongo_collection():
    """Creates and returns the MongoDB Atlas collection handle."""
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    # Trigger a quick ping so connection/auth errors are caught immediately
    client.admin.command("ping")
    db = client[DB_NAME]
    return db[COLLECTION_NAME]


# Task 1: JSON API Route (/api)
@app.route("/api", methods=["GET"])
def get_api_data():
    """Reads JSON list from backend data.json file and returns it as JSON."""
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        return jsonify(data), 200
    except FileNotFoundError:
        return jsonify({"error": "Backend data.json file not found."}), 404
    except json.JSONDecodeError:
        return jsonify({"error": "Invalid JSON format in data.json."}), 500


# Task 2: Frontend Form + MongoDB Atlas Insertion
@app.route("/", methods=["GET", "POST"])
def index():
    """Renders the submission form and inserts submitted data into MongoDB Atlas."""
    error = None
    form_data = {"name": "", "email": "", "course": "", "message": ""}

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()
        message = request.form.get("message", "").strip()

        form_data = {
            "name": name,
            "email": email,
            "course": course,
            "message": message,
        }

        if not name or not email:
            error = "Validation Error: Name and Email are required fields."
            return render_template("index.html", error=error, form_data=form_data), 400

        try:
            collection = get_mongo_collection()
            collection.insert_one({
                "name": name,
                "email": email,
                "course": course,
                "message": message,
            })
            # On success: redirect to dedicated success page
            return redirect(url_for("success"))
        except PyMongoError as exc:
            # On error: display error on the same page without redirection
            error = f"MongoDB Atlas Error: {str(exc)}"
            return render_template("index.html", error=error, form_data=form_data), 500
        except Exception as exc:
            error = f"Unexpected Error: {str(exc)}"
            return render_template("index.html", error=error, form_data=form_data), 500

    return render_template("index.html", error=error, form_data=form_data)


@app.route("/success", methods=["GET"])
def success():
    """Displays confirmation message upon successful database insertion."""
    return render_template("success.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
