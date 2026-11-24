from src.dnd_battle_master.app import main

import subprocess
import sys

try:
    from PIL import Image
except ImportError:
    print("Pillow not found. Installing...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow"])
    from PIL import Image

if __name__ == "__main__":
    main()
