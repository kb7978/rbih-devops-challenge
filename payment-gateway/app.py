from flask import Flask, request, jsonify
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import requests
import os

app = Flask(__name__)

REQUEST_COUNT = Counter(
    "gateway_requests_total",
    "Gateway Requests"
)

PROCESSOR_URL = os.getenv(
    "PROCESSOR_URL",
    "http://payment-processor:8080/process"
)

@app.route("/payment", methods=["POST"])
def payment():

    REQUEST_COUNT.inc()

    try:
        response = requests.post(
            PROCESSOR_URL,
            json=request.get_json(),
            timeout=5
        )

        return jsonify(response.json()), response.status_code

    except Exception as e:

        return jsonify({
            "status":"FAILED",
            "error":str(e)
        }),500


@app.route("/health")
def health():
    return jsonify({"status":"UP"})


@app.route("/metrics")
def metrics():
    return generate_latest(),200,{
        "Content-Type":CONTENT_TYPE_LATEST
    }


if __name__=="__main__":
    app.run(host="0.0.0.0",port=8080)
