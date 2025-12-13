# # food_app/utils.py
# """
# Robust inference helper for the food_nutrition_project Django app.

# Features:
# - Loads model from training/saved_model/model.h5 (or any .h5 in that folder).
# - Loads label_map.json (handles "0": "class" or {0: "class"} formats).
# - Loads optional nutrition_map.json and does case-insensitive lookup fallback.
# - Preprocesses images WITHOUT dividing by 255 (assumes model contains Rescaling layer).
# - Handles both file-path strings and Django UploadedFile objects.
# - predict_food_label(...) -> (label, confidence, index, nutrition_dict)
# """

# from pathlib import Path
# import os
# import json
# from io import BytesIO
# from typing import Tuple, Optional, Any, Dict

# import numpy as np
# from PIL import Image
# import tensorflow as tf

# # --- Paths (adjust if your project layout differs) ---
# BASE_DIR = Path(__file__).resolve().parent.parent  # project root (one above app)
# TRAINING_DIR = BASE_DIR / "training"
# MODEL_H5_PATH = TRAINING_DIR / "saved_model" / "model.h5"
# LABEL_MAP_PATH = TRAINING_DIR / "label_map.json"
# NUTRITION_MAP_PATH = TRAINING_DIR / "nutrition_map.json"

# # --- Globals (cached) ---
# _model = None  # loaded TF/Keras model
# _label_map: Dict[int, str] = {}
# _nutrition_map: Dict[str, Any] = {}
# _model_load_error: Optional[str] = None
# _TARGET_SIZE = (224, 224)  # must match training image size used during training


# # ----------------- helpers for loading maps & model -----------------
# def _safe_load_json(path: Path):
#     if not path.exists():
#         return None
#     try:
#         with path.open("r", encoding="utf-8") as fh:
#             return json.load(fh)
#     except Exception as e:
#         print(f"[utils] JSON load error for {path}: {e}")
#         return None


# def _load_label_map():
#     """
#     Loads label_map.json and returns a dict mapping int index -> class string.
#     Accepts various formats:
#       - {"0": "pizza", "1": "sushi"}  (string keys)
#       - {0: "pizza", 1: "sushi"}      (int keys)
#       - ["pizza","sushi", ...]        (list -> indices by position)
#     """
#     global _label_map
#     raw = _safe_load_json(LABEL_MAP_PATH)
#     if not raw:
#         _label_map = {}
#         return

#     # if list -> convert to index map
#     if isinstance(raw, list):
#         try:
#             _label_map = {i: name for i, name in enumerate(raw)}
#             return
#         except Exception:
#             _label_map = {}

#     # if dict -> try to coerce keys to int first
#     if isinstance(raw, dict):
#         tmp = {}
#         for k, v in raw.items():
#             try:
#                 ik = int(k)
#                 tmp[ik] = v
#             except Exception:
#                 # keep string keys aside (we will not use them for int->label mapping)
#                 pass
#         if tmp:
#             _label_map = tmp
#             return
#         # fallback: maybe the mapping was label->index; try invert if values are ints
#         # e.g., {"pizza": 0, "sushi": 1} -> invert to {0: "pizza"}
#         invert_possible = all(isinstance(val, int) for val in raw.values())
#         if invert_possible:
#             inv = {val: k for k, val in raw.items()}
#             _label_map = inv
#             return

#     # ultimate fallback
#     _label_map = {}
#     print("[utils] label_map.json could not be parsed into an index->label mapping.")


# def _load_nutrition_map():
#     """
#     Loads nutrition_map.json into dict. Keys expected to be class strings,
#     but fuzzy lookup will be used at query time (case-insensitive strip).
#     """
#     global _nutrition_map
#     raw = _safe_load_json(NUTRITION_MAP_PATH)
#     if not raw:
#         _nutrition_map = {}
#         return
#     if isinstance(raw, dict):
#         _nutrition_map = raw
#     else:
#         _nutrition_map = {}
#         print("[utils] nutrition_map.json not a JSON object (expected dict).")


# def _load_model():
#     """
#     Attempts to load model into global _model. Tries model.h5 first,
#     then any .h5 in the saved_model folder.
#     """
#     global _model, _model_load_error
#     if _model is not None:
#         return

#     # Try explicit h5 first
#     candidates = []
#     if MODEL_H5_PATH.exists():
#         candidates.append(MODEL_H5_PATH)
#     # also scan folder for any .h5 files
#     saved_folder = MODEL_H5_PATH.parent
#     try:
#         if saved_folder.exists():
#             for f in saved_folder.glob("*.h5"):
#                 if f not in candidates:
#                     candidates.append(f)
#     except Exception as e:
#         print("[utils] error scanning saved_model folder:", e)

#     if not candidates:
#         _model_load_error = "No .h5 model file found under training/saved_model."
#         print("[utils] " + _model_load_error)
#         return

#     last_err = None
#     for cand in candidates:
#         try:
#             _model = tf.keras.models.load_model(str(cand))
#             print(f"[utils] Model loaded from {cand}")
#             break
#         except Exception as e:
#             last_err = str(e)
#             print(f"[utils] Failed to load candidate {cand}: {e}")

#     if _model is None:
#         _model_load_error = f"All model load attempts failed. Last error: {last_err}"
#         print("[utils] " + _model_load_error)

#     # load maps once model attempts done
#     _load_label_map()
#     _load_nutrition_map()


# # Prepare label & nutrition maps at import time (model load deferred until first predict)
# _load_label_map()
# _load_nutrition_map()


# # ----------------- image preprocessing -----------------
# def _open_and_resize_from_path(path: str, target_size: Tuple[int, int] = _TARGET_SIZE) -> np.ndarray:
#     """
#     Return uint8 image array shaped (1,H,W,3) WITHOUT scaling to 0..1.
#     Model is expected to contain Rescaling(1./255) as first layer.
#     """
#     img = Image.open(path).convert("RGB").resize((int(target_size[0]), int(target_size[1])))
#     arr = np.array(img)
#     if arr.ndim == 3:
#         arr = np.expand_dims(arr, 0)
#     return arr


# def _open_and_resize_from_fileobj(fileobj, target_size: Tuple[int, int] = _TARGET_SIZE) -> np.ndarray:
#     """
#     Accepts Django UploadedFile/File-like object (supports .read()).
#     """
#     raw = fileobj.read()
#     if isinstance(raw, str):
#         # unlikely, but guard
#         raw = raw.encode("utf-8")
#     b = BytesIO(raw)
#     img = Image.open(b).convert("RGB").resize((int(target_size[0]), int(target_size[1])))
#     arr = np.array(img)
#     if arr.ndim == 3:
#         arr = np.expand_dims(arr, 0)
#     return arr


# # ----------------- fuzzy nutrition lookup -----------------
# def _find_nutrition_for_label(label: str):
#     """
#     Try exact match; if not found, do case-insensitive stripped comparison
#     to handle minor mismatches.
#     """
#     if not label or not _nutrition_map:
#         return None

#     # exact match
#     if label in _nutrition_map:
#         return _nutrition_map[label]

#     # case-insensitive stripped match
#     label_norm = label.strip().lower()
#     for k, v in _nutrition_map.items():
#         if isinstance(k, str) and k.strip().lower() == label_norm:
#             return v

#     # try numeric index key
#     # label might be index-like string "0" etc
#     try:
#         if str(label) in _nutrition_map:
#             return _nutrition_map[str(label)]
#     except Exception:
#         pass

#     return None


# # ----------------- main prediction function -----------------
# def predict_food_label(image_path_or_file) -> Tuple[str, float, int, Optional[Dict[str, Any]]]:
#     """
#     Predicts a label for an image and returns:
#        (label_str, confidence_float_in_0_1, predicted_index, nutrition_dict_or_None)

#     image_path_or_file: either a filesystem path (str/Path) or a file-like (UploadedFile).
#     """
#     global _model

#     # make sure maps/model are loaded
#     _load_model()

#     if _model is None:
#         # return a predictable tuple so callers can handle gracefully
#         print("[utils] predict called but model not loaded:", _model_load_error)
#         return "model_not_loaded", 0.0, -1, None

#     # preprocess input
#     try:
#         if isinstance(image_path_or_file, (str, Path)):
#             x = _open_and_resize_from_path(str(image_path_or_file), _TARGET_SIZE)
#         else:
#             # assume file-like with read()
#             x = _open_and_resize_from_fileobj(image_path_or_file, _TARGET_SIZE)
#     except Exception as e:
#         print("[utils] Preprocessing error:", e)
#         return "preprocess_error", 0.0, -1, None

#     # prediction
#     try:
#         preds = _model.predict(x)
#         preds = np.asarray(preds)
#     except Exception as e:
#         print("[utils] Model prediction error:", e)
#         return "prediction_error", 0.0, -1, None

#     # interpret predictions
#     try:
#         if preds.ndim == 2:
#             idx = int(np.argmax(preds, axis=1)[0])
#             conf = float(np.max(preds, axis=1)[0])
#         elif preds.ndim == 1:
#             idx = int(np.argmax(preds))
#             conf = float(np.max(preds))
#         else:
#             idx, conf = -1, 0.0
#     except Exception as e:
#         print("[utils] Post-prediction processing error:", e)
#         idx, conf = -1, 0.0

#     # map index -> label via _label_map
#     label = None
#     if _label_map:
#         if idx in _label_map:
#             label = _label_map[idx]
#         elif str(idx) in _label_map:
#             label = _label_map[str(idx)]
#     # fallback: if label still None, try to use model output (some saved models carry class_names)
#     if label is None:
#         # try to recover class_names stored in model (if present)
#         try:
#             cn = getattr(_model, "class_names", None)
#             if cn and isinstance(cn, (list, tuple)) and len(cn) > idx >= 0:
#                 label = cn[idx]
#         except Exception:
#             pass
#     if label is None:
#         # final fallback to string of index
#         label = str(idx)

#     # nutrition lookup (fuzzy)
#     nutrition = _find_nutrition_for_label(label)

#     return label, conf, idx, nutrition


# # ----------------- optional utility: reload model (useful during dev) -----------------
# def reload_model():
#     """
#     Force reload model & maps (useful in dev after retraining).
#     """
#     global _model, _label_map, _nutrition_map, _model_load_error
#     _model = None
#     _label_map = {}
#     _nutrition_map = {}
#     _model_load_error = None
#     _load_label_map()
#     _load_nutrition_map()
#     _load_model()
#     return _model is not None



# food_app/utils.py
"""
Robust inference helper for the food_nutrition_project Django app.

- Loads model from training/saved_model/model.h5 (or any .h5 in that folder).
- Loads label_map.json (handles list / string-keyed dict / int-keyed dict formats).
- Loads optional nutrition_map.json and uses a robust fuzzy lookup.
- Preprocesses images WITHOUT dividing by 255 (assumes model has Rescaling layer).
- Handles both file-path strings and Django UploadedFile objects.
- predict_food_label(...) -> (label, confidence, index, nutrition_dict)
"""

from pathlib import Path
from typing import Tuple, Optional, Any, Dict
from io import BytesIO
import json
import os

import numpy as np
from PIL import Image
import tensorflow as tf

# --- Paths (adjust if your project layout differs) ---
BASE_DIR = Path(__file__).resolve().parent.parent  # project root (one above app)
TRAINING_DIR = BASE_DIR / "training"
MODEL_H5_PATH = TRAINING_DIR / "saved_model" / "model.h5"
LABEL_MAP_PATH = TRAINING_DIR / "label_map.json"
NUTRITION_MAP_PATH = TRAINING_DIR / "nutrition_map.json"

# --- Globals (cached) ---
_model = None  # loaded TF/Keras model
_label_map: Dict[int, str] = {}
_nutrition_map: Dict[str, Any] = {}
_model_load_error: Optional[str] = None
_TARGET_SIZE = (224, 224)  # must match training image size used during training


# ----------------- helper I/O -----------------
def _safe_load_json(path: Path):
    if not path.exists():
        return None
    try:
        with path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception as e:
        print(f"[utils] JSON load error for {path}: {e}")
        return None


# ----------------- label map loader -----------------
def _load_label_map():
    """
    Loads label_map.json and returns a dict mapping int index -> class string.
    Accepts various formats:
      - {"0": "pizza", "1": "sushi"}  (string keys)
      - {0: "pizza", 1: "sushi"}      (int keys)
      - ["pizza","sushi", ...]        (list -> indices by position)
      - {"pizza": 0, "sushi": 1}      (inverted) -> will invert
    """
    global _label_map
    raw = _safe_load_json(LABEL_MAP_PATH)
    if not raw:
        _label_map = {}
        return

    # list -> index map
    if isinstance(raw, list):
        try:
            _label_map = {i: name for i, name in enumerate(raw)}
            return
        except Exception:
            _label_map = {}

    # dict -> try to coerce keys to int
    if isinstance(raw, dict):
        tmp = {}
        for k, v in raw.items():
            try:
                ik = int(k)
                tmp[ik] = v
            except Exception:
                pass
        if tmp:
            _label_map = tmp
            return
        # maybe inverted mapping (label->index)
        invert_possible = all(isinstance(val, int) for val in raw.values())
        if invert_possible:
            inv = {val: k for k, val in raw.items()}
            _label_map = inv
            return

    _label_map = {}
    print("[utils] label_map.json could not be parsed into an index->label mapping.")


# ----------------- nutrition map loader -----------------
def _load_nutrition_map():
    global _nutrition_map
    raw = _safe_load_json(NUTRITION_MAP_PATH)
    if not raw:
        _nutrition_map = {}
        return
    if isinstance(raw, dict):
        _nutrition_map = raw
    else:
        _nutrition_map = {}
        print("[utils] nutrition_map.json not a JSON object (expected dict).")


# ----------------- model loader -----------------
def _load_model():
    """
    Attempts to load model into global _model. Tries model.h5 first,
    then any .h5 in the saved_model folder.
    """
    global _model, _model_load_error
    if _model is not None:
        return

    # Try explicit h5 first
    candidates = []
    if MODEL_H5_PATH.exists():
        candidates.append(MODEL_H5_PATH)
    # also scan folder for any .h5 files
    saved_folder = MODEL_H5_PATH.parent
    try:
        if saved_folder.exists():
            for f in saved_folder.glob("*.h5"):
                if f not in candidates:
                    candidates.append(f)
    except Exception as e:
        print("[utils] error scanning saved_model folder:", e)

    if not candidates:
        _model_load_error = "No .h5 model file found under training/saved_model."
        print("[utils] " + _model_load_error)
        # still load maps so label/nutrition debug possible
        _load_label_map()
        _load_nutrition_map()
        return

    last_err = None
    for cand in candidates:
        try:
            _model = tf.keras.models.load_model(str(cand))
            print(f"[utils] Model loaded from {cand}")
            break
        except Exception as e:
            last_err = str(e)
            print(f"[utils] Failed to load candidate {cand}: {e}")

    if _model is None:
        _model_load_error = f"All model load attempts failed. Last error: {last_err}"
        print("[utils] " + _model_load_error)

    # load maps regardless
    _load_label_map()
    _load_nutrition_map()


# Prepare label & nutrition maps at import time (model load deferred until first predict)
_load_label_map()
_load_nutrition_map()


# ----------------- image preprocessing -----------------
def _open_and_resize_from_path(path: str, target_size: Tuple[int, int] = _TARGET_SIZE) -> np.ndarray:
    """
    Return uint8 image array shaped (1,H,W,3) WITHOUT scaling to 0..1.
    Model is expected to contain Rescaling(1./255) as first layer.
    """
    img = Image.open(path).convert("RGB").resize((int(target_size[0]), int(target_size[1])))
    arr = np.array(img)
    if arr.ndim == 3:
        arr = np.expand_dims(arr, 0)
    return arr


def _open_and_resize_from_fileobj(fileobj, target_size: Tuple[int, int] = _TARGET_SIZE) -> np.ndarray:
    """
    Accepts Django UploadedFile/File-like object (supports .read()).
    """
    raw = fileobj.read()
    if isinstance(raw, str):
        raw = raw.encode("utf-8")
    b = BytesIO(raw)
    img = Image.open(b).convert("RGB").resize((int(target_size[0]), int(target_size[1])))
    arr = np.array(img)
    if arr.ndim == 3:
        arr = np.expand_dims(arr, 0)
    return arr


# ----------------- fuzzy nutrition lookup (the function you provided) -----------------
def _find_nutrition_for_label(label, idx=None):
    """
    Robust lookup for nutrition_map keys.
    Tries many normalized variants (exact, lower, underscores/spaces, title, simple singular)
    Also checks for index-keyed entries.
    """
    if not label and idx is None:
        return None

    if not _nutrition_map:
        return None

    candidates = []
    if label:
        s = str(label).strip()
        candidates += [s, s.lower(), s.title(), s.replace("_", " "), s.replace(" ", "_"), s.replace("-", " "), s.replace(" ", "-")]
        if s.endswith("s"):
            candidates.append(s[:-1])  # naive singular
        # also try removing trailing punctuation
        candidates += [s.rstrip(".,;:")]
    # index-based keys
    if idx is not None:
        candidates.append(str(idx))

    # unique preserve order
    seen = set()
    uniq = []
    for c in candidates:
        if c and c not in seen:
            uniq.append(c); seen.add(c)

    # exact lookup
    for c in uniq:
        if c in _nutrition_map:
            return _nutrition_map[c]

    # case-insensitive match
    lower_target = label.strip().lower() if label else None
    if lower_target:
        for k, v in _nutrition_map.items():
            try:
                if isinstance(k, str) and k.strip().lower() == lower_target:
                    return v
            except:
                pass

    # try numeric index keys
    for key in (str(idx), idx):
        try:
            if key in _nutrition_map:
                return _nutrition_map[key]
        except:
            pass

    return None


# ----------------- main prediction function -----------------
def predict_food_label(image_path_or_file) -> Tuple[str, float, int, Optional[Dict[str, Any]]]:
    """
    Predicts a label for an image and returns:
       (label_str, confidence_float_in_0_1, predicted_index, nutrition_dict_or_None)

    image_path_or_file: either a filesystem path (str/Path) or a file-like (UploadedFile).
    """
    global _model

    # ensure maps & model are loaded
    _load_model()

    if _model is None:
        print("[utils] predict called but model not loaded:", _model_load_error)
        return "model_not_loaded", 0.0, -1, None

    # preprocess input
    try:
        if isinstance(image_path_or_file, (str, Path)):
            x = _open_and_resize_from_path(str(image_path_or_file), _TARGET_SIZE)
        else:
            x = _open_and_resize_from_fileobj(image_path_or_file, _TARGET_SIZE)
    except Exception as e:
        print("[utils] Preprocessing error:", e)
        return "preprocess_error", 0.0, -1, None

    # do prediction
    try:
        preds = _model.predict(x)
        preds = np.asarray(preds)
    except Exception as e:
        print("[utils] Model prediction error:", e)
        return "prediction_error", 0.0, -1, None

    # interpret predictions
    try:
        if preds.ndim == 2:
            idx = int(np.argmax(preds, axis=1)[0])
            conf = float(np.max(preds, axis=1)[0])
        elif preds.ndim == 1:
            idx = int(np.argmax(preds))
            conf = float(np.max(preds))
        else:
            idx, conf = -1, 0.0
    except Exception as e:
        print("[utils] Post-prediction processing error:", e)
        idx, conf = -1, 0.0

    # map index -> label via _label_map
    label = None
    if _label_map:
        if idx in _label_map:
            label = _label_map[idx]
        elif str(idx) in _label_map:
            label = _label_map[str(idx)]
    # fallback: try model.class_names (if present)
    if label is None:
        try:
            cn = getattr(_model, "class_names", None)
            if cn and isinstance(cn, (list, tuple)) and 0 <= idx < len(cn):
                label = cn[idx]
        except Exception:
            pass
    if label is None:
        label = str(idx)

    # lookup nutrition using robust function
    nutrition = _find_nutrition_for_label(label, idx)

    return label, conf, idx, nutrition


# ----------------- dev helper -----------------
def reload_model():
    """
    Force reload model & maps (useful in dev after retraining).
    """
    global _model, _label_map, _nutrition_map, _model_load_error
    _model = None
    _label_map = {}
    _nutrition_map = {}
    _model_load_error = None
    _load_label_map()
    _load_nutrition_map()
    _load_model()
    return _model is not None
