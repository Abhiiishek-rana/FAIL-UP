from PySide6.QtCore import QSettings

class Config:
    def __init__(self):
        self.settings = QSettings("FailUp", "Settings")

    def get(self, key, default=None):
        return self.settings.value(key, default)

    def set(self, key, value):
        self.settings.setValue(key, value)

    @property
    def llm_type(self):
        return self.get("llm_type", "local")

    @llm_type.setter
    def llm_type(self, value):
        self.set("llm_type", value)

    @property
    def local_model(self):
        return self.get("local_model", "")

    @local_model.setter
    def local_model(self, value):
        self.set("local_model", value)

    @property
    def api_model(self):
        return self.get("api_model", "")

    @api_model.setter
    def api_model(self, value):
        self.set("api_model", value)

    @property
    def model(self):
        # Convenience property to get the active model based on type
        if self.llm_type == "local":
            return self.local_model
        return self.api_model

    @property
    def api_key(self):
        return self.get("api_key", "")

    @api_key.setter
    def api_key(self, value):
        self.set("api_key", value)
