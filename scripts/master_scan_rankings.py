import time
import sys
import pyautogui
sys.path.append('skills/aegis-operator/scripts')

try:
    import window_manager
    import market_scanner_rankings
except ImportError as e:
    print(f"ERROR: Could not import modules: {e}")
    sys.exit(1)

def run_mission():
    print("--- MISSION START: RANKINGS DASHBOARD SCAN ---")
    
    # PHASE 1: DOMINANCE
    print("\n[PHASE 1] Securing Browser Window...")
    try:
        window_manager.focus_and_maximize_browser()
    except Exception as e:
        print(f"WARNING: Focus failed: {e}")
    
    time.sleep(2)
    
    # PHASE 2: VISUAL INTELLIGENCE
    print("\n[PHASE 2] Launching Dashboard Scanner...")
    try:
        market_scanner_rankings.main()
    except Exception as e:
        print(f"ERROR: {e}")

    print("\n--- MISSION COMPLETE ---")

if __name__ == "__main__":
    run_mission()
