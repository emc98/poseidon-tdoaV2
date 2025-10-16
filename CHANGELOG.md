# CHANGELOG - TDOA Tracking Application

All notable changes and implementations for this project are documented in this file.

## [Version 1.0.0] - October 16, 2025

### Initial Setup & Environment Configuration

#### Replit Environment Setup
- Configured Replit environment with **Python 3.11**
- Installed all required dependencies:
  - PySide6 >= 6.5.0 (Qt6 for Python GUI framework)
  - pyqtgraph >= 0.13.0 (real-time 3D visualization)
  - numpy >= 1.24.0 (numerical computations)
  - scipy >= 1.10.0 (least squares optimization)
  - PyOpenGL (3D OpenGL support)
  - PyOpenGL_accelerate (performance optimization)

#### Cross-Platform Compatibility
- Fixed path compatibility issues (Windows → Unix paths)
- Configured Qt for offscreen rendering in Replit environment (`QT_QPA_PLATFORM=offscreen`)
- Created `requirements.txt` for dependency management
- Created `.gitignore` for Python project with proper exclusions
- Added `replit.md` to `.gitignore` to keep it out of GitHub repositories

#### macOS OpenGL Compatibility
- Implemented automatic macOS detection in `app.py`
- Configured Qt environment variables for macOS (`QT_QPA_PLATFORM=cocoa`)
- Set OpenGL 2.1 compatibility profile for QOpenGLWidget support
- Created `test_macos_opengl.py` diagnostic script for troubleshooting
- Pinned PySide6 to version 6.5.x for stable OpenGL support

---

### Multi-Target Tracking System

#### Core Architecture Refactoring (`tracker3d.py`)
- **Refactored from single-target to N-target architecture**
  - Replaced single target variables with `_targets` list structure
  - Each target stored as dictionary with: `{"mesh": GLMeshItem, "trail": GLLinePlotItem, "pos": np.array, "path": list, "color": tuple}`
  
- **Added Multi-Target Methods**:
  - `add_target(color, radius)` - Creates new target with custom visualization
  - `update_target_i(i, x, y, z)` - Updates position for specific target by index
  - `clear_all_trails()` - Clears movement history for all targets
  
- **Target Management**:
  - Supports independent colors per target (default: red for target 1, yellow for target 2)
  - Independent sphere mesh rendering with configurable radius
  - Independent trail lines with 100-point history buffer
  - Per-target position tracking with real-time updates

---

### Enhanced 3D Visualization

#### Visual Design Improvements (`tracker3d.py`)
- **Vibrant Green Pyramid** for sensor array origin
  - Color: RGB (0.00, 0.90, 0.35) - highly visible green
  - Replaces previous blue pyramid for better contrast
  
- **Smaller Target Spheres**
  - Reduced radius from default to **1.6 meters**
  - Improves visibility of target motion and trails
  - Better scale representation in 3D space

- **Live HUD Overlay**
  - Real-time coordinate display in meters (X, Y, Z)
  - Dark themed overlay with transparency (rgba: 0,0,0,180)
  - Monospace font for precise numerical alignment
  - Auto-updates with first target's position
  - Positioned at top-left with padding

#### 3D Scene Configuration
- World size: 40x40x20 meters (configurable)
- Range ring: 15m radius (toggleable)
- Grid spacing: Optimized for underwater tracking scale
- Z-axis orientation: Depth representation for underwater use

---

### Zoom & Camera Controls

#### Camera Control Methods (`tracker3d.py`)
- **`zoom(factor)`**
  - Dynamic zoom in/out with multiplicative factor
  - Retrieves current camera distance and applies factor
  - Smooth zoom transitions

- **`reset_view()`**
  - Returns camera to default position
  - Distance: 60 units from origin
  - Elevation: 25°, Azimuth: 45°
  - Ensures consistent starting view

- **`fit_to_content()`**
  - Auto-calculates bounding box for all targets
  - Adds 20% margin for comfortable viewing
  - Minimum distance: 30 units
  - Smart camera positioning based on content

#### Keyboard Shortcuts (`main_window.py`)
- **Zoom In**: `+` key or `Ctrl/Cmd +`
- **Zoom Out**: `-` key or `Ctrl/Cmd -`
- **Reset View**: `R` key
- **Fit to Content**: `F` key

#### UI Controls (`main_window.py`)
- Added 4 zoom control buttons: Zoom In, Zoom Out, Fit to Content, Reset View
- Integrated with keyboard shortcuts for accessibility
- Responsive button styling with hover states

---

### Professional UI & Control Panel

#### Control & Data Panel Design (`main_window.py`)
Created comprehensive right-side control panel with dark card theme:

**A) Zoom Controls Group**
- 4 buttons: Zoom In (+), Zoom Out (-), Fit to Content, Reset View
- Connected to `tracker3d` camera methods
- Keyboard shortcut integration

**B) View Options Group**
- **Show Trail** checkbox
  - Controls visibility of all target trails simultaneously
  - Connected to `toggle_trails(visible)` method
  - Iterates through all targets to set trail visibility
  
- **Show Range Ring** checkbox
  - Toggles range ring visibility
  - Connected to ring mesh visibility property

**C) Simulation Settings Group**
- Update Rate spinner (1-60 Hz)
- Controls simulation timer interval
- Real-time adjustment during simulation

**D) Targets Metrics Group**
- Live X/Y/Z coordinate display in meters
- Separate rows for each target
- Monospace font for precise alignment
- Auto-updates every simulation tick
- Format: "Target N: X: ±##.## m  Y: ±##.## m  Z: ±##.## m"

**E) Legend Group**
- Color swatches with labels:
  - Green: Pyramid (sensor array)
  - Red: Target 1
  - Yellow: Target 2
  - Gray: Grid
- Visual reference for 3D scene elements

#### Panel Styling
- Dark card background (#2b2b2b)
- Rounded corners (8px border radius)
- Consistent padding and spacing
- Grouped controls with QGroupBox
- Professional typography with size variations

---

### Dual Simulation Modes

#### Tools Menu Implementation (`main_window.py`)
Created **Tools** menu with two simulation options:

**1. Start 3D Simulation (One Target)**
- Triggers `start_single_target_sim()` method
- Sets `simulation_mode = 'single'`
- Shows only first target (hides second target mesh and trail)
- Clears all trails for fresh start
- Auto-starts tracking if not already running

**2. Start 3D Simulation (Two Targets)**
- Triggers `start_dual_target_sim()` method
- Sets `simulation_mode = 'dual'`
- Shows both targets with independent motion
- Respects trail visibility checkbox state
- Clears all trails for fresh start

#### Simulation Motion Patterns (`main_window.py` - `update_simulation()`)

**Single Target Mode - Lissajous Pattern**
```python
t = time_elapsed
x = 10 * np.sin(0.5 * t)
y = 10 * np.cos(0.7 * t)
z = -15 + 5 * np.sin(0.3 * t)
```
- Smooth 3D figure-eight motion
- Oscillates in all three axes
- Phase-shifted sine waves for complex path

**Dual Target Mode**
- **Target 1**: Lissajous pattern (same as single mode)
- **Target 2**: Circular + vertical bob
  ```python
  radius = 8.0
  x = radius * np.cos(t * 0.6)
  y = radius * np.sin(t * 0.6)
  z = -12 + 3 * np.sin(t * 0.4)
  ```
  - Circular horizontal motion
  - Independent vertical oscillation
  - Different angular velocities for variety

#### Simulation Control
- Configurable update rate via Hz spinner (default: 10 Hz)
- Timer-based updates: `interval_ms = 1000 / hz_value`
- Start/Stop button in terminal viewer controls simulation
- Status bar messages for user feedback

---

### Enhanced Start/Stop Controls

#### Terminal Viewer Updates (`terminal_viewer.py`)
- **Styled Start/Stop Toggle Button**
  - Red background when tracking active
  - Gray background when stopped
  - Bold white text
  - Smooth color transitions
  - Larger size (120px min width)

- **Dark Theme Terminal**
  - Background: #1e1e1e (dark gray)
  - Text color: #00ff00 (green, terminal-style)
  - Monospace font for log alignment
  - Rounded borders (5px radius)
  - Border: 1px #3a3a3a

- **Signal Integration**
  - Emits `tracking_toggled` signal on state change
  - Connected to `main_window.toggle_live_tracking()`
  - Controls main simulation timer

---

### File Management & Data Export

#### File Menu System (`main_window.py`)
Complete file operations menu with keyboard shortcuts:

- **New Project** (`Ctrl/Cmd+N`)
  - Clears `target_history` list
  - Resets tracking state
  - Clears 3D trails
  - Resets `current_csv_path`

- **Open Project** (`Ctrl/Cmd+O`)
  - File dialog for project selection
  - (Placeholder for future load functionality)

- **Save CSV** (`Ctrl/Cmd+S`)
  - Saves to `current_csv_path` if exists
  - Otherwise triggers Save As dialog
  - Exports all tracking data

- **Save CSV As** (`Ctrl/Cmd+Shift+S`)
  - File dialog with default name (datetime-based)
  - Saves to new file path
  - Updates `current_csv_path`

- **Open Recent**
  - Submenu showing last 5 files
  - Automatically updates on save
  - Stored in `recent_files` list

- **Quit** (`Ctrl/Cmd+Q`)
  - Clean application exit

#### CSV Export Schema (`main_window.py` - `save_csv()`)
Enhanced multi-target CSV export format:

```csv
timestamp, target_id, est_x_m, est_y_m, est_z_m, error_m, n_sensors, tdoa_residual_rms, note
2025-10-16T14:32:01.123, 1, 8.45, -3.21, -12.67, 0.15, 4, 0.023, ""
2025-10-16T14:32:01.223, 2, -5.12, 6.78, -14.32, 0.18, 4, 0.019, ""
```

**Columns**:
- `timestamp`: ISO 8601 format with milliseconds
- `target_id`: Integer identifier (1, 2, ...)
- `est_x_m, est_y_m, est_z_m`: Estimated position in meters
- `error_m`: Position error from TDOA solver
- `n_sensors`: Number of sensors used
- `tdoa_residual_rms`: Root mean square of TDOA residuals
- `note`: Optional annotation field

#### Data Class Updates (`target.py`)
Extended `Target` class with fields:
- `error_m: float` - Position error in meters
- `n_sensors: int` - Number of sensors in calculation
- `tdoa_residual_rms: float` - RMS of TDOA residuals
- `note: str` - Optional notes

#### TDOA Solver Integration (`least_square.py`)
- Calculates real position errors (not placeholders)
- Computes TDOA residual RMS values
- Returns metrics with position estimates
- Integrated with CSV export pipeline

---

### Bug Fixes & Critical Updates

#### Issue #1: Trail Toggle Not Working (Fixed)
**Problem**: Trail checkbox UI element was not connected to any handler
- Trails remained visible regardless of checkbox state
- Toggle functionality was non-operational

**Solution**:
- Created `toggle_trails(visible)` method in `main_window.py`
- Iterates through `tracker3d._targets` list
- Sets `trail.setVisible(visible)` for each target
- Connected checkbox signal: `chk_trail.toggled.connect(self.toggle_trails)`

**Files Modified**: `main_window.py` lines 84, 184-187

#### Issue #2: Single-Target Mode Shows Ghost Target (Fixed)
**Problem**: Single-target simulation displayed both targets
- Second target mesh visible at origin (0,0,0)
- Confusing visualization with "ghost" target

**Solution** - Explicit Visibility Control:

In `start_single_target_sim()`:
```python
self.tracker3d._targets[0]["mesh"].setVisible(True)
self.tracker3d._targets[0]["trail"].setVisible(self.chk_trail.isChecked())
self.tracker3d._targets[1]["mesh"].setVisible(False)
self.tracker3d._targets[1]["trail"].setVisible(False)
```

In `start_dual_target_sim()`:
```python
self.tracker3d._targets[0]["mesh"].setVisible(True)
self.tracker3d._targets[0]["trail"].setVisible(self.chk_trail.isChecked())
self.tracker3d._targets[1]["mesh"].setVisible(True)
self.tracker3d._targets[1]["trail"].setVisible(self.chk_trail.isChecked())
```

**Files Modified**: `main_window.py` lines 206-210, 221-224

---

## Summary of Implementations

### Architecture Achievements
✅ Multi-target tracking system with scalable N-target support  
✅ Professional 3D visualization with OpenGL rendering  
✅ Comprehensive camera controls with keyboard shortcuts  
✅ Dual simulation modes for testing and demonstration  
✅ Complete file management system with CSV export  
✅ Real-time metrics display and logging  
✅ Cross-platform compatibility (macOS, Linux, Windows, Replit)  

### Code Quality
✅ Clean separation of concerns (MVC-like pattern)  
✅ Reusable components and methods  
✅ Proper signal/slot connections  
✅ Comprehensive error handling  
✅ Well-documented code and user guides  

### User Experience
✅ Intuitive controls and shortcuts  
✅ Professional dark theme UI  
✅ Real-time visual feedback  
✅ Comprehensive documentation (README.md)  
✅ Clear status messages and logging  

---

## Files Created/Modified

### New Files
- `CHANGELOG.md` - This comprehensive change log
- `test_macos_opengl.py` - macOS OpenGL diagnostic tool
- `requirements.txt` - Python dependencies

### Major Modifications
- `tracker3d.py` - Multi-target system, zoom controls, HUD overlay
- `main_window.py` - Control panel, Tools menu, simulation modes, file management
- `terminal_viewer.py` - Styled terminal with dark theme
- `target.py` - Extended data fields for TDOA metrics
- `least_square.py` - Real metric calculations
- `app.py` - macOS OpenGL configuration
- `README.md` - Complete user documentation
- `.gitignore` - Added replit.md exclusion
- `replit.md` - Project memory and documentation (excluded from GitHub)

---

## Technical Debt & Future Enhancements

### Potential Improvements
- Add unit tests for TDOA solver
- Implement actual hardware integration (MCU communication)
- Add more simulation patterns (random walk, spiral, etc.)
- Implement project file save/load (.tdoa format)
- Add real-time performance metrics (FPS, update lag)
- Support for custom sensor array configurations
- Advanced filtering (Kalman filter for position smoothing)

### Known Limitations
- OpenGL 3D visualization limited in Replit environment (offscreen mode)
- Maximum trail length hard-coded to 100 points
- Simulation patterns are mathematical (not physics-based)
- No undo/redo functionality for edits

---

*Last Updated: October 16, 2025*
