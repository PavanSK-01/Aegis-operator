import pytesseract
from PIL import Image
import mss
import sys
import re

if sys.platform == 'win32':
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def surgical_scan(top_y=432):
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        
        # Capture the region below the "Losers" button
        # Assuming typical screen width 1920, table width likely center
        region = {'top': top_y + 50, 'left': 300, 'width': 1300, 'height': 800}
        
        sct_img = sct.grab(region)
        img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
        
        # Convert to grayscale + threshold for better OCR
        img = img.convert('L')
        # img.show() # Debug: Show what we are scanning
        
        text = pytesseract.image_to_string(img)
        lines = text.split('\n')
        
        losers = []
        
        print("\n--- RAW OCR SAMPLE (First 5 lines) ---")
        for i in range(min(5, len(lines))):
            print(lines[i])
            
        print("\n--- PARSING ---")
        for line in lines:
            # Look for negative percentages
            match = re.search(r'(-\d{1,2}\.\d{2}%)', line)
            if match:
                pct = match.group(1)
                # Look for coin symbol (3-5 UPPERCASE chars)
                coin_match = re.search(r'\b[A-Z]{3,5}\b', line)
                if coin_match:
                    coin = coin_match.group(0)
                    if coin not in ["VOL", "CHG", "HIGH", "LOW", "LAST", "TIME", "USDT", "BUSD"]:
                        losers.append((coin, pct))
                        print(f"FOUND: {coin} -> {pct}")
                        
        # Deduplicate
        unique = []
        seen = set()
        for c, p in losers:
            if c not in seen:
                unique.append((c, p))
                seen.add(c)
                if len(unique) >= 5:
                    break
        
        if unique:
            print("\n--- FINAL REPORT: TOP 5 LOSERS ---")
            for c, p in unique:
                print(f"{c}: {p}")
        else:
            print("NO_DATA_FOUND")

if __name__ == "__main__":
    surgical_scan()
