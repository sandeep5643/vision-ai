# test_rtsp_connection.py
import cv2
import time

print("Testing RTSP connection...")

rtsp_urls = [
    "rtsp://sandeep123:123456@192.168.31.165:1945/live",
    "rtsp://sandeep123:123456@192.168.31.165:1945/live3"
]

for url in rtsp_urls:
    print(f"\nTesting: {url}")
    
    cap = cv2.VideoCapture(url)
    
    # Set timeout for connection
    cap.set(cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000)
    
    if cap.isOpened():
        print("  Connected successfully!")
        
        # Try to read a frame
        success, frame = cap.read()
        if success:
            print(f"  Frame read: {frame.shape if frame is not None else 'None'}")
            
            # Try a few more frames
            for i in range(3):
                success, frame = cap.read()
                if success:
                    print(f"  Frame {i+2}: OK")
                else:
                    print(f"  Frame {i+2}: Failed")
                time.sleep(0.1)
        else:
            print("  Failed to read frame")
        
        cap.release()
    else:
        print("  Failed to connect")
    
    print("-" * 40)