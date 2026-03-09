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
pyautogui.PAUSE = 0.5 

# Configure Tesseract
if sys.platform == 'win32':
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Global queue for thread communication
msg_queue = Queue()

class AI_HUD:
    def __init__(self, root):
        self.root = root
        self.root.overrideredirect(True) # No title bar
        self.root.geometry("400x80+20+20") # Top-left, slightly larger
        self.root.wm_attributes("-topmost", True) # Always on top
        self.root.wm_attributes("-alpha", 0.85) # Semi-transparent
        self.root.configure(bg='black')
        
        # Status Label
        self.status_label = tk.Label(self.root, text="AI AGENT: INITIALIZING...", 
                                   font=("Consolas", 14, "bold"), fg="#00ff00", bg="black")
        self.status_label.pack(expand=True, fill='both', pady=10)
        
        # Check for updates every 100ms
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

def grab_text():
    with mss() as sct:
        monitor = sct.monitors[1]
        img = np.array(sct.grab(monitor))
        gray = cv2.cvtColor(img, cv2.COLOR_BGRA2GRAY)
        _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
        text = pytesseract.image_to_string(thresh)
        return text

def find_price(text):
    prices = re.findall(r'\$?\d{2,3},?\d{3}\.\d{2}', text)
    if prices:
        valid_prices = []
        for p in prices:
            try:
                val = float(p.replace('$','').replace(',',''))
                if 50000 < val < 200000:
                    valid_prices.append(val)
            except:
                continue
        if valid_prices:
            return valid_prices[0]
    return None

def agent_logic():
    """Runs in background thread"""
    time.sleep(2) # Wait for HUD to render
    
    update_hud("🔵 OPENING BROWSER...", "#00ffff")
    print("[ACT] Opening new tab...")
    pyautogui.hotkey('ctrl', 't')
    time.sleep(1)
    
    update_hud("⌨️ TYPING URL...", "#00ffff")
    pyautogui.write("https://www.binance.com/en/trade/BTC_USDT?type=spot", interval=0.01)
    pyautogui.press('enter')
    
    update_hud("⏳ WAITING FOR LOAD (12s)...", "#ffff00")
    print("[WAIT] Loading page (12s)...")
    time.sleep(12)
    
    attempts = 0
    max_attempts = 5
    
    while attempts < max_attempts:
        attempts += 1
        update_hud(f"👀 SCANNING SCREEN ({attempts}/{max_attempts})...", "#ffa500")
        print(f"\n[SCAN] Attempt {attempts}/{max_attempts}...")
        
        text = grab_text()
        price = find_price(text)
        
        if price:
            msg = f"✅ SUCCESS: ${price:,.2f}"
            update_hud(msg, "#00ff00")
            print(f"\n[SUCCESS] BTC PRICE FOUND: ${price:,.2f}")
            time.sleep(5) # Show success for 5s
            
            update_hud("👋 CLOSING TAB...", "#ff0000")
            print("[ACT] Closing tab...")
            # pyautogui.hotkey('ctrl', 'w') 
            update_hud("QUIT", "#000000")
            return
        
        if "Accept Cookies" in text or "Cookie Preferences" in text:
            update_hud("🍪 COOKIE BANNER DETECTED", "#ff00ff")
            print("[OBSTACLE] Cookie Banner detected.")
            pyautogui.press('tab')
            pyautogui.press('tab')
            pyautogui.press('enter')
            time.sleep(2)
            continue
            
        update_hud("⬇️ SCROLLING DOWN...", "#00ffff")
        print("[FAIL] Price not clear. Scrolling down...")
        pyautogui.scroll(-300)
        time.sleep(2)

    update_hud("❌ FAILED TO FIND PRICE", "#ff0000")
    print("\n[FAIL] Could not confirm price.")
    time.sleep(3)
    update_hud("QUIT", "#000000")

def main():
    root = tk.Tk()
    app = AI_HUD(root)
    
    # Start Agent in Background Thread
    agent_thread = threading.Thread(target=agent_logic)
    agent_thread.daemon = True
    agent_thread.start()
    
    # Start GUI Main Loop (Must be main thread)
    root.mainloop()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}")
