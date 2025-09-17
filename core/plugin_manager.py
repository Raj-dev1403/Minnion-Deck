"""
Plugin Manager for Stream Deck V5
Handles loading, managing, and executing plugin actions
"""

import os
import sys
import json
import importlib.util

class PluginManager:
    """Manages all plugins and their execution"""

    def __init__(self, plugins_dir="plugins"):
        self.plugins_dir = plugins_dir
        self.loaded_plugins = {}
        self.plugin_manifests = {}
        self.load_all_plugins()

    def load_all_plugins(self):
        """Load all plugins from the plugins directory"""
        if not os.path.exists(self.plugins_dir):
            return

        for plugin_folder in os.listdir(self.plugins_dir):
            if plugin_folder.endswith('.minniondeck.plugin'):
                self.load_plugin(plugin_folder)

    def load_plugin(self, plugin_folder):
        """Load a specific plugin"""
        plugin_path = os.path.join(self.plugins_dir, plugin_folder)
        manifest_path = os.path.join(plugin_path, 'manifest.json')

        if not os.path.exists(manifest_path):
            return False

        try:
            with open(manifest_path, 'r', encoding='utf-8') as f:
                manifest = json.load(f)

            plugin_uuid = manifest.get('UUID')
            if not plugin_uuid:
                return False

            self.plugin_manifests[plugin_uuid] = manifest

            # Load plugin code
            code_path = manifest.get('CodePath', 'plugin.py')
            plugin_file = os.path.join(plugin_path, code_path)

            if not os.path.exists(plugin_file):
                return False

            # Import the plugin module
            spec = importlib.util.spec_from_file_location(
                f"plugin_{plugin_uuid.replace('.', '_')}",
                plugin_file
            )
            plugin_module = importlib.util.module_from_spec(spec)

            sys.path.insert(0, plugin_path)
            try:
                spec.loader.exec_module(plugin_module)

                if hasattr(plugin_module, 'create_plugin'):
                    plugin_instance = plugin_module.create_plugin()
                    self.loaded_plugins[plugin_uuid] = plugin_instance
                    return True
                else:
                    return False

            finally:
                sys.path.remove(plugin_path)

        except Exception as e:
            print(f"Error loading plugin {plugin_folder}: {e}")
            return False

    def execute_action(self, action_uuid, settings=None, button_data=None):
        """Execute a plugin action"""
        if not settings:
            settings = {}

        plugin_uuid = self._find_plugin_for_action(action_uuid)
        if not plugin_uuid:
            return False

        plugin_instance = self.loaded_plugins.get(plugin_uuid)
        if not plugin_instance:
            return False

        try:
            result = plugin_instance.execute_action(action_uuid, settings, button_data)
            return result
        except Exception as e:
            print(f"Error executing action {action_uuid}: {e}")
            return False

    def _find_plugin_for_action(self, action_uuid):
        """Find which plugin owns the given action UUID"""
        for plugin_uuid, manifest in self.plugin_manifests.items():
            for action in manifest.get('Actions', []):
                if action.get('UUID') == action_uuid:
                    return plugin_uuid
        return None

# Global plugin manager instance
plugin_manager = PluginManager()

def execute_plugin_action(action_uuid, settings=None, button_data=None):
    """Execute a plugin action - convenience function"""
    return plugin_manager.execute_action(action_uuid, settings, button_data)

def get_plugin_manager():
    """Get the global plugin manager instance"""
    return plugin_manager
