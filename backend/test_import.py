import sys
import os
import traceback

print("Testing import of main module...")
try:
    import main
    print("Successfully imported main!")
    print(f"App object: {getattr(main, 'app', 'NOT FOUND')}")
except Exception as e:
    print(f"Failed to import main: {e}")
    traceback.print_exc()
