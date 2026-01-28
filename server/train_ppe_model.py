# train_ppe_model.py
from ultralytics import YOLO
import os

# Dataset path - aapko apna custom dataset banana hoga
DATA_YAML = 'ppe_dataset.yaml'  # Yeh file create karna hoga

# Model architecture (choose one)
MODEL_TYPE = 'yolo11n.pt'  # Nano - fastest
# MODEL_TYPE = 'yolo11s.pt'  # Small - balanced
# MODEL_TYPE = 'yolo11m.pt'  # Medium - more accurate

def train_ppe_model():
    # Load a pretrained model
    model = YOLO(MODEL_TYPE)
    
    # Train the model
    results = model.train(
        data=DATA_YAML,
        epochs=100,
        imgsz=640,
        batch=16,
        name='ppe_combined',
        patience=20,
        save=True,
        save_period=10,
        workers=4,
        device=0,  # Use GPU
        optimizer='AdamW',
        lr0=0.001,
        lrf=0.01,
        momentum=0.937,
        weight_decay=0.0005,
        warmup_epochs=3.0,
        warmup_momentum=0.8,
        box=7.5,
        cls=0.5,
        dfl=1.5,
        fl_gamma=0.0,
        label_smoothing=0.0,
        nbs=64,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        degrees=0.0,
        translate=0.1,
        scale=0.5,
        shear=0.0,
        perspective=0.0,
        flipud=0.0,
        fliplr=0.5,
        mosaic=1.0,
        mixup=0.0,
        copy_paste=0.0,
        auto_augment='randaugment',
        erasing=0.4,
        crop_fraction=1.0
    )
    
    print("Training completed!")
    print(f"Best model saved at: runs/detect/ppe_combined/weights/best.pt")
    
    # Validate the model
    metrics = model.val()
    print(f"mAP50-95: {metrics.box.map:.4f}")
    print(f"mAP50: {metrics.box.map50:.4f}")
    print(f"mAP75: {metrics.box.map75:.4f}")

if __name__ == "__main__":
    train_ppe_model()