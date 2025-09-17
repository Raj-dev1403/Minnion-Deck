import json
import os
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QScrollArea, QLabel, QHBoxLayout, QFrame
from PyQt6.QtCore import Qt, pyqtSignal, QMimeData
from PyQt6.QtGui import QPixmap, QIcon, QDrag

def load_icon_config(path="action_menu_icons.json"):
    """Load action menu icon configuration"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "arrows": {
                "right": "icons/action_menu/arrow_right.png",
                "down": "icons/action_menu/arrow_down.png"
            },
            "search": "icons/action_menu/search.png",
            "fallback": {
                "arrow_right": "▶",
                "arrow_down": "▼", 
                "search": "🔍"
            }
        }

ICON_CONFIG = load_icon_config()

class PluginLoader:
    """Load plugins from the plugins directory"""
    
    @staticmethod
    def load_plugins():
        """Load all plugins from plugins directory"""
        plugins = []
        plugins_dir = "plugins"
        
        if not os.path.exists(plugins_dir):
            return []
        
        for plugin_folder in os.listdir(plugins_dir):
            if plugin_folder.endswith('.minniondeck.plugin'):
                plugin_path = os.path.join(plugins_dir, plugin_folder)
                manifest_path = os.path.join(plugin_path, 'manifest.json')
                
                if os.path.exists(manifest_path):
                    try:
                        with open(manifest_path, 'r', encoding='utf-8') as f:
                            manifest = json.load(f)
                            
                        plugin_data = {
                            'name': manifest.get('Name', plugin_folder),
                            'uuid': manifest.get('UUID', ''),
                            'description': manifest.get('Description', ''),
                            'category': manifest.get('Category', 'Uncategorized'),
                            'icon': PluginLoader._resolve_icon_path(plugin_path, manifest.get('CategoryIcon', 'imgs/system_icon')),
                            'actions': []
                        }
                        
                        for action in manifest.get('Actions', []):
                            action_icon_path = action.get('Icon', 'imgs/actions/default')
                            resolved_icon_path = PluginLoader._resolve_icon_path(plugin_path, action_icon_path)
                            
                            button_image_path = ""
                            states = action.get('States', [])
                            if states and len(states) > 0:
                                button_image_path = states[0].get('Image', '')
                            
                            resolved_button_image_path = PluginLoader._resolve_icon_path(plugin_path, button_image_path) if button_image_path else resolved_icon_path
                            
                            action_data = {
                                'name': action.get('Name', ''),
                                'uuid': action.get('UUID', ''),
                                'tooltip': action.get('Tooltip', ''),
                                'icon': resolved_icon_path,
                                'button_image': resolved_button_image_path,
                                'plugin_path': plugin_path
                            }
                            plugin_data['actions'].append(action_data)
                        
                        plugins.append(plugin_data)
                        
                    except Exception as e:
                        print(f"Error loading plugin {plugin_folder}: {e}")
        
        return plugins
    
    @staticmethod
    def _resolve_icon_path(plugin_path, icon_path):
        """Resolve icon path from manifest to actual file path"""
        if not icon_path:
            return ""
        
        # Try the exact path as specified in manifest
        full_path = os.path.join(plugin_path, icon_path)
        if os.path.exists(full_path):
            return full_path
        
        # Try with .png extension
        if not icon_path.endswith(('.png', '.svg', '.jpg', '.jpeg')):
            png_path = os.path.join(plugin_path, icon_path + '.png')
            if os.path.exists(png_path):
                return png_path
        
        # Try with .svg extension
        if not icon_path.endswith(('.png', '.svg', '.jpg', '.jpeg')):
            svg_path = os.path.join(plugin_path, icon_path + '.svg')
            if os.path.exists(svg_path):
                return svg_path
        
        # Try alternate paths for icon/ directory
        if 'icon/' in icon_path:
            filename = os.path.basename(icon_path)
            name_without_ext = os.path.splitext(filename)[0]
            
            alt_path1 = os.path.join(plugin_path, 'imgs', name_without_ext + '.png')
            if os.path.exists(alt_path1):
                return alt_path1
            
            alt_path2 = os.path.join(plugin_path, 'imgs', name_without_ext + '.svg')
            if os.path.exists(alt_path2):
                return alt_path2
        
        return full_path

class ActionRow(QWidget):
    """Individual action row that supports drag and drop"""
    
    action_dragged = pyqtSignal(dict)
    
    def __init__(self, action_data):
        super().__init__()
        self.action_data = action_data
        self.setFixedHeight(35)
        self.setup_ui()
        
    def setup_ui(self):
        """Setup action row UI with HD icon rendering"""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(28, 0, 10, 0)
        
        # Action icon
        icon_loaded = False
        if self.action_data['icon'] and os.path.exists(self.action_data['icon']):
            icon_label = QLabel()
            pixmap = QPixmap(self.action_data['icon'])
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    19, 19, 
                    Qt.AspectRatioMode.KeepAspectRatio, 
                    Qt.TransformationMode.SmoothTransformation
                )
                icon_label.setPixmap(scaled_pixmap)
                icon_loaded = True
            
            icon_label.setFixedWidth(22)
            icon_label.setScaledContents(False)
            layout.addWidget(icon_label)
        
        if not icon_loaded:
            placeholder_label = QLabel("📁")
            placeholder_label.setFixedWidth(22)
            placeholder_label.setStyleSheet("color: #888888; font-size: 16px;")
            placeholder_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(placeholder_label)
        
        # Action name
        name_label = QLabel(self.action_data['name'])
        name_label.setStyleSheet("font: 14px; color: #f4f4f4;")
        layout.addWidget(name_label)
        layout.addStretch()
        
        self.setAcceptDrops(False)
        
    def mousePressEvent(self, event):
        """Handle mouse press for drag initiation"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_start_position = event.pos()
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        """Handle mouse move for drag and drop"""
        if not (event.buttons() & Qt.MouseButton.LeftButton):
            return
        
        if not hasattr(self, 'drag_start_position'):
            return
        
        if ((event.pos() - self.drag_start_position).manhattanLength() < 
            QWidget().style().pixelMetric(QWidget().style().PixelMetric.PM_DefaultFrameWidth)):
            return
        
        # Start drag operation
        drag = QDrag(self)
        mime_data = QMimeData()
        
        action_json = json.dumps(self.action_data)
        mime_data.setText(action_json)
        mime_data.setData("application/x-streamdeck-action", action_json.encode())
        
        drag.setMimeData(mime_data)
        
        # Set drag pixmap
        drag_image_path = self.action_data.get('button_image') or self.action_data['icon']
        if drag_image_path and os.path.exists(drag_image_path):
            pixmap = QPixmap(drag_image_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    32, 32, 
                    Qt.AspectRatioMode.KeepAspectRatio, 
                    Qt.TransformationMode.SmoothTransformation
                )
                drag.setPixmap(scaled_pixmap)
                drag.setHotSpot(scaled_pixmap.rect().center())
        
        drop_action = drag.exec(Qt.DropAction.CopyAction)
        self.action_dragged.emit(self.action_data)

class ArrowIcon(QLabel):
    """Custom arrow icon widget"""
    
    def __init__(self, expanded=True):
        super().__init__()
        self.expanded = expanded
        self.update_icon()

    def set_expanded(self, state):
        self.expanded = state
        self.update_icon()

    def update_icon(self):
        """Update arrow icon based on state"""
        icon_path = ICON_CONFIG["arrows"]["down" if self.expanded else "right"]
        
        if os.path.exists(icon_path):
            pixmap = QPixmap(icon_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    20, 20, 
                    Qt.AspectRatioMode.KeepAspectRatio, 
                    Qt.TransformationMode.SmoothTransformation
                )
                self.setPixmap(scaled_pixmap)
                self.setText("")
                self.setFixedSize(20, 20)
                self.setScaledContents(False)
                return
        
        # Fallback to text arrows
        self.setPixmap(QPixmap())
        self.setText(ICON_CONFIG["fallback"]["arrow_down"] if self.expanded else ICON_CONFIG["fallback"]["arrow_right"])
        self.setStyleSheet("color: #CCCCCC; font-size: 16px;")
        self.setFixedSize(20, 20)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

class CategoryWidget(QWidget):
    """Plugin category widget"""
    
    def __init__(self, plugin_data):
        super().__init__()
        self.plugin_data = plugin_data
        self.expanded = False
        self.setup_ui()

    def setup_ui(self):
        """Setup category UI"""
        outer = QVBoxLayout(self)
        outer.setSpacing(0)
        outer.setContentsMargins(0, 0, 0, 0)

        # Header
        header = QHBoxLayout()
        header.setContentsMargins(8, 0, 8, 0)

        self.arrow = ArrowIcon(self.expanded)
        header.addWidget(self.arrow)

        # Category icon
        category_icon_loaded = False
        if self.plugin_data['icon'] and os.path.exists(self.plugin_data['icon']):
            icon_label = QLabel()
            pixmap = QPixmap(self.plugin_data['icon'])
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(
                    21, 21, 
                    Qt.AspectRatioMode.KeepAspectRatio, 
                    Qt.TransformationMode.SmoothTransformation
                )
                icon_label.setPixmap(scaled_pixmap)
                category_icon_loaded = True
            
            icon_label.setFixedWidth(28)
            icon_label.setScaledContents(False)
            header.addWidget(icon_label)
        
        if not category_icon_loaded:
            placeholder_label = QLabel("⚙️")
            placeholder_label.setFixedWidth(28)
            placeholder_label.setStyleSheet("color: #888888; font-size: 18px;")
            placeholder_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            header.addWidget(placeholder_label)

        # Category title
        title_label = QLabel(self.plugin_data['name'])
        title_label.setStyleSheet("font-weight: 600; font-size: 15px; color: #EEEEEE;")
        header.addWidget(title_label)
        header.addStretch()

        header_widget = QWidget()
        header_widget.setFixedHeight(35)
        header_widget.setLayout(header)
        header_widget.setStyleSheet("""
            QWidget { background: #242424; }
            QWidget:hover { background: #262626; }
        """)
        header_widget.mousePressEvent = self.toggle

        outer.addWidget(header_widget)

        # Actions List
        self.actions_frame = QFrame()
        self.actions_layout = QVBoxLayout(self.actions_frame)
        self.actions_layout.setSpacing(0)
        self.actions_frame.setVisible(self.expanded)

        # Add actions
        for action_data in self.plugin_data['actions']:
            action_row = ActionRow(action_data)
            self.actions_layout.addWidget(action_row)

        outer.addWidget(self.actions_frame)

    def toggle(self, _):
        """Toggle category expansion"""
        self.expanded = not self.expanded
        self.arrow.set_expanded(self.expanded)
        self.actions_frame.setVisible(self.expanded)

class ActionMenu(QWidget):
    """Action menu with plugin support and drag-drop"""
    
    action_dragged = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
        self.load_plugins()

    def setup_ui(self):
        """Setup action menu UI"""
        self.setFixedWidth(252)
        self.setStyleSheet("background: #292929; border-right: 1px solid #222;")

        vbox = QVBoxLayout(self)
        vbox.setContentsMargins(0, 0, 0, 0)
        vbox.setSpacing(7)

        # Search bar
        search_container = QWidget()
        search_container.setFixedSize(225, 25)
        search_container.setStyleSheet("""
            QWidget {
                background: #3B3B3B;
                border: none;
                border-radius: 5px;
            }
        """)

        search_layout = QHBoxLayout(search_container)
        search_layout.setContentsMargins(8, 0, 8, 0)
        search_layout.setSpacing(8)

        # Search icon
        search_icon = QLabel()
        search_icon_path = ICON_CONFIG["search"]
        
        if os.path.exists(search_icon_path):
            search_pixmap = QPixmap(search_icon_path)
            if not search_pixmap.isNull():
                scaled_pixmap = search_pixmap.scaled(
                    16, 16, 
                    Qt.AspectRatioMode.KeepAspectRatio, 
                    Qt.TransformationMode.SmoothTransformation
                )
                search_icon.setPixmap(scaled_pixmap)
                search_icon.setText("")
                search_icon.setScaledContents(False)
            else:
                search_icon.setText(ICON_CONFIG["fallback"]["search"])
                search_icon.setStyleSheet("color: #CCCCCC; font-size: 14px;")
        else:
            search_icon.setText(ICON_CONFIG["fallback"]["search"])
            search_icon.setStyleSheet("color: #CCCCCC; font-size: 14px;")
        
        search_icon.setFixedSize(16, 16)
        search_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        search_layout.addWidget(search_icon)

        # Search input
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search")
        self.search_input.setStyleSheet("""
            QLineEdit {
                background: transparent;
                border: none;
                color: #FFFFFF;
                font-family: Arial, sans-serif;
                font-size: 12px;
                padding: 0px;
            }
            QLineEdit::placeholder {
                color: #888888;
            }
        """)
        search_layout.addWidget(self.search_input)

        vbox.addWidget(search_container)

        # Scroll area for categories
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none; background: #292929;")
        vbox.addWidget(scroll, 1)

        self.sidebar = QWidget()
        self.categories_layout = QVBoxLayout(self.sidebar)
        self.categories_layout.setSpacing(0)
        self.categories_layout.setContentsMargins(0, 0, 0, 0)

        scroll.setWidget(self.sidebar)
        self.search_input.textChanged.connect(self.perform_search)

    def load_plugins(self):
        """Load plugins and create categories"""
        plugins = PluginLoader.load_plugins()
        self.category_widgets = []

        for plugin_data in plugins:
            if plugin_data['actions']:
                category_widget = CategoryWidget(plugin_data)
                self.category_widgets.append(category_widget)
                self.categories_layout.addWidget(category_widget)

        self.categories_layout.addStretch()

        if not plugins:
            no_plugins_label = QLabel("No plugins found\nMake sure plugins are in the 'plugins/' directory")
            no_plugins_label.setStyleSheet("color: #888888; font-size: 14px; padding: 20px;")
            no_plugins_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.categories_layout.addWidget(no_plugins_label)

    def perform_search(self, text):
        """Filter actions based on search text"""
        text = text.lower().strip()
        
        for category_widget in self.category_widgets:
            category_visible = False
            
            if not text or text in category_widget.plugin_data['name'].lower():
                category_visible = True
                for i in range(category_widget.actions_layout.count()):
                    item = category_widget.actions_layout.itemAt(i)
                    if item and item.widget():
                        item.widget().setVisible(True)
            else:
                for i in range(category_widget.actions_layout.count()):
                    item = category_widget.actions_layout.itemAt(i)
                    if item and item.widget():
                        action_row = item.widget()
                        if hasattr(action_row, 'action_data'):
                            action_name = action_row.action_data['name'].lower()
                            if text in action_name:
                                action_row.setVisible(True)
                                category_visible = True
                            else:
                                action_row.setVisible(False)
            
            category_widget.setVisible(category_visible)
