import pyautogui
import time
import sys
import os
from mss import mss
import cv2
import numpy as np

# Configure
OUTPUT_FILE = "chart_capture.png"
URL = "https://www.binance.com/en/trade/BTC_USDT?type=spot"

def capture_chart():
    print("Waiting for previous scan to clear (30s)...")
    time.sleep(30)
    print(f"Opening {URL}...")
    # Open browser (blindly assuming default browser is okay)
    # Using 'start' on Windows to open URL in default browser
    if sys.platform == 'win32':
        os.system(f'start {URL}')
    else:
        # Fallback for linux/mac if needed, but user is on Windows
        pass
        
    print("Waiting for page load (15s)...")
    time.sleep(15)
    
    print("Capturing screen...")
    with mss() as sct:
        # Capture full screen of primary monitor
        monitor = sct.monitors[1] 
        sct_img = sct.grab(monitor)
        
        # Save to file
        img = np.array(sct_img)
        cv2.imwrite(OUTPUT_FILE, img)
        print(f"Saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    capture_chart()
