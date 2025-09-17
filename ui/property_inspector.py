"""

Property Inspector - Main Module - FIXED TO SHOW ACTION-SPECIFIC COMPONENTS

"""

import json

import os

from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QScrollArea, QLabel

from PyQt6.QtCore import Qt, pyqtSignal

from ui.pi_button_preview import ButtonPreview

from ui.pi_component_loader import PIComponentLoader

from ui.pi_components import PIComponentsFactory

class PropertyInspector(QWidget):

    """Main Property Inspector Widget - FIXED TO LOAD ACTION-SPECIFIC COMPONENTS"""

    # Signals

    setting_changed = pyqtSignal(str, object)

    button_deleted = pyqtSignal()

    icon_changed = pyqtSignal(str)

    def __init__(self):

        super().__init__()

        self.current_button_data = None

        self.action_uuid = ""

        # Initialize component factory and loader

        self.pi_factory = PIComponentsFactory()

        self.component_loader = None  # Will be initialized in setup_ui

        self.setup_ui()

        self.setup_connections()

    def setup_ui(self):

        """Setup PI with FIXED dimensions - 597x247 to fit in main window"""

        self.setFixedSize(597, 247) # CHANGED: Must fit in bottom area

        self.setStyleSheet("""

PropertyInspector {

background-color: #2B2B2B;

border: 1px solid #3E3E3E;

border-radius: 8px;

}

""")

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(0, 0, 0, 0)

        main_layout.setSpacing(0)

        # Header

        self.header = self.create_header()

        main_layout.addWidget(self.header)

        # Content area - HORIZONTAL LAYOUT (Button Preview + Components)

        content_layout = QHBoxLayout()

        content_layout.setContentsMargins(8, 4, 8, 4) # Smaller margins

        content_layout.setSpacing(4)

        # LEFT: Button preview - ALWAYS CREATE AND SHOW

        self.button_preview = ButtonPreview()

        self.button_preview.setFixedSize(153, 195) # Original size

        content_layout.addWidget(self.button_preview)

        # RIGHT: Components area

        self.setup_components_area(content_layout)

        main_layout.addLayout(content_layout, 1)

        # Initialize component loader AFTER components_layout is created

        self.component_loader = PIComponentLoader(

            self.pi_factory, 

            self.components_layout, 

            self.setting_changed

        )

        self.show_default_message()

        # ENSURE BUTTON PREVIEW IS VISIBLE

        self.button_preview.show()

    def create_header(self):

        """Create header"""

        header = QWidget()

        header.setFixedHeight(30) # Smaller header

        header.setStyleSheet("""

QWidget {

background-color: #2B2B2B;

border-bottom: 1px solid #3E3E3E;

}

""")

        layout = QHBoxLayout(header)

        layout.setContentsMargins(8, 4, 8, 4)

        layout.setSpacing(8)

        # Plugin and action name label

        self.plugin_label = QLabel('Plugin name: Action name')

        self.plugin_label.setStyleSheet("""

QLabel {

color: #FFFFFF;

font-size: 12px;

font-family: Arial, sans-serif;

font-weight: 600;

}

""")

        layout.addWidget(self.plugin_label)

        layout.addStretch()

        return header

    def setup_components_area(self, content_layout):

        """Setup scrollable components area"""

        self.scroll_area = QScrollArea()

        self.scroll_area.setFixedWidth(425) # Remaining width: 597 - 153 - 16 = 428

        self.scroll_area.setWidgetResizable(True)

        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self.scroll_area.setStyleSheet("""

QScrollArea {

background-color: #2B2B2B;

border: none;

border-left: 1px solid #3E3E3E;

}

QScrollBar:vertical {

background-color: #1E1E1E;

width: 12px;

border-radius: 6px;

margin: 1px;

border: 1px solid #3E3E3E;

}

QScrollBar::handle:vertical {

background-color: #505050;

border-radius: 5px;

min-height: 20px;

margin: 1px;

border: 1px solid #606060;

}

QScrollBar::handle:vertical:hover {

background-color: #606060;

border-color: #707070;

}

""")

        self.components_container = QWidget()

        self.components_container.setMinimumWidth(400)

        self.components_layout = QVBoxLayout(self.components_container)

        self.components_layout.setContentsMargins(12, 8, 12, 12)

        self.components_layout.setSpacing(8)

        self.scroll_area.setWidget(self.components_container)

        content_layout.addWidget(self.scroll_area)

    def setup_connections(self):

        """Setup signal connections"""

        if self.button_preview:

            self.button_preview.icon_changed.connect(self.icon_changed.emit)

    def show_default_message(self):

        """Show default message when no action is selected"""

        self.clear_components()

        message_widget = QWidget()

        message_layout = QVBoxLayout(message_widget)

        message_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        message_label = QLabel("Select a key to configure its action")

        message_label.setStyleSheet("""

QLabel {

color: #888888;

font-size: 14px;

font-family: Arial, sans-serif;

}

""")

        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        message_layout.addWidget(message_label)

        self.components_layout.addStretch()

        self.components_layout.addWidget(message_widget)

        self.components_layout.addStretch()

        self.update_header("Plugin name", "Action name")

        # ALWAYS update button preview

        if self.button_preview:

            self.button_preview.update_preview(None)

    def load_button_data(self, button_data):

        """Load button data and update PI - FIXED TO LOAD ACTION-SPECIFIC COMPONENTS"""

        print(f"PI: Loading button data: {button_data}")

        self.current_button_data = button_data if button_data else {}

        # ALWAYS ensure button preview is visible

        if self.button_preview:

            self.button_preview.show()

        if not button_data or not button_data.get("action_uuid"):

            self.show_default_message()

            return

        self.action_uuid = button_data.get("action_uuid", "")

        # Update header

        if self.action_uuid:

            uuid_parts = self.action_uuid.split('.')

            plugin_name = uuid_parts[2].capitalize() if len(uuid_parts) > 2 else "System"

            if len(uuid_parts) > 3:

                action_name = uuid_parts[-1].replace('_', ' ')

                action_name = ' '.join(word.capitalize() for word in action_name.split())

            else:

                action_name = "Unknown"

            self.update_header(plugin_name, action_name)

        else:

            self.update_header("Plugin name", "Action name")

        # ALWAYS update preview

        print("PI: Updating button preview with data")

        if self.button_preview:

            self.button_preview.update_preview(button_data)

        # LOAD ACTION-SPECIFIC COMPONENTS - THIS WAS MISSING!

        self.load_action_components(self.action_uuid, button_data.get("settings", {}))

    def update_header(self, plugin_name, action_name):

        """Update header text"""

        if self.plugin_label:

            self.plugin_label.setText(f"{plugin_name}: {action_name}")

    def load_action_components(self, action_uuid, settings):

        """Load PI components based on action UUID - FIXED TO USE COMPONENT LOADER"""

        self.clear_components()

        print(f"PI: Loading action-specific components for: {action_uuid}")

        # Use the component loader to load action-specific components

        if self.component_loader and action_uuid:

            try:

                self.component_loader.load_components_for_action(

                    action_uuid, 

                    settings, 

                    self.current_button_data

                )

                print(f"PI: Successfully loaded components for action: {action_uuid}")

            except Exception as e:

                print(f"PI: Error loading components for {action_uuid}: {e}")

                # Fallback to basic title field

                self.create_basic_title_field()

        else:

            print("PI: No component loader or action UUID available")

            self.create_basic_title_field()

        self.components_layout.addStretch()

    def create_basic_title_field(self):

        """Create basic title field as fallback"""

        from PyQt6.QtWidgets import QLineEdit

        title_widget = QWidget()

        title_layout = QVBoxLayout(title_widget)

        title_layout.setContentsMargins(0, 0, 0, 0)

        title_layout.setSpacing(4)

        title_label = QLabel("Title")

        title_label.setStyleSheet("""

QLabel {

color: #FFFFFF;

font-size: 11px;

font-family: Arial, sans-serif;

font-weight: 500;

}

""")

        title_layout.addWidget(title_label)

        title_field = QLineEdit()

        title_field.setPlaceholderText("Enter button title...")

        title_field.setText(self.current_button_data.get("title", ""))

        title_field.setStyleSheet("""

QLineEdit {

background-color: #333333;

border: 1px solid #555555;

border-radius: 4px;

padding: 4px 6px;

font-size: 11px;

color: #FFFFFF;

}

QLineEdit:focus {

border-color: #0078D4;

background-color: #3A3A3A;

}

QLineEdit::placeholder {

color: #888888;

}

""")

        def on_title_changed(text):

            self.setting_changed.emit("title", text)

            # Update button data and preview

            if self.current_button_data:

                self.current_button_data["title"] = text

                if self.button_preview:

                    self.button_preview.update_preview(self.current_button_data)

        title_field.textChanged.connect(on_title_changed)

        title_layout.addWidget(title_field)

        self.components_layout.addWidget(title_widget)

    def clear_components(self):

        """Clear all components from the layout"""

        while self.components_layout.count():

            item = self.components_layout.takeAt(0)

            if item.widget():

                item.widget().deleteLater()
