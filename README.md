Certificate Issuer (Blockchain Demo)
-----------------------------------

What this project does:
- Provides a simple admin UI to issue internship certificates.
- When a certificate is issued, its record is hashed and added to a toy blockchain stored in backend/chain.json.
- Verification checks the record hash against the chain.

Included:
- backend/
  - app.py           (Flask API: /api/issue, /api/verify, /api/chain)
  - blockchain.py    (toy blockchain implementation)
  - cert_db.json     (certificate database; initially empty)
  - chain.json       (blockchain data; genesis created automatically)
  - requirements.txt

- frontend/
  - index.html       (UI to issue and verify certificates)

How to run locally:
1. Unzip the archive.
2. Ensure Python 3.8+ is installed.
3. (Recommended) Create and activate virtualenv:
   python3 -m venv venv
   source venv/bin/activate   (Linux/macOS)
   venv\Scripts\activate    (Windows)
4. Install requirements:
   pip install -r backend/requirements.txt
5. Start the backend:
   python backend/app.py
6. Open your browser to:
   http://127.0.0.1:5000/

Usage:
- Issue a certificate using the "Issue Certificate" form (choose a unique CERT ID).
- The backend will add the certificate to cert_db.json and append a block in chain.json.
- Verify via the "Verify Certificate" section. If the stored record's hash matches a chain block, it's considered on-chain.

Security & Production notes:
- This is a demo toy blockchain. For real production use, deploy to a real blockchain (Ethereum, Polygon, etc.) or use secure digital signatures.
- Protect the /api/issue endpoint (authentication) before using publicly.
- The simple PoW here is slow for many blocks; it's only for demonstration.

