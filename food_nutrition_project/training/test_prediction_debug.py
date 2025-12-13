# training/test_prediction_debug.py
import json, sys, os
from pathlib import Path
import numpy as np
from PIL import Image
import tensorflow as tf

BASE = Path(__file__).resolve().parent
MODEL_H5 = BASE / "saved_model" / "model.h5"
LABEL_MAP = BASE / "label_map.json"
NUTR_MAP = BASE / "nutrition_map.json"

print("MODEL_H5 exists:", MODEL_H5.exists())
print("LABEL_MAP exists:", LABEL_MAP.exists())
print("NUTR_MAP exists:", NUTR_MAP.exists())

# load maps
label_map = {}
if LABEL_MAP.exists():
    with open(LABEL_MAP, "r", encoding="utf-8") as f:
        label_map = json.load(f)
print("label_map (first 10):")
if isinstance(label_map, dict):
    items = list(label_map.items())[:10]
    for k,v in items:
        print(" ", k, "->", v)
else:
    print(" label_map content type:", type(label_map))

if NUTR_MAP.exists():
    with open(NUTR_MAP, "r", encoding="utf-8") as f:
        nutr = json.load(f)
    print("nutrition_map keys (sample 20):", list(nutr.keys())[:20])
else:
    nutr = {}

# load model
try:
    model = tf.keras.models.load_model(str(MODEL_H5))
    print("Model loaded OK.")
except Exception as e:
    print("Model load error:", e)
    sys.exit(1)

# sample image path from argv
if len(sys.argv) < 2:
    print("\nUSAGE: python training/test_prediction_debug.py path/to/sample.jpg\n")
    sys.exit(0)

img_path = Path(sys.argv[1])
if not img_path.exists():
    print("Image not found:", img_path)
    sys.exit(1)

# preprocess: match the fixed utils (no /255, model will rescale)
img = Image.open(img_path).convert("RGB").resize((224,224))
arr = np.array(img)
arr = np.expand_dims(arr, 0)  # shape (1,224,224,3)

preds = model.predict(arr)
print("raw preds shape:", preds.shape)
if preds.ndim == 2:
    idx = int(preds.argmax(axis=1)[0])
    conf = float(preds.max(axis=1)[0])
else:
    idx = int(preds.argmax())
    conf = float(preds.max())
print("predicted index:", idx, "confidence:", conf)

# map index -> label (label_map may have string keys)
label = None
if isinstance(label_map, dict):
    try:
        if idx in label_map:
            label = label_map[idx]
        elif str(idx) in label_map:
            label = label_map[str(idx)]
    except Exception:
        pass

print("label (mapped):", label)
if label:
    if label in nutr:
        print("nutrition found for label:", label, nutr[label])
    elif str(idx) in nutr:
        print("nutrition found for index:", idx, nutr[str(idx)])
    else:
        print("NO nutrition data found for label/index. Keys sample (first 20):", list(nutr.keys())[:20])
else:
    print("Label mapping failed. label_map contents might use different format.")
