from flask import Flask, request, jsonify
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

REQUEST_COUNT = Counter(
    "processor_requests_total",
    "Total Processor Requests"
)

@app.route("/process", methods=["POST"])
def process():
    REQUEST_COUNT.inc()

    data = request.get_json()

    return jsonify({
        "status": "SUCCESS",
        "transactionId": "TXN123456",
        "payment": data
    })

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "UP"}), 200

@app.route("/metrics", methods=["GET"])
def metrics():
    return generate_latest(), 200, {
        "Content-Type": CONTENT_TYPE_LATEST
    }

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
