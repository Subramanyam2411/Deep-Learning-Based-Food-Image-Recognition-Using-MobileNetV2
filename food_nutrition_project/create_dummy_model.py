from pathlib import Path
import tensorflow as tf

BASE_DIR = Path(__file__).resolve().parent
ML_DIR = BASE_DIR / "food_app" / "ml"
ML_DIR.mkdir(parents=True, exist_ok=True)

IMG_SIZE = (224, 224, 3)
NUM_CLASSES = 3  # matches 0,1,2 in labels.json

model = tf.keras.Sequential([
    tf.keras.layers.Input(shape=IMG_SIZE),
    tf.keras.layers.Rescaling(1./255),
    tf.keras.layers.Conv2D(16, 3, activation="relu"),
    tf.keras.layers.MaxPooling2D(),
    tf.keras.layers.Conv2D(32, 3, activation="relu"),
    tf.keras.layers.MaxPooling2D(),
    tf.keras.layers.Flatten(),
    tf.keras.layers.Dense(32, activation="relu"),
    tf.keras.layers.Dense(NUM_CLASSES, activation="softmax"),
])

model.compile(optimizer="adam",
              loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])

# We won’t train it; just save an initialized model
model_path = ML_DIR / "food_model.h5"
model.save(model_path)

print(f"✅ Dummy model saved to: {model_path}")
