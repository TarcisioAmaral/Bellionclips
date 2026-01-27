import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.append(os.getcwd())

print("Attempting to import main...")
try:
    import main
    print("Import successful.")
    if hasattr(main, 'app'):
        print("SUCCESS: 'app' attribute found in main.")
        print(f"App object: {main.app}")
    else:
        print("FAILURE: 'app' attribute NOT found in main.")
        print(f"Available attributes: {dir(main)}")
except Exception as e:
    print(f"CRITICAL FAILURE: Could not import main. Error: {e}")
    import traceback
    traceback.print_exc()
