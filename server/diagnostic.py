# diagnostic.py
from ultralytics import YOLO

# Load models
vest_model = YOLO('C:/wamp64/www/vision ai/server/ppe_detection/models/vest_best.pt')
gloves_model = YOLO('C:/wamp64/www/vision ai/server/ppe_detection/models/gloves_best.pt')

print("=" * 50)
print("VEST MODEL CLASSES/LABELS:")
print("=" * 50)
if hasattr(vest_model, 'names'):
    for idx, name in vest_model.names.items():
        print(f"Class {idx}: {name}")
else:
    print("No class names found in vest model")

print("\n" + "=" * 50)
print("GLOVES MODEL CLASSES/LABELS:")
print("=" * 50)
if hasattr(gloves_model, 'names'):
    for idx, name in gloves_model.names.items():
        print(f"Class {idx}: {name}")
else:
    print("No class names found in gloves model")