import logging
from flask import Flask, request, jsonify

from utils.verify import verify_secret
from solver import solve_quiz_chain

app = Flask(__name__)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "message": "LLM Analysis Quiz solver running"}), 200


@app.route("/quiz", methods=["POST"])
def quiz_endpoint():
    # 1. Parse JSON
    try:
        data = request.get_json(force=True)
    except Exception:
        # Spec: invalid JSON → 400
        return jsonify({"error": "Invalid JSON"}), 400

    email = data.get("email")
    secret = data.get("secret")
    url = data.get("url")

    if not email or not secret or not url:
        # treat missing fields as invalid input
        return jsonify({"error": "Missing email, secret, or url"}), 400

    # 2. Verify secret
    if not verify_secret(secret):
        # Spec: invalid secret → 403
        return jsonify({"error": "Forbidden: invalid secret"}), 403

    # 3. Solve quiz
    try:
        logger.info(f"Starting quiz chain for email={email}, url={url}")
        result = solve_quiz_chain(start_url=url, email=email, secret=secret)
        logger.info("Quiz chain finished")
        # Spec: on valid secret, must respond with HTTP 200 and JSON
        return jsonify({
            "status": "ok",
            "message": "Quiz processing completed (see steps for details).",
            "result": result
        }), 200
    except Exception as e:
        logger.exception("Error while solving quiz")
        # Still respond 200 (secret was valid); they will check if you solved correctly
        return jsonify({
            "status": "error",
            "message": "Exception while solving quiz",
            "error": str(e)
        }), 200


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 7860))
    app.run(host="0.0.0.0", port=port)
