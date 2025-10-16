# app.py (main launcher)
import sys
import os 
import time
import platform

# Configure Qt platform and OpenGL settings based on environment
# For macOS: use native Cocoa plugin and desktop OpenGL
# For Replit/headless: use offscreen rendering
if platform.system() == 'Darwin':  # macOS
    os.environ.setdefault("QT_QPA_PLATFORM", "cocoa")
    os.environ.setdefault("QT_OPENGL", "desktop")
    os.environ.setdefault("QT_MAC_WANTS_LAYER", "1")
else:
    # Replit or headless Linux environment
    if 'REPL_ID' in os.environ or not os.environ.get('DISPLAY'):
        os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from PySide6.QtWidgets import QApplication, QSplashScreen
from PySide6.QtGui import QPixmap, QSurfaceFormat
from main_window import MainWindow

# --- Add this helper function ---
def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temporary folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # If not running in PyInstaller, use the current directory
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)
# --- End of helper function ---


def main():
    # Configure OpenGL surface format for compatibility (especially macOS)
    fmt = QSurfaceFormat()
    fmt.setDepthBufferSize(24)
    fmt.setStencilBufferSize(8)
    fmt.setVersion(2, 1)  # OpenGL 2.1 - widely supported on macOS
    fmt.setProfile(QSurfaceFormat.CompatibilityProfile)
    QSurfaceFormat.setDefaultFormat(fmt)
    
    app = QApplication(sys.argv)

    # Splash screen
    # Use the resource_path function to correctly locate the image
    splash_pixmap = QPixmap(resource_path(os.path.join("images", "splashpage.jpg")))
    splash_screen = QSplashScreen(splash_pixmap)
    splash_screen.setMask(splash_pixmap.mask())
    splash_screen.show()
    time.sleep(1)

    # Main Window
    window = MainWindow()
    splash_screen.finish(window)
    window.show()

    app.exec()

if __name__ == "__main__":
    main()