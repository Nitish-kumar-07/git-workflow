import json
import os
from flask import Flask, jsonify, request
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

MONGO_URI = os.getenv("MONGO_URI")
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client["flask_assignment_db"]
    collection = db["submissions"]
except Exception as e:
    print(f"MongoDB setup error: {e}")
    collection = None


# Task 1: Read JSON list from backend file
@app.route("/api", methods=["GET"])
def get_api_data():
    file_path = os.path.join(os.path.dirname(__file__), "data.json")
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
        return jsonify(data), 200
    except FileNotFoundError:
        return jsonify({"error": "Backend data file not found"}), 404
    except json.JSONDecodeError:
        return jsonify({"error": "Invalid JSON format in backend file"}), 500


# Task 2 Backend Endpoint: Receive JSON payload & insert into MongoDB Atlas
@app.route("/api/submit", methods=["POST"])
def submit_data():
    payload = request.get_json(silent=True) or {}
    name = payload.get("name", "").strip()
    email = payload.get("email", "").strip()
    message = payload.get("message", "").strip()

    if not name or not email or not message:
        return jsonify({"error": "All fields (Name, Email, and Message) are required."}), 400

    try:
        if collection is None:
            raise ConnectionError("Database connection is not configured.")

        collection.insert_one({
            "name": name,
            "email": email,
            "message": message
        })
        return jsonify({"message": "Data submitted successfully"}), 201

    except (PyMongoError, Exception) as e:
        return jsonify({"error": f"Database error: {str(e)}"}), 500

@app.route("/todo" , methods=["get" ,"[post]"])
def todo():
    if request.method == "post":
        item_name = request.form.get("itemName", "").strip()
        item_description = request.form.get("itemDescription", "").strip()
        requests.post(
            f"{BACKEND_URL}/submittodoitem",
            json={"itemName":item_name, "itemDescription":item_description},
            timeout=8
        )
        return redirect(url_for("succes"))
    return  render_templates("todo.html")

todo_collection = db["todo_items"]

@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():
    payload = request.get_json(silent=True) or {}
    item_name = payload.get("itemName", "").strip()
    item_description = payload.get("itemDescription", "").strip()

    if not item_name or not item_description:
        return jsonify({"error": "itemName and itemDescription are required"}), 400

    todo_collection.insert_one({
        "itemName": item_name,
        "itemDescription": item_description
    })
    return jsonify({"message": "To-Do item saved successfully"}), 201




if __name__ == "__main__":
    app.run(debug=True, port=5001)