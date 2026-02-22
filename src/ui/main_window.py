from PySide6.QtWidgets import QMainWindow, QStackedWidget, QWidget, QVBoxLayout, QLabel, QFrame
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QIcon
from src.ui.views.home_view import HomeView
from src.ui.views.youtube_view import YouTubeView
from src.ui.views.settings_view import SettingsView
from src.ui.views.notes_view import NotesView
from src.ui.styles import Styles
from src.utils.config import Config
from src.utils.paths import get_icon_path

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.config = Config()
        self.setWindowTitle("FAIL UP - Smart Note Taker")
        self.setWindowIcon(QIcon(get_icon_path("ai.ico")))
        self.setMinimumSize(1000, 700)
        
        self.init_ui()
        self.setStyleSheet(Styles.MAIN_STYLE)

    def init_ui(self):
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)
        self.layout.setContentsMargins(0, 0, 0, 0)

        # Notification Overlay
        self.notification = QLabel(self)
        self.notification.setAlignment(Qt.AlignCenter)
        self.notification.hide()
        self.notification.setStyleSheet("""
            background-color: #00ff88;
            color: #0f0c18;
            font-weight: bold;
            border-radius: 20px;
            padding: 10px 20px;
        """)

        # Stacked Widget
        self.stack = QStackedWidget()
        self.home_view = HomeView(self)
        self.youtube_view = YouTubeView(self)
        self.settings_view = SettingsView(self)
        self.notes_view = NotesView(self)

        self.stack.addWidget(self.home_view)
        self.stack.addWidget(self.youtube_view)
        self.stack.addWidget(self.settings_view)
        self.stack.addWidget(self.notes_view)

        self.layout.addWidget(self.stack)

    def switch_view(self, name):
        # Stop YouTube playback if switching away from YouTube
        if name != "youtube":
            self.youtube_view.stop_playback()

        if name == "home":
            self.stack.setCurrentWidget(self.home_view)
        elif name == "youtube":
            self.stack.setCurrentWidget(self.youtube_view)
        elif name == "settings":
            self.settings_view.populate_models()
            self.stack.setCurrentWidget(self.settings_view)
        elif name == "notes":
            self.notes_view.refresh_list()
            self.stack.setCurrentWidget(self.notes_view)

    def show_notification(self, message, duration=3000):
        self.notification.setText(message)
        self.notification.adjustSize()
        
        # Position at bottom center
        x = (self.width() - self.notification.width()) // 2
        y = self.height() - self.notification.height() - 40
        self.notification.move(x, y)
        
        self.notification.show()
        self.notification.raise_()
        
        QTimer.singleShot(duration, self.notification.hide)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.notification.isVisible():
            x = (self.width() - self.notification.width()) // 2
            y = self.height() - self.notification.height() - 40
            self.notification.move(x, y)
