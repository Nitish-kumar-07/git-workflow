import requests
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

BACKEND_URL = "http://127.0.0.1:5001"


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        message = request.form.get("message", "").strip()

        try:
            # Forward form data to Backend Microservice via REST API
            response = requests.post(
                f"{BACKEND_URL}/api/submit",
                json={"name": name, "email": email, "message": message},
                timeout=8
            )

            if response.status_code == 201:
                return redirect(url_for("success"))
            else:
                error_msg = response.json().get("error", "Submission failed.")
                return render_template("index.html", error=error_msg, name=name, email=email, message=message)

        except requests.exceptions.RequestException as e:
            # Handle case where Backend Microservice is unreachable
            error_msg = f"Backend service unavailable: {str(e)}"
            return render_template("index.html", error=error_msg, name=name, email=email, message=message)

    return render_template("index.html")



@app.route("/todo", methods=["GET", "POST"])
def todo():
    if request.method == "POST":
        item_name = request.form.get("itemName", "").strip()
        item_description = request.form.get("itemDescription", "").strip()
        requests.post(
            f"{BACKEND_URL}/submittodoitem",
            json={"itemName": item_name, "itemDescription": item_description},
            timeout=8
        )
        return redirect(url_for("success"))
    return render_template("todo.html")

@app.route("/success", methods=["GET"])
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)