# from pathlib import Path
# import json
# import tensorflow as tf
# from tensorflow.keras.preprocessing.image import ImageDataGenerator
# from tensorflow.keras.applications import MobileNetV2
# from tensorflow.keras.layers import GlobalAveragePooling2D, Dense, Dropout
# from tensorflow.keras.models import Model

# # ===== Paths =====
# BASE_DIR = Path(__file__).resolve().parent.parent      # project root
# DATASET_ROOT = Path(__file__).resolve().parent / "dataset"

# TRAIN_DIR = DATASET_ROOT / "train"
# VAL_DIR = DATASET_ROOT / "valid"
# TEST_DIR = DATASET_ROOT / "test"

# IMG_SIZE = (224, 224)
# BATCH_SIZE = 16
# EPOCHS = 5  # increase later

# print("Train dir:", TRAIN_DIR)
# print("Valid dir:", VAL_DIR)
# print("Test dir:", TEST_DIR)

# # ===== Data Generators =====
# train_datagen = ImageDataGenerator(
#     rescale=1.0 / 255,
#     horizontal_flip=True,
#     zoom_range=0.2
# )

# val_datagen = ImageDataGenerator(
#     rescale=1.0 / 255
# )

# test_datagen = ImageDataGenerator(
#     rescale=1.0 / 255
# )

# train_gen = train_datagen.flow_from_directory(
#     TRAIN_DIR,
#     target_size=IMG_SIZE,
#     batch_size=BATCH_SIZE,
#     class_mode="categorical",
#     shuffle=True
# )

# val_gen = val_datagen.flow_from_directory(
#     VAL_DIR,
#     target_size=IMG_SIZE,
#     batch_size=BATCH_SIZE,
#     class_mode="categorical",
#     shuffle=False
# )

# test_gen = test_datagen.flow_from_directory(
#     TEST_DIR,
#     target_size=IMG_SIZE,
#     batch_size=BATCH_SIZE,
#     class_mode="categorical",
#     shuffle=False
# )

# print("Train samples:", train_gen.samples)
# print("Val samples:", val_gen.samples)
# print("Test samples:", test_gen.samples)
# print("Classes:", train_gen.class_indices)

# if train_gen.samples == 0 or train_gen.num_classes == 0:
#     raise SystemExit(
#         "No data found.\n"
#         "Check that you have this structure:\n"
#         "training/dataset/train/<class>/images...\n"
#         "training/dataset/valid/<class>/images...\n"
#         "training/dataset/test/<class>/images..."
#     )

# # ===== Save labels.json for Django =====
# class_indices = train_gen.class_indices           # {'apple': 0, 'banana': 1, ...}
# index_to_label = {v: k for k, v in class_indices.items()}
# labels_sorted = {str(i): index_to_label[i] for i in sorted(index_to_label.keys())}

# labels_path = BASE_DIR / "food_app" / "ml" / "labels.json"
# labels_path.parent.mkdir(parents=True, exist_ok=True)
# with open(labels_path, "w") as f:
#     json.dump(labels_sorted, f, indent=4)

# print("Saved labels to:", labels_path)
# print("Labels mapping:", labels_sorted)

# # ===== Build Model (MobileNetV2) =====
# base_model = MobileNetV2(
#     weights="imagenet",
#     include_top=False,
#     input_shape=(IMG_SIZE[0], IMG_SIZE[1], 3)
# )
# base_model.trainable = False   # freeze base model

# x = base_model.output
# x = GlobalAveragePooling2D()(x)
# x = Dropout(0.3)(x)
# preds = Dense(train_gen.num_classes, activation="softmax")(x)

# model = Model(inputs=base_model.input, outputs=preds)
# model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])

# model.summary()

# # ===== Train =====
# history = model.fit(
#     train_gen,
#     validation_data=val_gen,
#     epochs=EPOCHS
# )

# # ===== Evaluate on test set =====
# test_loss, test_acc = model.evaluate(test_gen)
# print("Test loss:", test_loss)
# print("Test accuracy:", test_acc)

# # ===== Save trained model =====
# model_path = BASE_DIR / "food_app" / "ml" / "food_model.h5"
# model.save(model_path)
# print("Trained model saved to:", model_path)






#!/usr/bin/env python3
"""
Train a food image classifier and save model + label map.

Project structure expected:
training/
  dataset/
    train/
      class_a/
      class_b/
      ...
    valid/
      class_a/
      ...
    test/
      class_a/
      ...
  saved_model/   <-- will be created/overwritten
  label_map.json <-- will be written

Run:
venv\Scripts\activate
python training/train_model.py --epochs 10 --batch_size 16
"""

import argparse
import json
import os
import sys
import tensorflow as tf
from tensorflow.keras import layers, models, optimizers, callbacks
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.preprocessing import image_dataset_from_directory

# ----------------------------
# Config / CLI args
# ----------------------------
parser = argparse.ArgumentParser()
parser.add_argument("--data_dir", type=str, default="training/dataset",
                    help="Path to dataset folder containing train/valid/test subfolders")
parser.add_argument("--saved_model_dir", type=str, default="training/saved_model",
                    help="Where to save the trained model (SavedModel dir + model.h5)")
parser.add_argument("--image_size", type=int, nargs=2, default=(224, 224),
                    help="Image size (height width)")
parser.add_argument("--batch_size", type=int, default=16)
parser.add_argument("--epochs", type=int, default=8)
parser.add_argument("--learning_rate", type=float, default=1e-4)
parser.add_argument("--workers", type=int, default=4)
parser.add_argument("--use_augmentation", action="store_true",
                    help="Enable simple data augmentation")
args = parser.parse_args()

DATA_DIR = args.data_dir
TRAIN_DIR = os.path.join(DATA_DIR, "train")
VALID_DIR = os.path.join(DATA_DIR, "valid")
TEST_DIR = os.path.join(DATA_DIR, "test")
SAVED_MODEL_DIR = args.saved_model_dir
H5_PATH = os.path.join(SAVED_MODEL_DIR, "model.h5")
LABEL_MAP_PATH = os.path.join("training", "label_map.json")

IMG_HEIGHT, IMG_WIDTH = args.image_size
BATCH_SIZE = args.batch_size
EPOCHS = args.epochs
LR = args.learning_rate

print("Config:")
print(" TRAIN_DIR:", TRAIN_DIR)
print(" VALID_DIR:", VALID_DIR)
print(" TEST_DIR :", TEST_DIR)
print(" IMG_SIZE:", (IMG_HEIGHT, IMG_WIDTH))
print(" BATCH_SIZE:", BATCH_SIZE)
print(" EPOCHS:", EPOCHS)
print(" SAVED_MODEL_DIR:", SAVED_MODEL_DIR)
print(" H5_PATH:", H5_PATH)
print(" LABEL_MAP_PATH:", LABEL_MAP_PATH)
print()

if not os.path.exists(TRAIN_DIR):
    print("ERROR: train dir not found:", TRAIN_DIR)
    sys.exit(1)

# ----------------------------
# Load datasets
# ----------------------------
train_ds = image_dataset_from_directory(
    TRAIN_DIR,
    labels="inferred",
    label_mode="int",
    image_size=(IMG_HEIGHT, IMG_WIDTH),
    batch_size=BATCH_SIZE,
    shuffle=True
)

val_ds = None
if os.path.exists(VALID_DIR):
    val_ds = image_dataset_from_directory(
        VALID_DIR,
        labels="inferred",
        label_mode="int",
        image_size=(IMG_HEIGHT, IMG_WIDTH),
        batch_size=BATCH_SIZE,
        shuffle=False
    )

test_ds = None
if os.path.exists(TEST_DIR):
    test_ds = image_dataset_from_directory(
        TEST_DIR,
        labels="inferred",
        label_mode="int",
        image_size=(IMG_HEIGHT, IMG_WIDTH),
        batch_size=BATCH_SIZE,
        shuffle=False
    )

class_names = train_ds.class_names
num_classes = len(class_names)
print("Classes (index -> name):")
for i, c in enumerate(class_names):
    print(f"  {i}: {c}")

# Save label_map.json (string keys for compatibility)
label_map = {str(i): name for i, name in enumerate(class_names)}
os.makedirs(os.path.dirname(LABEL_MAP_PATH), exist_ok=True)
with open(LABEL_MAP_PATH, "w", encoding="utf-8") as f:
    json.dump(label_map, f, indent=2, ensure_ascii=False)
print("Wrote label map to", LABEL_MAP_PATH)

# ----------------------------
# Prefetch / performance
# ----------------------------
AUTOTUNE = tf.data.AUTOTUNE
train_ds = train_ds.prefetch(AUTOTUNE)
if val_ds is not None:
    val_ds = val_ds.prefetch(AUTOTUNE)
if test_ds is not None:
    test_ds = test_ds.prefetch(AUTOTUNE)

# ----------------------------
# Data augmentation (optional)
# ----------------------------
data_augmentation = tf.keras.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.08),
    layers.RandomZoom(0.08),
])

# ----------------------------
# Build model: transfer learning (MobileNetV2)
# ----------------------------
base_model = MobileNetV2(input_shape=(IMG_HEIGHT, IMG_WIDTH, 3),
                         include_top=False,
                         weights="imagenet" if num_classes > 1 else None)  # if single class, avoid imagenet mismatch

base_model.trainable = False  # freeze base

inputs = layers.Input(shape=(IMG_HEIGHT, IMG_WIDTH, 3))
x = inputs
if args.use_augmentation:
    x = data_augmentation(x)
# Rescale to [0,1]
x = layers.Rescaling(1./255)(x)
x = base_model(x, training=False)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dropout(0.3)(x)
if num_classes == 1:
    # binary (rare for directory-style dataset)
    outputs = layers.Dense(1, activation="sigmoid")(x)
else:
    outputs = layers.Dense(num_classes, activation="softmax")(x)

model = models.Model(inputs, outputs)

# Compile
if num_classes == 1:
    loss = "binary_crossentropy"
    metrics = ["accuracy"]
else:
    loss = "sparse_categorical_crossentropy"
    metrics = ["accuracy"]

model.compile(optimizer=optimizers.Adam(learning_rate=LR),
              loss=loss,
              metrics=metrics)

model.summary()

# ----------------------------
# Callbacks
# ----------------------------
os.makedirs(SAVED_MODEL_DIR, exist_ok=True)
ckpt_path = os.path.join(SAVED_MODEL_DIR, "best_ckpt.h5")
cb = [
    callbacks.ModelCheckpoint(ckpt_path, save_best_only=True, monitor="val_loss" if val_ds is not None else "loss"),
    callbacks.EarlyStopping(monitor="val_loss" if val_ds is not None else "loss", patience=6, restore_best_weights=True),
    callbacks.ReduceLROnPlateau(monitor="val_loss" if val_ds is not None else "loss", factor=0.5, patience=3)
]

# ----------------------------
# Train
# ----------------------------
history = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS,
    callbacks=cb,
    workers=args.workers
)

# ----------------------------
# Optionally unfreeze some base layers and fine-tune
# ----------------------------
print("\nStarting fine-tuning: unfreeze base model\n")
base_model.trainable = True
# freeze first N layers or set small LR
fine_tune_at = int(len(base_model.layers) * 0.6)
for layer in base_model.layers[:fine_tune_at]:
    layer.trainable = False

model.compile(optimizer=optimizers.Adam(learning_rate=LR/10),
              loss=loss,
              metrics=metrics)

ft_epochs = max(3, EPOCHS // 4)
history_ft = model.fit(
    train_ds,
    validation_data=val_ds,
    epochs=EPOCHS + ft_epochs,
    initial_epoch=EPOCHS,
    callbacks=cb,
    workers=args.workers
)

# ----------------------------
# Evaluate on test set (if present)
# ----------------------------
if test_ds is not None:
    print("\nEvaluating on test set:")
    results = model.evaluate(test_ds)
    print("Test results:", results)

# ----------------------------
# Save model (SavedModel dir + h5)
# ----------------------------
print("Saving model to SavedModel dir:", SAVED_MODEL_DIR)
try:
    model.save(SAVED_MODEL_DIR, include_optimizer=False)
    print("Saved SavedModel successfully.")
except Exception as e:
    print("SavedModel save error:", e)

print("Also saving HDF5 to:", H5_PATH)
try:
    model.save(H5_PATH)
    print("Saved HDF5 model successfully.")
except Exception as e:
    print("HDF5 save error:", e)

print("Training complete.")
