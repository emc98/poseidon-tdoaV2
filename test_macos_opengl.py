#!/usr/bin/env python3
"""
Test script to verify Qt OpenGL context works on macOS.
Run this before running the main app to ensure your environment is configured correctly.
"""
import sys
import os
import platform

print("=" * 60)
print("macOS Qt OpenGL Test Script")
print("=" * 60)

# 1. Check platform
print(f"\n1. Platform: {platform.system()}")
print(f"   Machine: {platform.machine()}")
print(f"   Python: {sys.version}")

# 2. Check Qt environment variables
print("\n2. Qt Environment Variables:")
print(f"   QT_QPA_PLATFORM = {os.environ.get('QT_QPA_PLATFORM', 'not set')}")
print(f"   QT_OPENGL = {os.environ.get('QT_OPENGL', 'not set')}")
print(f"   QT_MAC_WANTS_LAYER = {os.environ.get('QT_MAC_WANTS_LAYER', 'not set')}")

# 3. Set up environment (same as app.py)
if platform.system() == 'Darwin':
    os.environ.setdefault("QT_QPA_PLATFORM", "cocoa")
    os.environ.setdefault("QT_OPENGL", "desktop")
    os.environ.setdefault("QT_MAC_WANTS_LAYER", "1")
    print("\n   ✓ Set macOS Qt environment variables")

# 4. Import PySide6
print("\n3. Importing PySide6...")
try:
    import PySide6
    print(f"   ✓ PySide6 version: {PySide6.__version__}")
except ImportError as e:
    print(f"   ✗ Failed to import PySide6: {e}")
    print("\n   Install with: pip install -r requirements.txt")
    sys.exit(1)

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QSurfaceFormat
from PySide6.QtOpenGLWidgets import QOpenGLWidget

# 5. Configure OpenGL format
print("\n4. Configuring OpenGL surface format...")
fmt = QSurfaceFormat()
fmt.setDepthBufferSize(24)
fmt.setStencilBufferSize(8)
fmt.setVersion(2, 1)
fmt.setProfile(QSurfaceFormat.CompatibilityProfile)
QSurfaceFormat.setDefaultFormat(fmt)
print(f"   ✓ OpenGL version: {fmt.majorVersion()}.{fmt.minorVersion()}")
print(f"   ✓ Profile: Compatibility")

# 6. Create QApplication and test QOpenGLWidget
print("\n5. Testing QOpenGLWidget creation...")
try:
    app = QApplication([])
    widget = QOpenGLWidget()
    widget.resize(400, 300)
    widget.setWindowTitle("OpenGL Test - Close this window to continue")
    widget.show()
    print("   ✓ QOpenGLWidget created successfully!")
    print("\n   A test window should appear. Close it to finish the test.")
    print("   If you see a window, your OpenGL setup is working! ✓")
    app.exec()
    print("\n" + "=" * 60)
    print("SUCCESS! Your macOS Qt OpenGL setup is working correctly.")
    print("You can now run: python app.py")
    print("=" * 60)
except Exception as e:
    print(f"   ✗ Failed to create QOpenGLWidget: {e}")
    print("\n" + "=" * 60)
    print("FAILED - OpenGL context creation failed")
    print("=" * 60)
    print("\nTroubleshooting:")
    print("1. Ensure you're using the native macOS Python (not Rosetta)")
    print("2. Try: pip install --upgrade 'PySide6>=6.5.0,<6.6.0'")
    print("3. Check that you have OpenGL 2.1+ support (should be default on macOS)")
    sys.exit(1)
