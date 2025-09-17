"""
System Plugin for Stream Deck V5
Handles system actions like opening files, websites, hotkeys, text input, and multimedia controls
"""

import os
import sys
import subprocess
import webbrowser
import time
import json
import platform
from pathlib import Path

# Windows-specific imports
if platform.system() == "Windows":
    try:
        import pyautogui
        import psutil
        import win32gui
        import win32con
        import win32process
        import win32api
        import ctypes
        from ctypes import wintypes
    except ImportError as e:
        print(f"Windows-specific imports failed: {e}")
        print("Please install required packages: pip install pyautogui psutil pywin32")

# macOS-specific imports
elif platform.system() == "Darwin":
    try:
        import pyautogui
        import psutil
    except ImportError as e:
        print(f"macOS-specific imports failed: {e}")
        print("Please install required packages: pip install pyautogui psutil")

class SystemPlugin:
    """Main system plugin class that handles all system actions"""
    
    def __init__(self):
        self.plugin_name = "System"
        self.plugin_uuid = "com.minniondeck.system"
        self.hotkey_switch_states = {}  # Track hotkey switch states
        
        # Setup pyautogui if available
        try:
            import pyautogui
            pyautogui.FAILSAFE = False  # Disable failsafe for automation
        except ImportError:
            pass
    
    def execute_action(self, action_uuid, settings=None, button_data=None):
        """
        Execute the specified action with given settings
        
        Args:
            action_uuid (str): UUID of the action to execute
            settings (dict): Settings for the action
            button_data (dict): Additional button data
        """
        if not settings:
            settings = {}
            
        try:
            # Route to specific action handlers
            if "open" in action_uuid:
                return self.handle_open_action(settings)
            elif "close" in action_uuid:
                return self.handle_close_action(settings)
            elif "website" in action_uuid:
                return self.handle_website_action(settings)
            elif "hotkey_switch" in action_uuid:
                return self.handle_hotkey_switch_action(settings, button_data)
            elif "hotkey" in action_uuid:
                return self.handle_hotkey_action(settings)
            elif "text" in action_uuid:
                return self.handle_text_action(settings)
            elif "multimedia" in action_uuid:
                return self.handle_multimedia_action(settings)
            else:
                print(f"Unknown action: {action_uuid}")
                return False
                
        except Exception as e:
            print(f"Error executing action {action_uuid}: {e}")
            return False
    
    def handle_open_action(self, settings):
        """Handle opening files, folders, or applications"""
        file_path = settings.get("file_path", "")
        application = settings.get("application", "")
        
        # Determine what to open
        target = file_path or application
        if not target:
            print("No file path or application specified for open action")
            return False
        
        try:
            if platform.system() == "Windows":
                # Use Windows-specific opening
                os.startfile(target)
            elif platform.system() == "Darwin":
                # macOS
                subprocess.run(["open", target])
            else:
                # Linux and others
                subprocess.run(["xdg-open", target])
            
            print(f"Successfully opened: {target}")
            return True
            
        except Exception as e:
            print(f"Failed to open {target}: {e}")
            return False
    
    def handle_close_action(self, settings):
        """Handle closing applications"""
        application = settings.get("application", "")
        
        if not application:
            print("No application specified for close action")
            return False
        
        try:
            if platform.system() == "Windows":
                return self._close_windows_app(application)
            elif platform.system() == "Darwin":
                return self._close_macos_app(application)
            else:
                return self._close_linux_app(application)
                
        except Exception as e:
            print(f"Failed to close {application}: {e}")
            return False
    
    def _close_windows_app(self, app_name):
        """Close application on Windows"""
        try:
            import psutil
            
            # Find and terminate processes
            terminated = False
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if app_name.lower() in proc.info['name'].lower():
                        proc.terminate()
                        terminated = True
                        print(f"Terminated process: {proc.info['name']} (PID: {proc.info['pid']})")
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if terminated:
                time.sleep(1)  # Give processes time to terminate
                return True
            else:
                print(f"No process found matching: {app_name}")
                return False
                
        except ImportError:
            print("psutil not available for process management")
            return False
    
    def _close_macos_app(self, app_name):
        """Close application on macOS"""
        try:
            subprocess.run(["pkill", "-f", app_name])
            print(f"Attempted to close: {app_name}")
            return True
        except Exception as e:
            print(f"Failed to close macOS app: {e}")
            return False
    
    def _close_linux_app(self, app_name):
        """Close application on Linux"""
        try:
            subprocess.run(["pkill", "-f", app_name])
            print(f"Attempted to close: {app_name}")
            return True
        except Exception as e:
            print(f"Failed to close Linux app: {e}")
            return False
    
    def handle_website_action(self, settings):
        """Handle opening websites"""
        url = settings.get("url", "")
        background_request = settings.get("background_request", False)
        
        if not url:
            print("No URL specified for website action")
            return False
        
        # Ensure URL has protocol
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        
        try:
            if background_request:
                # Make background HTTP request without opening browser
                import urllib.request
                try:
                    with urllib.request.urlopen(url, timeout=10) as response:
                        print(f"Background request to {url}: {response.status}")
                        return True
                except Exception as e:
                    print(f"Background request failed: {e}")
                    return False
            else:
                # Open in default browser
                webbrowser.open(url)
                print(f"Opened URL: {url}")
                return True
                
        except Exception as e:
            print(f"Failed to handle website action: {e}")
            return False
    
    def handle_hotkey_action(self, settings):
        """Handle sending hotkeys"""
        hotkey = settings.get("hotkey", "")
        
        if not hotkey:
            print("No hotkey specified")
            return False
        
        try:
            import pyautogui
            
            # Parse and execute hotkey
            keys = self._parse_hotkey(hotkey)
            if keys:
                if len(keys) == 1:
                    pyautogui.press(keys[0])
                else:
                    pyautogui.hotkey(*keys)
                
                print(f"Executed hotkey: {hotkey}")
                return True
            else:
                print(f"Invalid hotkey format: {hotkey}")
                return False
                
        except ImportError:
            print("pyautogui not available for hotkey execution")
            return False
        except Exception as e:
            print(f"Failed to execute hotkey: {e}")
            return False
    
    def handle_hotkey_switch_action(self, settings, button_data):
        """Handle hotkey switch (toggle between two hotkeys)"""
        hotkey1 = settings.get("hotkey1", "")
        hotkey2 = settings.get("hotkey2", "")
        
        if not hotkey1 or not hotkey2:
            print("Both hotkeys must be specified for hotkey switch")
            return False
        
        try:
            # Use button position as unique identifier
            button_id = f"{button_data.get('row', 0)}_{button_data.get('col', 0)}"
            
            # Get current state (default to False = first hotkey)
            current_state = self.hotkey_switch_states.get(button_id, False)
            
            # Choose hotkey based on state
            hotkey_to_execute = hotkey2 if current_state else hotkey1
            
            # Execute the hotkey
            if self.handle_hotkey_action({"hotkey": hotkey_to_execute}):
                # Toggle state for next press
                self.hotkey_switch_states[button_id] = not current_state
                print(f"Hotkey switch executed: {hotkey_to_execute} (next: {'hotkey1' if current_state else 'hotkey2'})")
                return True
            else:
                return False
                
        except Exception as e:
            print(f"Failed to execute hotkey switch: {e}")
            return False
    
    def handle_text_action(self, settings):
        """Handle typing text"""
        text = settings.get("text", "")
        press_enter = settings.get("press_enter", False)
        
        if not text:
            print("No text specified for text action")
            return False
        
        try:
            import pyautogui
            
            # Type the text
            pyautogui.typewrite(text, interval=0.01)  # Small delay between characters
            
            # Press Enter if requested
            if press_enter:
                pyautogui.press('enter')
            
            print(f"Typed text: {text[:50]}{'...' if len(text) > 50 else ''}")
            return True
            
        except ImportError:
            print("pyautogui not available for text typing")
            return False
        except Exception as e:
            print(f"Failed to type text: {e}")
            return False
    
    def handle_multimedia_action(self, settings):
        """Handle multimedia controls"""
        action = settings.get("action", "play_pause")
        
        try:
            import pyautogui
            
            # Map actions to media keys
            media_keys = {
                "play_pause": "playpause",
                "previous": "prevtrack",
                "next": "nexttrack", 
                "stop": "stop",
                "mute": "volumemute",
                "volume_up": "volumeup",
                "volume_down": "volumedown"
            }
            
            key = media_keys.get(action)
            if key:
                pyautogui.press(key)
                print(f"Executed multimedia action: {action}")
                return True
            else:
                print(f"Unknown multimedia action: {action}")
                return False
                
        except ImportError:
            print("pyautogui not available for multimedia controls")
            return False
        except Exception as e:
            print(f"Failed to execute multimedia action: {e}")
            return False
    
    def _parse_hotkey(self, hotkey_str):
        """Parse hotkey string into pyautogui format"""
        if not hotkey_str:
            return None
        
        # Normalize the hotkey string
        hotkey_str = hotkey_str.lower().strip()
        
        # Key mappings
        key_mappings = {
            "ctrl": "ctrl",
            "control": "ctrl", 
            "alt": "alt",
            "shift": "shift",
            "cmd": "cmd",
            "win": "winleft",
            "windows": "winleft",
            "tab": "tab",
            "enter": "enter",
            "space": "space",
            "esc": "escape",
            "escape": "escape",
            "del": "delete",
            "delete": "delete",
            "backspace": "backspace",
            "home": "home",
            "end": "end",
            "pageup": "pageup",
            "pagedown": "pagedown",
            "up": "up",
            "down": "down", 
            "left": "left",
            "right": "right"
        }
        
        # Split by + and normalize
        parts = [part.strip() for part in hotkey_str.split('+')]
        keys = []
        
        for part in parts:
            # Check for function keys
            if part.startswith('f') and part[1:].isdigit():
                keys.append(part)
            # Check mappings
            elif part in key_mappings:
                keys.append(key_mappings[part])
            # Single character keys
            elif len(part) == 1:
                keys.append(part)
            else:
                keys.append(part)  # Hope pyautogui understands it
        
        return keys if keys else None

# Plugin entry point
def create_plugin():
    """Create and return plugin instance"""
    return SystemPlugin()

# Direct execution for testing
if __name__ == "__main__":
    plugin = create_plugin()
    
    # Test different actions
    test_cases = [
        {
            "action": "com.minniondeck.system.website",
            "settings": {"url": "https://www.google.com"}
        },
        {
            "action": "com.minniondeck.system.hotkey", 
            "settings": {"hotkey": "ctrl+c"}
        },
        {
            "action": "com.minniondeck.system.text",
            "settings": {"text": "Hello World!", "press_enter": True}
        },
        {
            "action": "com.minniondeck.system.multimedia",
            "settings": {"action": "play_pause"}
        }
    ]
    
    print("Testing System Plugin...")
    for i, test in enumerate(test_cases):
        print(f"\nTest {i+1}: {test['action']}")
        result = plugin.execute_action(test["action"], test["settings"])
        print(f"Result: {'SUCCESS' if result else 'FAILED'}")
