import os
import sys
import tkinter as tk
from gui.interface import GiftCardScannerApp

def main():
    """
    Main entry point for the Multi-Tool Scanner.
    Initializes the modular structure and launches the GUI.
    """
    # Ensure directories exist
    os.makedirs('results', exist_ok=True)
    os.makedirs('logs', exist_ok=True)
    
    # Initialize GUI
    root = tk.Tk()
    app = GiftCardScannerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()