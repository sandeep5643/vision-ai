from ultralytics import YOLO
import os

if __name__ == '__main__':
    dataset_path = r'C:\wamp64\www\vision ai\server\dataset\Headphone-Earphone-Detection.yolov8\data.yaml'

    model = YOLO('yolov8n.pt')  # Nano – fast rahega

    results = model.train(
        data=dataset_path,
        epochs=50,                  # Quick complete
        imgsz=640,
        batch=16,                   # Safe ab
        name='headphone_detection_stable',  # Naya folder
        device=0,                   # GPU
        patience=10,
        save=True,
        plots=True,
        workers=0                   # Yeh main fix – error gayab!
    )

    metrics = model.val()

    print("Training finish! Best model: runs/detect/headphone_detection_stable/weights/best.pt")