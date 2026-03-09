import pyautogui
import time
import sys

# Configure PyAutoGUI
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 1.0

def open_binance():
    print("Starting Aegis Operator - Binance Mission...")
    print("SAFETY: Move mouse to any corner to ABORT.")
    
    # 1. Open new tab
    print("1. Opening new tab...")
    pyautogui.hotkey('ctrl', 't')
    time.sleep(2)
    
    # 2. Navigate to BTC/USDT Spot
    url = "https://www.binance.com/en/trade/BTC_USDT?type=spot"
    print(f"2. Navigating to: {url}...")
    pyautogui.write(url, interval=0.05)
    pyautogui.press('enter')
    
    # 3. Wait for load (Binance is heavy)
    print("3. Waiting 15s for chart to render...")
    time.sleep(15)
    
    # 4. Scroll slightly to center chart if needed (optional)
    # pyautogui.scroll(-200)
    
    print("Mission Complete. Browser is open for visual inspection.")

if __name__ == "__main__":
    try:
        open_binance()
    except pyautogui.FailSafeException:
        print("\nFAILSAFE TRIGGERED - ABORTING.")
        sys.exit(1)
