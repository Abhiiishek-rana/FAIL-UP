import os
import datetime
import markdown
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, 
                             QPushButton, QLabel, QFrame, QProgressBar, QSplitter,
                             QTextEdit, QGraphicsDropShadowEffect)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage
from PySide6.QtCore import Qt, QUrl, QThread, Signal, QPropertyAnimation, QEasingCurve, QPoint
from src.core.transcript_fetcher import TranscriptFetcher
from src.core.llm_engine import NotesGenerationWorker
from src.core.pdf_generator import PDFWorker
from src.utils.paths import OUTPUT_DIR, PROFILE_DIR
from src.utils.config import Config
from src.ui.styles import Styles

class YouTubeView(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.config = Config()
        self.fetcher = TranscriptFetcher()
        self.init_ui()

    def init_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # Main Container with Splitter
        self.splitter = QSplitter(Qt.Horizontal)
        self.splitter.setHandleWidth(1)
        self.splitter.setStyleSheet(f"QSplitter::handle {{ background-color: {Styles.COLORS['border']}; }}")

        # Left Side: YouTube Browser
        self.browser_frame = QFrame()
        browser_layout = QVBoxLayout(self.browser_frame)
        browser_layout.setContentsMargins(0, 0, 0, 0)
        
        # Make the session persistent to keep logins active
        self.profile = QWebEngineProfile("yt_persistent_session")
        self.profile.setPersistentStoragePath(PROFILE_DIR)
        self.profile.setPersistentCookiesPolicy(QWebEngineProfile.ForcePersistentCookies)
        
        self.web_page = QWebEnginePage(self.profile, self)
        
        self.web_view = QWebEngineView()
        self.web_view.setPage(self.web_page)
        self.web_view.setUrl(QUrl("https://www.youtube.com"))
        self.web_view.urlChanged.connect(self.update_video_state)
        browser_layout.addWidget(self.web_view)
        
        # Right Side: Real-time Notes
        self.notes_panel = QFrame()
        self.notes_panel.setStyleSheet(f"background-color: {Styles.COLORS['bg_dark']}; border-left: 1px solid {Styles.COLORS['border']};")
        self.notes_panel.setMinimumWidth(0)
        self.notes_panel.hide()
        
        notes_layout = QVBoxLayout(self.notes_panel)
        notes_layout.setContentsMargins(20, 20, 20, 20)
        
        panel_header = QHBoxLayout()
        panel_title = QLabel("AI Notes Preview")
        panel_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #b388ff;")
        panel_header.addWidget(panel_title)
        panel_header.addStretch()
        
        self.close_panel_btn = QPushButton("✕")
        self.close_panel_btn.setFixedSize(30, 30)
        self.close_panel_btn.clicked.connect(self.hide_notes_panel)
        self.close_panel_btn.setStyleSheet("QPushButton { background: transparent; border: none; font-size: 16px; }")
        panel_header.addWidget(self.close_panel_btn)
        
        notes_layout.addLayout(panel_header)

        self.notes_display = QTextEdit()
        self.notes_display.setReadOnly(True)
        self.notes_display.setStyleSheet(f"""
            QTextEdit {{
                background-color: {Styles.COLORS['bg_lighter']};
                border: 1px solid {Styles.COLORS['border']};
                border-radius: 10px;
                padding: 15px;
                color: {Styles.COLORS['text']};
                font-size: 13px;
            }}
        """)
        notes_layout.addWidget(self.notes_display)
        
        # Panel Footer
        self.pdf_btn = QPushButton("Generate PDF")
        self.pdf_btn.setFixedHeight(50)
        self.pdf_btn.setCursor(Qt.PointingHandCursor)
        self.pdf_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {Styles.COLORS['primary']};
                color: white;
                font-weight: bold;
                border-radius: 25px;
                margin-top: 10px;
            }}
            QPushButton:hover {{ background-color: {Styles.COLORS['primary_light']}; }}
            QPushButton:disabled {{ background-color: #333; color: #666; }}
        """)
        self.pdf_btn.clicked.connect(self.generate_pdf_threaded)
        self.pdf_btn.setEnabled(False)
        notes_layout.addWidget(self.pdf_btn)

        self.splitter.addWidget(self.browser_frame)
        self.splitter.addWidget(self.notes_panel)
        self.main_layout.addWidget(self.splitter)

        # Loading Overlay (for PDF Gen)
        self.loading_overlay = QFrame(self)
        self.loading_overlay.setStyleSheet("background-color: rgba(15, 12, 24, 220);")
        self.loading_overlay.hide()
        loading_layout = QVBoxLayout(self.loading_overlay)
        self.loading_label = QLabel("Generating PDF...")
        self.loading_label.setStyleSheet("color: white; font-size: 18px; font-weight: bold;")
        loading_layout.addWidget(self.loading_label, alignment=Qt.AlignCenter)

        # Overlays
        self.setup_overlays()

    def setup_overlays(self):
        # Floating Menu
        self.floating_menu = QFrame(self)
        self.floating_menu.setFixedWidth(340)
        self.floating_menu.setFixedHeight(66)
        self.floating_menu.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(26, 20, 38, 240);
                border: 1px solid {Styles.COLORS['border']};
                border-radius: 33px;
            }}
        """)
        
        menu_shadow = QGraphicsDropShadowEffect()
        menu_shadow.setBlurRadius(25)
        menu_shadow.setColor(Qt.black)
        self.floating_menu.setGraphicsEffect(menu_shadow)
        
        menu_layout = QHBoxLayout(self.floating_menu)
        menu_layout.setContentsMargins(10, 5, 10, 5)
        
        self.back_btn = QPushButton("Home")
        self.back_btn.setFixedHeight(40)
        self.back_btn.setCursor(Qt.PointingHandCursor)
        self.back_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {Styles.COLORS['bg_lighter']};
                color: {Styles.COLORS['text']};
                border: 1px solid {Styles.COLORS['border']};
                border-radius: 20px;
                padding: 0 20px;
            }}
            QPushButton:hover {{
                background-color: {Styles.COLORS['primary']};
            }}
        """)
        self.back_btn.clicked.connect(lambda: self.main_window.switch_view("home"))
        
        self.gen_btn = QPushButton("Generate Notes")
        self.gen_btn.setFixedHeight(40)
        self.gen_btn.setCursor(Qt.PointingHandCursor)
        self.gen_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {Styles.COLORS['accent']};
                color: {Styles.COLORS['bg_dark']};
                font-weight: bold;
                border-radius: 20px;
                padding: 0 15px;
            }}
            QPushButton:disabled {{ background-color: #222; color: #555; }}
        """)
        self.gen_btn.clicked.connect(self.start_generation)
        
        self.notes_lib_btn = QPushButton("My Notes")
        self.notes_lib_btn.setFixedHeight(40)
        self.notes_lib_btn.setCursor(Qt.PointingHandCursor)
        self.notes_lib_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {Styles.COLORS['bg_lighter']};
                color: {Styles.COLORS['text']};
                border: 1px solid {Styles.COLORS['border']};
                border-radius: 20px;
                padding: 0 20px;
            }}
            QPushButton:hover {{
                background-color: {Styles.COLORS['primary']};
            }}
        """)
        self.notes_lib_btn.clicked.connect(lambda: self.main_window.switch_view("notes"))

        menu_layout.addWidget(self.back_btn)
        menu_layout.addWidget(self.notes_lib_btn)
        menu_layout.addWidget(self.gen_btn)

        # Progress
        self.progress_bar = QProgressBar(self)
        self.progress_bar.setFixedHeight(3)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setStyleSheet("QProgressBar { background: transparent; border: none; } QProgressBar::chunk { background-color: #00ff88; }")
        self.progress_bar.hide()

        self.status_popup = QLabel(self)
        self.status_popup.setStyleSheet("background: rgba(0,0,0,180); color: white; padding: 6px 15px; border-radius: 12px; font-size: 11px;")
        self.status_popup.hide()

    def update_video_state(self, qurl):
        url = qurl.toString()
        is_vid = any(p in url for p in ["watch?v=", "youtu.be/", "shorts/"])
        self.gen_btn.setEnabled(is_vid)
        if is_vid: self.show_status("Video detected.", 2000)

    def show_status(self, text, duration=3000):
        self.status_popup.setText(text)
        self.status_popup.adjustSize()
        self.status_popup.show()
        self.reposition_overlays()
        if duration:
            from PySide6.QtCore import QTimer
            QTimer.singleShot(duration, self.status_popup.hide)

    def hide_notes_panel(self):
        self.notes_panel.hide()
        self.splitter.setSizes([self.width(), 0])
        self.reposition_overlays()

    def start_generation(self):
        self.notes_display.clear()
        self.notes_panel.show()
        self.splitter.setSizes([self.width() // 2, self.width() // 2])
        self.reposition_overlays()
        
        self.gen_btn.setEnabled(False)
        self.pdf_btn.setEnabled(False)
        self.progress_bar.show()
        self.progress_bar.setRange(0, 0)
        
        url = self.web_view.url().toString()
        self.show_status("Analyzing...")
        
        self.fetch_thread = QThread()
        class FetchTask(QThread):
            done = Signal(str)
            error = Signal(str)
            def run(this):
                data = self.fetcher.fetch(url)
                if data: this.done.emit(data)
                else: this.error.emit("Failed.")
        
        self.fetch_worker = FetchTask()
        self.fetch_worker.done.connect(self.on_transcript_ready)
        self.fetch_worker.error.connect(self.on_error)
        self.fetch_worker.start()

    def on_transcript_ready(self, transcript):
        self.notes_worker = NotesGenerationWorker(transcript, self.config.llm_type, self.config.model, self.config.api_key)
        self.gen_thread = QThread()
        self.notes_worker.moveToThread(self.gen_thread)
        self.full_content = ""
        self.notes_worker.chunk_received.connect(self.on_chunk)
        self.notes_worker.finished.connect(self.on_finished)
        self.notes_worker.error.connect(self.on_error)
        self.gen_thread.started.connect(self.notes_worker.generate_notes)
        self.gen_thread.start()

    def on_chunk(self, chunk):
        self.full_content += chunk
        self.notes_display.setHtml(self.full_content)
        self.notes_display.verticalScrollBar().setValue(self.notes_display.verticalScrollBar().maximum())

    def on_error(self, msg):
        self.show_status(f"Error: {msg}", 4000)
        self.gen_btn.setEnabled(True)
        self.progress_bar.hide()
        self.loading_overlay.hide()

    def on_finished(self):
        self.show_status("Generation complete.", 4000)
        self.gen_btn.setEnabled(True)
        self.pdf_btn.setEnabled(True)
        self.progress_bar.hide()

    def generate_pdf_threaded(self):
        self.loading_overlay.show()
        self.loading_overlay.raise_()
        
        styled_html = f"<html><body style='font-family: Arial; padding: 40px;'>{self.full_content}</body></html>"
        title = self.web_view.title() or "Video Note"
        
        self.pdf_thread = QThread()
        self.pdf_worker = PDFWorker(styled_html, title=f"{title}")
        self.pdf_worker.moveToThread(self.pdf_thread)
        
        self.pdf_worker.finished.connect(self.on_pdf_success)
        self.pdf_worker.error.connect(self.on_error)
        self.pdf_thread.started.connect(self.pdf_worker.run)
        self.pdf_thread.start()

    def on_pdf_success(self, filepath):
        self.loading_overlay.hide()
        self.pdf_thread.quit()
        # Reset View
        self.hide_notes_panel()
        # Switch to Notes Library and open PDF
        self.main_window.notes_view.refresh_list()
        self.main_window.switch_view("notes")
        self.main_window.notes_view.open_note(filepath)

    def stop_playback(self):
        # Stop video/audio when switching screens
        self.web_view.page().runJavaScript("var v = document.querySelector('video'); if(v) v.pause();")
        # Alternatively, we could load a blank page if we want to be sure
        # self.web_view.setUrl(QUrl("about:blank"))

    def reposition_overlays(self) :
        # Menu stick to browser side if panel is open
        if self.notes_panel.isVisible():
            # Menu center relative to browser side
            target_x = (self.browser_frame.width() - self.floating_menu.width()) // 2
        else:
            target_x = (self.width() - self.floating_menu.width()) // 2
            
        target_y = self.height() - self.floating_menu.height() - 20
        self.floating_menu.move(target_x, target_y)
        
        # Status Popup
        sx = target_x + (self.floating_menu.width() - self.status_popup.width()) // 2
        sy = target_y - self.status_popup.height() - 10
        self.status_popup.move(sx, sy)
        
        # Progress Bar
        self.progress_bar.setGeometry(0, 0, self.width(), 3)
        
        # Loading Overlay
        self.loading_overlay.setGeometry(0, 0, self.width(), self.height())

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.reposition_overlays()
