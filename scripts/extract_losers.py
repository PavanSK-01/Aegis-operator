import pytesseract
from PIL import Image
import mss
import sys
import re

# Config
if sys.platform == 'win32':
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def extract_losers(limit=5):
    with mss.mss() as sct:
        monitor = sct.monitors[1] # Primary screen
        sct_img = sct.grab(monitor)
        img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
        
        # Simple OCR on the *whole* screen for now (inefficient but works for a quick list)
        text = pytesseract.image_to_string(img)
        lines = text.split('\n')
        
        losers = []
        for line in lines:
            # Look for: "COIN -12.34%" pattern
            # Or just structured text: "BNB ... -5.24%"
            # Regex: (COIN) (PRICE) (CHANGE%)
            
            # Simple heuristic: Lines with negative percentages
            if '-' in line and '%' in line:
                # Extract the coin symbol (UPPERCASE, 3-5 chars)
                coin_match = re.search(r'\b[A-Z]{3,5}\b', line)
                pct_match = re.search(r'(-\d{1,2}\.\d{2}%)', line)
                
                if coin_match and pct_match:
                    coin = coin_match.group(0)
                    pct = pct_match.group(1)
                    
                    # Filter out common UI words
                    if coin not in ["VOL", "CHG", "HIGH", "LOW", "LAST", "TIME", "USDT"]:
                        losers.append((coin, pct))
        
        # Deduplicate and return top N
        unique = []
        seen = set()
        for c, p in losers:
            if c not in seen:
                unique.append((c, p))
                seen.add(c)
                if len(unique) >= limit:
                    break
        
        if unique:
            print("\n--- TOP LOSERS FOUND ---")
            for c, p in unique:
                print(f"{c}: {p}")
        else:
            print("NO_LOSERS_FOUND_YET")

if __name__ == "__main__":
    extract_losers()
