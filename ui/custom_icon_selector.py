"""
Custom Icon Selector - SILENT VERSION (NO LOGS)
Ultra-fast lazy loading with clean terminal output
"""

import os
import json
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLineEdit, QScrollArea, 
    QWidget, QLabel, QPushButton, QGridLayout, QListWidget, QListWidgetItem,
    QSplitter, QApplication
)
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QTimer, QRect
from PyQt6.QtGui import QPixmap, QIcon, QFont

class LazyIconButton(QPushButton):
    """Icon button that loads image only when visible"""
    
    def __init__(self, icon_path, icon_name, parent=None):
        super().__init__(parent)
        self.icon_path = icon_path
        self.icon_name = icon_name
        self.is_loaded = False
        self.cached_pixmap = None
        
        # Setup button
        self.setFixedSize(64, 64)
        self.setStyleSheet("""
            QPushButton {
                background-color: #2A2A2A;
                border: 1px solid #404040;
                border-radius: 4px;
                padding: 2px;
                color: #888888;
                font-size: 9px;
            }
            QPushButton:hover {
                background-color: #3A3A3A;
                border-color: #0078D4;
            }
            QPushButton:pressed {
                background-color: #1A1A1A;
            }
        """)
        
        # Show icon name as placeholder
        short_name = icon_name[:8] + "..." if len(icon_name) > 8 else icon_name
        self.setText(short_name)
        self.setToolTip(icon_name)
    
    def load_icon_if_needed(self):
        """Load icon if not already loaded"""
        if self.is_loaded or not os.path.exists(self.icon_path):
            return
        
        try:
            # Load and cache pixmap
            pixmap = QPixmap(self.icon_path)
            if not pixmap.isNull():
                # High-quality scaling
                self.cached_pixmap = pixmap.scaled(
                    60, 60,  # Button size - 4px padding
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
                
                # Update button
                self.setIcon(QIcon(self.cached_pixmap))
                self.setIconSize(QSize(60, 60))
                self.setText("")  # Remove text
                self.is_loaded = True
                
        except Exception:
            pass  # Silent error handling

class CustomIconSelector(QDialog):
    """Custom Icon Selector - SILENT ULTRA FAST LAZY LOADING"""
    
    icon_selected = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.iconpacks = {}
        self.current_pack_icons = []
        self.current_buttons = []
        self.lazy_load_timer = QTimer()
        self.iconpack_base_path = r"D:\Projects\MinnionDeck\V5\iconpack"
        
        self.setup_ui()
        self.setup_lazy_loading()
        self.load_iconpacks()
        self.populate_pack_list()
    
    def setup_ui(self):
        """Setup UI"""
        self.setWindowTitle("Icon Library - Stream Deck")
        self.setModal(True)
        self.setFixedSize(420, 500)
        
        self.setStyleSheet("""
            QDialog {
                background-color: #1E1E1E;
                color: #FFFFFF;
            }
            QLineEdit {
                background-color: #333333;
                border: 1px solid #555555;
                border-radius: 4px;
                padding: 6px 8px;
                color: #FFFFFF;
                font-size: 11px;
            }
            QLineEdit:focus {
                border-color: #0078D4;
            }
            QListWidget {
                background-color: #2B2B2B;
                border: 1px solid #3E3E3E;
                color: #FFFFFF;
                font-size: 11px;
                outline: none;
                border-right: 1px solid #3E3E3E;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #3A3A3A;
                color: #FFFFFF;
                background-color: transparent;
            }
            QListWidget::item:selected {
                background-color: #0078D4;
                color: #FFFFFF;
            }
            QListWidget::item:hover {
                background-color: #404040;
            }
            QScrollArea {
                border: none;
                background-color: #2B2B2B;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)
        
        # Search field
        self.search_field = QLineEdit()
        self.search_field.setPlaceholderText("Search in icons...")
        self.search_field.textChanged.connect(self.filter_icons)
        layout.addWidget(self.search_field)
        
        # Main content - side by side
        main_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # LEFT: Icon pack list
        self.pack_list = QListWidget()
        self.pack_list.setFixedWidth(180)
        self.pack_list.itemClicked.connect(self.on_pack_selected)
        main_splitter.addWidget(self.pack_list)
        
        # RIGHT: Icon grid with lazy loading
        self.icon_scroll_area = QScrollArea()
        self.icon_scroll_area.setWidgetResizable(True)
        self.icon_scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.icon_scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Connect scroll events for lazy loading
        self.icon_scroll_area.verticalScrollBar().valueChanged.connect(self.on_scroll)
        
        self.icon_grid_widget = QWidget()
        self.icon_grid_layout = QGridLayout(self.icon_grid_widget)
        self.icon_grid_layout.setSpacing(2)
        self.icon_grid_layout.setContentsMargins(4, 4, 4, 4)
        
        self.icon_scroll_area.setWidget(self.icon_grid_widget)
        main_splitter.addWidget(self.icon_scroll_area)
        
        main_splitter.setSizes([180, 240])
        layout.addWidget(main_splitter)
    
    def setup_lazy_loading(self):
        """Setup lazy loading timer"""
        self.lazy_load_timer.setSingleShot(True)
        self.lazy_load_timer.timeout.connect(self.load_visible_icons)
        
    def load_iconpacks(self):
        """Load icon packs metadata only - NO IMAGE LOADING"""
        if not os.path.exists(self.iconpack_base_path):
            return
        
        try:
            for folder_name in os.listdir(self.iconpack_base_path):
                folder_path = os.path.join(self.iconpack_base_path, folder_name)
                
                if not os.path.isdir(folder_path):
                    continue
                
                # Quick file validation
                manifest_path = os.path.join(folder_path, "manifest.json")
                icons_json_path = os.path.join(folder_path, "icons.json")
                icons_folder = os.path.join(folder_path, "icons")
                
                if not all(os.path.exists(f) for f in [manifest_path, icons_json_path, icons_folder]):
                    continue
                
                try:
                    # Load metadata only
                    with open(manifest_path, 'r', encoding='utf-8') as f:
                        manifest = json.load(f)
                    
                    with open(icons_json_path, 'r', encoding='utf-8') as f:
                        icons_data = json.load(f)
                    
                    # Process icon paths (but don't load images)
                    icons = []
                    for icon in icons_data:
                        icon_filename = icon.get("path", "")
                        if icon_filename:
                            icon_path = os.path.join(icons_folder, icon_filename)
                            if os.path.exists(icon_path):
                                icon["full_path"] = icon_path
                                icon["pack_name"] = manifest.get("Name", folder_name)
                                icons.append(icon)
                    
                    if icons:
                        self.iconpacks[folder_name] = {
                            "name": manifest.get("Name", folder_name),
                            "author": manifest.get("Author", "Unknown"),
                            "path": folder_path,
                            "icons": icons,
                            "folder_name": folder_name
                        }
                
                except Exception:
                    continue
        
        except Exception:
            return
    
    def populate_pack_list(self):
        """Populate pack list"""
        self.pack_list.clear()
        
        if not self.iconpacks:
            item = QListWidgetItem("No icon packs found")
            self.pack_list.addItem(item)
            return
        
        # Add packs to list
        sorted_packs = sorted(self.iconpacks.items(), key=lambda x: x[1]["name"])
        
        for pack_id, pack_data in sorted_packs:
            item_text = f"{pack_data['name']} ({len(pack_data['icons'])})"
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, pack_id)
            self.pack_list.addItem(item)
        
        # Auto-select first pack
        if self.pack_list.count() > 0:
            self.pack_list.setCurrentRow(0)
            first_item = self.pack_list.item(0)
            if first_item:
                # Delay selection to avoid blocking
                QTimer.singleShot(50, lambda: self.on_pack_selected(first_item))
    
    def on_pack_selected(self, item):
        """Handle pack selection"""
        pack_id = item.data(Qt.ItemDataRole.UserRole)
        
        if not pack_id or pack_id not in self.iconpacks:
            self.clear_icon_grid()
            return
        
        pack_data = self.iconpacks[pack_id]
        self.current_pack_icons = pack_data["icons"]
        
        self.display_icons_ultra_fast(self.current_pack_icons)
    
    def display_icons_ultra_fast(self, icons):
        """Display icons with ultra-fast lazy loading"""
        self.clear_icon_grid()
        
        if not icons:
            no_icons_label = QLabel("No icons in this pack")
            no_icons_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_icons_label.setStyleSheet("color: #888888; font-size: 12px; padding: 20px;")
            self.icon_grid_layout.addWidget(no_icons_label, 0, 0, 1, 4)
            return
        
        # Create all buttons instantly (no image loading)
        self.create_lazy_buttons(icons)
        
        # Start lazy loading for visible icons
        QTimer.singleShot(10, self.load_visible_icons)
    
    def create_lazy_buttons(self, icons):
        """Create buttons instantly without loading images"""
        columns = 4
        self.current_buttons = []
        
        for i, icon in enumerate(icons):
            row = i // columns
            col = i % columns
            
            # Create lazy button (no image loading)
            icon_name = icon.get("name", os.path.basename(icon.get("path", "Unknown")))
            button = LazyIconButton(icon["full_path"], icon_name)
            
            # Connect selection event
            button.clicked.connect(lambda checked, path=icon["full_path"], name=icon_name: self.select_icon(path, name))
            
            # Add to layout
            self.icon_grid_layout.addWidget(button, row, col)
            self.current_buttons.append(button)
        
        # Force immediate layout update
        QApplication.processEvents()
    
    def on_scroll(self):
        """Handle scroll events - trigger lazy loading"""
        # Delay loading to avoid excessive calls during fast scrolling
        self.lazy_load_timer.stop()
        self.lazy_load_timer.start(100)  # Load after 100ms of no scrolling
    
    def load_visible_icons(self):
        """Load icons only for visible buttons"""
        if not self.current_buttons:
            return
        
        # Get scroll area viewport
        viewport = self.icon_scroll_area.viewport()
        scroll_area_rect = viewport.rect()
        
        # Get scroll position
        scroll_value = self.icon_scroll_area.verticalScrollBar().value()
        
        loaded_count = 0
        
        for button in self.current_buttons:
            if button.is_loaded:
                continue
            
            # Check if button is visible
            button_pos = button.mapTo(self.icon_grid_widget, button.rect().topLeft())
            button_rect = QRect(button_pos, button.size())
            
            # Add scroll offset
            visible_rect = QRect(0, scroll_value, scroll_area_rect.width(), scroll_area_rect.height())
            
            # Load if visible (with some buffer)
            buffer = 200  # Load icons 200px outside visible area
            expanded_visible = visible_rect.adjusted(0, -buffer, 0, buffer)
            
            if expanded_visible.intersects(button_rect):
                button.load_icon_if_needed()
                loaded_count += 1
                
                # Process events to keep UI responsive
                if loaded_count % 5 == 0:
                    QApplication.processEvents()
    
    def clear_icon_grid(self):
        """Clear icon grid"""
        # Clear layout
        for i in reversed(range(self.icon_grid_layout.count())):
            item = self.icon_grid_layout.itemAt(i)
            if item:
                widget = item.widget()
                if widget:
                    widget.deleteLater()
        
        # Clear button references
        self.current_buttons.clear()
    
    def filter_icons(self, search_text):
        """Filter icons"""
        if not search_text.strip():
            current_item = self.pack_list.currentItem()
            if current_item:
                self.on_pack_selected(current_item)
            return
        
        search_text = search_text.lower()
        
        if not self.current_pack_icons:
            return
        
        # Filter icons
        filtered_icons = []
        for icon in self.current_pack_icons:
            searchable = f"{icon.get('name', '')} {icon.get('path', '')} {' '.join(icon.get('tags', []))}".lower()
            
            if search_text in searchable:
                filtered_icons.append(icon)
        
        self.display_icons_ultra_fast(filtered_icons)
    
    def select_icon(self, icon_path, icon_name):
        """Handle icon selection"""
        self.icon_selected.emit(icon_path)
        self.accept()
    
    def showEvent(self, event):
        """Load visible icons when dialog is shown"""
        super().showEvent(event)
        # Load initial visible icons after dialog is fully shown
        QTimer.singleShot(50, self.load_visible_icons)
    
    def resizeEvent(self, event):
        """Load visible icons when dialog is resized"""
        super().resizeEvent(event)
        if hasattr(self, 'current_buttons') and self.current_buttons:
            QTimer.singleShot(100, self.load_visible_icons)
