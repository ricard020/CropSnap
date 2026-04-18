import io

try:
    import win32clipboard
except ImportError:
    win32clipboard = None

class ClipboardError(Exception):
    pass

class DependencyError(ImportError):
    pass

def copy_image_to_clipboard(image):
    """
    Copies a PIL Image to the Windows clipboard.
    
    Raises:
        DependencyError: If win32clipboard is not installed.
        ClipboardError: If copying fails.
    """
    if win32clipboard is None:
        raise DependencyError("Librería pywin32 no instalada")

    try:
        out = io.BytesIO()
        # BMP format header is 14 bytes, DIB content starts after that
        image.convert('RGB').save(out, 'BMP')
        data = out.getvalue()[14:]
        out.close()
        
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
        win32clipboard.CloseClipboard()
    except Exception as e:
        raise ClipboardError(f"Error accediendo al portapapeles: {e}")
