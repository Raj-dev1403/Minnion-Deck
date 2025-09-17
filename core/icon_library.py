"""
Icon Library Manager for Stream Deck V5
Handles loading and managing icon packs similar to Elgato Stream Deck
"""

import os
import json
import glob
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import QObject, pyqtSignal

class IconPack:
    """Represents an individual icon pack"""
    
    def __init__(self, pack_path):
        self.pack_path = pack_path
        self.pack_name = os.path.basename(pack_path)
        self.manifest = {}
        self.icons = []
        self.icon_count = 0
        self.preview_icon = None
        
        self.load_manifest()
        self.load_icons()
    
    def load_manifest(self):
        """Load manifest.json for the icon pack"""
        manifest_path = os.path.join(self.pack_path, "manifest.json")
        if os.path.exists(manifest_path):
            try:
                with open(manifest_path, 'r', encoding='utf-8') as f:
                    self.manifest = json.load(f)
                    
                # Load preview icon
                icon_path = self.manifest.get("Icon", "")
                if icon_path:
                    full_icon_path = os.path.join(self.pack_path, icon_path)
                    if os.path.exists(full_icon_path):
                        self.preview_icon = full_icon_path
                        
            except Exception as e:
                print(f"Error loading manifest for {self.pack_name}: {e}")
                self.manifest = {"Name": self.pack_name, "Description": "No description available"}
        else:
            # Create default manifest
            self.manifest = {"Name": self.pack_name, "Description": "Custom icon pack"}
    
    def load_icons(self):
        """Load icons from the pack"""
        icons_json_path = os.path.join(self.pack_path, "icons.json")
        
        if os.path.exists(icons_json_path):
            # Load from icons.json file (Elgato format)
            try:
                with open(icons_json_path, 'r', encoding='utf-8') as f:
                    icons_data = json.load(f)
                    
                for icon_data in icons_data:
                    icon_path = os.path.join(self.pack_path, icon_data["path"])
                    if os.path.exists(icon_path):
                        self.icons.append({
                            "path": icon_path,
                            "name": icon_data.get("name", os.path.basename(icon_path)),
                            "tags": icon_data.get("tags", []),
                            "relative_path": icon_data["path"]
                        })
            except Exception as e:
                print(f"Error loading icons.json for {self.pack_name}: {e}")
        else:
            # Fallback: scan for image files
            self.scan_for_images()
        
        self.icon_count = len(self.icons)
        print(f"Loaded {self.icon_count} icons from {self.pack_name}")
    
    def scan_for_images(self):
        """Fallback method to scan for image files"""
        image_extensions = [".png", ".jpg", ".jpeg", ".svg", ".bmp", ".gif", ".webp"]
        
        for root, dirs, files in os.walk(self.pack_path):
            for file in files:
                if any(file.lower().endswith(ext) for ext in image_extensions):
                    if file.lower() in ['icon.png', 'icon.jpg', 'icon.svg']:  # Skip pack icon
                        continue
                        
                    full_path = os.path.join(root, file)
                    relative_path = os.path.relpath(full_path, self.pack_path)
                    
                    # Clean up name
                    name = os.path.splitext(file)[0]
                    name = name.replace('_', ' ').replace('-', ' ').title()
                    
                    self.icons.append({
                        "path": full_path,
                        "name": name,
                        "tags": [],
                        "relative_path": relative_path
                    })
    
    def search_icons(self, query):
        """Search icons by name or tags"""
        if not query:
            return self.icons
        
        query = query.lower()
        results = []
        
        for icon in self.icons:
            # Search in name
            if query in icon["name"].lower():
                results.append(icon)
                continue
            
            # Search in tags
            for tag in icon["tags"]:
                if query in tag.lower():
                    results.append(icon)
                    break
        
        return results

class IconLibraryManager(QObject):
    """Manages all icon packs"""
    
    pack_loaded = pyqtSignal(str)  # pack_name
    loading_finished = pyqtSignal()
    
    def __init__(self, iconpack_dir="iconpack"):
        super().__init__()
        self.iconpack_dir = iconpack_dir
        self.icon_packs = {}
        self.load_all_packs()
    
    def load_all_packs(self):
        """Load all icon packs from the iconpack directory"""
        if not os.path.exists(self.iconpack_dir):
            os.makedirs(self.iconpack_dir, exist_ok=True)
            print(f"Created iconpack directory: {self.iconpack_dir}")
            return
        
        for pack_folder in os.listdir(self.iconpack_dir):
            pack_path = os.path.join(self.iconpack_dir, pack_folder)
            if os.path.isdir(pack_path):
                try:
                    icon_pack = IconPack(pack_path)
                    if icon_pack.icon_count > 0:  # Only load packs with icons
                        self.icon_packs[pack_folder] = icon_pack
                        self.pack_loaded.emit(pack_folder)
                        print(f"Loaded icon pack: {icon_pack.manifest.get('Name', pack_folder)} ({icon_pack.icon_count} icons)")
                except Exception as e:
                    print(f"Error loading icon pack {pack_folder}: {e}")
        
        self.loading_finished.emit()
        print(f"Icon library loaded: {len(self.icon_packs)} packs")
    
    def get_pack(self, pack_name):
        """Get a specific icon pack"""
        return self.icon_packs.get(pack_name)
    
    def get_all_packs(self):
        """Get all loaded icon packs"""
        return list(self.icon_packs.values())
    
    def search_all_packs(self, query):
        """Search across all icon packs"""
        results = {}
        for pack_name, pack in self.icon_packs.items():
            pack_results = pack.search_icons(query)
            if pack_results:
                results[pack_name] = pack_results
        return results
    
    def reload_packs(self):
        """Reload all icon packs"""
        self.icon_packs.clear()
        self.load_all_packs()
