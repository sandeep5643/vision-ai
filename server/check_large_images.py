import os
from PIL import Image

dataset_dir = r'C:\wamp64\www\vision ai\server\dataset\Headphone-Earphone-Detection.yolov8'

folders = ['train/images', 'valid/images', 'test/images']

for folder in folders:
    path = os.path.join(dataset_dir, folder)
    if os.path.exists(path):
        print(f"\nChecking {folder}:")
        for file in os.listdir(path):
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                img_path = os.path.join(path, file)
                try:
                    with Image.open(img_path) as img:
                        width, height = img.size
                        pixels = width * height
                        file_size = os.path.getsize(img_path) / (1024*1024)  # MB
                        if pixels > 10000000 or file_size > 10:  # 10M pixels ya 10MB se badi
                            print(f"Large Image: {file} | Size: {width}x{height} ({pixels} pixels) | File: {file_size:.2f} MB")
                except Exception as e:
                    print(f"Error reading {file}: {e}")