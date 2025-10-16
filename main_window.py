# main_window.py
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QStatusBar, QToolBar,
    QHBoxLayout, QVBoxLayout, QLabel, QFileDialog, QMessageBox
)
from PySide6.QtCore import QSize, Qt, QTimer, Slot, QSettings
from PySide6.QtGui import QAction, QKeySequence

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

        # --- 2. Side Panel ---
        side_panel = QWidget()
        side_panel.setFixedWidth(250) 
        side_panel.setStyleSheet("background-color: #E0E0E0; border-left: 2px solid black;") 
        side_layout = QVBoxLayout(side_panel)
        side_layout.setAlignment(Qt.AlignTop)
        
        header_label = QLabel("Controls & Data Panel")
        header_label.setStyleSheet("font-size: 14px; font-weight: bold; margin-bottom: 10px;")
        side_layout.addWidget(header_label)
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
        tool_menu.addAction("Start 3D Simulation")
        
        # --- Timer and Signal Setup ---
        self.target_history = []
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_terminal_and_viewer)
        
        # CRITICAL FIX: Connect TerminalViewer's signal to the control slot
        self.terminal_viewer.tracking_toggled.connect(self.toggle_live_tracking)


    @Slot(bool)
    def toggle_live_tracking(self, is_tracking):
        """Starts or stops the main update timer based on the button state."""
        if is_tracking:
            self.timer.start(2000)
            self.statusBar().showMessage("Tracking started...")
        else:
            self.timer.stop()
            self.statusBar().showMessage("Tracking stopped.")

    # Central update method
    def update_terminal_and_viewer(self):
        # 1. Retrieve the Target object 
        current_target = get_dummy_position() 
        
        # 2. Extract coordinates 
        x, y, z = current_target.get_position_tuple() 
        
        # 3. Store the object (optional)
        self.target_history.append(current_target)
        
        # 4. Log the data
        self.terminal_viewer.log_message(str(current_target))
        
        # 5. Update the 3D Tracker
        self.tracker3d.update_target(x, y, z, add_to_trail=True)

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
        self.tracker3d.clear_trail()
        self.target_history = []
        self._current_project_path = None
        self._current_csv_path = None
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
                    "timestamp", "est_x_m", "est_y_m", "est_z_m", "error_m", "n_sensors", "tdoa_residual_rms", "note"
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
            rows.append({
                "timestamp": t.strftime("%Y-%m-%d %H:%M:%S"),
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