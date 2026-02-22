import os
import re
from PySide6.QtCore import QObject, Signal
from playwright.sync_api import sync_playwright
from src.utils.paths import OUTPUT_DIR

class PDFWorker(QObject):
    finished = Signal(str)
    error = Signal(str)

    def __init__(self, html_content, title="notes"):
        super().__init__()
        self.html_content = html_content
        self.title = title

    def run(self):
        try:
            if not os.path.exists(OUTPUT_DIR):
                os.makedirs(OUTPUT_DIR)
            
            # Clean title for filename
            clean_title = re.sub(r'[^\w\-_\. ]', '', self.title).strip()
            if not clean_title:
                clean_title = "notes"
            if len(clean_title) > 50:
                clean_title = clean_title[:50]
            
            filename = os.path.join(OUTPUT_DIR, f"{clean_title}.pdf")
            
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page()
                page.set_content(self.html_content)
                page.pdf(
                    path=filename,
                    print_background=True,
                    format='A4',
                    margin={'top': '15mm', 'right': '15mm', 'bottom': '15mm', 'left': '15mm'},
                    display_header_footer=True,
                    header_template='<div style="height: 0;"></div>',
                    footer_template='<div style="font-size: 10px; width: 100%; text-align: center;"><span class="pageNumber"></span></div>',
                    prefer_css_page_size=True
                )
                browser.close()
            self.finished.emit(filename)
        except Exception as e:
            print(f"DEBUG: PDF Error: {str(e)}")
            self.error.emit(str(e))

class PDFGenerator:
    @staticmethod
    def generate_async(html_content, title="notes"):
        # This is now handled by the worker in the view
        pass
