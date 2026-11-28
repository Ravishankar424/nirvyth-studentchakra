# run_app.py
# Launcher script for NIRVYTH Accountable Decision System (Student Chakra)

import os
import sys
import webbrowser
import threading
import time

def open_browser():
    time.sleep(1.2)
    webbrowser.open("http://127.0.0.1:8080")

if __name__ == "__main__":
    print("[*] Launching NIRVYTH Decision System on Student Chakra harness...")
    t = threading.Thread(target=open_browser, daemon=True)
    t.start()
    
    import nirvyth_app
    nirvyth_app.main()
