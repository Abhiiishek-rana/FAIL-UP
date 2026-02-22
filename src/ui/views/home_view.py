from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel
from PySide6.QtCore import Qt
from src.ui.components.custom_buttons import ShadowButton
from src.utils.paths import get_icon_path

class HomeView(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(40)

        # Title Section
        title_label = QLabel("FAIL UP")
        title_label.setStyleSheet("font-size: 48px; font-weight: bold; color: #b388ff;")
        subtitle_label = QLabel("Turn YouTube videos into clean, structured notes")
        subtitle_label.setStyleSheet("font-size: 18px; color: #a0a0a0;")
        
        layout.addWidget(title_label, alignment=Qt.AlignCenter)
        layout.addWidget(subtitle_label, alignment=Qt.AlignCenter)

        # Buttons Grid
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(30)
        btn_layout.setAlignment(Qt.AlignCenter)

        self.youtube_btn = ShadowButton(get_icon_path("yt.svg"))
        self.notes_btn = ShadowButton(get_icon_path("note.png"))
        self.settings_btn = ShadowButton(get_icon_path("settings.png"))

        btn_layout.addWidget(self.youtube_btn)
        btn_layout.addWidget(self.notes_btn)
        btn_layout.addWidget(self.settings_btn)

        layout.addLayout(btn_layout)
        
        # Connect signals
        self.youtube_btn.clicked.connect(lambda: self.main_window.switch_view("youtube"))
        self.notes_btn.clicked.connect(lambda: self.main_window.switch_view("notes"))
        self.settings_btn.clicked.connect(lambda: self.main_window.switch_view("settings"))
