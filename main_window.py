# main_window.py
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QStatusBar, QToolBar,
    QHBoxLayout, QVBoxLayout, QLabel 
)
from PySide6.QtCore import QSize, Qt, QTimer, Slot
from PySide6.QtGui import QAction 

from viewer_canvas import ViewerCanvas
from terminal_viewer import TerminalViewer
from least_square import get_dummy_position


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

        self.viewer_canvas = ViewerCanvas()
        left_layout.addWidget(self.viewer_canvas, 3)  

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

        # --- Menu Bar Setup ---
        menu_bar = self.menuBar()
        file_menu = menu_bar.addMenu("&File")
        tool_menu = menu_bar.addMenu("&Tools")
        help_menu = menu_bar.addMenu("&Help")
        exit_action = QAction("E&xit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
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
        
        # 5. Update the 3D Viewer
        self.viewer_canvas.update_data(x, y, z)

    def closeEvent(self, event):
        """Called when the window is closed."""
        super().closeEvent(event)