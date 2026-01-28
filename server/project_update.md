
    Layer	                     Technology	                                            Purpose
Face Detection	         face_recognition + dlib	                            Find and encode faces
Image Processing	         OpenCV + numpy	                                           Capture and process frames
Data Storage	                 pickle	                                                 Store face encodings
Database	             MySQL + mysql-connector	                                Persistent storage
Web Framework	               Flask	                                                  API and streaming
Duplicate Prevention	    Multi-layer checks	                                      Prevent double marking



----------------===============this command is for vision ai project taki cpu pe frame na chal karke GPU pe chale 

1. pip uninstall torch torchvision torchaudio -y
2. pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
3. python -c "import torch; print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'No GPU')"