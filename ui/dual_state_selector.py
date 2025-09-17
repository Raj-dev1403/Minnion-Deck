"""
Dual State Image Selector for Toggle Actions
"""

import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QPixmap

class DualStateSelector(QWidget):
    """Dual-state image selector for toggle actions"""
    
    state_image_changed = pyqtSignal(int, str)  # state, image_path
    
    def __init__(self):
        super().__init__()
        self.state_images = {0: "", 1: ""}  # State 0 (OFF), State 1 (ON)
        self.current_state = 0
        self.setup_ui()
    
    def setup_ui(self):
        """Setup dual-state image selector UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        # Header
        header_label = QLabel("Button States")
        header_label.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-size: 13px;
                font-family: Arial, sans-serif;
                font-weight: 600;
                margin-bottom: 4px;
            }
        """)
        layout.addWidget(header_label)
        
        # State selector tabs
        tabs_layout = QHBoxLayout()
        tabs_layout.setSpacing(0)
        
        self.state_0_tab = QPushButton("OFF")
        self.state_1_tab = QPushButton("ON")
        
        for i, tab in enumerate([self.state_0_tab, self.state_1_tab]):
            tab.setCheckable(True)
            tab.setFixedSize(50, 28)
            tab.clicked.connect(lambda checked, state=i: self.switch_state(state))
            tabs_layout.addWidget(tab)
        
        self.state_0_tab.setChecked(True)
        self.update_tab_styles()
        
        tabs_layout.addStretch()
        layout.addLayout(tabs_layout)
        
        # Image preview and selector
        self.create_image_selector()
        layout.addWidget(self.image_selector_frame)
    
    def update_tab_styles(self):
        """Update tab button styles based on active state"""
        active_style = """
            QPushButton {
                background-color: #0078D4;
                color: #FFFFFF;
                border: none;
                border-radius: 4px;
                font-size: 11px;
                font-weight: 600;
                font-family: Arial, sans-serif;
            }
        """
        
        inactive_style = """
            QPushButton {
                background-color: #404040;
                color: #CCCCCC;
                border: none;
                border-radius: 4px;
                font-size: 11px;
                font-weight: 500;
                font-family: Arial, sans-serif;
            }
            QPushButton:hover {
                background-color: #505050;
            }
        """
        
        self.state_0_tab.setStyleSheet(active_style if self.current_state == 0 else inactive_style)
        self.state_1_tab.setStyleSheet(active_style if self.current_state == 1 else inactive_style)
    
    def create_image_selector(self):
        """Create image selector for current state"""
        self.image_selector_frame = QFrame()
        self.image_selector_frame.setFixedHeight(120)
        self.image_selector_frame.setStyleSheet("""
            QFrame {
                background-color: #333333;
                border: 1px solid #555555;
                border-radius: 6px;
            }
        """)
        
        layout = QVBoxLayout(self.image_selector_frame)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        # State label
        self.state_label = QLabel("State 0 (OFF)")
        self.state_label.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-size: 12px;
                font-family: Arial, sans-serif;
                font-weight: 500;
            }
        """)
        layout.addWidget(self.state_label)
        
        # Image preview and controls
        image_layout = QHBoxLayout()
        
        # Preview
        self.image_preview = QLabel()
        self.image_preview.setFixedSize(48, 48)
        self.image_preview.setStyleSheet("""
            QLabel {
                background-color: #222222;
                border: 2px solid #555555;
                border-radius: 8px;
            }
        """)
        self.image_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_preview.setText("No Image")
        self.image_preview.setStyleSheet(self.image_preview.styleSheet() + "color: #888888; font-size: 10px;")
        image_layout.addWidget(self.image_preview)
        
        # Controls
        controls_layout = QVBoxLayout()
        
        # Select button
        self.select_btn = QPushButton("Select Image")
        self.select_btn.setFixedHeight(24)
        self.select_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078D4;
                color: #FFFFFF;
                border: none;
                border-radius: 4px;
                font-size: 11px;
                font-weight: 500;
                padding: 2px 8px;
            }
            QPushButton:hover {
                background-color: #106EBE;
            }
        """)
        self.select_btn.clicked.connect(self.select_image)
        controls_layout.addWidget(self.select_btn)
        
        # Clear button
        self.clear_btn = QPushButton("Clear")
        self.clear_btn.setFixedHeight(24)
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #666666;
                color: #FFFFFF;
                border: none;
                border-radius: 4px;
                font-size: 11px;
                font-weight: 500;
                padding: 2px 8px;
            }
            QPushButton:hover {
                background-color: #777777;
            }
        """)
        self.clear_btn.clicked.connect(self.clear_image)
        controls_layout.addWidget(self.clear_btn)
        
        image_layout.addLayout(controls_layout)
        image_layout.addStretch()
        
        layout.addLayout(image_layout)
    
    def switch_state(self, state):
        """Switch between states"""
        if state == self.current_state:
            return
            
        self.current_state = state
        
        # Update tab styles
        self.state_0_tab.setChecked(state == 0)
        self.state_1_tab.setChecked(state == 1)
        self.update_tab_styles()
        
        # Update UI
        self.state_label.setText(f"State {state} ({'OFF' if state == 0 else 'ON'})")
        self.update_preview()
    
    def select_image(self):
        """Select image for current state"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, f"Select Image for State {self.current_state}", 
            "", "Image Files (*.png *.jpg *.jpeg *.bmp *.svg)"
        )
        
        if file_path:
            self.state_images[self.current_state] = file_path
            self.update_preview()
            self.state_image_changed.emit(self.current_state, file_path)
    
    def clear_image(self):
        """Clear image for current state"""
        self.state_images[self.current_state] = ""
        self.update_preview()
        self.state_image_changed.emit(self.current_state, "")
    
    def update_preview(self):
        """Update image preview"""
        image_path = self.state_images[self.current_state]
        
        if image_path and os.path.exists(image_path):
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    44, 44, 
                    Qt.AspectRatioMode.KeepAspectRatio, 
                    Qt.TransformationMode.SmoothTransformation
                )
                self.image_preview.setPixmap(scaled_pixmap)
                self.image_preview.setText("")
                self.image_preview.setStyleSheet("""
                    QLabel {
                        background-color: #222222;
                        border: 2px solid #555555;
                        border-radius: 8px;
                    }
                """)
            else:
                self.show_no_image()
        else:
            self.show_no_image()
    
    def show_no_image(self):
        """Show no image placeholder"""
        self.image_preview.setPixmap(QPixmap())
        self.image_preview.setText("No Image")
        self.image_preview.setStyleSheet("""
            QLabel {
                background-color: #222222;
                border: 2px solid #555555;
                border-radius: 8px;
                color: #888888;
                font-size: 10px;
            }
        """)
    
    def set_state_images(self, state_0_image="", state_1_image=""):
        """Set images for both states"""
        self.state_images[0] = state_0_image
        self.state_images[1] = state_1_image
        self.update_preview()
    
    def get_state_images(self):
        """Get both state images"""
        return self.state_images.copy()
