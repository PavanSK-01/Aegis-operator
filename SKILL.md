# Aegis Operator - Desktop Automation

This skill grants the agent direct control over the mouse and keyboard, enabling automated desktop interactions.

## Dependencies

- Python 3.12+
- `pyautogui`: Mouse/keyboard control
- `pytesseract` (Optional): OCR for reading text on screen
- `opencv-python`: For template matching (finding buttons/icons)

## Safety

- **Failsafe:** Move the mouse cursor to any corner of the screen to abort a running script instantly.
- **Delays:** Scripts should include small pauses (`time.sleep`) to mimic human behavior and allow the UI to load.

## Usage

1. **Run a script:**
   ```bash
   python skills/aegis-operator/scripts/open_tabs.py
   ```

2. **Wait:** The script will take control of the mouse. DO NOT interfere unless necessary.
