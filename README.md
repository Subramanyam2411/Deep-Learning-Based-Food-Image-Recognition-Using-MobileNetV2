# 🍽️ GastroVision — Deep Learning Food Image Recognition (MobileNetV2)

GastroVision is a deep-learning–based food classification system built using **MobileNetV2**, designed to recognize **31 different food categories** from images.  
The model is lightweight, fast, and optimized for deployment in mobile apps, nutrition trackers, and real-time food recognition systems.

---

## ✅ Features

- ✔ **MobileNetV2 backbone** (pretrained on ImageNet)  
- ✔ **31 food classes**  
- ✔ **85% test accuracy**  
- ✔ **Lightweight model (~8.7 MB)**  
- ✔ **Supports augmentation & directory-based datasets**  
- ✔ **Exports model in `.h5` or `.keras` format**  

---

## ✅ Dataset

- **Total training images:** 24,800  
- **Validation images:** 3,100  
- **Test images:** 3,100  
- **Image size:** `224 × 224`  
- **Classes:**  
  `apple_pie`, `baby_back_ribs`, `beef_carpaccio`, `cheesecake`, `chicken_curry`,  
  `chicken_quesadilla`, `chocolate_cake`, `crab_cakes`, `cup_cakes`, `deviled_eggs`,  
  `donuts`, `eggs_benedict`, `fish_and_chips`, `french_fries`, `french_onion_soup`,  
  `fried_rice`, `garlic_bread`, `greek_salad`, `grilled_cheese_sandwich`,  
  `hot_and_sour_soup`, `hot_dog`, `ice_cream`, `lobster_roll_sandwich`, `macarons`,  
  `omelette`, `onion_rings`, `pizza`, `red_velvet_cake`, `samosa`, `spring_rolls`,  
  `strawberry_shortcake`

---

## ✅ Model Architecture

| Layer Name | Type | Output Shape | Parameters |
|-----------|------|--------------|------------|
| input_layer | InputLayer | (224, 224, 3) | 0 |
| rescaling | Rescaling | (224, 224, 3) | 0 |
| MobileNetV2 | Pretrained CNN | (7, 7, 1280) | 2,257,984 |
| GAP | GlobalAveragePooling2D | (1280) | 0 |
| dropout | Dropout | (1280) | 0 |
| dense | Dense (31 classes) | (31) | 39,711 |

**Total params:** 2,297,695  
**Trainable params:** 39,711  
**Non-trainable params:** 2,257,984  

---

## ✅ Training Configuration

| Setting | Value |
|--------|--------|
| Epochs | 10 |
| Batch Size | 16 |
| Image Size | 224 × 224 |
| Optimizer | Adam |
| Learning Rate | 1e‑4 |
| Augmentation | Enabled |
| Mode | Directory-based dataset |

---

## ✅ Training Results

- ✅ **Training accuracy:** ~89%  
- ✅ **Validation accuracy:** ~87%  
- ✅ **Test accuracy:** **85%**  
- ✅ **Final loss:** ~1.01  

---

✅ How to Run the Project

Install Dependencies pip install -r requirements.txt

Run the Django server python manage.py runserver



## ✅ How to Train

```bash
python training/train_full.py \
    --mode dir \
    --dataset_root training/dataset \
    --epochs 10 \
    --batch_size 16 \
    --use_augmentation
