import tkinter as tk
from tkinterdnd2 import TkinterDnD
from src.gui.app import ImageCropperApp

def main():
    root = TkinterDnD.Tk()
    app = ImageCropperApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
