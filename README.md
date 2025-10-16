# TDOA Underwater Tracking Application

A professional 3D Time Difference of Arrival (TDOA) tracking application designed for underwater acoustic target tracking. Built with PySide6 and PyQtGraph for real-time visualization and analysis.

## What Does This App Do?

This application visualizes the position of underwater targets in 3D space using TDOA (Time Difference of Arrival) measurements from multiple microphones. It provides:

- **Real-time 3D visualization** of tracked targets with trails showing movement history
- **Multi-target tracking** - track multiple objects simultaneously with independent colors and trails
- **Simulation modes** for testing and demonstration without hardware
- **CSV data export** for analysis and reporting
- **Live position metrics** displayed in real-time

## Key Features

### 3D Visualization
- **Multi-target support** with independent colors, trails, and position markers
- **Interactive camera controls** - zoom, rotate, pan, and auto-fit views
- **Live HUD overlay** showing real-time coordinates in meters
- **Visual indicators** including sensor array pyramid, range rings, and grid

### Camera & View Controls
- **Zoom In/Out**: Click buttons or press `+`/`-` keys (or `Ctrl/Cmd +/-`)
- **Reset View**: Press `R` to return to default camera position
- **Fit to Content**: Press `F` to auto-fit camera to show all targets
- **Toggle Trails**: Show/hide movement trails for all targets
- **Toggle Range Ring**: Show/hide the range ring indicator

### Simulation Modes
Access via the **Tools** menu:
- **Single Target Simulation** - One target following a Lissajous motion pattern
- **Dual Target Simulation** - Two targets with different motion paths (Lissajous + circular)
- **Configurable Update Rate** - Adjust simulation speed from 1-60 Hz

### Data Management
- **New Project** (`Ctrl/Cmd+N`) - Clear all tracking data and start fresh
- **Save CSV** (`Ctrl/Cmd+S`) - Export tracking data to CSV format
- **Save CSV As** (`Ctrl/Cmd+Shift+S`) - Save with a new filename
- **Open Recent** - Quick access to your last 5 files
- **CSV Export Format**: timestamp, target_id, est_x_m, est_y_m, est_z_m, error_m, n_sensors, tdoa_residual_rms, note

## How to Run

### Running on Replit
The app runs in Replit with limited 3D OpenGL support (offscreen rendering mode). The application will start automatically when you open the project.

```bash
python app.py
```

**Note**: Due to Replit's environment constraints, OpenGL 3D visualization is limited. For full functionality, run the application locally.

### Running Locally (macOS/Linux/Windows)

#### 1. Install Python Dependencies
```bash
pip install -r requirements.txt
```

#### 2. macOS Users - Test OpenGL Setup (Optional)
```bash
python test_macos_opengl.py
```

If you encounter OpenGL errors:
- Ensure you're using native Python (not Rosetta on Apple Silicon)
- Verify PySide6 version: `pip list | grep PySide6` (should be 6.5.x)
- If needed: `pip install --upgrade 'PySide6>=6.5.0,<6.6.0'`

#### 3. Run the Application
```bash
python app.py
```

## How to Use the Application

### Starting a Simulation
1. Open the **Tools** menu
2. Select either:
   - **Start 3D Simulation (One Target)** - for single target tracking
   - **Start 3D Simulation (Two Targets)** - for dual target tracking
3. Use the **Start/Stop** button in the terminal panel to control tracking

### Adjusting the View
- **Zoom**: Use `+`/`-` buttons or keyboard shortcuts
- **Reset Camera**: Press `R` or click "Reset View"
- **Auto-Fit**: Press `F` or click "Fit to Content"
- **Rotate**: Click and drag in the 3D view
- **Pan**: Right-click and drag in the 3D view

### Customizing the Display
- **Show/Hide Trails**: Check/uncheck "Show trail" in View Options
- **Show/Hide Range Ring**: Check/uncheck "Show range ring"
- **Adjust Update Rate**: Change the Hz value in Simulation settings

### Viewing Target Data
- **Live Metrics Panel**: See real-time X/Y/Z coordinates for each target
- **Terminal Log**: View timestamped position data in the console
- **Color Legend**: Reference the color coding for pyramid, targets, and grid

### Saving Your Data
1. **File → Save CSV** (or `Ctrl/Cmd+S`) to save current tracking data
2. Data includes: timestamp, target ID, 3D position, error metrics, and TDOA residuals
3. Use **File → Open Recent** to quickly reload previous sessions

## System Requirements

### For Full 3D Visualization
- **Python 3.11+**
- **OpenGL 2.0+** compatible graphics card
- **Display server**: X11 (Linux), macOS native, or Windows desktop

### Dependencies
- PySide6 >= 6.5.0
- pyqtgraph >= 0.13.0
- numpy >= 1.24.0
- scipy >= 1.10.0
- PyOpenGL (for 3D OpenGL support)
- PyOpenGL_accelerate (optional, for better performance)

## Project Structure

```
├── app.py                  # Main application launcher with splash screen
├── main_window.py          # Main window with controls and layout
├── tracker3d.py            # 3D OpenGL visualization canvas
├── terminal_viewer.py      # Terminal logging panel
├── target.py               # Target data class
├── least_square.py         # TDOA position solver
├── test_macos_opengl.py    # macOS OpenGL diagnostic tool
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Technical Details

### TDOA Solver
The application uses **least squares optimization** to calculate target positions from time difference of arrival measurements. It provides:
- Real position error calculations
- TDOA residual RMS metrics
- Multi-sensor support with configurable sensor arrays

### Architecture
- **Model**: `target.py`, `least_square.py` (data and calculations)
- **View**: `tracker3d.py`, `terminal_viewer.py` (visualization)
- **Controller**: `main_window.py` (coordinates updates and user interaction)

## Troubleshooting

### "QOpenGLWidget is not supported on this platform"
This warning appears in Replit and other environments without full OpenGL support. The app will still run with limited 3D visualization. For full functionality, run locally with proper OpenGL support.

### macOS OpenGL Issues
1. Run the diagnostic: `python test_macos_opengl.py`
2. Check PySide6 version: `pip list | grep PySide6`
3. Ensure version is 6.5.x (not 6.6+)
4. Use native Python (not Rosetta on Apple Silicon)

### Blank 3D View
- Verify OpenGL drivers are installed and up to date
- Check that your graphics card supports OpenGL 2.0+
- On Linux, ensure X11 display server is running

## Credits

This is a senior design project for underwater acoustic tracking using TDOA methodology.

## License

See project documentation for licensing information.
