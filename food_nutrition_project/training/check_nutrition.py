# training/check_nutrition.py
import json, sys
from pathlib import Path
from PIL import Image
import numpy as np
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
print("\nLABEL_MAP preview (first 40):")
if isinstance(label_map, dict):
    i=0
    for k,v in label_map.items():
        print(f" {k} -> {v}")
        i+=1
        if i>=40: break
else:
    print(" label_map type:", type(label_map), "content:", label_map)

nutrition_map = {}
if NUTR_MAP.exists():
    with open(NUTR_MAP, "r", encoding="utf-8") as f:
        nutrition_map = json.load(f)
print("\nNUTRITION_MAP keys sample (first 40):")
if isinstance(nutrition_map, dict):
    for i,k in enumerate(list(nutrition_map.keys())[:40]):
        print(" ", i, k)
else:
    print(" nutrition_map type:", type(nutrition_map), "content:", nutrition_map)

if len(sys.argv) < 2:
    print("\nUSAGE: python training/check_nutrition.py path/to/sample.jpg\n")
    sys.exit(0)

img_path = Path(sys.argv[1])
if not img_path.exists():
    print("Image not found:", img_path); sys.exit(1)

print("\nLoading model...")
try:
    model = tf.keras.models.load_model(str(MODEL_H5))
    print("Model loaded OK")
except Exception as e:
    print("Model load error:", e); sys.exit(1)

# preprocess like utils (no /255)
img = Image.open(img_path).convert("RGB").resize((224,224))
arr = np.array(img)[None,...]

pred = model.predict(arr)
print("raw pred shape:", pred.shape)
if pred.ndim==2:
    idx = int(pred.argmax(axis=1)[0])
    conf = float(pred.max(axis=1)[0])
else:
    idx = int(pred.argmax())
    conf = float(pred.max())

print(f"\nPredicted index: {idx}")
print(f"Predicted confidence: {conf:.4f}")

# map index -> label using the same fallback logic we used in utils
label = None
if isinstance(label_map, dict):
    # try integer keys
    try:
        if idx in label_map:
            label = label_map[idx]
    except Exception:
        pass
    if label is None:
        try:
            if str(idx) in label_map:
                label = label_map[str(idx)]
        except Exception:
            pass
    if label is None:
        # try invert if values are ints
        try:
            if all(isinstance(v,int) for v in label_map.values()):
                inv = {v:k for k,v in label_map.items()}
                if idx in inv:
                    label = inv[idx]
        except Exception:
            pass

print("Mapped label:", label)

# try the same fuzzy nutrition lookup used in utils
def fuzzy_find(label, idx, nutrition_map):
    if not nutrition_map:
        return None, None
    candidates=[]
    if label:
        s=str(label).strip()
        candidates += [s, s.lower(), s.title(), s.replace("_"," "), s.replace(" ","_"), s.replace("-"," "), s.replace(" ","-")]
        if s.endswith("s"):
            candidates.append(s[:-1])
        candidates += [s.rstrip(".,;:")]
    if idx is not None:
        candidates.append(str(idx))
    # unique
    seen=set(); uniq=[]
    for c in candidates:
        if c and c not in seen:
            uniq.append(c); seen.add(c)
    for c in uniq:
        if c in nutrition_map:
            return c, nutrition_map[c]
    # case-insensitive match
    if label:
        ln=label.strip().lower()
        for k,v in nutrition_map.items():
            try:
                if isinstance(k,str) and k.strip().lower()==ln:
                    return k,v
            except:
                pass
    # numeric
    for k in (str(idx), idx):
        try:
            if k in nutrition_map:
                return k, nutrition_map[k]
        except:
            pass
    return None, None

key, found = fuzzy_find(label, idx, nutrition_map)
print("Nutrition map matched key:", key)
print("Nutrition value found:", found)
