import os
import numpy as np

try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras.initializers import Orthogonal
    print("[INFO] TensorFlow and Keras successfully imported.")
except Exception as e:
    tf = None
    keras = None
    print(f"[ERROR] TensorFlow/Keras import failed: {e}")

# ---------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
MODEL_PATH = os.path.join(BASE_DIR, "models", "sleep_stage_models", "sleep_stage_model.h5")
print(f"[INFO] Model path resolved to: {MODEL_PATH}")

_sleep_model = None

# ---------------------------------------------------------------------
# Custom Lambda Function (Serializable)
# ---------------------------------------------------------------------
def sum_over_time(x):
    """Replacement for Lambda(lambda x: tf.reduce_sum(x, axis=1))."""
    return tf.reduce_sum(x, axis=1)

# ---------------------------------------------------------------------
# Model Loader
# ---------------------------------------------------------------------
def load_sleep_model():
    """Load the sleep stage model once, robustly and safely."""
    global _sleep_model

    if _sleep_model is not None:
        print("[DEBUG] Model already loaded, using cached version.")
        return _sleep_model

    print("[INFO] Loading sleep stage model...")

    if keras is None:
        print("[ERROR] Keras not available — TensorFlow import failed.")
        return None

    if not os.path.exists(MODEL_PATH):
        print(f"[ERROR] Model file not found: {MODEL_PATH}")
        return None

    try:
        # Try the most robust load with custom objects & safe_mode disabled
        _sleep_model = keras.models.load_model(
            MODEL_PATH,
            compile=False,
            custom_objects={
                'Orthogonal': Orthogonal,
                'sum_over_time': sum_over_time,
                'Lambda': keras.layers.Lambda
            },
            safe_mode=False
        )
        print(f"[INFO] Model loaded successfully from: {MODEL_PATH}")
    except Exception as e:
        print(f"[ERROR] Model load failed: {e}")
        _sleep_model = None

    return _sleep_model

# ---------------------------------------------------------------------
# Prediction Function
# ---------------------------------------------------------------------
def predict_sleep_stage(x_1d: np.ndarray) -> int:
    """Predict a single 30s EEG epoch's sleep stage."""
    print("\n[INFO] Starting sleep stage prediction for one epoch...")

    model = load_sleep_model()
    if model is None:
        print("[ERROR] No model loaded — returning default class 0.")
        return 0

    # Step 1: Normalize
    x_mean, x_std = x_1d.mean(), x_1d.std()
    print(f"[DEBUG] Input mean: {x_mean:.6f}, std: {x_std:.6f}")
    x = (x_1d - x_mean) / (x_std + 1e-6)

    # Step 2: Pad/truncate
    SAMPLES = 3000
    if x.shape[0] > SAMPLES:
        print(f"[WARN] Epoch longer than {SAMPLES}, truncating.")
        x = x[:SAMPLES]
    elif x.shape[0] < SAMPLES:
        print(f"[WARN] Epoch shorter than {SAMPLES}, padding with zeros.")
        x = np.pad(x, (0, SAMPLES - x.shape[0]))

    # Step 3: Reshape
    x = x.reshape(1, SAMPLES, 1).astype("float32")
    print(f"[DEBUG] Input reshaped to: {x.shape}, dtype: {x.dtype}")

    # Step 4: Predict
    try:
        preds = model.predict(x, verbose=0)
        print(f"[DEBUG] Raw model output: {preds}")
        pred_class = int(np.argmax(preds, axis=1)[0])
        print(f"[INFO] Predicted class: {pred_class}")
        return pred_class

    except Exception as e:
        print(f"[ERROR] Model prediction failed: {e}")
        return 0
