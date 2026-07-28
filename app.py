from io import BytesIO
from pathlib import Path
from datetime import datetime, timezone
import json
from uuid import uuid4

import numpy as np
import tensorflow as tf
from flask import Flask, jsonify, render_template, request
from PIL import Image, ImageOps, UnidentifiedImageError


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "intellibin_final.keras"
LABELS_PATH = BASE_DIR / "labels.txt"
IMAGE_SIZE = (224, 224)
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
FEEDBACK_DIR = BASE_DIR / "feedback_dataset"
FEEDBACK_LOG = FEEDBACK_DIR / "feedback.jsonl"
UNCERTAIN_CONFIDENCE = 60.0
UNCERTAIN_MARGIN = 12.0

if not MODEL_PATH.exists():
    raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
if not LABELS_PATH.exists():
    raise FileNotFoundError(f"Labels not found: {LABELS_PATH}")

LABELS = [
    label.strip()
    for label in LABELS_PATH.read_text(encoding="utf-8").splitlines()
    if label.strip()
]
MODEL = tf.keras.models.load_model(MODEL_PATH, compile=False)

GUIDANCE = {
    "cardboard": {
        "bin": "Dry recyclable",
        "advice": "Keep it clean and dry, flatten it, and remove food residue or plastic lining.",
    },
    "glass": {
        "bin": "Glass recycling",
        "advice": "Rinse the item and place it in glass recycling. Wrap broken glass safely.",
    },
    "metal": {
        "bin": "Metal recycling",
        "advice": "Empty and rinse cans or containers before placing them in dry recycling.",
    },
    "paper": {
        "bin": "Paper recycling",
        "advice": "Keep paper clean and dry. Heavily soiled or laminated paper may be general waste.",
    },
    "plastic": {
        "bin": "Plastic recycling",
        "advice": "Check the recycling symbol, rinse the item, and follow your local collection rules.",
    },
    "trash": {
        "bin": "General waste",
        "advice": "This item may not be recyclable. Check local rules before placing it in general waste.",
    },
}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_BYTES


def prepare_image(uploaded_file):
    raw = uploaded_file.read()
    if not raw:
        raise ValueError("The selected file is empty.")

    try:
        image = Image.open(BytesIO(raw))
        image.verify()
        image = Image.open(BytesIO(raw))
        image = ImageOps.exif_transpose(image).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("Please select a valid JPG, PNG, or WebP image.") from exc

    image = image.resize(IMAGE_SIZE, Image.Resampling.LANCZOS)
    array = np.asarray(image, dtype=np.float32)
    return np.expand_dims(array, axis=0)


def read_feedback_image(uploaded_file):
    raw = uploaded_file.read()
    if not raw:
        raise ValueError("The selected file is empty.")

    try:
        image = Image.open(BytesIO(raw))
        image.verify()
        image = Image.open(BytesIO(raw))
        image = ImageOps.exif_transpose(image).convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("Please select a valid JPG, PNG, or WebP image.") from exc

    return image


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/predict")
def predict():
    uploaded_file = request.files.get("image")
    if uploaded_file is None:
        return jsonify({"error": "Select an image before running classification."}), 400

    try:
        batch = prepare_image(uploaded_file)
        probabilities = MODEL.predict(batch, verbose=0)[0]
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error": "The image could not be classified."}), 500

    ranked = sorted(
        (
            {"label": label, "confidence": round(float(probability) * 100, 2)}
            for label, probability in zip(LABELS, probabilities)
        ),
        key=lambda item: item["confidence"],
        reverse=True,
    )
    prediction = ranked[0]
    runner_up = ranked[1]
    margin = prediction["confidence"] - runner_up["confidence"]
    is_uncertain = (
        prediction["confidence"] < UNCERTAIN_CONFIDENCE
        or margin < UNCERTAIN_MARGIN
    )
    guidance = GUIDANCE.get(
        prediction["label"],
        {"bin": "Check local guidance", "advice": "Follow your local waste-disposal rules."},
    )

    return jsonify(
        {
            "prediction": prediction,
            "runner_up": runner_up,
            "uncertain": is_uncertain,
            "confidence_margin": round(margin, 2),
            "probabilities": ranked,
            "guidance": guidance,
        }
    )


@app.post("/api/feedback")
def save_feedback():
    uploaded_file = request.files.get("image")
    correct_label = request.form.get("correct_label", "").strip().lower()
    predicted_label = request.form.get("predicted_label", "").strip().lower()
    confidence = request.form.get("confidence", "").strip()

    if uploaded_file is None:
        return jsonify({"error": "The original image is required."}), 400
    if correct_label not in LABELS:
        return jsonify({"error": "Select a valid correct category."}), 400

    try:
        image = read_feedback_image(uploaded_file)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    class_directory = FEEDBACK_DIR / correct_label
    class_directory.mkdir(parents=True, exist_ok=True)
    image_name = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}_{uuid4().hex[:10]}.jpg"
    image_path = class_directory / image_name
    image.save(image_path, format="JPEG", quality=95, optimize=True)

    record = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "file": str(image_path.relative_to(BASE_DIR)),
        "correct_label": correct_label,
        "predicted_label": predicted_label if predicted_label in LABELS else None,
        "confidence": confidence,
    }
    FEEDBACK_DIR.mkdir(parents=True, exist_ok=True)
    with FEEDBACK_LOG.open("a", encoding="utf-8") as log:
        log.write(json.dumps(record) + "\n")

    return jsonify(
        {
            "message": (
                f"Saved as {correct_label}. It will be included in the next "
                "model retraining cycle."
            )
        }
    )


@app.errorhandler(413)
def file_too_large(_error):
    return jsonify({"error": "The image is too large. Maximum size is 10 MB."}), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
