import os
import glob
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QScrollArea, QFrame, QPushButton, QMenu, QStackedWidget
)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtCore import Qt, Signal, QUrl
from src.utils.paths import OUTPUT_DIR
from src.ui.styles import Styles

class PDFViewer(QWidget):
    back_clicked = Signal()

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Viewer Header
        self.header = QFrame()
        self.header.setFixedHeight(50)
        self.header.setStyleSheet(f"background-color: {Styles.COLORS['bg_dark']}; border-bottom: 1px solid {Styles.COLORS['border']};")
        h_layout = QHBoxLayout(self.header)
        
        self.back_btn = QPushButton("Back to My Notes")
        self.back_btn.setCursor(Qt.PointingHandCursor)
        self.back_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: #e0e0e0;
                border: 1px solid {Styles.COLORS['border']};
                border-radius: 15px;
                padding: 6px 15px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: rgba(124, 77, 255, 0.2);
                border: 1px solid #b388ff;
                color: #ffffff;
            }}
        """)
        self.back_btn.clicked.connect(lambda: self.back_clicked.emit())
        h_layout.addWidget(self.back_btn)
        
        self.title_label = QLabel("Loading My Notes...")
        self.title_label.setStyleSheet("font-weight: bold; color: #b388ff;")
        h_layout.addStretch()
        h_layout.addWidget(self.title_label)
        h_layout.addStretch()
        
        layout.addWidget(self.header)

        # WebEngine PDF Viewer
        self.browser = QWebEngineView()
        self.browser.settings().setAttribute(self.browser.settings().WebAttribute.PluginsEnabled, True)
        self.browser.settings().setAttribute(self.browser.settings().WebAttribute.PdfViewerEnabled, True)
        layout.addWidget(self.browser)

    def load_pdf(self, filepath):
        self.title_label.setText(os.path.basename(filepath))
        file_url = QUrl.fromLocalFile(filepath)
        self.browser.setUrl(file_url)

class NoteCard(QFrame):
    clicked = Signal(str)
    deleted = Signal()

    def __init__(self, filename):
        super().__init__()
        self.filename = filename
        self.setFrameShape(QFrame.StyledPanel)
        self.setFixedHeight(60) 
        self.setCursor(Qt.PointingHandCursor)
        self.setObjectName("noteCard")
        self.setStyleSheet(f"""
            #noteCard {{
                background-color: {Styles.COLORS['bg_lighter']};
                border: 1px solid {Styles.COLORS['border']};
                border-radius: 8px;
                margin: 2px;
            }}
            #noteCard:hover {{
                border: 1px solid {Styles.COLORS['primary']};
                background-color: #251b35;
            }}
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        
        title = os.path.splitext(filename)[0]
        if title.startswith("FAILUP_"):
            title = title[7:]
            
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("font-size: 16px; font-weight: bold; color: white;")
        self.title_label.setWordWrap(False)
        layout.addWidget(self.title_label)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            filepath = os.path.join(OUTPUT_DIR, self.filename)
            self.clicked.emit(filepath)
        super().mousePressEvent(event)

    def contextMenuEvent(self, event):
        menu = QMenu(self)
        delete_action = menu.addAction("Delete Note")
        delete_action.triggered.connect(self.delete_note)
        menu.exec(event.globalPos())

    def delete_note(self):
        try:
            filepath = os.path.join(OUTPUT_DIR, self.filename)
            if os.path.exists(filepath):
                os.remove(filepath)
            self.deleted.emit()
        except Exception as e:
            print(f"Error: {e}")

class NotesView(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.init_ui()

    def init_ui(self):
        self.stack = QStackedWidget(self)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.stack)

        # Library Page
        self.library_page = QWidget()
        lib_layout = QVBoxLayout(self.library_page)
        lib_layout.setContentsMargins(40, 40, 40, 40)
        lib_layout.setSpacing(20)

        header = QHBoxLayout()
        back_btn = QPushButton("Home")
        back_btn.clicked.connect(lambda: self.main_window.switch_view("home"))
        header.addWidget(back_btn)
        
        title = QLabel("My Notes")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #b388ff;")
        header.addStretch()
        header.addWidget(title)
        header.addStretch()
        
        self.refresh_btn = QPushButton("Refresh")
        self.refresh_btn.clicked.connect(self.refresh_list)
        header.addWidget(self.refresh_btn)
        lib_layout.addLayout(header)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("background: transparent; border: none;")
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setAlignment(Qt.AlignTop)
        self.scroll_layout.setSpacing(10)
        self.scroll.setWidget(self.scroll_content)
        lib_layout.addWidget(self.scroll)

        # Viewer Page
        self.viewer_page = PDFViewer()
        self.viewer_page.back_clicked.connect(lambda: self.stack.setCurrentIndex(0))

        self.stack.addWidget(self.library_page)
        self.stack.addWidget(self.viewer_page)

    def open_note(self, filepath):
        self.viewer_page.load_pdf(filepath)
        self.stack.setCurrentIndex(1)

    def refresh_list(self):
        for i in reversed(range(self.scroll_layout.count())): 
            w = self.scroll_layout.itemAt(i).widget()
            if w: w.setParent(None)

        if not os.path.exists(OUTPUT_DIR): os.makedirs(OUTPUT_DIR, exist_ok=True)
        files = glob.glob(os.path.join(OUTPUT_DIR, "*.html")) + glob.glob(os.path.join(OUTPUT_DIR, "*.pdf"))
        files.sort(key=os.path.getmtime, reverse=True)

        if not files:
            empty = QLabel("No notes yet.")
            empty.setAlignment(Qt.AlignCenter)
            empty.setStyleSheet("color: #666; font-size: 16px; margin-top: 50px;")
            self.scroll_layout.addWidget(empty)
        else:
            for f in files:
                card = NoteCard(os.path.basename(f))
                card.clicked.connect(self.open_note)
                card.deleted.connect(self.refresh_list)
                self.scroll_layout.addWidget(card)
