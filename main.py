import tkinter as tk

from ui.main_window import MainWindow
from src.object_detector import ObjectDetector


def main():

    detector = ObjectDetector()

    root = tk.Tk()

    app = MainWindow(root, detector)

    root.mainloop()


if __name__ == "__main__":
    main()