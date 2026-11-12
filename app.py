"""Flask API for speech-based Huntington's disease screening (research prototype).

NOT a medical device. See README.md for limitations.
"""
import logging
import os
import tempfile
import uuid
from functools import lru_cache

import numpy as np
from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename

from audio_utils import ALLOWED_EXTENSIONS, extract_features

os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")  # CPU inference is plenty for this model

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.environ.get("MODEL_PATH", os.path.join(BASE_DIR, "huntington_audio_model.h5"))
LABELS_PATH = os.environ.get("LABELS_PATH", os.path.join(BASE_DIR, "label_encoder.npy"))
MAX_UPLOAD_MB = int(os.environ.get("MAX_UPLOAD_MB", "10"))
ALLOWED_ORIGINS = os.environ.get("ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")

DISCLAIMER = (
    "Research prototype trained on a very small dataset. "
    "Not a medical device and not a substitute for professional diagnosis."
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024
CORS(app, origins=ALLOWED_ORIGINS)


@lru_cache(maxsize=1)
def get_model_and_labels():
    """Load the model lazily (once) so importing this module stays cheap."""
    from tensorflow.keras.models import load_model

    model = load_model(MODEL_PATH, compile=False)
    labels = np.load(LABELS_PATH, allow_pickle=True)
    return model, labels


def error(message: str, status: int):
    return jsonify({"error": message}), status


@app.errorhandler(RequestEntityTooLarge)
def too_large(_):
    return error(f"File too large. Maximum size is {MAX_UPLOAD_MB} MB.", 413)


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/predict", methods=["POST"])
def predict():
    file = request.files.get("audio")
    if file is None or not file.filename:
        return error("No audio file provided. Send it as multipart form field 'audio'.", 400)

    filename = secure_filename(file.filename)
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return error("Unsupported file type. Please upload a .wav or .mp3 file.", 415)

    # Save to a private temp file with a random name; never trust the client's filename.
    tmp_path = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4().hex}{ext}")
    try:
        file.save(tmp_path)
        try:
            features = extract_features(tmp_path)
        except Exception as exc:  # unreadable / corrupt / silent audio
            logger.warning("Could not process audio: %s", exc)
            return error("Could not read this audio file. Please upload a clear .wav or .mp3 recording.", 422)

        model, labels = get_model_and_labels()
        probabilities = model.predict(np.expand_dims(features, axis=0), verbose=0)[0]
        best = int(np.argmax(probabilities))
        return jsonify(
            {
                "prediction": str(labels[best]),
                "confidence": round(float(probabilities[best]), 4),
                "probabilities": {str(l): round(float(p), 4) for l, p in zip(labels, probabilities)},
                "disclaimer": DISCLAIMER,
            }
        )
    except Exception:
        logger.exception("Prediction failed")
        return error("Internal error while analysing the audio.", 500)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
