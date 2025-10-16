# TDOA Tracking Application

## Overview
This is a 3D Time Difference of Arrival (TDOA) tracking application for a senior design project. The application provides real-time visualization of target positions calculated from TDOA measurements from multiple microphones, designed for underwater acoustic tracking.

## Project Structure
- **app.py** - Main launcher with splash screen
- **main_window.py** - Main window with 3D viewer and terminal
- **viewer_canvas.py** - 3D OpenGL visualization canvas using PyQtGraph
- **terminal_viewer.py** - Terminal viewer for logging position data
- **target.py** - Data class for target position with timestamp
- **least_square.py** - TDOA solver using least squares optimization
- **Poseidon_TDOA/** - MATLAB reference implementation
- **airloc.ino** - Arduino MCU code for the hardware component

## Technology Stack
- **Python 3.11**
- **PySide6** (Qt6 for Python) - GUI framework
- **PyQtGraph** - Real-time 3D visualization with OpenGL
- **NumPy** - Numerical computations
- **SciPy** - Least squares optimization

## Current Setup (Replit Environment)
This is a **desktop GUI application** designed to run on local machines with full OpenGL support. Due to the Replit environment limitations:

- The application runs with `QT_QPA_PLATFORM=offscreen` which allows basic Qt widgets to work
- **3D OpenGL visualization is limited** - QOpenGLWidget is not fully supported in offscreen mode
- The application currently generates warnings: "QOpenGLWidget is not supported on this platform"
- For full functionality with 3D visualization, this application should be run on a local machine with a proper display

## Running Locally
To run this application locally with full 3D visualization support:

```bash
# Install dependencies
pip install -r requirements.txt

# Test OpenGL setup (macOS only - optional but recommended)
python test_macos_opengl.py

# Run the application
python app.py
```

### macOS Setup Notes
The application now includes automatic macOS detection and configuration:
- Automatically sets `QT_QPA_PLATFORM=cocoa` for native macOS rendering
- Configures OpenGL 2.1 compatibility profile
- Uses desktop OpenGL (not Metal) for QOpenGLWidget support

If you encounter OpenGL errors on macOS:
1. Run the test script: `python test_macos_opengl.py`
2. Ensure you're using native Python (not Rosetta on Apple Silicon)
3. Verify PySide6 version is 6.5.x (not 6.6+): `pip list | grep PySide6`
4. If needed, reinstall: `pip install --upgrade 'PySide6>=6.5.0,<6.6.0'`

## Features

### 3D Visualization
1. **Multi-Target Tracking**: 
   - Vibrant green pyramid (sensor array origin)
   - Support for N targets with independent colors, trails, and meshes
   - Smaller sphere radius (1.6m) for better motion visibility
   - Live HUD overlay showing coordinates in meters
   - Configurable world size and ring radius

2. **Zoom & Camera Controls**:
   - Zoom In/Out buttons and keyboard shortcuts (+/-, Ctrl/Cmd +/-)
   - Reset View (R key) - Return to default camera position
   - Fit to Content (F key) - Auto-fit camera to show all targets
   - Interactive camera rotation and panning

### Control & Data Panel
3. **Zoom Controls**: UI buttons and keyboard shortcuts for camera management
4. **View Options**: 
   - Toggle trail visibility for all targets
   - Toggle range ring display
5. **Simulation Settings**: Configurable update rate (1-60 Hz)
6. **Live Target Metrics**: Real-time X/Y/Z coordinates in meters for each target
7. **Color Legend**: Visual guide showing pyramid, targets, and grid colors

### Simulation & Tracking
8. **Tools Menu**:
   - Start 3D Simulation (One Target) - Lissajous motion pattern
   - Start 3D Simulation (Two Targets) - Dual targets with different motion paths
9. **TDOA Solver**: Least squares optimization with real position error and residual metrics
10. **Terminal Logging**: Dark-themed console with monospace font, timestamped data

### File Management
11. **File Menu System**:
    - New Project (Ctrl/Cmd+N) - Clear tracking data and start fresh
    - Open Project (Ctrl/Cmd+O) - Load project files
    - Save CSV (Ctrl/Cmd+S) - Export tracking data to CSV
    - Save CSV As (Ctrl/Cmd+Shift+S) - Save CSV with new filename
    - Open Recent - Quick access to last 5 files
    - Quit (Ctrl/Cmd+Q) - Exit application

12. **CSV Export**: Multi-target data export with schema:
    - timestamp, target_id, est_x_m, est_y_m, est_z_m, error_m, n_sensors, tdoa_residual_rms, note
    - Real calculated metrics (not placeholders)

## Dependencies
- PySide6 >= 6.5.0
- pyqtgraph >= 0.13.0
- numpy >= 1.24.0
- scipy >= 1.10.0
- PyOpenGL (for 3D OpenGL support)
- PyOpenGL_accelerate (optional, for better performance)

## System Requirements
For full functionality:
- OpenGL 2.0+ compatible graphics card
- X11 display server (Linux) or equivalent
- Python 3.11+

## Recent Changes (October 16, 2025)

### Initial Setup
- Set up Replit environment with Python 3.11
- Installed all required dependencies (PySide6, pyqtgraph, PyOpenGL, numpy, scipy)
- Fixed path compatibility (Windows → Unix)
- Created requirements.txt and .gitignore for Python project
- Configured for offscreen rendering (limited 3D support in Replit)

### Enhanced 3D Visualization & Multi-Target Support
- **Multi-Target Architecture**: Refactored tracker3d.py to support N targets
- **Visual Enhancements**: Vibrant green pyramid (0.00, 0.90, 0.35), smaller spheres (1.6m radius)
- **Live HUD Overlay**: Real-time coordinate display in meters with dark themed overlay
- **Zoom Controls**: Added zoom(), reset_view(), fit_to_content() methods
- **Keyboard Shortcuts**: +/-, R, F keys for camera control

### Professional UI & Controls
- **Control & Data Panel**: Dark card-themed UI with grouped controls
  - Zoom controls (buttons + shortcuts)
  - View options (trail/ring toggles with functional handlers)
  - Simulation settings (Hz rate control)
  - Live target metrics (X/Y/Z coordinates in meters)
  - Color legend (pyramid, targets, grid)
- **Tools Menu**: Dual simulation modes (one target / two targets)
  - Single target: Lissajous motion pattern
  - Dual target: Lissajous + circular with vertical bob
- **UI Polish**: Styled Start/Stop buttons (red/gray), monospace terminal font, consistent dark theme

### Data Management
- **File Menu System**: Complete menu with New/Open/Save/Recent/Quit
- **CSV Export Enhancement**: Added target_id column for multi-target data tracking
- **Target Class Updates**: Includes error_m, n_sensors, tdoa_residual_rms, note fields
- **TDOA Solver**: Calculates real position error and residual metrics

### macOS OpenGL Compatibility
- Auto-detects macOS and sets appropriate Qt environment variables
- Configures OpenGL 2.1 compatibility profile for QOpenGLWidget
- Added test_macos_opengl.py diagnostic script
- Pinned PySide6 to 6.5.x (stable OpenGL support)

## Known Limitations in Replit
- OpenGL 3D visualization not fully functional due to platform constraints
- Application runs but 3D view may not render properly
- Best viewed and tested on local development environment

## Architecture Notes
The application follows an MVC-like pattern:
- **Model**: `target.py`, `least_square.py` (data and calculations)
- **View**: `viewer_canvas.py`, `terminal_viewer.py` (visualization components)
- **Controller**: `main_window.py` (coordinates updates and user interaction)

The main update loop (2-second timer) retrieves dummy position data, logs it to the terminal, and updates the 3D visualization.
