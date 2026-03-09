# Aegis Operator

Aegis Operator is a desktop automation and computer-use skill for OpenClaw. It gives agents native control over the mouse and keyboard to perform UI interactions, scan visual elements, and extract data from the screen.

### Overview

The tool is designed to bypass API limitations by letting the agent interact with software exactly as a human would. Using pyautogui for input and Tesseract OCR for reading text, it can navigate complex interfaces and understand the real-time visual state of applications.

It includes basic window management to focus on specific apps and a mandatory failsafe: moving the mouse to any corner of the screen will instantly abort the active script.

### Current state and limitations

The core computer-use primitives are functional. We initially populated the repository with automation scripts targeting Binance and the cryptocurrency market (such as market_scanner.py and autonomous_binance.py).

Crypto is used here simply as a testing ground for stress-testing visual scanning and data extraction capabilities in complex, real-time UIs. The underlying primitives support any desktop application, and these scripts serve only as concrete examples.

Because it relies on GUI automation, there are inherent limitations. The system is highly dependent on screen resolution, meaning hardcoded coordinates or template matching can break if display scaling or UI themes change. Execution is slower than direct API calls because scripts require deliberate pauses to let UI elements load. The automation flow can also be fragile, as unexpected pop-ups, system notifications, or changes in window focus will interrupt the process. Finally, the current implementation is tailored heavily toward Windows environments due to specific window management behaviors.

The included scripts are specialized to the original developer's screen setup. They should be treated as templates for building your own generalized automation tasks.

### Setup

Clone the repository and install the dependencies. You will also need Tesseract OCR installed on your system and added to your PATH.

```bash
git clone https://github.com/YOUR_USERNAME/aegis-operator.git
cd aegis-operator
pip install pyautogui pytesseract opencv-python pillow
```

Test the setup by running:

```bash
python scripts/browser_test.py
```

### Safety warning

When running Aegis Operator scripts, the agent takes over your mouse and keyboard. Do not interfere with the physical mouse while a script is running unless you intend to trigger the failsafe by dragging your mouse to any corner of the screen.
