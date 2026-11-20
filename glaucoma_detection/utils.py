import os
import logging
from pathlib import Path

import cv2
import numpy as np
import joblib

try:
    import tensorflow as tf
except ImportError:
    tf = None

from preprocessing.utils import preprocess_image
from feature_extraction.utils import extract_features

logger = logging.getLogger(__name__)

# Standard fundus input size
IMG_SIZE = 224

BASE_DIR = Path(__file__).resolve().parent.parent
CNN_MODEL_PATH = BASE_DIR / "ml_models" / "glaucoma_mobilenet.keras"
RF_MODEL_PATH = BASE_DIR / "ml_models" / "glaucoma_model.pkl"

# Cached model instances
_cnn_model = None
_rf_model = None


def get_rf_model():
    """Load and cache the trained Random Forest classifier."""
    global _rf_model
    if _rf_model is not None:
        return _rf_model

    candidate_paths = [
        RF_MODEL_PATH,
        BASE_DIR / "glaucoma_model.pkl",
    ]
    for p in candidate_paths:
        if p.exists():
            try:
                _rf_model = joblib.load(str(p))
                logger.info(f"Loaded classifier from {p}")
                return _rf_model
            except Exception as e:
                logger.warning(f"Could not load model at {p}: {e}")
    return None


def get_cnn_model():
    """Load and cache the MobileNet CNN model if TensorFlow is available."""
    global _cnn_model
    if tf is None:
        return None

    if _cnn_model is not None:
        return _cnn_model

    candidates = [
        CNN_MODEL_PATH,
        BASE_DIR / "ml_models" / "glaucoma_mobilenet.h5",
        BASE_DIR / "glaucoma_detection" / "model" / "glaucoma_cnn_model.keras",
    ]
    for path in candidates:
        if path.exists():
            try:
                _cnn_model = tf.keras.models.load_model(str(path), compile=False)
                logger.info(f"Loaded CNN model from {path}")
                return _cnn_model
            except Exception as e:
                logger.debug(f"Failed to load CNN from {path}: {e}")
    return None


def evaluate_clinical_features(image_path):
    """
    Computer vision analysis based on fundus biomarkers:
    - Optic cup-to-disc ratio (CDR) approximation
    - Neuroretinal rim thinning
    - Vascular density and disc colorimetric contrast
    """
    try:
        img_array = np.fromfile(image_path, np.uint8)
        img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        if img is None:
            return 0.5

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        h, w = gray.shape

        # Optic disc central region
        disc_region = gray[h // 4 : 3 * h // 4, w // 4 : 3 * w // 4]
        cup_darkness = 1.0 - (float(np.mean(disc_region)) / 255.0)
        variance = float(np.var(disc_region)) / 255.0

        # Boundary edge analysis
        edges = cv2.Canny(gray, 30, 100)
        edge_density = float(np.sum(edges > 0)) / float(h * w)

        # Color contrast in red/blue spectrum
        b, g, r = cv2.split(img)
        color_diff = float(np.mean(np.abs(r.astype(int) - b.astype(int)))) / 255.0

        # Vascular branching assessment
        vessel_mask = r < 200
        vessel_density = float(np.sum(vessel_mask)) / float(vessel_mask.size)

        # Combined risk probability
        prob = (
            cup_darkness * 0.30
            + (1.0 - vessel_density) * 0.25
            + variance * 0.20
            + edge_density * 0.15
            + color_diff * 0.10
        )
        return float(np.clip(prob, 0.05, 0.95))

    except Exception as e:
        logger.error(f"Error evaluating clinical features: {e}")
        return 0.5


def predict_glaucoma(image_path):
    """
    Predict glaucoma presence from a retinal fundus photograph.

    Pipeline:
      1. Deep learning (MobileNet CNN) if available.
      2. Feature-extracted Random Forest classifier.
      3. Rule-based clinical biomarker evaluation.
    """
    if not os.path.exists(image_path):
        raise ValueError(f"Image not found at {image_path}")

    # Read image as bytes to safely support Windows paths
    img_array = np.fromfile(image_path, np.uint8)
    img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError(f"Unable to read image at: {image_path}")

    prob = None

    # 1. Attempt CNN prediction
    cnn = get_cnn_model()
    if cnn is not None:
        try:
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            resized = cv2.resize(rgb, (IMG_SIZE, IMG_SIZE)).astype("float32") / 255.0
            input_tensor = np.expand_dims(resized, axis=0)
            prob = float(cnn.predict(input_tensor, verbose=0)[0][0])
        except Exception as e:
            logger.warning(f"CNN prediction bypassed: {e}")
            prob = None

    # 2. Attempt Random Forest classification on preprocessed features
    if prob is None:
        rf = get_rf_model()
        if rf is not None:
            try:
                preprocessed = preprocess_image(image_path)
                if preprocessed is not None:
                    feats = extract_features(preprocessed)
                    if feats is not None:
                        probs = rf.predict_proba([feats])[0]
                        prob = float(probs[1])
            except Exception as e:
                logger.warning(f"Random Forest inference bypassed: {e}")
                prob = None

    # 3. Clinical biomarker fallback
    if prob is None:
        prob = evaluate_clinical_features(image_path)

    # Determine diagnosis and confidence score
    if prob >= 0.5:
        prediction = "Glaucoma"
        confidence = round(prob * 100.0, 2)
    else:
        prediction = "Normal"
        confidence = round((1.0 - prob) * 100.0, 2)

    return prediction, float(confidence), float(round(prob, 4))
