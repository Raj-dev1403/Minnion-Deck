from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout
from PyQt6.QtCore import Qt
from core.config import Config
from ui.button_grid import ButtonGrid
from ui.action_menu import ActionMenu
from ui.page_controls import PageControls
from ui.property_inspector import PropertyInspector

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(Config.APP_WIDTH, Config.APP_HEIGHT)
        self.setStyleSheet(f"background: {Config.APP_BG};")
        self.setWindowTitle("Stream Deck V5")
        
        # Create components
        self.button_grid = ButtonGrid()
        self.page_controls = PageControls()
        self.property_inspector = PropertyInspector()
        self.action_menu = ActionMenu()
        
        # Setup layout
        self.setup_layout()
        
        # Connect signals
        self.setup_connections()
    
    def setup_layout(self):
        """Setup the main layout with exact 598x750 left area"""
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Left side container: exactly 598x750
        left_container = QWidget()
        left_container.setFixedSize(598, 750)
        left_container.setStyleSheet(f"background: {Config.APP_BG};")
        
        # Add components as children of left_container for absolute positioning
        self.button_grid.setParent(left_container)
        self.page_controls.setParent(left_container) 
        self.property_inspector.setParent(left_container)
        
        # Position components in left container
        # Button grid: w=550, h=350 at top
        self.button_grid.move(24, 50) # Centered horizontally in 598px container
        
        # Page controls: below button grid
        self.page_controls.move(254, 420) # Centered below button grid
        
        # Property Inspector: w=597, h=247 from bottom of app
        pi_y = 750 - 247 - 10 # 10px margin from bottom
        self.property_inspector.move(0, pi_y) # Left aligned, bottom positioned
        
        # Show all components
        self.button_grid.show()
        self.page_controls.show()
        self.property_inspector.show()
        
        main_layout.addWidget(left_container)
        main_layout.addWidget(self.action_menu)
    
    def setup_connections(self):
        """Setup signal connections between components - FIXED SIGNALS"""
        try:
            # Button grid to property inspector - CHECK SIGNAL NAMES
            if hasattr(self.button_grid, 'button_selected'):
                self.button_grid.button_selected.connect(self.on_button_selected)
            elif hasattr(self.button_grid, 'button_clicked'):
                self.button_grid.button_clicked.connect(self.on_button_selected)
            
            if hasattr(self.button_grid, 'button_right_clicked'):
                self.button_grid.button_right_clicked.connect(self.on_button_right_clicked)
                
            if hasattr(self.button_grid, 'action_assigned'):
                self.button_grid.action_assigned.connect(self.on_action_assigned)
                
            if hasattr(self.button_grid, 'action_executed'):
                self.button_grid.action_executed.connect(self.on_action_executed)
            
            # Property inspector signals
            if hasattr(self.property_inspector, 'setting_changed'):
                self.property_inspector.setting_changed.connect(self.on_setting_changed)
                
            if hasattr(self.property_inspector, 'button_deleted'):
                self.property_inspector.button_deleted.connect(self.on_button_deleted)
                
            if hasattr(self.property_inspector, 'icon_changed'):
                self.property_inspector.icon_changed.connect(self.on_icon_changed)
            
            # Page controls
            if hasattr(self.page_controls, 'page_changed'):
                self.page_controls.page_changed.connect(self.on_page_changed)
                
        except Exception as e:
            print(f"Warning: Some signal connections failed: {e}")
    
    def on_button_selected(self, row, col):
        """Handle button selection"""
        button = None
        try:
            if hasattr(self.button_grid, 'get_button'):
                button = self.button_grid.get_button(row, col)
            else:
                # Alternative method to get button data
                button_data = {
                    "action_id": "",
                    "action_uuid": "", 
                    "title": "",
                    "icon": "",
                    "settings": {}
                }
                self.property_inspector.load_button_data(button_data)
                return
        except Exception as e:
            print(f"Error getting button: {e}")
            
        if button:
            # Get button data
            try:
                button_data = {
                    "action_id": getattr(button, 'action_id', ''),
                    "action_uuid": getattr(button, 'action_uuid', ''),
                    "title": getattr(button, 'button_title', '') or "",
                    "icon": getattr(button, 'icon_path', '') or "",
                    "settings": getattr(button, 'settings', {}) or {}
                }
                self.property_inspector.load_button_data(button_data)
            except Exception as e:
                print(f"Error processing button data: {e}")
                self.property_inspector.load_button_data(None)
        else:
            self.property_inspector.load_button_data(None)
    
    def on_action_assigned(self, row, col, action_data):
        """Handle action assignment to button"""
        print(f"Action '{action_data.get('name', 'Unknown')}' assigned to button ({row}, {col})")
        
        # Update property inspector
        button = None
        try:
            if hasattr(self.button_grid, 'get_button'):
                button = self.button_grid.get_button(row, col)
        except:
            pass
            
        if button:
            try:
                button_data = {
                    "action_id": action_data.get('name', '').lower().replace(' ', '_'),
                    "action_uuid": action_data.get('uuid', ''),
                    "title": "", # ALWAYS start with empty title
                    "icon": getattr(button, 'icon_path', '') or action_data.get('button_image', action_data.get('icon', '')),
                    "settings": getattr(button, 'settings', {}) or {}
                }
                
                # Auto-select the button that received the action
                if hasattr(self.button_grid, 'set_selected_button'):
                    self.button_grid.set_selected_button(row, col)
                    
                self.property_inspector.load_button_data(button_data)
            except Exception as e:
                print(f"Error handling action assignment: {e}")
    
    def on_action_executed(self, row, col, action_uuid, success):
        """Handle action execution feedback"""
        status = "SUCCESS" if success else "FAILED"
        print(f"Action executed at ({row}, {col}): {action_uuid} - {status}")
    
    def on_button_right_clicked(self, row, col):
        """Handle button right click"""
        print(f"Right clicked button at {row}, {col}")
    
    def on_setting_changed(self, setting_key, value):
        """Handle setting changes from property inspector"""
        try:
            if hasattr(self.button_grid, 'selected_button') and self.button_grid.selected_button:
                row, col = self.button_grid.selected_button
                
                if hasattr(self.button_grid, 'get_button'):
                    button = self.button_grid.get_button(row, col)
                    if button:
                        if setting_key == "title":
                            button.button_title = value
                            print(f"Title updated for button ({row},{col}): '{value}'")
                        else:
                            if not hasattr(button, 'settings') or not button.settings:
                                button.settings = {}
                            button.settings[setting_key] = value
                        
                        # Update display after any change
                        if hasattr(button, 'update_display'):
                            button.update_display()
        except Exception as e:
            print(f"Error handling setting change: {e}")
    
    def on_button_deleted(self):
        """Handle button deletion"""
        try:
            if hasattr(self.button_grid, 'selected_button') and self.button_grid.selected_button:
                row, col = self.button_grid.selected_button
                
                if hasattr(self.button_grid, 'get_button'):
                    button = self.button_grid.get_button(row, col)
                    if button:
                        if hasattr(button, 'clear_button'):
                            button.clear_button()
                        if hasattr(button, 'update_display'):
                            button.update_display()
                        
                if hasattr(self.property_inspector, 'show_default_message'):
                    self.property_inspector.show_default_message()
        except Exception as e:
            print(f"Error handling button deletion: {e}")
    
    def on_icon_changed(self, icon_path):
        """Handle icon changes"""
        try:
            if hasattr(self.button_grid, 'selected_button') and self.button_grid.selected_button:
                row, col = self.button_grid.selected_button
                
                if hasattr(self.button_grid, 'get_button'):
                    button = self.button_grid.get_button(row, col)
                    if button:
                        button.icon_path = icon_path
                        if hasattr(button, 'update_display'):
                            button.update_display()
        except Exception as e:
            print(f"Error handling icon change: {e}")
    
    def on_page_changed(self, page_number):
        """Handle page changes"""
        print(f"Page changed to: {page_number}")
