from PIL import Image
import os

# Dataset root path
dataset_dir = r'C:\wamp64\www\vision ai\server\dataset\Headphone-Earphone-Detection.yolov8'

# Folders to process
folders = ['train/images', 'valid/images', 'test/images']

max_size = 1024  # Longer side max 1024 pixels (640 bhi rakh sakte ho if zyada strict)

resized_count = 0

for folder in folders:
    path = os.path.join(dataset_dir, folder)
    if not os.path.exists(path):
        print(f"Folder not found: {path}")
        continue
    
    print(f"\nProcessing {folder}...")
    for file in os.listdir(path):
        if file.lower().endswith(('.png', '.jpg', '.jpeg')):
            img_path = os.path.join(path, file)
            try:
                with Image.open(img_path) as img:
                    width, height = img.size
                    if max(width, height) > max_size:
                        # Calculate new size keeping aspect ratio
                        if width > height:
                            new_width = max_size
                            new_height = int((height * max_size) / width)
                        else:
                            new_height = max_size
                            new_width = int((width * max_size) / height)
                        
                        img_resized = img.resize((new_width, new_height), Image.LANCZOS)  # High quality resize
                        img_resized.save(img_path, optimize=True, quality=95)  # Overwrite with good quality
                        print(f"Resized: {file} | Old: {width}x{height} -> New: {new_width}x{new_height}")
                        resized_count += 1
                    # Else: chhoti image, skip
            except Exception as e:
                print(f"Error with {file}: {e}")

print(f"\nDone! Total resized images: {resized_count}")
print("Ab training try kar – memory error nahi aayega!")