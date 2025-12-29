#!/usr/bin/env python3
"""
AI Assistant GUI Launcher
Launch the desktop GUI application
"""

import sys
from pathlib import Path

# Add the frontend directory to path
frontend_dir = Path(__file__).parent / "frontend"
sys.path.insert(0, str(frontend_dir))

try:
    from main_window import main
    
    if __name__ == "__main__":
        main()
        
except ImportError as e:
    print(f"Error importing GUI components: {e}")
    print("Make sure PySide6 is installed: pip install PySide6")
    sys.exit(1)
except Exception as e:
    print(f"Error starting GUI: {e}")
    sys.exit(1)