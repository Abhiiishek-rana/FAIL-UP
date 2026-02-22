import sys
import os

# Add the project root to sys.path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from PySide6.QtWidgets import QApplication
from src.ui.main_window import MainWindow
from src.utils.paths import ensure_dirs

def main():
    ensure_dirs()
    app = QApplication(sys.argv)
    app.setApplicationName("FailUp")
    app.setOrganizationName("FailUpProject")

    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
