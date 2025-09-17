from PyQt6.QtWidgets import QWidget, QGridLayout, QPushButton, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal, QSize, QTimer
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QPainterPath
from core.config import Config
from core.plugin_manager import execute_plugin_action
import json

class StreamDeckButton(QPushButton):
    """Individual Stream Deck button widget with drag-drop support and action execution"""

    # Signals
    right_clicked = pyqtSignal(int, int)  # row, col
    button_selected = pyqtSignal(int, int)  # row, col
    action_dropped = pyqtSignal(int, int, dict)  # row, col, action_data
    action_executed = pyqtSignal(int, int, str, bool)  # row, col, action_uuid, success
    navigation_clicked = pyqtSignal(str)  # nav_type: "next" or "back"

    def __init__(self, row: int, col: int, size: int = 72):
        super().__init__()
        self.row = row
        self.col = col
        self.button_size = size

        # Button state
        self.action_id = None
        self.action_uuid = None
        self.button_title = ""
        self.icon_path = ""
        self.settings = {}
        self.is_selected = False
        self.is_navigation_button = False
        self.nav_type = None
        self.is_clicking = False  # Prevent double clicks

        self.setup_button()

    def setup_button(self):
        """Setup button properties matching Figma design exactly"""
        self.setFixedSize(QSize(self.button_size, self.button_size))

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: #222222;
                border: 3px solid #474747;
                border-radius: 15px;
                color: #FFFFFF;
                font-family: Arial, sans-serif;
                font-size: 12px;
                font-weight: 500;
                text-align: center;
                padding: 0px;
                margin: 0px;
            }}
            QPushButton:hover {{
                background-color: #2A2A2A;
                border-color: #5A5A5A;
            }}
            QPushButton:pressed {{
                background-color: #1A1A1A;
                border-color: #3A3A3A;
            }}
            QPushButton:focus {{
                outline: none;
                border-color: #0078D4;
            }}
        """)

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAcceptDrops(True)

    def set_selected(self, selected: bool):
        """Set button selection state - NAVIGATION BUTTONS CANNOT BE SELECTED"""
        # Navigation buttons should never be selectable for PI configuration
        if self.is_navigation_button:
            return
            
        self.is_selected = selected
        if selected:
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: #222222;
                    border: 3px solid #0078D4;
                    border-radius: 15px;
                    color: #FFFFFF;
                    font-family: Arial, sans-serif;
                    font-size: 12px;
                    font-weight: 500;
                    text-align: center;
                    padding: 0px;
                    margin: 0px;
                }}
                QPushButton:hover {{
                    background-color: #2A2A2A;
                    border-color: #0084E8;
                }}
            """)
        else:
            self.setup_button()

    def create_centered_rounded_pixmap(self, pixmap, target_size):
        """Create a perfectly centered rounded pixmap that fits the button"""
        if pixmap.isNull():
            return pixmap

        result_pixmap = QPixmap(target_size, target_size)
        result_pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(result_pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        # Create rounded rect path
        path = QPainterPath()
        radius = 12
        path.addRoundedRect(0, 0, target_size, target_size, radius, radius)
        painter.setClipPath(path)

        # Scale and center the image
        original_size = min(pixmap.width(), pixmap.height())
        scale_factor = target_size / original_size if original_size > target_size else 1.0

        scaled_width = int(pixmap.width() * scale_factor)
        scaled_height = int(pixmap.height() * scale_factor)
        scaled_pixmap = pixmap.scaled(
            scaled_width, scaled_height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )

        x = (target_size - scaled_pixmap.width()) // 2
        y = (target_size - scaled_pixmap.height()) // 2

        painter.drawPixmap(x, y, scaled_pixmap)
        painter.end()

        return result_pixmap

    def update_button_data(self, button_data):
        """Update button with new data"""
        if not button_data:
            self.clear_button()
            return

        self.action_id = button_data.get("action_id")
        self.action_uuid = button_data.get("action_uuid")
        self.button_title = button_data.get("title", "")
        self.icon_path = button_data.get("icon", "")
        self.settings = button_data.get("settings", {})
        
        # Check if this is a navigation button
        if self.action_uuid and "navigation" in self.action_uuid:
            self.is_navigation_button = True
            if "next" in self.action_uuid:
                self.nav_type = "next"
            elif "previous" in self.action_uuid:
                self.nav_type = "back"
            print(f"Navigation button configured: {self.nav_type} at ({self.row}, {self.col})")
        else:
            self.is_navigation_button = False
            self.nav_type = None

        self.update_display()

    def clear_button(self):
        """Clear button data"""
        self.action_id = None
        self.action_uuid = None
        self.button_title = ""
        self.icon_path = ""
        self.settings = {}
        self.is_navigation_button = False
        self.nav_type = None
        self.setText("")
        self.setIcon(QIcon())

    def update_display(self):
        """Update button visual display with properly centered images"""
        self.setIcon(QIcon())

        if self.icon_path:
            try:
                original_pixmap = QPixmap(self.icon_path)
                if not original_pixmap.isNull():
                    if self.button_title:
                        icon_size = self.button_size - 30
                        centered_pixmap = self.create_centered_rounded_pixmap(original_pixmap, icon_size)
                        self.setIcon(QIcon(centered_pixmap))
                        self.setIconSize(QSize(icon_size, icon_size))
                    else:
                        icon_size = self.button_size - 8
                        centered_pixmap = self.create_centered_rounded_pixmap(original_pixmap, icon_size)
                        self.setIcon(QIcon(centered_pixmap))
                        self.setIconSize(QSize(icon_size, icon_size))
                else:
                    self.setIcon(QIcon())
            except Exception as e:
                print(f"Error loading button icon {self.icon_path}: {e}")
                self.setIcon(QIcon())
        else:
            self.setIcon(QIcon())

        # Text logic: Navigation buttons never show text, only icons
        if self.is_navigation_button:
            self.setText("")
        elif self.button_title:
            words = self.button_title.split()
            if len(words) > 2:
                mid = len(words) // 2
                line1 = " ".join(words[:mid])
                line2 = " ".join(words[mid:])
                self.setText(f"{line1}\n{line2}")
            else:
                self.setText(self.button_title)
        else:
            self.setText("")

    def execute_navigation_action(self):
        """Execute navigation action with proper debouncing"""
        if self.is_clicking or not self.is_navigation_button or not self.nav_type:
            return False
            
        print(f"Executing navigation: {self.nav_type} at ({self.row}, {self.col})")
        
        # Prevent double clicks
        self.is_clicking = True
        
        # Show visual feedback
        self.flash_success()
        
        # Emit navigation signal
        self.navigation_clicked.emit(self.nav_type)
        
        # Reset click state after a short delay
        QTimer.singleShot(300, lambda: setattr(self, 'is_clicking', False))
        
        return True

    def execute_action(self):
        """Execute the button's assigned action"""
        if not self.action_uuid:
            print(f"No action assigned to button ({self.row}, {self.col})")
            return False

        # Handle navigation buttons specially - NO PI INVOLVEMENT
        if self.is_navigation_button:
            return self.execute_navigation_action()

        # Regular buttons use plugin manager
        if self.is_clicking:
            return False
            
        self.is_clicking = True
        
        button_data = {
            "row": self.row,
            "col": self.col,
            "title": self.button_title,
            "icon": self.icon_path
        }

        success = execute_plugin_action(self.action_uuid, self.settings, button_data)

        if success:
            self.flash_success()
        else:
            self.flash_error()

        self.action_executed.emit(self.row, self.col, self.action_uuid, success)
        
        # Reset click state
        QTimer.singleShot(300, lambda: setattr(self, 'is_clicking', False))
        
        return success

    def flash_success(self):
        """Flash green for successful action execution"""
        original_style = self.styleSheet()

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: #2A4A2A;
                border: 3px solid #4CAF50;
                border-radius: 15px;
                color: #FFFFFF;
                font-family: Arial, sans-serif;
                font-size: 12px;
                font-weight: 500;
                text-align: center;
                padding: 0px;
                margin: 0px;
            }}
        """)

        QTimer.singleShot(200, lambda: self.setStyleSheet(original_style))

    def flash_error(self):
        """Flash red for failed action execution"""
        original_style = self.styleSheet()

        self.setStyleSheet(f"""
            QPushButton {{
                background-color: #4A2A2A;
                border: 3px solid #F44336;
                border-radius: 15px;
                color: #FFFFFF;
                font-family: Arial, sans-serif;
                font-size: 12px;
                font-weight: 500;
                text-align: center;
                padding: 0px;
                margin: 0px;
            }}
        """)

        QTimer.singleShot(200, lambda: self.setStyleSheet(original_style))

    def mousePressEvent(self, event):
        """Handle mouse press events - SIMPLIFIED NAVIGATION HANDLING"""
        if event.button() == Qt.MouseButton.LeftButton:
            if self.action_uuid:
                # Execute action directly - no selection logic for navigation buttons
                if self.is_navigation_button:
                    print(f"Navigation button pressed: {self.nav_type}")
                    self.execute_navigation_action()
                else:
                    # Regular button logic
                    if not self.is_selected:
                        self.execute_action()
                    else:
                        self.button_selected.emit(self.row, self.col)
            else:
                # No action, just select if not navigation button
                if not self.is_navigation_button:
                    self.button_selected.emit(self.row, self.col)
                    
        elif event.button() == Qt.MouseButton.RightButton:
            # Navigation buttons don't respond to right-click
            if not self.is_navigation_button:
                self.right_clicked.emit(self.row, self.col)
        
        super().mousePressEvent(event)

    def dragEnterEvent(self, event):
        """Handle drag enter event - NAVIGATION BUTTONS DON'T ACCEPT DROPS"""
        # Navigation buttons should not accept any drops
        if self.is_navigation_button:
            event.ignore()
            return
            
        if event.mimeData().hasFormat("application/x-streamdeck-action"):
            event.acceptProposedAction()
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: #2A4A2A;
                    border: 3px solid #4A8A4A;
                    border-radius: 15px;
                    color: #FFFFFF;
                    font-family: Arial, sans-serif;
                    font-size: 12px;
                    font-weight: 500;
                    text-align: center;
                    padding: 0px;
                    margin: 0px;
                }}
            """)
        else:
            event.ignore()

    def dragLeaveEvent(self, event):
        """Handle drag leave event"""
        if self.is_selected:
            self.set_selected(True)
        else:
            self.setup_button()

    def dropEvent(self, event):
        """Handle drop event - NAVIGATION BUTTONS DON'T ACCEPT DROPS"""
        # Navigation buttons should not accept any drops
        if self.is_navigation_button:
            event.ignore()
            return
            
        if event.mimeData().hasFormat("application/x-streamdeck-action"):
            action_data = json.loads(event.mimeData().data("application/x-streamdeck-action").data().decode())

            button_data = {
                "action_id": action_data['name'].lower().replace(' ', '_'),
                "action_uuid": action_data['uuid'],
                "title": "",
                "icon": action_data.get('button_image', action_data.get('icon', '')),
                "settings": {}
            }

            self.update_button_data(button_data)
            self.action_dropped.emit(self.row, self.col, action_data)
            event.acceptProposedAction()
        else:
            event.ignore()

        if self.is_selected:
            self.set_selected(True)
        else:
            self.setup_button()

class ButtonGrid(QWidget):
    """Button grid widget with exact 550x350px dimensions and drag-drop support"""

    # Signals
    button_clicked = pyqtSignal(int, int)
    button_right_clicked = pyqtSignal(int, int)
    button_selected = pyqtSignal(int, int)
    action_assigned = pyqtSignal(int, int, dict)
    action_executed = pyqtSignal(int, int, str, bool)
    navigation_requested = pyqtSignal(str)  # "next" or "back"

    def __init__(self, rows: int = 4, cols: int = 6, button_size: int = 72):
        super().__init__()
        self.rows = rows
        self.cols = cols
        self.button_size = button_size

        self.buttons = []
        self.selected_button = None
        self.setup_ui()
        self.create_buttons()

    def setup_ui(self):
        """Setup UI layout with exact 550x350px grid area"""
        self.setFixedSize(550, 350)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(15)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)

        grid_container = QWidget()
        grid_container.setLayout(self.grid_layout)
        grid_container.setStyleSheet("""
            QWidget {
                background: transparent;
            }
        """)

        center_layout = QHBoxLayout()
        center_layout.addStretch()
        center_layout.addWidget(grid_container)
        center_layout.addStretch()

        layout.addStretch()
        layout.addLayout(center_layout)
        layout.addStretch()

    def create_buttons(self):
        """Create button grid with exact spacing"""
        self.buttons = []
        for row in range(self.rows):
            button_row = []
            for col in range(self.cols):
                button = StreamDeckButton(row, col, self.button_size)

                # Connect signals - DIRECT CONNECTION FOR NAVIGATION
                button.clicked.connect(lambda checked, r=row, c=col: self.on_button_clicked(r, c))
                button.right_clicked.connect(self.button_right_clicked)
                button.button_selected.connect(self.button_selected)
                button.action_dropped.connect(self.on_action_dropped)
                button.action_executed.connect(self.action_executed)
                
                # Direct connection for navigation - NO INTERMEDIARY
                button.navigation_clicked.connect(self.navigation_requested.emit)

                self.grid_layout.addWidget(button, row, col)
                button_row.append(button)
            self.buttons.append(button_row)

    def on_button_clicked(self, row: int, col: int):
        """Handle button click - NAVIGATION BUTTONS DON'T TRIGGER SELECTION"""
        button = self.get_button(row, col)
        
        # Navigation buttons should not be selectable
        if button and button.is_navigation_button:
            return
            
        self.set_selected_button(row, col)
        self.button_clicked.emit(row, col)

    def on_action_dropped(self, row: int, col: int, action_data: dict):
        """Handle action drop on button"""
        self.action_assigned.emit(row, col, action_data)

    def set_selected_button(self, row: int, col: int):
        """Set the selected button - SKIP NAVIGATION BUTTONS"""
        button = self.get_button(row, col)
        
        # Navigation buttons cannot be selected
        if button and button.is_navigation_button:
            return
            
        if self.selected_button:
            prev_row, prev_col = self.selected_button
            prev_button = self.buttons[prev_row][prev_col]
            if prev_button and not prev_button.is_navigation_button:
                prev_button.set_selected(False)

        self.selected_button = (row, col)
        if button:
            button.set_selected(True)

    def clear_selection(self):
        """Clear button selection"""
        if self.selected_button:
            row, col = self.selected_button
            button = self.buttons[row][col]
            if button and not button.is_navigation_button:
                button.set_selected(False)
            self.selected_button = None

    def get_button(self, row: int, col: int):
        """Get button at specific position"""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.buttons[row][col]
        return None

    def update_button(self, row: int, col: int, button_data):
        """Update specific button"""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            self.buttons[row][col].update_button_data(button_data)

    def clear_all_buttons(self):
        """Clear all buttons in the grid"""
        for row in range(self.rows):
            for col in range(self.cols):
                self.buttons[row][col].clear_button()
                self.buttons[row][col].update_display()
