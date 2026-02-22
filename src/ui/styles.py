class Styles:
    COLORS = {
        "bg_dark": "#0f0c18",
        "bg_lighter": "#1a1426",
        "primary": "#7c4dff",
        "primary_light": "#b388ff",
        "accent": "#00ff88",
        "text": "#e0e0e0",
        "text_muted": "#a0a0a0",
        "border": "#2a1e42"
    }

    MAIN_STYLE = f"""
        QMainWindow {{
            background-color: {COLORS['bg_dark']};
        }}
        
        QWidget {{
            color: {COLORS['text']};
            font-family: 'Segoe UI', sans-serif;
        }}

        QPushButton {{
            background-color: {COLORS['border']};
            border: none;
            border-radius: 8px;
            padding: 10px 20px;
            font-weight: bold;
        }}

        QPushButton:hover {{
            background-color: {COLORS['primary']};
        }}

        QPushButton:pressed {{
            background-color: {COLORS['primary_light']};
        }}

        QLineEdit, QComboBox {{
            background-color: {COLORS['bg_lighter']};
            border: 1px solid {COLORS['border']};
            border-radius: 4px;
            padding: 8px;
            color: {COLORS['text']};
        }}

        QScrollArea {{
            border: none;
            background-color: transparent;
        }}

        QScrollBar:vertical {{
            border: none;
            background: transparent;
            width: 10px;
        }}

        QScrollBar::handle:vertical {{
            background: {COLORS['border']};
            border-radius: 5px;
        }}

        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
    """

    @staticmethod
    def get_markdown_style(for_pdf=False):
        if for_pdf:
            return """
                body { color: #000; font-family: serif; line-height: 1.6; padding: 20px; }
                h1, h2, h3 { color: #000; }
                blockquote { border-left: 4px solid #888; padding-left: 15px; font-style: italic; }
                code { background: #f0f0f0; padding: 2px 4px; border-radius: 3px; }
            """
        else:
            return f"""
                body {{ color: {Styles.COLORS['text']}; background-color: {Styles.COLORS['bg_lighter']}; line-height: 1.6; padding: 10px; }}
                h1, h2, h3 {{ color: {Styles.COLORS['primary_light']}; }}
                blockquote {{ border-left: 4px solid {Styles.COLORS['primary']}; padding-left: 15px; color: {Styles.COLORS['text_muted']}; }}
                code {{ background: {Styles.COLORS['border']}; padding: 2px 4px; border-radius: 3px; font-family: monospace; }}
            """
