import pygetwindow as gw
import pyautogui
import time
import sys

def focus_and_maximize_browser():
    # 1. List potential windows
    targets = ["Binance", "Chrome", "Edge", "Google"]
    found = None
    
    print("Searching for browser windows...")
    for w in gw.getAllTitles():
        # Match against our targets
        for t in targets:
            if t.lower() in w.lower():
                print(f"FOUND MATCH: {w}")
                found = gw.getWindowsWithTitle(w)[0]
                break
        if found: break
    
    if not found:
        print("ERROR: No browser window found. Launching new one...")
        pyautogui.hotkey('win', 'r')
        time.sleep(0.5)
        pyautogui.write('chrome https://www.binance.com/en/markets/overview')
        pyautogui.press('enter')
        time.sleep(5)
        return
        
    print(f"ACTIVATING: {found.title}")
    
    # 2. Activate (Bring to Front)
    try:
        if found.isMinimized:
            found.restore()
        found.activate()
    except Exception as e:
        print(f"Warning: Activation failed ({e}). Trying Alt-Tab...")
        pyautogui.hotkey('alt', 'tab')

    time.sleep(1)
    
    # 3. Maximize (Win + Up)
    print("MAXIMIZING window...")
    found.maximize()
    time.sleep(1) # Allow animation
    
    # Verify size
    if found.width < 1000:
        print("Warning: Window still small? Retrying maximize...")
        pyautogui.hotkey('win', 'up')
        pyautogui.hotkey('win', 'up') # Twice for good measure

if __name__ == "__main__":
    focus_and_maximize_browser()
