import os
import sys

def get_project_root():
    """
    Returns the root directory of the project.
    """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        return sys._MEIPASS
    except Exception:
        # Assuming this file is at src/utils/resources.py
        # src/utils -> src/ -> root
        return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def get_resource_path(relative_path):
    """
    Returns the absolute path for a resource relative to the project root.
    Example: get_resource_path('assets/logo/logo-ico.ico')
    """
    base_path = get_project_root()
    return os.path.join(base_path, relative_path)
