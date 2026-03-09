import pyautogui
import time
import sys
import numpy as np
from mss import mss
import cv2
import pytesseract
import threading
import tkinter as tk
from queue import Queue

# Configure PyAutoGUI
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.8

# Configure Tesseract
if sys.platform == 'win32':
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Global queue for thread communication
msg_queue = Queue()

class AI_HUD:
    def __init__(self, root):
        self.root = root
        self.root.overrideredirect(True)
        self.root.geometry("400x100+20+20")
        self.root.wm_attributes("-topmost", True)
        self.root.wm_attributes("-alpha", 0.85)
        self.root.configure(bg='black')
        
        self.status_label = tk.Label(self.root, text="MARKET SCANNER: IDLE", 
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

def grab_screen_text():
    with mss() as sct:
        monitor = sct.monitors[1]
        img = np.array(sct.grab(monitor))
        gray = cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)
        # Adaptive threshold for better table reading
        thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
        text = pytesseract.image_to_string(thresh)
        return text

def parse_losers(text):
    """
    Look for patterns like:
    BNB -5.24%
    BTC -2.10%
    """
    lines = text.split('\n')
    losers = []
    
    # Heuristic: Find lines with negative percentages and uppercase coin names
    # Example line might look like: "1 BNB $600.00 -5.24%"
    
    for line in lines:
        # Regex to find negative percentage: -12.34%
        match = re.search(r'(-\d{1,2}\.\d{1,2}%)', line)
        if match:
            percent = match.group(1)
            # Find coin name (uppercase, 3-5 chars) at start of line
            coin_match = re.search(r'\b[A-Z]{3,5}\b', line)
            if coin_match:
                coin = coin_match.group(0)
                # Avoid common false positives
                if coin not in ["VOL", "CHG", "HIGH", "LOW", "LAST", "TIME"]:
                    losers.append((coin, percent))
    
    # Return top unique losers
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
    update_hud("🔵 OPENING BROWSER...", "#00ffff")
    print("[ACT] Opening new tab...")
    pyautogui.hotkey('ctrl', 't')
    time.sleep(1)
    
    # 2. Go to Rankings (Losers)
    # URL V2: Use the main overview which is stable, or the 'trading-data' root.
    # New stable URL for rankings often defaults to: https://www.binance.com/en/markets/overview
    # But let's try the overview and filter.
    
    url = "https://www.binance.com/en/markets/overview" 
    update_hud("⌨️ NAVIGATING TO OVERVIEW...", "#00ffff")
    pyautogui.write(url, interval=0.01)
    pyautogui.press('enter')
    
    update_hud("⏳ LOADING DATA (15s)...", "#ffff00")
    print("[WAIT] Loading page (15s)...")
    time.sleep(15)

    # 3. Select 'Losers' Tab
    # On the Overview page, there is usually a "Top Losers" or "Losers" tab in the "24h Market Data" section.
    # We will use text search to find it and click.
    
    update_hud("👀 SEARCHING FOR 'LOSERS'...", "#ffa500")
    print("[ACT] Searching for 'Losers' button...")
    
    # Method: Ctrl+F to highlight, then Esc, then Enter to click.
    # This is a robust heuristic for text-based buttons.
    pyautogui.hotkey('ctrl', 'f')
    time.sleep(0.5)
    pyautogui.write("Losers") # "Top Losers" or just "Losers"
    time.sleep(1)
    pyautogui.press('esc') # Close Find bar
    pyautogui.press('enter') # Click the focused element
    
    # Wait for sort/render
    update_hud("⏳ WAITING FOR SORT (5s)...", "#ffff00")
    time.sleep(5)
    
    # 4. Scan & Extract
    attempts = 0
    while attempts < 3:
        attempts += 1
        update_hud(f"📸 SCANNING TABLE ({attempts}/3)...", "#ff00ff")
        text = grab_screen_text()
        losers = parse_losers(text)
        
        if len(losers) >= 3:
            update_hud("✅ DATA EXTRACTED!", "#00ff00")
            print("\n--- REPORT START ---")
            print("TOP 5 LOSERS FOUND:")
            for coin, pct in losers:
                print(f"{coin}: {pct}")
            print("--- REPORT END ---")
            
            time.sleep(3)
            update_hud("👋 CLOSING TAB...", "#ff0000")
            # pyautogui.hotkey('ctrl', 'w')
            update_hud("QUIT", "#000000")
            return
        
        update_hud("⚠️ REFINING VIEW...", "#ffa500")
        pyautogui.scroll(-300) # Scroll down a bit to see more rows
        time.sleep(2)
        
    update_hud("❌ FAILED TO EXTRACT DATA", "#ff0000")
    print("\n[FAIL] Could not extract structured loser data.")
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
