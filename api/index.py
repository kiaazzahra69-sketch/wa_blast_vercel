import os
import re
import requests
from flask import Flask, render_template, request, jsonify

# Path templates
template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
app = Flask(__name__, template_folder=template_dir)

WA_API_URL = "https://api.fonnte.com/send"
DEFAULT_TOKEN = "XNCVDuqaY6FBdm3tauZf"

def normalize_number(raw):
    number = re.sub(r"\D", "", raw)
    if number.startswith("08"):
        number = "62" + number[1:]
    elif number.startswith("8"):
        number = "62" + number
    return number

# Menerima rute root dan rute proxy Vercel
@app.route("/", methods=["GET"])
@app.route("/api/index", methods=["GET"])
def index():
    return render_template("dashboard.html")

@app.route("/send-single", methods=["POST"])
@app.route("/api/index/send-single", methods=["POST"])
def send_single():
    data = request.get_json(silent=True) or {}
    raw_number = data.get("number", "")
    message = data.get("message", "")
    token = data.get("token", "").strip() or DEFAULT_TOKEN

    clean_number = normalize_number(raw_number)
    if len(clean_number) < 10:
        return jsonify({"status": False, "number": raw_number, "reason": "Format nomor tidak valid"})

    headers = {"Authorization": token}
    payload = {
        "target": clean_number,
        "message": message,
        "countryCode": "62"
    }

    try:
        response = requests.post(WA_API_URL, headers=headers, data=payload, timeout=15)
        res_json = response.json() if response.status_code == 200 else {}
        
        if response.status_code == 200 and res_json.get("status") is True:
            return jsonify({"status": True, "number": clean_number, "reason": "Terkirim"})
        else:
            reason = res_json.get("reason", response.text)
            return jsonify({"status": False, "number": clean_number, "reason": str(reason)})
    except Exception as e:
        return jsonify({"status": False, "number": clean_number, "reason": str(e)})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
