import json
import os
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, jsonify
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data.json"

MONGO_URI = os.getenv("MONGO_URI", "")
DB_NAME = os.getenv("MONGO_DB_NAME", "simple_users_db")
COLLECTION_NAME = os.getenv("MONGO_COLLECTION_NAME", "users")


def get_collection():
    if not MONGO_URI:
        raise ValueError("MONGO_URI is missing in .env")
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    client.admin.command("ping")
    return client[DB_NAME][COLLECTION_NAME]


@app.route("/", methods=["GET", "POST"])
def index():
    form_data = {"name": "", "email": ""}
    error = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        form_data = {"name": name, "email": email}

        if not name or not email:
            error = "Name and Email are required."
            return render_template("index.html", error=error, form_data=form_data), 400

        try:
            collection = get_collection()
            collection.insert_one({
                "name": name,
                "email": email,
                "created_at": datetime.now(timezone.utc),
            })
            return redirect(url_for("success"))
        except PyMongoError as exc:
            error = f"MongoDB error: {exc}"
            return render_template("index.html", error=error, form_data=form_data), 500
        except Exception as exc:
            error = f"Error: {exc}"
            return render_template("index.html", error=error, form_data=form_data), 500

    return render_template("index.html", error=error, form_data=form_data)


@app.route("/success", methods=["GET"])
def success():
    return render_template("success.html")


@app.route("/api", methods=["GET"])
def get_api_data():
    try:
        collection = get_collection()
        users = list(collection.find({}))

        for user in users:
            if "_id" in user:
                user["_id"] = str(user["_id"])
            if "created_at" in user and hasattr(user["created_at"], "isoformat"):
                user["created_at"] = user["created_at"].isoformat()

        return jsonify(users), 200
    except PyMongoError as exc:
        return jsonify({"error": f"MongoDB error: {exc}"}), 500
    except Exception as exc:
        return jsonify({"error": f"Error: {exc}"}), 500


if __name__ == "__main__":
    print("Starting Flask server on http://127.0.0.1:5000 ...")
    app.run(host="127.0.0.1", port=5000, debug=True)
