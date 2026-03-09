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

def find_text_coordinates(target_text):
    """Scan screen for text and return (x, y) center"""
    with mss() as sct:
        monitor = sct.monitors[1]
        img = np.array(sct.grab(monitor))
        # RGB for OCR
        rgb = cv2.cvtColor(img, cv2.COLOR_BGRA2RGB)
        
        data = pytesseract.image_to_data(rgb, output_type=pytesseract.Output.DICT)
        n_boxes = len(data['text'])
        
        # Fuzzy match approach
        for i in range(n_boxes):
            text = data['text'][i].lower()
            if target_text.lower() in text:
                (x, y, w, h) = (data['left'][i], data['top'][i], data['width'][i], data['height'][i])
                return x + w//2, y + h//2
    return None

def grab_table_region():
    # Capture the likely table area (middle of screen)
    with mss() as sct:
        monitor = sct.monitors[1]
        region = {'top': 400, 'left': 200, 'width': 1500, 'height': 800}
        sct_img = sct.grab(region)
        img = np.array(sct_img)
        gray = cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)
        thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
        text = pytesseract.image_to_string(thresh)
        return text

def parse_losers(text):
    lines = text.split('\n')
    losers = []
    
    print("\n--- OCR DEBUG SAMPLE ---")
    print(text[:300]) 
    
    for line in lines:
        # Regex: Look for negative percentage like -12.34%
        match = re.search(r'(-\d{1,2}\.\d{2}%)', line)
        if match:
            pct = match.group(1)
            # Look for coin symbol (3-5 uppercase letters)
            coin_match = re.search(r'\b[A-Z]{3,5}\b', line)
            if coin_match:
                coin = coin_match.group(0)
                if coin not in ["VOL", "CHG", "HIGH", "LOW", "LAST", "TIME", "USDT", "BUSD"]:
                    losers.append((coin, pct))
    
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
    
    # 1. Open Browser
    update_hud("🔵 OPENING OVERVIEW...", "#00ffff")
    pyautogui.hotkey('ctrl', 't')
    time.sleep(1)
    pyautogui.write("https://www.binance.com/en/markets/overview", interval=0.01)
    pyautogui.press('enter')
    
    update_hud("⏳ LOADING (12s)...", "#ffff00")
    time.sleep(12)

    # 2. Visually Find "Losers"
    update_hud("👀 SCANNING FOR BUTTON...", "#ffa500")
    
    # Scroll down slightly to ensure buttons are visible
    pyautogui.scroll(-200)
    time.sleep(1)
    
    # Try finding "Losers" text coordinates
    coords = find_text_coordinates("Losers")
    
    if coords:
        x, y = coords
        update_hud(f"🎯 FOUND BUTTON AT ({x}, {y})", "#00ff00")
        print(f"[ACT] Clicking 'Losers' at ({x}, {y})...")
        pyautogui.click(x, y)
        time.sleep(0.5)
        pyautogui.click(x, y) # Double click to be sure (sometimes selects text)
    else:
        update_hud("⚠️ BUTTON NOT FOUND VISUALLY", "#ff0000")
        # Fallback to Text Search if visual fails
        pyautogui.hotkey('ctrl', 'f')
        time.sleep(0.5)
        pyautogui.write("Top Losers")
        time.sleep(1)
        pyautogui.press('esc')
        pyautogui.press('enter')
    
    update_hud("⏳ WAITING FOR SORT (5s)...", "#ffff00")
    time.sleep(5)
    
    # 3. Extract Data
    attempts = 0
    while attempts < 3:
        attempts += 1
        update_hud(f"📸 READING TABLE ({attempts}/3)...", "#ff00ff")
        
        text = grab_table_region()
        losers = parse_losers(text)
        
        if len(losers) >= 3:
            msg = "✅ FOUND: " + ", ".join([f"{c} {p}" for c, p in losers[:2]]) + "..."
            update_hud(msg, "#00ff00")
            print("\n--- REPORT START ---")
            print("TOP 5 LOSERS:")
            for coin, pct in losers:
                print(f"{coin}: {pct}")
            print("--- REPORT END ---")
            
            time.sleep(5)
            update_hud("👋 CLOSING...", "#ff0000")
            # pyautogui.hotkey('ctrl', 'w')
            update_hud("QUIT", "#000000")
            return

        update_hud("⬇️ SCROLLING...", "#00ffff")
        pyautogui.scroll(-300)
        time.sleep(2)

    update_hud("❌ FAILED TO EXTRACT", "#ff0000")
    print("\n[FAIL] Could not extract data.")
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
