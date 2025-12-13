r"""train_full.py

Usage examples (from project root with venv active):

# directory mode:
.\venv\Scripts\python.exe training\train_full.py --mode dir --dataset_root training/dataset --epochs 10 --batch_size 16 --use_augmentation

# csv mode:
.\venv\Scripts\python.exe training\train_full.py --mode csv --csv annotations.csv --images_dir "C:\path\to\images" --epochs 10 --batch_size 16
"""
import argparse
import json
import os
import random
from pathlib import Path
from pprint import pprint

import tensorflow as tf
from tensorflow.keras import layers, models, optimizers, callbacks
from tensorflow.keras.applications import MobileNetV2

# ---------------- dataset builders ----------------
def build_datasets_from_dirs(dataset_root, image_size=(224,224), batch_size=16):
    """
    Loads train/valid/test datasets from:
      dataset_root/train/<class>/*
      dataset_root/valid/<class>/*
      dataset_root/test/<class>/*

    Returns: train_ds, val_ds, test_ds, class_names
    """
    dataset_root = Path(dataset_root)
    train_dir = dataset_root / "train"
    valid_dir = dataset_root / "valid"
    test_dir  = dataset_root / "test"

    if not train_dir.exists():
        raise FileNotFoundError(f"Train directory not found: {train_dir}")

    AUTOTUNE = tf.data.AUTOTUNE

    # Keep original dataset objects so we can read .class_names before transformations
    train_ds_raw = tf.keras.preprocessing.image_dataset_from_directory(
        str(train_dir),
        labels="inferred",
        label_mode="int",
        image_size=image_size,
        batch_size=batch_size,
        shuffle=True
    )
    class_names = train_ds_raw.class_names  # capture class names BEFORE transformations

    val_ds_raw = None
    if valid_dir.exists() and any(valid_dir.iterdir()):
        val_ds_raw = tf.keras.preprocessing.image_dataset_from_directory(
            str(valid_dir),
            labels="inferred",
            label_mode="int",
            image_size=image_size,
            batch_size=batch_size,
            shuffle=False
        )

    test_ds_raw = None
    if test_dir.exists() and any(test_dir.iterdir()):
        test_ds_raw = tf.keras.preprocessing.image_dataset_from_directory(
            str(test_dir),
            labels="inferred",
            label_mode="int",
            image_size=image_size,
            batch_size=batch_size,
            shuffle=False
        )

    # apply prefetch for performance
    train_ds = train_ds_raw.prefetch(AUTOTUNE)
    val_ds = val_ds_raw.prefetch(AUTOTUNE) if val_ds_raw is not None else None
    test_ds = test_ds_raw.prefetch(AUTOTUNE) if test_ds_raw is not None else None

    return train_ds, val_ds, test_ds, class_names

def build_datasets_from_csv(csv_path, images_dir, image_size=(224,224), batch_size=16,
                            train_pct=0.8, valid_pct=0.1, test_pct=0.1, seed=42):
    import csv
    from collections import defaultdict

    csv_path = Path(csv_path)
    images_dir = Path(images_dir)
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV not found: {csv_path}")
    if not images_dir.exists():
        raise FileNotFoundError(f"Images dir not found: {images_dir}")

    rows = []
    with csv_path.open("r", encoding="utf-8", newline='') as fh:
        reader = csv.DictReader(fh)
        if "filename" not in reader.fieldnames or "class" not in reader.fieldnames:
            raise SystemExit("CSV must contain 'filename' and 'class' columns")
        for r in reader:
            fname = r["filename"].strip()
            cls = r["class"].strip()
            if fname and cls:
                rows.append((fname, cls))

    by_class = defaultdict(list)
    missing = []
    for fname, cls in rows:
        src = images_dir / fname
        if not src.exists():
            src2 = images_dir / Path(fname).name
            if src2.exists():
                src = src2
            else:
                missing.append(str(src))
                continue
        by_class[cls].append(str(src))

    if missing:
        print(f"Warning: {len(missing)} files listed in CSV not found. Example:\n  {missing[:5]}")

    class_names = sorted(by_class.keys())
    if not class_names:
        raise SystemExit("No valid classes found in CSV/images_dir")

    train_files, valid_files, test_files = [], [], []
    random.seed(seed)
    for cls in class_names:
        files = by_class[cls]
        random.shuffle(files)
        n = len(files)
        n_train = int(round(n * train_pct))
        n_valid = int(round(n * valid_pct))
        n_test = n - n_train - n_valid
        if n_test < 0:
            n_test = max(0, n - n_train)
            n_valid = n - n_train - n_test
        train_files += [(f, cls) for f in files[:n_train]]
        valid_files += [(f, cls) for f in files[n_train:n_train+n_valid]]
        test_files += [(f, cls) for f in files[n_train+n_valid:]]

    cls_to_idx = {c:i for i,c in enumerate(class_names)}
    AUTOTUNE = tf.data.AUTOTUNE

    def make_dataset(file_label_list, shuffle=False):
        paths = [p for p,_ in file_label_list]
        labels = [cls_to_idx[c] for _,c in file_label_list]
        ds = tf.data.Dataset.from_tensor_slices((paths, labels))
        if shuffle:
            ds = ds.shuffle(buffer_size=max(1024, len(paths)))
        def _load_image(path, label):
            image = tf.io.read_file(path)
            image = tf.image.decode_image(image, channels=3, expand_animations=False)
            image.set_shape([None, None, 3])
            image = tf.image.resize(image, image_size)
            image = tf.cast(image, tf.float32) / 255.0
            return image, label
        ds = ds.map(lambda p,l: tf.py_function(_load_image, [p,l], [tf.float32, tf.int32]), num_parallel_calls=AUTOTUNE)
        def _fix_shapes(img, label):
            img.set_shape([image_size[0], image_size[1], 3])
            label.set_shape([])
            return img, label
        ds = ds.map(_fix_shapes, num_parallel_calls=AUTOTUNE)
        ds = ds.batch(batch_size).prefetch(AUTOTUNE)
        return ds

    train_ds = make_dataset(train_files, shuffle=True) if train_files else None
    val_ds = make_dataset(valid_files, shuffle=False) if valid_files else None
    test_ds = make_dataset(test_files, shuffle=False) if test_files else None

    return train_ds, val_ds, test_ds, class_names

# ---------------- model builder ----------------
def build_model(num_classes, image_size=(224,224), dropout=0.3, base_trainable=False):
    inputs = layers.Input(shape=(image_size[0], image_size[1], 3))
    x = layers.Rescaling(1./255)(inputs)
    base = MobileNetV2(input_shape=(image_size[0], image_size[1], 3), include_top=False, weights="imagenet")
    base.trainable = base_trainable
    x = base(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(dropout)(x)
    if num_classes == 1:
        outputs = layers.Dense(1, activation="sigmoid")(x)
        loss = "binary_crossentropy"
    else:
        outputs = layers.Dense(num_classes, activation="softmax")(x)
        loss = "sparse_categorical_crossentropy"
    model = models.Model(inputs, outputs)
    return model, loss

# ---------------- main ----------------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["dir","csv"], default="dir")
    parser.add_argument("--dataset_root", type=str, default="training/dataset")
    parser.add_argument("--csv", type=str, default="annotations.csv")
    parser.add_argument("--images_dir", type=str, default="images")
    parser.add_argument("--saved_model_dir", type=str, default="training/saved_model")
    parser.add_argument("--image_size", type=int, nargs=2, default=(224,224))
    parser.add_argument("--batch_size", type=int, default=16)
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--fine_tune", action="store_true")
    parser.add_argument("--use_augmentation", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    tf.random.set_seed(args.seed)
    random.seed(args.seed)

    IMG_SIZE = tuple(args.image_size)
    BATCH = args.batch_size
    EPOCHS = args.epochs

    if args.mode == "dir":
        train_ds, val_ds, test_ds, class_names = build_datasets_from_dirs(args.dataset_root, image_size=IMG_SIZE, batch_size=BATCH)
    else:
        train_ds, val_ds, test_ds, class_names = build_datasets_from_csv(args.csv, args.images_dir, image_size=IMG_SIZE, batch_size=BATCH)

    num_classes = len(class_names)
    print("Classes:", class_names)
    pprint({"mode": args.mode, "num_classes": num_classes, "img_size": IMG_SIZE, "batch_size": BATCH, "epochs": EPOCHS})

    os.makedirs(args.saved_model_dir, exist_ok=True)
    LABEL_MAP_PATH = Path("training") / "label_map.json"
    label_map = {str(i): name for i, name in enumerate(class_names)}
    LABEL_MAP_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(LABEL_MAP_PATH, "w", encoding="utf-8") as f:
        json.dump(label_map, f, indent=2, ensure_ascii=False)
    print("Wrote label_map.json ->", LABEL_MAP_PATH)

    AUTOTUNE = tf.data.AUTOTUNE

    # optional augmentation
    if args.use_augmentation and train_ds is not None:
        augmentation = tf.keras.Sequential([
            layers.RandomFlip("horizontal"),
            layers.RandomRotation(0.08),
            layers.RandomZoom(0.08),
        ])
        train_ds = train_ds.map(lambda x,y: (augmentation(x, training=True), y), num_parallel_calls=AUTOTUNE)

    model, loss = build_model(num_classes, image_size=IMG_SIZE, base_trainable=False)
    model.compile(optimizer=optimizers.Adam(learning_rate=1e-4), loss=loss, metrics=["accuracy"])
    model.summary()

    ckpt = os.path.join(args.saved_model_dir, "best_ckpt.h5")
    monitor = "val_loss" if val_ds is not None else "loss"
    cbs = [
        callbacks.ModelCheckpoint(ckpt, save_best_only=True, monitor=monitor),
        callbacks.EarlyStopping(monitor=monitor, patience=6, restore_best_weights=True),
        callbacks.ReduceLROnPlateau(monitor=monitor, factor=0.5, patience=3)
    ]

    print("Starting training...")
    history = model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS, callbacks=cbs)

    if args.fine_tune:
        print("Starting fine-tuning: unfreezing base model")
        # try to unfreeze nested base model if present
        for layer in model.layers:
            if isinstance(layer, tf.keras.Model):
                try:
                    layer.trainable = True
                except:
                    pass
        model.compile(optimizer=optimizers.Adam(learning_rate=1e-5), loss=loss, metrics=["accuracy"])
        ft_epochs = max(3, EPOCHS // 3)
        model.fit(train_ds, validation_data=val_ds, epochs=EPOCHS + ft_epochs, initial_epoch=EPOCHS, callbacks=cbs)

    if test_ds is not None:
        print("Evaluating on test set...")
        res = model.evaluate(test_ds)
        print("Test results:", res)

    print("Saving model to:", args.saved_model_dir)
    try:
        model.save(args.saved_model_dir, include_optimizer=False)
        print("Saved SavedModel dir.")
    except Exception as e:
        print("SavedModel save error:", e)
    h5p = os.path.join(args.saved_model_dir, "model.h5")
    try:
        model.save(h5p)
        print("Saved HDF5 to", h5p)
    except Exception as e:
        print("HDF5 save error:", e)

    print("Training complete.")

if __name__ == "__main__":
    main()
