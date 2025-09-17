"""
Property Inspector Component Loader
Handles loading action-specific components
"""

from PyQt6.QtWidgets import QLineEdit, QTextEdit, QCheckBox, QComboBox

class PIComponentLoader:
    """Loads components based on action type"""
    
    def __init__(self, pi_factory, layout, setting_changed_signal):
        self.pi_factory = pi_factory
        self.layout = layout
        self.setting_changed = setting_changed_signal
    
    def load_components_for_action(self, action_uuid, settings, button_data):
        """Load components based on action UUID"""
        # Title field (always present)
        self.create_title_field(button_data)
        
        # Action-specific components
        if "open" in action_uuid:
            self.create_open_components(settings)
        elif "close" in action_uuid:
            self.create_close_components(settings)
        elif "website" in action_uuid:
            self.create_website_components(settings)
        elif "hotkey_switch" in action_uuid:
            self.create_hotkey_switch_components(settings)
        elif "hotkey" in action_uuid:
            self.create_hotkey_components(settings)
        elif "text" in action_uuid:
            self.create_text_components(settings)
        elif "multimedia" in action_uuid:
            self.create_multimedia_components(settings)
    
    def create_title_field(self, button_data):
        """Create title input field"""
        title_value = button_data.get("title", "") if button_data else ""
        title_field = self.pi_factory.create_sdpi_item("Title", 
                                                      self.pi_factory.sdpi.create_textfield("", title_value))
        title_textfield = title_field.findChild(QLineEdit)
        if title_textfield:
            title_textfield.textChanged.connect(lambda text: self.setting_changed.emit("title", text))
        self.layout.addWidget(title_field)
    
    def create_open_components(self, settings):
        """Create components for Open action"""
        path_item = self.pi_factory.create_sdpi_item("Application/File",
                                                    self.pi_factory.sdpi.create_file("All Files (*)", "Choose application or file..."))
        self.layout.addWidget(path_item)
    
    def create_close_components(self, settings):
        """Create components for Close action"""
        app_item = self.pi_factory.create_sdpi_item("Application",
                                                   self.pi_factory.sdpi.create_textfield("Application name", settings.get("application", "")))
        app_textfield = app_item.findChild(QLineEdit)
        if app_textfield:
            app_textfield.textChanged.connect(lambda text: self.setting_changed.emit("application", text))
        self.layout.addWidget(app_item)
    
    def create_website_components(self, settings):
        """Create components for Website action"""
        url_item = self.pi_factory.create_sdpi_item("URL",
                                                   self.pi_factory.sdpi.create_textfield("https://", settings.get("url", "")))
        url_textfield = url_item.findChild(QLineEdit)
        if url_textfield:
            url_textfield.textChanged.connect(lambda text: self.setting_changed.emit("url", text))
        self.layout.addWidget(url_item)

        bg_request_item = self.pi_factory.create_sdpi_item("GET request in background",
                                                          self.pi_factory.sdpi.create_checkbox(settings.get("background_request", False)))
        bg_checkbox = bg_request_item.findChild(QCheckBox)
        if bg_checkbox:
            bg_checkbox.stateChanged.connect(lambda state: self.setting_changed.emit("background_request", state == 2))
        self.layout.addWidget(bg_request_item)
    
    def create_hotkey_switch_components(self, settings):
        """Create components for Hotkey Switch action (DUAL-STATE)"""
        hotkey1_item = self.pi_factory.create_sdpi_item("Hotkey 1 (OFF State)",
                                                       self.pi_factory.sdpi.create_textfield("Ctrl+C", settings.get("hotkey1", "")))
        hotkey1_textfield = hotkey1_item.findChild(QLineEdit)
        if hotkey1_textfield:
            hotkey1_textfield.textChanged.connect(lambda text: self.setting_changed.emit("hotkey1", text))
        self.layout.addWidget(hotkey1_item)

        hotkey2_item = self.pi_factory.create_sdpi_item("Hotkey 2 (ON State)",
                                                       self.pi_factory.sdpi.create_textfield("Ctrl+V", settings.get("hotkey2", "")))
        hotkey2_textfield = hotkey2_item.findChild(QLineEdit)
        if hotkey2_textfield:
            hotkey2_textfield.textChanged.connect(lambda text: self.setting_changed.emit("hotkey2", text))
        self.layout.addWidget(hotkey2_item)
    
    def create_hotkey_components(self, settings):
        """Create components for Hotkey action"""
        hotkey_item = self.pi_factory.create_sdpi_item("Hotkey",
                                                      self.pi_factory.sdpi.create_textfield("Ctrl+S", settings.get("hotkey", "")))
        hotkey_textfield = hotkey_item.findChild(QLineEdit)
        if hotkey_textfield:
            hotkey_textfield.textChanged.connect(lambda text: self.setting_changed.emit("hotkey", text))
        self.layout.addWidget(hotkey_item)
    
    def create_text_components(self, settings):
        """Create components for Text action"""
        text_item = self.pi_factory.create_sdpi_item("Text",
                                                    self.pi_factory.sdpi.create_textarea("Enter text to type...", settings.get("text", ""), 4))
        text_textarea = text_item.findChild(QTextEdit)
        if text_textarea:
            text_textarea.textChanged.connect(lambda: self.setting_changed.emit("text", text_textarea.toPlainText()))
        self.layout.addWidget(text_item)

        enter_item = self.pi_factory.create_sdpi_item("Press Enter after text",
                                                     self.pi_factory.sdpi.create_checkbox(settings.get("press_enter", False)))
        enter_checkbox = enter_item.findChild(QCheckBox)
        if enter_checkbox:
            enter_checkbox.stateChanged.connect(lambda state: self.setting_changed.emit("press_enter", state == 2))
        self.layout.addWidget(enter_item)
    
    def create_multimedia_components(self, settings):
        """Create components for Multimedia action"""
        media_options = [
            {"text": "Play / Pause", "value": "play_pause"},
            {"text": "Previous Track", "value": "previous"},
            {"text": "Next Track", "value": "next"},
            {"text": "Stop", "value": "stop"},
            {"text": "Mute", "value": "mute"},
            {"text": "Volume Up", "value": "volume_up"},
            {"text": "Volume Down", "value": "volume_down"}
        ]

        media_item = self.pi_factory.create_sdpi_item("Action",
                                                     self.pi_factory.sdpi.create_select(media_options, settings.get("action", "play_pause")))
        media_select = media_item.findChild(QComboBox)
        if media_select:
            def handle_media_change():
                data = media_select.currentData()
                self.setting_changed.emit("action", data)
            media_select.currentIndexChanged.connect(handle_media_change)
        self.layout.addWidget(media_item)
