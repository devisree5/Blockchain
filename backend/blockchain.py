import json, os, hashlib, time

class SimpleBlockchain:
    """
    Toy blockchain for demo issuing/verification.
    Stores blocks in a JSON file. Not production-ready.
    """
    def __init__(self, chain_path="chain.json", db_path=None):
        self.chain_path = chain_path
        self.db_path = db_path
        if not os.path.exists(self.chain_path):
            genesis = [{
                "index": 0,
                "timestamp": time.time(),
                "certId": "GENESIS",
                "certHash": self._simple_hash("genesis"),
                "prevHash": "0"*64,
                "nonce": 0,
                "blockHash": self._simple_hash("genesisblock")
            }]
            with open(self.chain_path, "w") as f:
                json.dump(genesis, f, indent=2)

    def _simple_hash(self, s):
        return hashlib.sha256(s.encode("utf-8")).hexdigest()

    def _read_chain(self):
        with open(self.chain_path, "r") as f:
            return json.load(f)

    def _write_chain(self, chain):
        with open(self.chain_path, "w") as f:
            json.dump(chain, f, indent=2)

    def add_block(self, certId, certHash):
        chain = self._read_chain()
        last = chain[-1]
        block = {
            "index": last["index"] + 1,
            "timestamp": time.time(),
            "certId": certId,
            "certHash": certHash,
            "prevHash": last.get("blockHash", last.get("certHash")),
            "nonce": 0
        }
        # very small PoW for demo (find hash starting with '0000')
        nonce = 0
        while True:
            guess = f'{block["index"]}{block["timestamp"]}{block["certId"]}{block["certHash"]}{block["prevHash"]}{nonce}'
            h = self._simple_hash(guess)
            if h.startswith("0000"):
                block["nonce"] = nonce
                block["blockHash"] = h
                break
            nonce += 1
        chain.append(block)
        self._write_chain(chain)
        return block

    def verify_certificate_hash(self, certId, certHash):
        chain = self._read_chain()
        for b in chain:
            if b.get("certId") == certId and b.get("certHash") == certHash:
                return True
        return False

    def ensure_demo_chain(self):
        # if db exists, ensure all db entries are in chain
        if not self.db_path or not os.path.exists(self.db_path):
            return
        with open(self.db_path, "r") as f:
            db = json.load(f)
        chain = self._read_chain()
        existing = {b.get("certId") for b in chain}
        for certId, rec in db.items():
            if certId in existing:
                continue
            cert_json = json.dumps(rec, sort_keys=True)
            cert_hash = self._simple_hash(cert_json)
            self.add_block(certId, cert_hash)
