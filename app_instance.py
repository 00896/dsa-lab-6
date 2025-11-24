from flask import Flask, jsonify, request
import os

app = Flask(__name__)

# Уникальный идентификатор инстанса (можно задать через порт)
INSTANCE_ID = os.environ.get("INSTANCE_ID", "instance_default")

@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "instance": INSTANCE_ID
    })

@app.route("/process")
def process():
    return jsonify({
        "message": "Request processed",
        "instance": INSTANCE_ID
    })

if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5001
    INSTANCE_ID = f"instance_{port}"
    app.run(host="0.0.0.0", port=port)
