import pytesseract
from PIL import Image
import mss
import sys
import re

# Config
if sys.platform == 'win32':
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def find_text_on_screen(target_text="Losers"):
    with mss.mss() as sct:
        monitor = sct.monitors[1] # Primary screen
        sct_img = sct.grab(monitor)
        img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
        
        # Get verbose data including box coordinates
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        
        n_boxes = len(data['text'])
        for i in range(n_boxes):
            if target_text.lower() in data['text'][i].lower():
                (x, y, w, h) = (data['left'][i], data['top'][i], data['width'][i], data['height'][i])
                center_x = x + w // 2
                center_y = y + h // 2
                print(f"FOUND: '{data['text'][i]}' at ({center_x}, {center_y})")
                return center_x, center_y
        
        print("NOT_FOUND")
        return None

if __name__ == "__main__":
    # Check for "Top Losers" or just "Losers"
    find_text_on_screen("Losers")
