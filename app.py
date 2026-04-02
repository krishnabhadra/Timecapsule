from flask import Flask, render_template, request, jsonify
import json
import os
from datetime import datetime
import hashlib

app = Flask(__name__)

DATA_FILE = "capsules.json"
# The SHA-256 hash for the password "future"
PASSWORD_HASH = hashlib.sha256(b"future").hexdigest()

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/verify', methods=['POST'])
def verify():
    """Verifies the login password."""
    data = request.json
    entered_hash = hashlib.sha256(data.get('password', '').encode()).hexdigest()
    if entered_hash == PASSWORD_HASH:
        return jsonify({"status": "success"})
    return jsonify({"status": "error", "message": "ACCESS DENIED"}), 401

@app.route('/api/capsules', methods=['GET', 'POST'])
def handle_capsules():
    """Handles fetching and creating capsules."""
    capsules = load_data()
    
    if request.method == 'POST':
        data = request.json
        new_capsule = {
            "id": str(datetime.now().timestamp()),
            "message": data['message'],
            "unlock_date": data['unlock_date'],
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        capsules.append(new_capsule)
        save_data(capsules)
        return jsonify({"status": "success"})
        
    return jsonify(capsules)

@app.route('/api/capsules/<id>', methods=['DELETE'])
def delete_capsule(id):
    """Deletes a specific capsule."""
    capsules = load_data()
    capsules = [c for c in capsules if c['id'] != id]
    save_data(capsules)
    return jsonify({"status": "success"})

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)