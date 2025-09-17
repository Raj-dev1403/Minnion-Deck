"""

Property Inspector Button Preview Component - USING CUSTOM ADD ICON

"""

import os

from PyQt6.QtWidgets import QWidget, QPushButton, QLabel, QDialog

from PyQt6.QtCore import Qt, pyqtSignal, QSize

from PyQt6.QtGui import QPixmap, QIcon, QPainter, QPainterPath

class ButtonPreview(QWidget):

    """Fixed Button Preview - USING CUSTOM ADD.PNG ICON"""

    icon_changed = pyqtSignal(str)

    def __init__(self):

        super().__init__()

        self.button_data = None

        self.has_custom_icon = False

        self.setup_ui()

        # ENSURE ALWAYS VISIBLE

        self.show()

    def create_filled_rounded_pixmap(self, pixmap, target_size):

        """Create a pixmap that FILLS the entire button space"""

        if pixmap.isNull():

            return pixmap

        result_pixmap = QPixmap(target_size, target_size)

        result_pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(result_pixmap)
        
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            # Remove SmoothTransformation - it's not a RenderHint

            # Create rounded rect path - FILL ENTIRE SPACE

            path = QPainterPath()

            radius = 8

            path.addRoundedRect(0, 0, target_size, target_size, radius, radius)

            painter.setClipPath(path)

            # Scale to FILL the entire space (not keeping aspect ratio for full coverage)

            scaled_pixmap = pixmap.scaled(

                target_size, target_size,

                Qt.AspectRatioMode.IgnoreAspectRatio, # FILL ENTIRE SPACE

                Qt.TransformationMode.SmoothTransformation

            )

            # Draw at 0,0 to fill completely

            painter.drawPixmap(0, 0, scaled_pixmap)
            
        finally:
            painter.end()

        return result_pixmap

    def setup_ui(self):

        """Setup button preview - ICON ONLY"""

        self.setFixedSize(153, 195)

        # Main preview button - BIGGER SIZE

        container_size = 72 # Increased size

        container_x = (153 - container_size) // 2

        container_y = (195 - container_size) // 2 - 10

        self.preview_button = QPushButton(self)

        self.preview_button.setFixedSize(container_size, container_size)

        self.preview_button.move(container_x, container_y)

        self.preview_button.setStyleSheet("""

QPushButton {

background-color: #222222;

border: 2px solid #474747;

border-radius: 12px;

color: #FFFFFF;

font-family: Arial, sans-serif;

font-size: 9px;

font-weight: 500;

text-align: center;

padding: 0px;

margin: 0px;

}

QPushButton:hover {

background-color: #2A2A2A;

border-color: #5A5A5A;

}

""")

        # Add icon button - USING YOUR CUSTOM ICON

        plus_size = 16

        plus_x = container_size - plus_size - 4 # Top right corner

        plus_y = 4

        self.add_btn = QPushButton(self)

        self.add_btn.setFixedSize(plus_size, plus_size)

        self.add_btn.move(container_x + plus_x, container_y + plus_y)

        # Load YOUR custom Add.png icon

        self.load_custom_add_icon()

        self.add_btn.setStyleSheet("""

QPushButton {

background: rgba(0, 0, 0, 0.8);

border: 1px solid #888888;

border-radius: 8px;

color: #FFFFFF;

font-size: 11px;

font-weight: bold;

}

QPushButton:hover {

background: rgba(255, 255, 255, 0.3);

border-color: #AAAAAA;

}

""")

        self.add_btn.clicked.connect(self.select_icon)

        self.setStyleSheet("""

ButtonPreview {

background-color: #2B2B2B;

border-right: 1px solid #3E3E3E;

}

""")

        # Show both buttons initially

        self.preview_button.show()

        self.add_btn.show() # ALWAYS SHOW + BUTTON INITIALLY

    def load_custom_add_icon(self):

        """Load YOUR custom Add.png icon"""

        icon_path = r"D:\Projects\MinnionDeck\V5\icons\property_inspector\Add.png"

        try:

            if os.path.exists(icon_path):

                # Load your custom icon

                pixmap = QPixmap(icon_path)

                if not pixmap.isNull():

                    # Scale to fit the button perfectly

                    scaled_pixmap = pixmap.scaled(

                        16, 16,

                        Qt.AspectRatioMode.KeepAspectRatio,

                        Qt.TransformationMode.SmoothTransformation

                    )

                    self.add_btn.setIcon(QIcon(scaled_pixmap))

                    self.add_btn.setIconSize(QSize(16, 16))

                    self.add_btn.setText("") # No text, just icon

                    print(f"Successfully loaded custom Add icon: {icon_path}")

                else:

                    print(f"Failed to load pixmap from: {icon_path}")

                    self.create_fallback_plus_icon()

            else:

                print(f"Add.png icon not found at: {icon_path}")

                self.create_fallback_plus_icon()

        except Exception as e:

            print(f"Error loading custom Add icon: {e}")

            self.create_fallback_plus_icon()

    def create_fallback_plus_icon(self):

        """Create fallback + icon if custom icon fails to load"""

        try:

            from PyQt6.QtGui import QPainter, QColor, QPen

            pixmap = QPixmap(16, 16)

            pixmap.fill(Qt.GlobalColor.transparent)

            painter = QPainter(pixmap)
            
            try:
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)

                # Draw plus sign - WHITE COLOR

                pen = QPen(QColor(255, 255, 255), 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)

                painter.setPen(pen)

                # Horizontal line

                painter.drawLine(4, 8, 12, 8)

                # Vertical line

                painter.drawLine(8, 4, 8, 12)
                
            finally:
                painter.end()

            self.add_btn.setIcon(QIcon(pixmap))

            self.add_btn.setIconSize(QSize(16, 16))

            self.add_btn.setText("")

            print("Using fallback + icon")

        except Exception as e:

            print(f"Error creating fallback plus icon: {e}")

            self.add_btn.setText("+") # Last resort text

    def select_icon(self):

        """Open Custom Icon Selector"""

        try:

            from ui.custom_icon_selector import CustomIconSelector

            # Create custom icon selector

            icon_selector = CustomIconSelector(self)

            icon_selector.icon_selected.connect(self._on_custom_icon_selected)

            # Show the selector

            if icon_selector.exec() == QDialog.DialogCode.Accepted:

                print("Custom icon selector closed with selection")

        except Exception as e:

            print(f"Error opening icon selector: {e}")

    def _on_custom_icon_selected(self, icon_path):

        """Handle icon selection from custom selector"""

        print(f"Custom icon selected: {icon_path}")

        self.icon_changed.emit(icon_path)

        if self.button_data:

            self.button_data["icon"] = icon_path

            self.update_preview(self.button_data)

    def update_preview(self, button_data):

        """Update preview with button data - ICON ONLY, NO TEXT"""

        self.button_data = button_data

        # ALWAYS SHOW THE PREVIEW

        self.show()

        self.preview_button.show()

        if not button_data:

            # NO ACTION ASSIGNED

            self.preview_button.setText("") # NO TEXT

            self.preview_button.setIcon(QIcon())

            self.has_custom_icon = False

            self.add_btn.show() # SHOW + BUTTON

            return

        # NEVER SET TEXT - ONLY ICONS

        self.preview_button.setText("")

        # Update icon

        self.update_preview_image()

        self.update_plus_button_visibility()

    def update_preview_image(self):

        """Update the preview button image - FILL ENTIRE BUTTON"""

        self.preview_button.setIcon(QIcon())

        # Get icon path

        image_path = self.button_data.get("icon", "") if self.button_data else ""

        if image_path and os.path.exists(image_path):

            original_pixmap = QPixmap(image_path)

            if not original_pixmap.isNull():

                # FILL ENTIRE BUTTON (72x72) - NO TEXT SPACE NEEDED

                icon_size = 68 # Almost fill entire button

                filled_pixmap = self.create_filled_rounded_pixmap(original_pixmap, icon_size)

                self.preview_button.setIcon(QIcon(filled_pixmap))

                self.preview_button.setIconSize(QSize(icon_size, icon_size))

                self.has_custom_icon = True

                print(f"Icon loaded and displayed: {image_path}")

            else:

                # No icon available

                self.has_custom_icon = False

                print("No valid icon path available")

    def update_plus_button_visibility(self):

        """Show/hide plus button based on state"""

        # ALWAYS SHOW + BUTTON (user requested this)

        self.add_btn.show()

        self.add_btn.raise_()

        print(f"+ button visibility updated. Has custom icon: {self.has_custom_icon}")
