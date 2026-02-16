from flask import Flask, request, jsonify, send_from_directory
import json, os, hashlib
from blockchain import SimpleBlockchain
from flask_cors import CORS   # <--- ADDED THIS

app = Flask(__name__, static_folder='../frontend', static_url_path='/')

# Enable CORS for all routes
CORS(app)   # <--- ADDED THIS

BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "cert_db.json")
CHAIN_PATH = os.path.join(BASE_DIR, "chain.json")

# Initialize simple DB if missing
if not os.path.exists(DB_PATH):
    with open(DB_PATH, "w") as f:
        json.dump({}, f, indent=2)

# Initialize blockchain
blockchain = SimpleBlockchain(chain_path=CHAIN_PATH, db_path=DB_PATH)
# Ensure genesis exists
blockchain.ensure_demo_chain()

@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/api/verify', methods=['GET'])
def verify():
    cert_id = request.args.get('certId', '').strip().upper()
    if not cert_id:
        return jsonify({"ok": False, "error": "Missing certId parameter"}), 400

    with open(DB_PATH, 'r') as f:
        db = json.load(f)
    record = db.get(cert_id)
    if not record:
        return jsonify({"ok": False, "error": "Certificate not found"}), 404

    cert_json = json.dumps(record, sort_keys=True)
    cert_hash = hashlib.sha256(cert_json.encode('utf-8')).hexdigest()
    on_chain = blockchain.verify_certificate_hash(cert_id, cert_hash)
    return jsonify({"ok": True, "certId": cert_id, "on_chain": on_chain, "record": record})

@app.route('/api/issue', methods=['POST'])
def issue():
    data = request.get_json() or {}
    cert_id = data.get("certId", "").strip().upper()
    if not cert_id:
        return jsonify({"ok": False, "error": "certId required"}), 400

    with open(DB_PATH, "r") as f:
        db = json.load(f)

    if cert_id in db:
        return jsonify({"ok": False, "error": "certId already exists"}), 400

    required = ["internName", "internshipDuration", "completionDate", "skills", "mentor", "issueDate"]
    missing = [k for k in required if not data.get(k)]
    if missing:
        return jsonify({"ok": False, "error": f"Missing fields: {', '.join(missing)}"}), 400

    record = {
        "internName": data["internName"],
        "internshipDuration": data["internshipDuration"],
        "completionDate": data["completionDate"],
        "skills": data["skills"],
        "mentor": data["mentor"],
        "issueDate": data["issueDate"]
    }

    db[cert_id] = record
    with open(DB_PATH, "w") as f:
        json.dump(db, f, indent=2)

    cert_json = json.dumps(record, sort_keys=True)
    cert_hash = hashlib.sha256(cert_json.encode('utf-8')).hexdigest()
    block = blockchain.add_block(cert_id, cert_hash)
    return jsonify({"ok": True, "certId": cert_id, "cert_hash": cert_hash, "block": block})

@app.route('/api/chain', methods=['GET'])
def get_chain():
    chain = blockchain._read_chain()
    return jsonify({"ok": True, "length": len(chain), "chain": chain})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
