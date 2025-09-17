"""
Icon Library Window - Stream Deck Style with Zoom Controls
Complete implementation matching Elgato's official design
"""

import os
import json
import math
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QScrollArea, QWidget, QFrame, QGridLayout, QSlider, QButtonGroup
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QTimer, QThread, pyqtSlot
from PyQt6.QtGui import QPixmap, QIcon, QPainter, QPainterPath, QFont

class IconThumbnail(QPushButton):
    """Individual icon thumbnail with Stream Deck styling"""
    
    icon_selected = pyqtSignal(str, str)  # icon_path, icon_name
    
    def __init__(self, icon_data, size=72, parent=None):
        super().__init__(parent)
        self.icon_data = icon_data
        self.icon_path = icon_data["path"]
        self.icon_name = icon_data["name"]
        self.thumbnail_size = size
        
        self.setFixedSize(size + 16, size + 16)
        self.setStyleSheet(f"""
            QPushButton {{
                background-color: #2A2A2A;
                border: 2px solid #404040;
                border-radius: 8px;
                padding: 6px;
            }}
            QPushButton:hover {{
                border-color: #0078D4;
                background-color: #333333;
            }}
            QPushButton:pressed {{
                background-color: #0078D4;
                border-color: #106EBE;
            }}
        """)
        
        self.load_thumbnail()
        self.clicked.connect(self.on_clicked)
        
        # Tooltip
        self.setToolTip(self.icon_name)
    
    def load_thumbnail(self):
        """Load and set the thumbnail image"""
        if os.path.exists(self.icon_path):
            try:
                pixmap = QPixmap(self.icon_path)
                if not pixmap.isNull():
                    # Create rounded thumbnail
                    thumbnail = self.create_rounded_thumbnail(pixmap, self.thumbnail_size)
                    self.setIcon(QIcon(thumbnail))
                    self.setIconSize(QSize(self.thumbnail_size, self.thumbnail_size))
            except Exception as e:
                print(f"Error loading thumbnail for {self.icon_path}: {e}")
    
    def create_rounded_thumbnail(self, pixmap, size):
        """Create a rounded thumbnail"""
        if pixmap.isNull():
            return pixmap
            
        result = QPixmap(size, size)
        result.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        
        # Create rounded path
        path = QPainterPath()
        path.addRoundedRect(0, 0, size, size, 6, 6)
        painter.setClipPath(path)
        
        # Scale and center
        scaled_pixmap = pixmap.scaled(
            size, size, 
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        
        x = (size - scaled_pixmap.width()) // 2
        y = (size - scaled_pixmap.height()) // 2
        
        painter.drawPixmap(x, y, scaled_pixmap)
        painter.end()
        
        return result
    
    def update_size(self, new_size):
        """Update thumbnail size for zoom"""
        self.thumbnail_size = new_size
        self.setFixedSize(new_size + 16, new_size + 16)
        self.load_thumbnail()
    
    def on_clicked(self):
        """Handle thumbnail click"""
        self.icon_selected.emit(self.icon_path, self.icon_name)

class IconPackSection(QFrame):
    """Collapsible section for each icon pack with zoom support"""
    
    icon_selected = pyqtSignal(str, str)  # icon_path, icon_name
    
    def __init__(self, icon_pack, parent=None):
        super().__init__(parent)
        self.icon_pack = icon_pack
        self.is_expanded = False
        self.thumbnails = []
        self.current_zoom = 72  # Default size
        self.icons_per_row = 6  # Default for 72px icons
        
        self.setup_ui()
        self.load_icons()
    
    def setup_ui(self):
        """Setup the pack section UI"""
        self.setStyleSheet("""
            IconPackSection {
                background-color: #2B2B2B;
                border: 1px solid #404040;
                border-radius: 8px;
                margin: 4px 0px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        self.header = self.create_header()
        layout.addWidget(self.header)
        
        # Content area (initially hidden)
        self.content_area = QWidget()
        self.content_layout = QGridLayout(self.content_area)
        self.content_layout.setContentsMargins(12, 8, 12, 12)
        self.content_layout.setSpacing(8)
        
        layout.addWidget(self.content_area)
        self.content_area.hide()
    
    def create_header(self):
        """Create the collapsible header"""
        header = QFrame()
        header.setFixedHeight(60)
        header.setStyleSheet("""
            QFrame {
                background-color: #333333;
                border-radius: 8px;
                border-bottom-left-radius: 0px;
                border-bottom-right-radius: 0px;
            }
            QFrame:hover {
                background-color: #3A3A3A;
            }
        """)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)
        
        # Pack icon
        self.pack_icon_label = QLabel()
        self.pack_icon_label.setFixedSize(40, 40)
        self.pack_icon_label.setStyleSheet("""
            QLabel {
                background-color: #404040;
                border: 1px solid #555555;
                border-radius: 6px;
            }
        """)
        
        if hasattr(self.icon_pack, 'preview_icon') and self.icon_pack.preview_icon and os.path.exists(self.icon_pack.preview_icon):
            pixmap = QPixmap(self.icon_pack.preview_icon)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    38, 38,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                self.pack_icon_label.setPixmap(scaled_pixmap)
                self.pack_icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(self.pack_icon_label)
        
        # Pack info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        # Pack name
        pack_name = getattr(self.icon_pack, 'pack_name', 'Unknown Pack')
        if hasattr(self.icon_pack, 'manifest') and 'Name' in self.icon_pack.manifest:
            pack_name = self.icon_pack.manifest['Name']
        
        self.pack_name_label = QLabel(pack_name)
        self.pack_name_label.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-size: 14px;
                font-weight: 600;
                font-family: Arial, sans-serif;
            }
        """)
        info_layout.addWidget(self.pack_name_label)
        
        # Icon count
        icon_count = getattr(self.icon_pack, 'icon_count', len(self.icon_pack.icons) if hasattr(self.icon_pack, 'icons') else 0)
        self.count_label = QLabel(f"({icon_count})")
        self.count_label.setStyleSheet("""
            QLabel {
                color: #CCCCCC;
                font-size: 12px;
                font-family: Arial, sans-serif;
            }
        """)
        info_layout.addWidget(self.count_label)
        
        layout.addLayout(info_layout)
        layout.addStretch()
        
        # Expand/collapse arrow
        self.arrow_label = QLabel("▶")
        self.arrow_label.setStyleSheet("""
            QLabel {
                color: #CCCCCC;
                font-size: 14px;
                font-family: Arial, sans-serif;
            }
        """)
        layout.addWidget(self.arrow_label)
        
        # Make header clickable
        header.mousePressEvent = self.toggle_expansion
        
        return header
    
    def toggle_expansion(self, event):
        """Toggle the expansion state"""
        self.is_expanded = not self.is_expanded
        
        if self.is_expanded:
            self.content_area.show()
            self.arrow_label.setText("▼")
            self.setStyleSheet("""
                IconPackSection {
                    background-color: #2B2B2B;
                    border: 1px solid #0078D4;
                    border-radius: 8px;
                    margin: 4px 0px;
                }
            """)
        else:
            self.content_area.hide()
            self.arrow_label.setText("▶")
            self.setStyleSheet("""
                IconPackSection {
                    background-color: #2B2B2B;
                    border: 1px solid #404040;
                    border-radius: 8px;
                    margin: 4px 0px;
                }
            """)
    
    def load_icons(self):
        """Load icon thumbnails"""
        if not hasattr(self.icon_pack, 'icons') or not self.icon_pack.icons:
            return
        
        # Load icons in grid
        for i, icon_data in enumerate(self.icon_pack.icons):
            thumbnail = IconThumbnail(icon_data, self.current_zoom)
            thumbnail.icon_selected.connect(self.icon_selected.emit)
            self.thumbnails.append(thumbnail)
            
            row = i // self.icons_per_row
            col = i % self.icons_per_row
            self.content_layout.addWidget(thumbnail, row, col)
    
    def update_zoom(self, zoom_level):
        """Update thumbnail sizes based on zoom level"""
        # Zoom levels: 48, 64, 72, 96, 128
        zoom_sizes = {0: 48, 1: 64, 2: 72, 3: 96, 4: 128}
        icons_per_row_map = {48: 8, 64: 7, 72: 6, 96: 5, 128: 4}
        
        new_size = zoom_sizes.get(zoom_level, 72)
        self.icons_per_row = icons_per_row_map.get(new_size, 6)
        
        if new_size != self.current_zoom:
            self.current_zoom = new_size
            
            # Clear current layout
            while self.content_layout.count():
                child = self.content_layout.takeAt(0)
                if child.widget():
                    child.widget().setParent(None)
            
            # Update thumbnails and re-layout
            for i, thumbnail in enumerate(self.thumbnails):
                thumbnail.update_size(new_size)
                row = i // self.icons_per_row
                col = i % self.icons_per_row
                self.content_layout.addWidget(thumbnail, row, col)

class ZoomControls(QFrame):
    """Zoom controls with slider and zoom buttons"""
    
    zoom_changed = pyqtSignal(int)  # 0-4 zoom levels
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_zoom = 2  # Default to 72px
        self.setup_ui()
    
    def setup_ui(self):
        """Setup zoom controls UI"""
        self.setFixedHeight(40)
        self.setStyleSheet("""
            QFrame {
                background-color: #2B2B2B;
                border-top: 1px solid #404040;
            }
        """)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 8, 16, 8)
        layout.setSpacing(12)
        
        # Zoom out button
        self.zoom_out_btn = QPushButton("🔍-")
        self.zoom_out_btn.setFixedSize(32, 24)
        self.zoom_out_btn.setStyleSheet("""
            QPushButton {
                background-color: #404040;
                border: 1px solid #555555;
                border-radius: 4px;
                color: #FFFFFF;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #505050;
                border-color: #666666;
            }
            QPushButton:pressed {
                background-color: #0078D4;
            }
            QPushButton:disabled {
                background-color: #2A2A2A;
                border-color: #333333;
                color: #666666;
            }
        """)
        self.zoom_out_btn.clicked.connect(self.zoom_out)
        layout.addWidget(self.zoom_out_btn)
        
        # Zoom slider
        self.zoom_slider = QSlider(Qt.Orientation.Horizontal)
        self.zoom_slider.setMinimum(0)
        self.zoom_slider.setMaximum(4)
        self.zoom_slider.setValue(2)
        self.zoom_slider.setFixedWidth(120)
        self.zoom_slider.setStyleSheet("""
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
        self.zoom_slider.valueChanged.connect(self.on_zoom_changed)
        layout.addWidget(self.zoom_slider)
        
        # Zoom in button
        self.zoom_in_btn = QPushButton("🔍+")
        self.zoom_in_btn.setFixedSize(32, 24)
        self.zoom_in_btn.setStyleSheet(self.zoom_out_btn.styleSheet())
        self.zoom_in_btn.clicked.connect(self.zoom_in)
        layout.addWidget(self.zoom_in_btn)
        
        layout.addStretch()
        
        # Zoom level indicator
        zoom_sizes = ["48px", "64px", "72px", "96px", "128px"]
        self.zoom_label = QLabel(zoom_sizes[self.current_zoom])
        self.zoom_label.setStyleSheet("""
            QLabel {
                color: #CCCCCC;
                font-size: 12px;
                font-family: Arial, sans-serif;
                padding: 4px 8px;
                background-color: #333333;
                border-radius: 4px;
                min-width: 40px;
                text-align: center;
            }
        """)
        layout.addWidget(self.zoom_label)
        
        self.update_button_states()
    
    def zoom_out(self):
        """Zoom out one level"""
        if self.current_zoom > 0:
            self.current_zoom -= 1
            self.zoom_slider.setValue(self.current_zoom)
            self.on_zoom_changed(self.current_zoom)
    
    def zoom_in(self):
        """Zoom in one level"""
        if self.current_zoom < 4:
            self.current_zoom += 1
            self.zoom_slider.setValue(self.current_zoom)
            self.on_zoom_changed(self.current_zoom)
    
    def on_zoom_changed(self, value):
        """Handle zoom level changes"""
        self.current_zoom = value
        
        zoom_sizes = ["48px", "64px", "72px", "96px", "128px"]
        self.zoom_label.setText(zoom_sizes[value])
        
        self.update_button_states()
        self.zoom_changed.emit(value)
    
    def update_button_states(self):
        """Update zoom button enabled/disabled states"""
        self.zoom_out_btn.setEnabled(self.current_zoom > 0)
        self.zoom_in_btn.setEnabled(self.current_zoom < 4)

class IconLibraryWindow(QDialog):
    """Main Icon Library Window with Stream Deck styling"""
    
    icon_selected = pyqtSignal(str)  # icon_path
    
    def __init__(self, icon_library_manager, parent=None):
        super().__init__(parent)
        self.icon_library = icon_library_manager
        self.pack_sections = []
        self.current_search = ""
        
        self.setup_ui()
        self.setup_connections()
        self.load_packs()
    
    def setup_ui(self):
        """Setup the main UI"""
        self.setWindowTitle("Icon Library - Stream Deck")
        self.setFixedSize(800, 700)  # Increased height for zoom controls
        self.setStyleSheet("""
            QDialog {
                background-color: #1E1E1E;
                color: #FFFFFF;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = self.create_header()
        layout.addWidget(header)
        
        # Search bar
        search_widget = self.create_search_bar()
        layout.addWidget(search_widget)
        
        # Content area
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: #1E1E1E;
                border: none;
            }
            QScrollBar:vertical {
                background-color: #333333;
                width: 12px;
                border-radius: 6px;
                margin: 2px;
            }
            QScrollBar::handle:vertical {
                background-color: #555555;
                border-radius: 5px;
                min-height: 30px;
                margin: 1px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #666666;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
                height: 0px;
                width: 0px;
            }
        """)
        
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(12, 8, 12, 8)
        self.content_layout.setSpacing(4)
        
        self.scroll_area.setWidget(self.content_widget)
        layout.addWidget(self.scroll_area)
        
        # Zoom controls
        self.zoom_controls = ZoomControls()
        layout.addWidget(self.zoom_controls)
        
        # Status bar
        self.status_label = QLabel("Ready")
        self.status_label.setFixedHeight(30)
        self.status_label.setStyleSheet("""
            QLabel {
                background-color: #2B2B2B;
                color: #CCCCCC;
                padding: 6px 12px;
                border-top: 1px solid #404040;
                font-size: 12px;
            }
        """)
        layout.addWidget(self.status_label)
    
    def create_header(self):
        """Create header with title and close button"""
        header = QFrame()
        header.setFixedHeight(50)
        header.setStyleSheet("""
            QFrame {
                background-color: #2B2B2B;
                border-bottom: 1px solid #404040;
            }
        """)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(16, 8, 16, 8)
        
        # Icon and title
        title_label = QLabel("🎨 Icon Library - Stream Deck")
        title_label.setStyleSheet("""
            QLabel {
                color: #FFFFFF;
                font-size: 16px;
                font-weight: 600;
                font-family: Arial, sans-serif;
            }
        """)
        layout.addWidget(title_label)
        layout.addStretch()
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(32, 32)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 16px;
                font-size: 16px;
                color: #CCCCCC;
            }
            QPushButton:hover {
                background-color: #FF4444;
                color: #FFFFFF;
            }
        """)
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)
        
        return header
    
    def create_search_bar(self):
        """Create search bar"""
        search_widget = QFrame()
        search_widget.setFixedHeight(60)
        search_widget.setStyleSheet("""
            QFrame {
                background-color: #2B2B2B;
                border-bottom: 1px solid #404040;
            }
        """)
        
        layout = QHBoxLayout(search_widget)
        layout.setContentsMargins(16, 12, 16, 12)
        
        # Search icon
        search_icon = QLabel("🔍")
        search_icon.setStyleSheet("""
            QLabel {
                color: #888888;
                font-size: 16px;
                padding-right: 8px;
            }
        """)
        layout.addWidget(search_icon)
        
        # Search field
        self.search_field = QLineEdit()
        self.search_field.setPlaceholderText("Search in Icons...")
        self.search_field.setStyleSheet("""
            QLineEdit {
                background-color: #333333;
                border: 1px solid #555555;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 14px;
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
        layout.addWidget(self.search_field)
        
        # View toggle buttons (optional - you can add grid/list view)
        view_btn = QPushButton("⚏")
        view_btn.setFixedSize(32, 32)
        view_btn.setStyleSheet("""
            QPushButton {
                background-color: #404040;
                border: 1px solid #555555;
                border-radius: 6px;
                color: #FFFFFF;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #505050;
            }
        """)
        layout.addWidget(view_btn)
        
        return search_widget
    
    def setup_connections(self):
        """Setup signal connections"""
        self.search_field.textChanged.connect(self.on_search_changed)
        self.zoom_controls.zoom_changed.connect(self.on_zoom_changed)
    
    def load_packs(self):
        """Load all icon packs"""
        packs = self.icon_library.get_all_packs()
        
        for pack in packs:
            section = IconPackSection(pack)
            section.icon_selected.connect(self.on_icon_selected)
            self.pack_sections.append(section)
            self.content_layout.addWidget(section)
        
        self.content_layout.addStretch()
        
        total_icons = sum(getattr(pack, 'icon_count', 0) for pack in packs)
        self.status_label.setText(f"Loaded {len(packs)} icon packs with {total_icons} icons")
    
    def on_search_changed(self, text):
        """Handle search text changes"""
        self.current_search = text.lower().strip()
        
        # Hide/show sections based on search
        for section in self.pack_sections:
            if not self.current_search:
                section.show()
            else:
                # Simple search in pack name - you can extend this
                pack_name = getattr(section.icon_pack, 'pack_name', '').lower()
                if hasattr(section.icon_pack, 'manifest'):
                    pack_name = section.icon_pack.manifest.get('Name', pack_name).lower()
                
                if self.current_search in pack_name:
                    section.show()
                else:
                    section.hide()
    
    def on_zoom_changed(self, zoom_level):
        """Handle zoom level changes"""
        for section in self.pack_sections:
            section.update_zoom(zoom_level)
    
    def on_icon_selected(self, icon_path, icon_name):
        """Handle icon selection"""
        print(f"Selected icon: {icon_name} at {icon_path}")
        self.icon_selected.emit(icon_path)
        self.accept()  # Close the dialog
