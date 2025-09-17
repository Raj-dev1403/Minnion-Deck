"""
Property Inspector Header Component
"""

import os
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal, QSize
from PyQt6.QtGui import QPixmap, QIcon
from core.config import Config

# Icon paths
DELETE_ICON_PATH = "icons/property_inspector/Trash.png"

class PIHeader(QWidget):
    """PI Header with exact dimensions"""
    
    delete_clicked = pyqtSignal()
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        
    def setup_ui(self):
        """Setup header with exact dimensions"""
        self.setFixedSize(Config.PI_WIDTH - 28, 43)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(8)
        
        # Plugin and action name label
        self.plugin_label = QLabel('Plugin name: Action name')
        self.plugin_label.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-size: 14px;
                font-family: Arial, sans-serif;
                font-weight: 600;
            }
        """)
        layout.addWidget(self.plugin_label)
        layout.addStretch()
        
        # Delete button
        self.delete_btn = QPushButton()
        self.delete_btn.setFixedSize(24, 24)
        
        if os.path.exists(DELETE_ICON_PATH):
            delete_pixmap = QPixmap(DELETE_ICON_PATH)
            if not delete_pixmap.isNull():
                scaled_delete = delete_pixmap.scaled(
                    20, 20, 
                    Qt.AspectRatioMode.KeepAspectRatio, 
                    Qt.TransformationMode.SmoothTransformation
                )
                self.delete_btn.setIcon(QIcon(scaled_delete))
                self.delete_btn.setIconSize(QSize(20, 20))
                self.delete_btn.setText("")
            else:
                self.delete_btn.setText("🗑")
        else:
            self.delete_btn.setText("🗑")
        
        self.delete_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 4px;
                font-size: 16px;
                color: #CCCCCC;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.1);
                color: #FF6B6B;
            }
        """)
        self.delete_btn.clicked.connect(self.delete_clicked)
        layout.addWidget(self.delete_btn)
        
        self.setStyleSheet("""
            PIHeader {
                background-color: #2B2B2B;
                border-bottom: 1px solid #3E3E3E;
            }
        """)
    
    def update_header(self, plugin_name, action_name):
        """Update header text"""
        self.plugin_label.setText(f"{plugin_name}: {action_name}")
