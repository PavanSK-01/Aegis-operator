import pyautogui
import time
import sys
import numpy as np
from mss import mss
import cv2
import pytesseract
import re
import threading
import tkinter as tk
from queue import Queue

# Configure PyAutoGUI
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.8

if sys.platform == 'win32':
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

msg_queue = Queue()

class AI_HUD:
    def __init__(self, root):
        self.root = root
        self.root.overrideredirect(True)
        self.root.geometry("400x120+20+20")
        self.root.wm_attributes("-topmost", True)
        self.root.wm_attributes("-alpha", 0.85)
        self.root.configure(bg='black')
        
        self.status_label = tk.Label(self.root, text="SCANNER: IDLE", 
                                   font=("Consolas", 12, "bold"), fg="#00ff00", bg="black", wraplength=380)
        self.status_label.pack(expand=True, fill='both', pady=10)
        
        self.root.after(100, self.check_queue)

    def check_queue(self):
        try:
            while not msg_queue.empty():
                msg, color = msg_queue.get_nowait()
                if msg == "QUIT":
                    self.root.quit()
                    return
                self.status_label.config(text=msg, fg=color)
        except:
            pass
        self.root.after(100, self.check_queue)

def update_hud(message, color="#00ff00"):
    msg_queue.put((message, color))

def grab_right_column():
    # Capture the RIGHT column ("Top Losers") based on the user screenshot
    # Assuming 1920x1080 maximized window
    # Region: Top 300, Left 1200, Width 600, Height 800
    with mss() as sct:
        monitor = sct.monitors[1]
        region = {'top': 300, 'left': 1200, 'width': 700, 'height': 800}
        sct_img = sct.grab(region)
        img = np.array(sct_img)
        gray = cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)
        thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
        text = pytesseract.image_to_string(thresh)
        return text

def parse_losers(text):
    lines = text.split('\n')
    losers = []
    
    print("\n--- RIGHT COLUMN OCR DEBUG ---")
    print(text[:300]) 
    
    for line in lines:
        parts = line.split()
        if len(parts) >= 3:
            # Typical row: "1 KEKE $0.2331 -12.76%"
            # Or: "KEKE $0.2331 12.76%"
            
            # Extract change from the LAST part
            last_part = parts[-1]
            # Clean up OCR noise like '%)' -> '%'
            last_part = last_part.replace(')', '').replace('(', '')
            
            # Check if it looks like a percentage (has digits and maybe %)
            # ERROR FIX: '15:05' causes float conversion error. Added strict checks.
            try:
                clean_val = last_part.replace('%','').replace('-','')
                # Skip timestamps or non-numeric trash
                if ":" in last_part or not re.match(r'^\d+(\.\d+)?$', clean_val):
                    continue
                    
                if re.search(r'\d', last_part) and ('%' in last_part or float(clean_val) < 100):
                     pct = last_part
                     if "-" not in pct:
                         pct = "-" + pct
                     if "%" not in pct:
                         pct = pct + "%"
                     
                     # Extract Coin (likely 2nd part if index exists, or 1st)
                     # Heuristic: Find the first UPPERCASE word
                     coin = "UNKNOWN"
                     for p in parts:
                         clean_p = re.sub(r'[^A-Z]', '', p)
                         if len(clean_p) >= 2 and clean_p not in ["USDT", "BUSD", "USD"]:
                             coin = clean_p
                             break
                     
                     if coin != "UNKNOWN":
                         losers.append((coin, pct))
            except Exception as e:
                # Silently ignore parse errors for this line
                pass
    
    unique_losers = []
    seen = set()
    for coin, pct in losers:
        if coin not in seen:
            unique_losers.append((coin, pct))
            seen.add(coin)
            if len(unique_losers) >= 5:
                break
    return unique_losers

def agent_logic():
    time.sleep(2)
    
    # 1. Open Browser to CORRECT URL
    update_hud("🔵 OPENING RANKINGS...", "#00ffff")
    pyautogui.hotkey('ctrl', 't')
    time.sleep(1)
    
    # Using the specific URL from the user image
    url = "https://www.binance.com/en/markets/trading_data/rankings"
    pyautogui.write(url, interval=0.01)
    pyautogui.press('enter')
    
    update_hud("⏳ LOADING DASHBOARD (15s)...", "#ffff00")
    time.sleep(15)

    # 2. Direct Extraction (Right Column)
    attempts = 0
    while attempts < 3:
        attempts += 1
        update_hud(f"📸 SCANNING RIGHT COLUMN ({attempts}/3)...", "#ff00ff")
        
        # We target the right side where "Top Losers" lives
        text = grab_right_column()
        losers = parse_losers(text)
        
        if len(losers) >= 3:
            msg = "✅ FOUND: " + ", ".join([f"{c} {p}" for c, p in losers[:2]]) + "..."
            update_hud(msg, "#00ff00")
            print("\n--- REPORT START ---")
            print("TOP 5 LOSERS (RIGHT COLUMN):")
            for coin, pct in losers:
                print(f"{coin}: {pct}")
            print("--- REPORT END ---")
            
            time.sleep(5)
            update_hud("👋 CLOSING...", "#ff0000")
            # pyautogui.hotkey('ctrl', 'w')
            update_hud("QUIT", "#000000")
            return

        update_hud("⚠️ NO DATA. SCROLLING...", "#ffa500")
        pyautogui.scroll(-200) # Maybe header is pushing it down
        time.sleep(2)

    update_hud("❌ FAILED TO EXTRACT", "#ff0000")
    print("\n[FAIL] Could not extract right-column data.")
    time.sleep(2)
    update_hud("QUIT", "#000000")

def main():
    root = tk.Tk()
    app = AI_HUD(root)
    t = threading.Thread(target=agent_logic)
    t.daemon = True
    t.start()
    root.mainloop()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")
