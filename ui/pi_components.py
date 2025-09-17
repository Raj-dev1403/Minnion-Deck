import json
import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QTextEdit,
    QCheckBox, QComboBox, QPushButton, QFileDialog, QSlider
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

class SDPIComponents:
    """Factory class for creating SDPI components"""

    @staticmethod
    def create_item_container():
        """Create a container that acts like sdpi-item"""
        container = QWidget()
        container.setStyleSheet("""
            QWidget {
                background-color: transparent;
                margin-bottom: 8px;
            }
        """)
        return container

    @staticmethod
    def create_item_label(text):
        """Create a label that acts like sdpi-item-label"""
        label = QLabel(text)
        label.setStyleSheet("""
            QLabel {
                color: #CCCCCC;
                font-size: 12px;
                font-family: Arial, sans-serif;
                font-weight: 500;
                margin-bottom: 4px;
            }
        """)
        return label

    @staticmethod
    def create_checkbox(checked=False):
        """Create sdpi-checkbox equivalent"""
        checkbox = QCheckBox()
        checkbox.setChecked(checked)
        checkbox.setStyleSheet("""
            QCheckBox {
                color: #CCCCCC;
                font-size: 12px;
                font-family: Arial, sans-serif;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
                border-radius: 3px;
                border: 1px solid #555555;
                background-color: #404040;
            }
            QCheckBox::indicator:checked {
                background-color: #0078D4;
                border-color: #0078D4;
                image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIiIGhlaWdodD0iMTIiIHZpZXdCb3g9IjAgMCAxMiAxMiIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTEwIDNMNC41IDguNUwyIDYiIHN0cm9rZT0id2hpdGUiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIi8+Cjwvc3ZnPgo=);
            }
            QCheckBox::indicator:hover {
                border-color: #0078D4;
            }
        """)
        return checkbox

    @staticmethod
    def create_file(accept="*", placeholder="Choose file..."):
        """Create sdpi-file equivalent"""
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Display field
        display_field = QLineEdit()
        display_field.setReadOnly(True)
        display_field.setPlaceholderText(placeholder)
        display_field.setStyleSheet("""
            QLineEdit {
                background-color: #404040;
                color: #FFFFFF;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 12px;
                font-family: Arial, sans-serif;
            }
        """)

        # Browse button
        browse_btn = QPushButton("Browse")
        browse_btn.setFixedHeight(28)
        browse_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078D4;
                color: #FFFFFF;
                border: none;
                border-radius: 4px;
                font-size: 12px;
                padding: 4px 8px;
                min-width: 60px;
            }
            QPushButton:hover {
                background-color: #106EBE;
            }
        """)

        def browse_file():
            file_path, _ = QFileDialog.getOpenFileName(container, "Select File", "", accept)
            if file_path:
                display_field.setText(file_path)
                container.selected_file = file_path

        browse_btn.clicked.connect(browse_file)
        container.selected_file = ""

        layout.addWidget(display_field)
        layout.addWidget(browse_btn)

        return container

    @staticmethod
    def create_select(options=[], selected_value=""):
        """Create sdpi-select equivalent (dropdown)"""
        select = QComboBox()
        select.setFixedHeight(28)
        
        for option in options:
            if isinstance(option, dict):
                select.addItem(option.get("text", ""), option.get("value", ""))
            else:
                select.addItem(str(option))

        if selected_value:
            index = select.findData(selected_value) if isinstance(options[0] if options else {}, dict) else select.findText(selected_value)
            if index >= 0:
                select.setCurrentIndex(index)

        select.setStyleSheet("""
            QComboBox {
                background-color: #404040;
                color: #FFFFFF;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 12px;
                font-family: Arial, sans-serif;
                min-width: 120px;
            }
            QComboBox:focus {
                border-color: #0078D4;
                outline: none;
            }
            QComboBox::drop-down {
                border: none;
                width: 20px;
            }
            QComboBox::down-arrow {
                image: url(data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTIiIGhlaWdodD0iOCIgdmlld0JveD0iMCAwIDEyIDgiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxwYXRoIGQ9Ik0xIDFMNiA2TDExIDEiIHN0cm9rZT0iI0NDQ0NDQyIgc3Ryb2tlLXdpZHRoPSIyIiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiLz4KPC9zdmc+);
                width: 12px;
                height: 8px;
            }
            QComboBox QAbstractItemView {
                background-color: #404040;
                color: #FFFFFF;
                border: 1px solid #555555;
                selection-background-color: #0078D4;
                outline: none;
            }
        """)

        return select

    @staticmethod
    def create_textarea(placeholder="", value="", rows=4):
        """Create sdpi-textarea equivalent"""
        textarea = QTextEdit()
        textarea.setPlaceholderText(placeholder)
        textarea.setPlainText(value)
        textarea.setFixedHeight(28 * rows)

        textarea.setStyleSheet("""
            QTextEdit {
                background-color: #404040;
                color: #FFFFFF;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 12px;
                font-family: Arial, sans-serif;
            }
            QTextEdit:focus {
                border-color: #0078D4;
                background-color: #454545;
                outline: none;
            }
        """)

        return textarea

    @staticmethod
    def create_textfield(placeholder="", value=""):
        """Create sdpi-textfield equivalent"""
        textfield = QLineEdit()
        textfield.setPlaceholderText(placeholder)
        textfield.setText(value)
        textfield.setFixedHeight(28)

        textfield.setStyleSheet("""
            QLineEdit {
                background-color: #404040;
                color: #FFFFFF;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 12px;
                font-family: Arial, sans-serif;
            }
            QLineEdit:focus {
                border-color: #0078D4;
                background-color: #454545;
                outline: none;
            }
            QLineEdit::placeholder {
                color: #888888;
            }
        """)

        return textfield

    @staticmethod
    def create_range_slider(min_val=0, max_val=100, value=50, orientation=Qt.Orientation.Horizontal):
        """Create professional range slider with value display"""
        container = QWidget()
        
        if orientation == Qt.Orientation.Horizontal:
            layout = QVBoxLayout(container)
            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setFixedHeight(32)
            container.setFixedHeight(50)
        else:
            layout = QHBoxLayout(container)
            slider = QSlider(Qt.Orientation.Vertical)
            slider.setFixedWidth(32)
            container.setFixedWidth(50)
        
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        
        slider.setMinimum(min_val)
        slider.setMaximum(max_val)
        slider.setValue(value)
        
        # Value display label
        value_label = QLabel(str(value))
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value_label.setStyleSheet("""
            QLabel {
                color: #CCCCCC;
                font-size: 11px;
                font-family: Arial, sans-serif;
                font-weight: 500;
                background: transparent;
                border: none;
                padding: 2px;
            }
        """)
        
        # Update label when slider value changes
        def update_label(val):
            value_label.setText(str(val))
            
        slider.valueChanged.connect(update_label)
        
        # Slider styling
        if orientation == Qt.Orientation.Horizontal:
            slider.setStyleSheet("""
                QSlider::groove:horizontal {
                    background: #404040;
                    height: 4px;
                    border-radius: 2px;
                    border: none;
                    margin: 0px;
                }
                QSlider::sub-page:horizontal {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0078D4, stop:1 #106EBE);
                    height: 4px;
                    border-radius: 2px;
                    margin: 0px;
                }
                QSlider::add-page:horizontal {
                    background: #404040;
                    height: 4px;
                    border-radius: 2px;
                    margin: 0px;
                }
                QSlider::handle:horizontal {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #FFFFFF, stop:1 #E0E0E0);
                    border: 2px solid #0078D4;
                    width: 16px;
                    height: 16px;
                    margin: -6px 0px;
                    border-radius: 8px;
                }
                QSlider::handle:horizontal:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #FFFFFF, stop:1 #F0F0F0);
                    border-color: #106EBE;
                }
                QSlider::handle:horizontal:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #E0E0E0, stop:1 #C0C0C0);
                    border-color: #005A9E;
                }
            """)
            layout.addWidget(slider)
            layout.addWidget(value_label)
        else:
            slider.setStyleSheet("""
                QSlider::groove:vertical {
                    background: #404040;
                    width: 4px;
                    border-radius: 2px;
                    border: none;
                    margin: 0px;
                }
                QSlider::sub-page:vertical {
                    background: qlineargradient(x1:0, y1:1, x2:0, y2:0, stop:0 #0078D4, stop:1 #106EBE);
                    width: 4px;
                    border-radius: 2px;
                    margin: 0px;
                }
                QSlider::add-page:vertical {
                    background: #404040;
                    width: 4px;
                    border-radius: 2px;
                    margin: 0px;
                }
                QSlider::handle:vertical {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #FFFFFF, stop:1 #E0E0E0);
                    border: 2px solid #0078D4;
                    width: 16px;
                    height: 16px;
                    margin: 0px -6px;
                    border-radius: 8px;
                }
                QSlider::handle:vertical:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #FFFFFF, stop:1 #F0F0F0);
                    border-color: #106EBE;
                }
                QSlider::handle:vertical:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #E0E0E0, stop:1 #C0C0C0);
                    border-color: #005A9E;
                }
            """)
            layout.addWidget(value_label)
            layout.addWidget(slider)
        
        # Store references for external access
        container.slider = slider
        container.value_label = value_label
        
        return container

    @staticmethod
    def create_color_picker(initial_color="#FFFFFF"):
        """Create a color picker component"""
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        # Color display button
        color_btn = QPushButton()
        color_btn.setFixedSize(60, 28)
        color_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {initial_color};
                border: 2px solid #555555;
                border-radius: 4px;
            }}
            QPushButton:hover {{
                border-color: #0078D4;
            }}
        """)
        
        # Color value field
        color_field = QLineEdit(initial_color)
        color_field.setFixedHeight(28)
        color_field.setStyleSheet("""
            QLineEdit {
                background-color: #404040;
                color: #FFFFFF;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 12px;
                font-family: 'Courier New', monospace;
            }
            QLineEdit:focus {
                border-color: #0078D4;
                outline: none;
            }
        """)
        
        def open_color_dialog():
            from PyQt6.QtWidgets import QColorDialog
            color = QColorDialog.getColor(QColor(initial_color), container)
            if color.isValid():
                hex_color = color.name().upper()
                color_field.setText(hex_color)
                color_btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {hex_color};
                        border: 2px solid #555555;
                        border-radius: 4px;
                    }}
                    QPushButton:hover {{
                        border-color: #0078D4;
                    }}
                """)
                container.selected_color = hex_color
        
        def update_color_from_field():
            color_text = color_field.text()
            if color_text.startswith('#') and len(color_text) == 7:
                try:
                    QColor(color_text)  # Validate color
                    color_btn.setStyleSheet(f"""
                        QPushButton {{
                            background-color: {color_text};
                            border: 2px solid #555555;
                            border-radius: 4px;
                        }}
                        QPushButton:hover {{
                            border-color: #0078D4;
                        }}
                    """)
                    container.selected_color = color_text
                except:
                    pass
        
        color_btn.clicked.connect(open_color_dialog)
        color_field.textChanged.connect(update_color_from_field)
        
        container.selected_color = initial_color
        
        layout.addWidget(color_btn)
        layout.addWidget(color_field)
        
        return container

class PIComponentsFactory:
    """Factory class to create SDPI component items with proper labeling"""

    def __init__(self):
        self.sdpi = SDPIComponents()

    def create_sdpi_item(self, label_text, control_widget):
        """Create an sdpi-item container with label and control"""
        item_container = self.sdpi.create_item_container()
        layout = QVBoxLayout(item_container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Add label if provided
        if label_text:
            label = self.sdpi.create_item_label(label_text)
            layout.addWidget(label)

        # Add control
        layout.addWidget(control_widget)

        return item_container

    def create_labeled_slider(self, label_text, min_val=0, max_val=100, value=50, orientation=Qt.Orientation.Horizontal):
        """Create a labeled slider with value display"""
        return self.create_sdpi_item(label_text, self.sdpi.create_range_slider(min_val, max_val, value, orientation))

    def create_labeled_color_picker(self, label_text, initial_color="#FFFFFF"):
        """Create a labeled color picker"""
        return self.create_sdpi_item(label_text, self.sdpi.create_color_picker(initial_color))

    def create_section_header(self, text):
        """Create a section header for grouping controls"""
        header = QLabel(text)
        header.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-size: 14px;
                font-family: Arial, sans-serif;
                font-weight: 700;
                margin-top: 12px;
                margin-bottom: 8px;
                padding-bottom: 4px;
                border-bottom: 1px solid #555555;
            }
        """)
        return header
