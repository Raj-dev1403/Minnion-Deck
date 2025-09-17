import json
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QIcon

def load_page_icons_config(path="page_icons.json"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {
            "minus": "icons/page_controls/PageDelete.png",
            "plus": "icons/page_controls/AddPage.png",
            "back": "icons/page_controls/back.png",
            "next": "icons/page_controls/next.png",
            "numbers": {
                "0": "icons/page_controls/0Circle.png",
                "1": "icons/page_controls/1Circle.png",
                "2": "icons/page_controls/2Circle.png",
                "3": "icons/page_controls/3Circle.png",
                "4": "icons/page_controls/4Circle.png",
                "5": "icons/page_controls/5Circle.png",
                "6": "icons/page_controls/6Circle.png",
                "7": "icons/page_controls/7Circle.png",
                "8": "icons/page_controls/8Circle.png",
                "9": "icons/page_controls/9Circle.png",
                "10": "icons/page_controls/10Circle.png"
            }
        }

PAGE_ICON_CONFIG = load_page_icons_config()

class PageButton(QPushButton):
    def __init__(self, icon_path, size=25):
        super().__init__()
        self.setFixedSize(size, size)

        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                border: none;
                border-radius: {size//2}px;
            }}
            QPushButton:hover {{
                background: rgba(255, 255, 255, 0.1);
            }}
            QPushButton:pressed {{
                background: rgba(255, 255, 255, 0.2);
            }}
            QPushButton:disabled {{
                opacity: 0.5;
            }}
        """)

        if icon_path:
            pixmap = QPixmap(icon_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                self.setIcon(QIcon(scaled_pixmap))

class PageNumberDisplay(QLabel):
    def __init__(self, current_page=0, size=25):
        super().__init__()
        self.current_page = current_page
        self.size = size
        self.setFixedSize(size, size)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.setStyleSheet(f"""
            QLabel {{
                background: #FFFFFF;
                color: #000000;
                border: none;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
                font-family: Arial, sans-serif;
            }}
        """)
        self.update_page_display()

    def update_page_display(self):
        page_str = str(self.current_page)
        icon_path = PAGE_ICON_CONFIG["numbers"].get(page_str, "")

        if icon_path:
            pixmap = QPixmap(icon_path)
            if not pixmap.isNull():
                scaled_pixmap = pixmap.scaled(self.size, self.size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                self.setPixmap(scaled_pixmap)
                self.setText("")

                self.setStyleSheet(f"""
                    QLabel {{
                        background: transparent;
                        border: none;
                        border-radius: 4px;
                    }}
                """)
                return

        # Fallback to text if no icon
        self.setPixmap(QPixmap())
        self.setText(page_str)
        self.setStyleSheet(f"""
            QLabel {{
                background: #FFFFFF;
                color: #000000;
                border: none;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
                font-family: Arial, sans-serif;
            }}
        """)

    def set_page(self, page_num):
        if 0 <= page_num <= 10:
            self.current_page = page_num
            self.update_page_display()

class PageControls(QWidget):
    # Signals - FIXED: 5 parameters now
    page_changed = pyqtSignal(int)
    page_added = pyqtSignal(int)  # Emit new page number
    page_removed = pyqtSignal(int)  # Emit removed page number
    navigation_button_needed = pyqtSignal(int, int, int, str, str)  # page, row, col, nav_type, icon_path

    def __init__(self):
        super().__init__()
        self.current_page = 0
        self.max_pages = 10
        self.total_pages = 1  # Start with page 0
        self.setup_ui()

    def setup_ui(self):
        """Setup page controls UI with pill-shaped container"""
        self.move(254, 456)
        self.setFixedHeight(40)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addStretch()

        # Container widget for the pill shape
        container = QWidget()
        container.setFixedSize(86, 25)
        container.setStyleSheet("""
            QWidget {
                background: #222222;
                border: 1px solid #444444;
                border-radius: 12px;
            }
        """)

        container_layout = QHBoxLayout(container)
        container_layout.setContentsMargins(3, 2, 3, 2)
        container_layout.setSpacing(3)

        # Minus button
        self.minus_btn = PageButton(PAGE_ICON_CONFIG["minus"], 21)
        self.minus_btn.clicked.connect(self.previous_page)
        container_layout.addWidget(self.minus_btn)

        # Page number display
        self.page_display = PageNumberDisplay(self.current_page, 21)
        container_layout.addWidget(self.page_display)

        # Plus button
        self.plus_btn = PageButton(PAGE_ICON_CONFIG["plus"], 21)
        self.plus_btn.clicked.connect(self.add_page)
        container_layout.addWidget(self.plus_btn)

        main_layout.addWidget(container)
        main_layout.addStretch()

        self.update_button_states()

    def update_button_states(self):
        """Update button enabled states based on current page"""
        self.minus_btn.setEnabled(self.current_page > 0 or self.total_pages > 1)
        self.plus_btn.setEnabled(self.total_pages < self.max_pages)

    def add_page(self):
        """Add a new page following Stream Deck logic"""
        if self.total_pages >= self.max_pages:
            print(f"Cannot create more than {self.max_pages} pages")
            return

        # Add new page
        self.total_pages += 1
        new_page_num = self.total_pages - 1
        
        print(f"Creating page {new_page_num}, total pages: {self.total_pages}")
        
        # Switch to the new page
        self.current_page = new_page_num
        self.page_display.set_page(self.current_page)
        self.update_button_states()
        
        # Emit signals for navigation button management
        self.manage_navigation_buttons()
        
        # Emit page added signal
        self.page_added.emit(new_page_num)
        self.page_changed.emit(self.current_page)

    def manage_navigation_buttons(self):
        """Manage navigation buttons across all pages following your specifications"""
        
        if self.total_pages <= 1:
            return  # No navigation needed for single page
        
        # YOUR SPECIFIED POSITIONS:
        # Next button: row 4, column 6 (0-indexed: row 3, col 5)
        # Back button: row 4, column 1 (0-indexed: row 3, col 0)
        
        for page in range(self.total_pages):
            if page == 0:
                # First page: only next button if there are more pages
                if self.total_pages > 1:
                    self.navigation_button_needed.emit(
                        page, 3, 5, "next", PAGE_ICON_CONFIG["next"]
                    )
                    
            elif page == self.total_pages - 1:
                # Last page: only back button
                self.navigation_button_needed.emit(
                    page, 3, 0, "back", PAGE_ICON_CONFIG["back"]
                )
                
            else:
                # Middle pages: both back and next buttons
                self.navigation_button_needed.emit(
                    page, 3, 0, "back", PAGE_ICON_CONFIG["back"]
                )
                self.navigation_button_needed.emit(
                    page, 3, 5, "next", PAGE_ICON_CONFIG["next"]
                )

    def previous_page(self):
        """Go to previous page or delete current page if it's the only action"""
        if self.total_pages <= 1:
            return
            
        if self.current_page > 0:
            # Navigate to previous page
            self.current_page -= 1
            self.page_display.set_page(self.current_page)
            self.update_button_states()
            self.page_changed.emit(self.current_page)
        else:
            # On page 0, delete the last page
            if self.total_pages > 1:
                self.delete_page(self.total_pages - 1)

    def delete_page(self, page_num):
        """Delete a specific page"""
        if page_num <= 0 or page_num >= self.total_pages:
            return
            
        print(f"Deleting page {page_num}")
        
        # If we're on the page being deleted, go to previous page
        if self.current_page == page_num:
            self.current_page = max(0, page_num - 1)
        elif self.current_page > page_num:
            # If we're on a page after the deleted one, adjust our page number
            self.current_page -= 1
            
        # Reduce total pages
        self.total_pages -= 1
        
        # Update display
        self.page_display.set_page(self.current_page)
        self.update_button_states()
        
        # Re-manage navigation buttons
        self.manage_navigation_buttons()
        
        # Emit signals
        self.page_removed.emit(page_num)
        self.page_changed.emit(self.current_page)

    def next_page(self):
        """Go to next page"""
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            self.page_display.set_page(self.current_page)
            self.update_button_states()
            self.page_changed.emit(self.current_page)

    def go_to_page(self, page_num):
        """Go to specific page"""
        if 0 <= page_num < self.total_pages:
            self.current_page = page_num
            self.page_display.set_page(self.current_page)
            self.update_button_states()
            self.page_changed.emit(self.current_page)

    def set_current_page(self, page_num):
        """Set current page programmatically"""
        if 0 <= page_num < self.total_pages:
            self.current_page = page_num
            self.page_display.set_page(self.current_page)
            self.update_button_states()
            self.page_changed.emit(self.current_page)

    def get_current_page(self):
        """Get current page number"""
        return self.current_page
        
    def get_total_pages(self):
        """Get total number of pages"""
        return self.total_pages
