"""
Icon Paths Configuration
Centralized icon path management
"""

import os

class IconPaths:
    """Centralized icon path management"""
    
    # Base directories
    ICONS_DIR = "icons"
    UI_ICONS_DIR = os.path.join(ICONS_DIR, "ui")
    PI_ICONS_DIR = os.path.join(ICONS_DIR, "property_inspector")
    CUSTOM_ICONS_DIR = os.path.join(ICONS_DIR, "custom")
    
    # Property Inspector Icons
    PI_ADD_ICON = os.path.join(PI_ICONS_DIR, "Add.png")
    PI_DELETE_ICON = os.path.join(PI_ICONS_DIR, "Trash.png")
    
    # UI Icons
    UI_CLOSE_ICON = os.path.join(UI_ICONS_DIR, "close.png")
    UI_SEARCH_ICON = os.path.join(UI_ICONS_DIR, "search.png")
    UI_GRID_ICON = os.path.join(UI_ICONS_DIR, "grid.png")
    UI_ZOOM_IN_ICON = os.path.join(UI_ICONS_DIR, "zoom-in.png")
    UI_ZOOM_OUT_ICON = os.path.join(UI_ICONS_DIR, "zoom-out.png")
    UI_LIBRARY_ICON = os.path.join(UI_ICONS_DIR, "library.png")
    UI_ADD_ICON = os.path.join(UI_ICONS_DIR, "add.png")
    
    @classmethod
    def get_icon_path(cls, icon_name, fallback_paths=None):
        """Get icon path with fallbacks"""
        if fallback_paths is None:
            fallback_paths = []
        
        primary_path = getattr(cls, icon_name.upper(), "")
        all_paths = [primary_path] + fallback_paths
        
        for path in all_paths:
            if path and os.path.exists(path):
                return path
        
        return None
    
    @classmethod
    def ensure_directories(cls):
        """Ensure all icon directories exist"""
        directories = [
            cls.ICONS_DIR,
            cls.UI_ICONS_DIR,
            cls.PI_ICONS_DIR,
            cls.CUSTOM_ICONS_DIR
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
            print(f"Ensured directory exists: {directory}")
    
    @classmethod
    def list_custom_icons(cls):
        """List all custom icons"""
        if not os.path.exists(cls.CUSTOM_ICONS_DIR):
            return []
        
        custom_icons = []
        image_extensions = [".png", ".jpg", ".jpeg", ".svg", ".bmp", ".gif", ".webp"]
        
        for file in os.listdir(cls.CUSTOM_ICONS_DIR):
            if any(file.lower().endswith(ext) for ext in image_extensions):
                full_path = os.path.join(cls.CUSTOM_ICONS_DIR, file)
                custom_icons.append({
                    "path": full_path,
                    "name": os.path.splitext(file)[0].replace('_', ' ').title(),
                    "file": file
                })
        
        return custom_icons
