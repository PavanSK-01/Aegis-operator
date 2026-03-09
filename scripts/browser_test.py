import pyautogui
import time
import sys

# Configure PyAutoGUI
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 1.0  # Wait 1s between commands (Human-like)

def run_automation():
    print("Starting Aegis Operator - Browser Control...")
    print("SAFETY: Move mouse to any corner to ABORT instantly.")
    
    # 1. Open new tab (Ctrl+T)
    print("1. Opening new tab...")
    pyautogui.hotkey('ctrl', 't')
    time.sleep(2)
    
    # 2. Type URL
    url = "https://www.google.com"
    print(f"2. Typing URL: {url}...")
    pyautogui.write(url, interval=0.1) # Type like a human (0.1s per char)
    pyautogui.press('enter')
    time.sleep(3) # Wait for load
    
    # 3. Scroll down/up
    print("3. Scrolling...")
    pyautogui.scroll(-500) # Down
    time.sleep(1)
    pyautogui.scroll(500)  # Up
    time.sleep(1)
    
    # 4. Close tab (Ctrl+W)
    print("4. Closing tab...")
    pyautogui.hotkey('ctrl', 'w')
    
    print("Automation complete.")

if __name__ == "__main__":
    try:
        run_automation()
    except pyautogui.FailSafeException:
        print("\nFAILSAFE TRIGGERED - ABORTING.")
        sys.exit(1)
