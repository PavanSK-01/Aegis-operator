import time
import sys
import pyautogui

# Import our modular skills
sys.path.append('skills/aegis-operator/scripts')
try:
    import window_manager
    import market_scanner_final
except ImportError as e:
    print(f"ERROR: Could not import modules: {e}")
    sys.exit(1)

def run_mission():
    print("--- MISSION START: BINANCE LOSERS SCAN ---")
    
    # PHASE 1: DOMINANCE (Window Management)
    print("\n[PHASE 1] Securing Browser Window...")
    try:
        window_manager.focus_and_maximize_browser()
    except Exception as e:
        print(f"WARNING: Window focus failed ({e}). Proceeding with caution...")
    
    time.sleep(2) # Allow UI to settle
    
    # PHASE 2: INTELLIGENCE (Scan & Extract)
    print("\n[PHASE 2] Launching Scanner Agent...")
    try:
        # Run the agent logic (which includes the HUD)
        market_scanner_final.main()
    except Exception as e:
        print(f"ERROR during scan: {e}")

    print("\n--- MISSION COMPLETE ---")

if __name__ == "__main__":
    run_mission()
