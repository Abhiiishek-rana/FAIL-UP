import requests
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QComboBox, QRadioButton, QButtonGroup, QPushButton
)
from PySide6.QtCore import Qt, QThread, Signal
from src.ui.components.custom_buttons import ModernButton
import ollama

class ModelFetchWorker(QThread):
    models_fetched = Signal(list)
    error = Signal(str)

    def run(self):
        try:
            url = "https://openrouter.ai/api/v1/models"
            response = requests.get(url)
            models = response.json()

            free_models = []

            for model in models["data"]:
                pricing = model.get("pricing", {})
                
                # Free models usually have 0 pricing
                if pricing.get("prompt") == "0" and pricing.get("completion") == "0":
                    free_models.append(model["id"])

            # Sort alphabetically for better UX
            free_models.sort()
            self.models_fetched.emit(free_models)
        except Exception as e:
            self.error.emit(str(e))

class SettingsView(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.config = main_window.config
        self.openrouter_models = []
        self.fetch_worker = None
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(50, 50, 50, 50)
        layout.setSpacing(30)

        # Header
        header = QHBoxLayout()
        back_btn = QPushButton("← Back")
        back_btn.setFixedWidth(80)
        back_btn.clicked.connect(lambda: self.main_window.switch_view("home"))
        header.addWidget(back_btn)
        
        title = QLabel("Settings")
        title.setStyleSheet("font-size: 32px; font-weight: bold; color: #b388ff;")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        # LLM Provider Selection
        provider_group = QVBoxLayout()
        provider_label = QLabel("LLM Service Provider")
        provider_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        provider_group.addWidget(provider_label)

        self.local_radio = QRadioButton("Local LLM (Ollama)")
        self.api_radio = QRadioButton("OpenRouter API")
        
        self.provider_btns = QButtonGroup()
        self.provider_btns.addButton(self.local_radio)
        self.provider_btns.addButton(self.api_radio)
        
        radios = QHBoxLayout()
        radios.addWidget(self.local_radio)
        radios.addWidget(self.api_radio)
        provider_group.addLayout(radios)
        layout.addLayout(provider_group)

        # Model Selection
        model_group = QVBoxLayout()
        model_label = QLabel("Select Model")
        model_label.setStyleSheet("font-size: 16px;")
        model_group.addWidget(model_label)
        
        self.model_combo = QComboBox()
        # Ensure typing is disabled as requested
        self.model_combo.setEditable(False)
        model_group.addWidget(self.model_combo)
        layout.addLayout(model_group)

        # API Key (for OpenRouter)
        self.api_key_group = QWidget()
        api_key_layout = QVBoxLayout(self.api_key_group)
        api_key_label = QLabel("OpenRouter API Key")
        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("sk-or-v1-...")
        self.api_key_input.setEchoMode(QLineEdit.Password)
        api_key_layout.addWidget(api_key_label)
        api_key_layout.addWidget(self.api_key_input)
        layout.addWidget(self.api_key_group)

        # Save Button
        save_btn = ModernButton("Save Settings")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn, alignment=Qt.AlignCenter)
        layout.addStretch()

        # Connect signals
        self.local_radio.toggled.connect(self.on_provider_changed)
        self.api_radio.toggled.connect(self.on_provider_changed)

        # Initial State
        llm_type = self.config.llm_type
        if llm_type == "local":
            self.local_radio.setChecked(True)
        else:
            self.api_radio.setChecked(True)
        
        self.api_key_input.setText(self.config.api_key)
        self.on_provider_changed()

    def on_provider_changed(self):
        is_local = self.local_radio.isChecked()
        self.api_key_group.setVisible(not is_local)
        
        if not is_local and not self.openrouter_models:
            self.fetch_openrouter_models()
        else:
            self.populate_models()

    def fetch_openrouter_models(self):
        if self.fetch_worker and self.fetch_worker.isRunning():
            return
            
        self.model_combo.clear()
        self.model_combo.addItem("Fetching free API models...")
        self.model_combo.setEnabled(False)
        
        self.fetch_worker = ModelFetchWorker()
        self.fetch_worker.models_fetched.connect(self.on_openrouter_models_ready)
        self.fetch_worker.error.connect(lambda e: self.main_window.show_notification(f"API Error: {e}"))
        self.fetch_worker.start()

    def on_openrouter_models_ready(self, models):
        self.openrouter_models = models
        if not self.local_radio.isChecked():
            self.populate_models()

    def populate_models(self):
        is_local = self.local_radio.isChecked()
        current_val = self.config.local_model if is_local else self.config.api_model
        
        self.model_combo.clear()
        self.model_combo.setEnabled(True)
        
        if is_local:
            try:
                models = ollama.list()
                if models and 'models' in models:
                    for m in models['models']:
                        self.model_combo.addItem(m['name'])
                
                if self.model_combo.count() == 0:
                    self.model_combo.addItem("No local models found")
                    self.model_combo.setEnabled(False)
            except Exception:
                self.model_combo.addItem("Ollama not running")
                self.model_combo.setEnabled(False)
        else:
            if self.openrouter_models:
                self.model_combo.addItems(self.openrouter_models)
            else:
                self.model_combo.addItem("Fetching models...")
                self.model_combo.setEnabled(False)
        
        # Select existing if found
        idx = self.model_combo.findText(current_val)
        if idx >= 0:
            self.model_combo.setCurrentIndex(idx)

    def save_settings(self):
        model_name = self.model_combo.currentText().strip()
        if not model_name or "running" in model_name or "Fetching" in model_name or "not found" in model_name:
            self.main_window.show_notification("Please select a valid model!")
            return

        is_local = self.local_radio.isChecked()
        self.config.llm_type = "local" if is_local else "api"
        
        if is_local:
            self.config.local_model = model_name
        else:
            self.config.api_model = model_name
            
        self.config.api_key = self.api_key_input.text().strip()
        self.main_window.show_notification("Settings Saved Successfully!")
