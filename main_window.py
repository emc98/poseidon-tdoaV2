# main_window.py
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QStatusBar, QToolBar,
    QHBoxLayout, QVBoxLayout, QLabel, QFileDialog, QMessageBox,
    QGroupBox, QFormLayout, QCheckBox, QSpinBox, QPushButton
)
from PySide6.QtCore import QSize, Qt, QTimer, Slot, QSettings
from PySide6.QtGui import QAction, QKeySequence, QShortcut

from tracker3d import Tracker3D
from terminal_viewer import TerminalViewer
from least_square import get_dummy_position
import csv
import time
import os


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("3D Tracking Project")
        self.resize(1000, 700)
        
        # --- Main Container and Layout ---
        main_container = QWidget()
        main_container.setStyleSheet("background-color: white;") 
        main_layout = QHBoxLayout(main_container)
        
        # --- 1. Left Panel with Viewer and Terminal (stacked vertically) ---
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)

        self.tracker3d = Tracker3D(world_size=200, ring_radius=75)
        self.tracker3d.set_origin(0, 0, 0)
        left_layout.addWidget(self.tracker3d, 3)  

        self.terminal_viewer = TerminalViewer()
        left_layout.addWidget(self.terminal_viewer, 1)  

        main_layout.addWidget(left_panel, 3)  

        # --- 2. Side Panel: Control & Data ---
        side_panel = QWidget()
        side_panel.setFixedWidth(280) 
        side_panel.setStyleSheet("background-color: #1a1a1a; border-left: 2px solid #333;") 
        side_layout = QVBoxLayout(side_panel)
        side_layout.setAlignment(Qt.AlignTop)
        side_layout.setSpacing(12)
        side_layout.setContentsMargins(10, 10, 10, 10)
        
        # Header
        header_label = QLabel("Controls & Data Panel")
        header_label.setStyleSheet("font-size: 14px; font-weight: bold; margin-bottom: 10px; color: #eaeaea;")
        side_layout.addWidget(header_label)
        
        # A) Zoom Controls
        zoom_box = QGroupBox("Zoom Controls")
        zoom_layout = QHBoxLayout(zoom_box)
        btn_in = QPushButton("+"); btn_out = QPushButton("–")
        btn_fit = QPushButton("Fit"); btn_reset = QPushButton("Reset")
        for b in (btn_in, btn_out, btn_fit, btn_reset):
            b.setFixedWidth(60)
        zoom_layout.addWidget(btn_in); zoom_layout.addWidget(btn_out)
        zoom_layout.addWidget(btn_fit); zoom_layout.addWidget(btn_reset)
        side_layout.addWidget(zoom_box)
        
        btn_in.clicked.connect(lambda: self.tracker3d.zoom(0.9))
        btn_out.clicked.connect(lambda: self.tracker3d.zoom(1.1))
        btn_fit.clicked.connect(self.tracker3d.fit_to_content)
        btn_reset.clicked.connect(self.tracker3d.reset_view)
        
        # B) View Options
        box_vis = QGroupBox("View Options")
        form_v = QFormLayout(box_vis)
        self.chk_trail = QCheckBox("Show trail"); self.chk_trail.setChecked(True)
        self.chk_ring = QCheckBox("Show range ring"); self.chk_ring.setChecked(True)
        form_v.addRow(self.chk_trail)
        form_v.addRow(self.chk_ring)
        side_layout.addWidget(box_vis)
        self.chk_ring.toggled.connect(lambda v: self.tracker3d.ring.setVisible(v))
        self.chk_trail.toggled.connect(self.toggle_trails)
        
        # C) Simulation Settings
        box_sim = QGroupBox("Simulation")
        form_s = QFormLayout(box_sim)
        self.spd_hz = QSpinBox(); self.spd_hz.setRange(1, 60); self.spd_hz.setValue(20); self.spd_hz.setSuffix(" Hz")
        form_s.addRow("Update rate:", self.spd_hz)
        side_layout.addWidget(box_sim)
        
        # D) Target Metrics
        self.targets_box = QGroupBox("Targets")
        self.targets_form = QFormLayout(self.targets_box)
        self.lbl_t1 = QLabel("x=–  y=–  z=–")
        self.lbl_t2 = QLabel("x=–  y=–  z=–")
        self.targets_form.addRow("Target 1:", self.lbl_t1)
        self.targets_form.addRow("Target 2:", self.lbl_t2)
        side_layout.addWidget(self.targets_box)
        
        # E) Legend
        legend = QGroupBox("Legend")
        legend_lay = QVBoxLayout(legend)
        legend_lay.setSpacing(6)
        legend_lay.addWidget(self._swatch("#00e55a", "Us / Array (pyramid)"))
        legend_lay.addWidget(self._swatch("#1f88e5", "Target 1 (sphere + trail)"))
        legend_lay.addWidget(self._swatch("#ff9821", "Target 2 (sphere + trail)"))
        legend_lay.addWidget(self._swatch("#888888", "Range ring / grid"))
        side_layout.addWidget(legend)
        
        # Apply card styling to all group boxes
        card_style = """
        QGroupBox {
            margin-top: 12px; background:#111; border:1px solid #2a2a2a; border-radius:8px;
            padding: 10px; color:#eaeaea; font-weight:600;
        }
        QGroupBox::title { subcontrol-origin: margin; left: 12px; top: -6px; padding: 0 4px; }
        QLabel { color: #ddd; }
        QCheckBox { color: #ddd; }
        """
        for g in (zoom_box, box_vis, box_sim, self.targets_box, legend):
            g.setStyleSheet(card_style)
        
        side_layout.addStretch(1)
        main_layout.addWidget(side_panel, 1)

        self.setCentralWidget(main_container)

        # --- Status Bar ---
        self.setStatusBar(QStatusBar(self))
        self.statusBar().showMessage("Tracking stopped.")

        # --- Settings and File Management ---
        self._settings = QSettings("PreferredRxx", "POSEIDON")
        self._current_project_path = None
        self._current_csv_path = None
        
        # --- Menu Bar Setup ---
        self._build_file_menu()
        menu_bar = self.menuBar()
        tool_menu = menu_bar.addMenu("&Tools")
        help_menu = menu_bar.addMenu("&Help")
        tool_menu.addAction(QAction("Start 3D Simulation (One Target)", self, triggered=self.start_single_target_sim))
        tool_menu.addAction(QAction("Start 3D Simulation (Two Targets)", self, triggered=self.start_dual_target_sim))
        
        # --- Keyboard Shortcuts for Zoom ---
        QShortcut(QKeySequence.ZoomIn, self, activated=lambda: self.tracker3d.zoom(0.9))
        QShortcut(QKeySequence.ZoomOut, self, activated=lambda: self.tracker3d.zoom(1.1))
        QShortcut(QKeySequence("R"), self, activated=self.tracker3d.reset_view)
        QShortcut(QKeySequence("F"), self, activated=self.tracker3d.fit_to_content)
        
        # --- Multi-Target Initialization ---
        self.target_ids = []
        self.target_ids.append(self.tracker3d.add_target(color=(0.05, 0.49, 0.85, 1.0), radius=1.6))  # Blue
        self.target_ids.append(self.tracker3d.add_target(color=(1.0, 0.60, 0.13, 1.0), radius=1.6))  # Orange
        self.simulation_mode = None  # 'single' or 'dual'
        
        # --- Timer and Signal Setup ---
        self.target_history = []
        self.sim_timer = QTimer(self)
        self.sim_timer.timeout.connect(self.update_simulation)
        
        # CRITICAL FIX: Connect TerminalViewer's signal to the control slot
        self.terminal_viewer.tracking_toggled.connect(self.toggle_live_tracking)


    def _swatch(self, color_hex, label_text):
        """Create a color swatch with label for the legend."""
        row = QWidget()
        rlay = QHBoxLayout(row)
        rlay.setContentsMargins(0, 0, 0, 0)
        sq = QLabel()
        sq.setFixedSize(14, 14)
        sq.setStyleSheet(f"background:{color_hex}; border-radius:3px;")
        txt = QLabel(label_text)
        txt.setStyleSheet("color:#ddd; font-size: 11px;")
        rlay.addWidget(sq)
        rlay.addSpacing(8)
        rlay.addWidget(txt)
        rlay.addStretch(1)
        return row

    def toggle_trails(self, visible):
        """Toggle visibility of all target trails."""
        for t in self.tracker3d._targets:
            t["trail"].setVisible(visible)

    @Slot(bool)
    def toggle_live_tracking(self, is_tracking):
        """Starts or stops the main update timer based on the button state."""
        if is_tracking:
            if self.simulation_mode:
                hz = max(1, self.spd_hz.value())
                self.sim_timer.start(int(1000 / hz))
                self.statusBar().showMessage(f"Simulation started ({self.simulation_mode} target)...")
        else:
            self.sim_timer.stop()
            self.statusBar().showMessage("Simulation stopped.")

    def start_single_target_sim(self):
        """Start single target simulation from Tools menu."""
        self.simulation_mode = 'single'
        self.tracker3d.clear_all_trails()
        self.target_history = []
        # Show only first target, hide second
        self.tracker3d._targets[0]["mesh"].setVisible(True)
        self.tracker3d._targets[0]["trail"].setVisible(self.chk_trail.isChecked())
        self.tracker3d._targets[1]["mesh"].setVisible(False)
        self.tracker3d._targets[1]["trail"].setVisible(False)
        if not self.terminal_viewer.is_tracking:
            self.terminal_viewer.toggle_btn.click()
        self.statusBar().showMessage("Single target simulation started", 3000)

    def start_dual_target_sim(self):
        """Start dual target simulation from Tools menu."""
        self.simulation_mode = 'dual'
        self.tracker3d.clear_all_trails()
        self.target_history = []
        # Show both targets
        self.tracker3d._targets[0]["mesh"].setVisible(True)
        self.tracker3d._targets[0]["trail"].setVisible(self.chk_trail.isChecked())
        self.tracker3d._targets[1]["mesh"].setVisible(True)
        self.tracker3d._targets[1]["trail"].setVisible(self.chk_trail.isChecked())
        if not self.terminal_viewer.is_tracking:
            self.terminal_viewer.toggle_btn.click()
        self.statusBar().showMessage("Dual target simulation started", 3000)

    def update_simulation(self):
        """Update simulation based on current mode."""
        import math
        t = time.time()
        
        if self.simulation_mode == 'single':
            # Single target: circular motion
            x1 = 40 * math.cos(t * 0.6)
            y1 = 35 * math.sin(t * 0.4)
            z1 = -5 + 8 * math.sin(t * 0.3)
            self.tracker3d.update_target_i(self.target_ids[0], x1, y1, z1, add_to_trail=self.chk_trail.isChecked())
            self.lbl_t1.setText(f"x={x1:5.2f} m  y={y1:5.2f} m  z={z1:5.2f} m")
            self.lbl_t2.setText("–")
            self.terminal_viewer.log_message(f"Target 1: x={x1:.2f} m, y={y1:.2f} m, z={z1:.2f} m")
        
        elif self.simulation_mode == 'dual':
            # Target 1: Lissajous path
            x1 = 40 * math.cos(t * 0.6)
            y1 = 35 * math.sin(t * 0.4)
            z1 = -5 + 8 * math.sin(t * 0.3)
            # Target 2: circular with vertical bob
            x2 = -30 * math.cos(t * 0.45)
            y2 = 30 * math.sin(t * 0.45)
            z2 = -3 + 5 * math.cos(t * 0.25)
            
            self.tracker3d.update_target_i(self.target_ids[0], x1, y1, z1, add_to_trail=self.chk_trail.isChecked())
            self.tracker3d.update_target_i(self.target_ids[1], x2, y2, z2, add_to_trail=self.chk_trail.isChecked())
            
            self.lbl_t1.setText(f"x={x1:5.2f} m  y={y1:5.2f} m  z={z1:5.2f} m")
            self.lbl_t2.setText(f"x={x2:5.2f} m  y={y2:5.2f} m  z={z2:5.2f} m")
            self.terminal_viewer.log_message(f"T1: x={x1:.2f} m, y={y1:.2f} m, z={z1:.2f} m | T2: x={x2:.2f} m, y={y2:.2f} m, z={z2:.2f} m")

    def _build_file_menu(self):
        m = self.menuBar().addMenu("&File")
        m.addAction(QAction("New Project", self, shortcut=QKeySequence.New, triggered=self.on_new_project))
        m.addAction(QAction("Open…", self, shortcut=QKeySequence.Open, triggered=self.on_open_project))
        m.addSeparator()
        m.addAction(QAction("Save CSV", self, shortcut=QKeySequence.Save, triggered=self.on_save_csv))
        m.addAction(QAction("Save CSV As…", self, shortcut=QKeySequence("Ctrl+Shift+S"), triggered=self.on_save_csv_as))
        m.addSeparator()
        self._recent_menu = m.addMenu("Open Recent")
        self._refresh_recent_menu()
        m.addSeparator()
        m.addAction(QAction("Quit", self, shortcut=QKeySequence.Quit, triggered=self.close))

    def _refresh_recent_menu(self):
        self._recent_menu.clear()
        files = self._settings.value("recentFiles", [], list)
        if not files:
            a = self._recent_menu.addAction("(No recent files)")
            a.setEnabled(False)
            return
        for p in files[:5]:
            act = self._recent_menu.addAction(p)
            act.triggered.connect(lambda _, path=p: self._open_project_path(path))

    def _remember_recent(self, path: str):
        files = self._settings.value("recentFiles", [], list)
        if path in files:
            files.remove(path)
        files.insert(0, path)
        self._settings.setValue("recentFiles", files[:10])
        self._refresh_recent_menu()

    def on_new_project(self):
        self.tracker3d.clear_all_trails()
        self.target_history = []
        self._current_project_path = None
        self._current_csv_path = None
        self.simulation_mode = None
        self.lbl_t1.setText("x=–  y=–  z=–")
        self.lbl_t2.setText("x=–  y=–  z=–")
        self.statusBar().showMessage("New project", 2500)

    def on_open_project(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Project", "", "POSEIDON Project (*.json);;All Files (*)")
        if path:
            self._open_project_path(path)

    def _open_project_path(self, path: str):
        try:
            self._current_project_path = path
            self._remember_recent(path)
            self.statusBar().showMessage(f"Opened: {os.path.basename(path)}", 2500)
        except Exception as e:
            QMessageBox.critical(self, "Open Failed", str(e))

    def on_save_csv(self):
        if not self._current_csv_path:
            return self.on_save_csv_as()
        self._write_csv(self._current_csv_path)

    def on_save_csv_as(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save CSV", "poseidon_results.csv", "CSV Files (*.csv)")
        if not path:
            return
        if not path.lower().endswith(".csv"):
            path += ".csv"
        self._current_csv_path = path
        self._write_csv(path)

    def _write_csv(self, path: str):
        try:
            rows = self._collect_rows_for_export()
            with open(path, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=[
                    "timestamp", "target_id", "est_x_m", "est_y_m", "est_z_m", "error_m", "n_sensors", "tdoa_residual_rms", "note"
                ])
                writer.writeheader()
                writer.writerows(rows)
            self.statusBar().showMessage(f"Saved: {os.path.basename(path)}", 2500)
            self._remember_recent(path)
        except Exception as e:
            QMessageBox.critical(self, "Save Failed", str(e))

    def _collect_rows_for_export(self):
        rows = []
        for target in self.target_history:
            t = target.timestamp
            x, y, z = target.get_position_tuple()
            # Determine target_id based on position or default to 1
            target_id = getattr(target, 'target_id', 1)
            rows.append({
                "timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
                "target_id": str(target_id),
                "est_x_m": f"{x:.3f}",
                "est_y_m": f"{y:.3f}",
                "est_z_m": f"{z:.3f}",
                "error_m": f"{target.error_m:.3f}",
                "n_sensors": str(target.n_sensors),
                "tdoa_residual_rms": f"{target.tdoa_residual_rms:.6f}",
                "note": target.note
            })
        return rows

    def closeEvent(self, event):
        """Called when the window is closed."""
        super().closeEvent(event)