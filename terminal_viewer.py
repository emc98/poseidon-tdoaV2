# terminal_viewer.py
from PySide6.QtWidgets import QWidget, QVBoxLayout, QPlainTextEdit, QPushButton
from PySide6.QtCore import Signal # CRITICAL FIX: Add Signal

# This import is no longer strictly necessary for this file, but can be kept.
# from least_square import estimate_position 

class TerminalViewer(QWidget):
    # CRITICAL FIX: Define a Signal to communicate the button click to MainWindow
    tracking_toggled = Signal(bool) 
    
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)

        # Terminal display
        self.terminal = QPlainTextEdit()
        self.terminal.setReadOnly(True)
        # ... (rest of setup remains the same) ...

        layout.addWidget(self.terminal)

        # Control button
        self.toggle_btn = QPushButton("Start Tracking")
        layout.addWidget(self.toggle_btn)

        # CRITICAL FIX: Remove QTimer logic (self.timer, self.timer.timeout.connect...)
        
        # Connect the button click to the exposed signal
        self.toggle_btn.clicked.connect(self._button_clicked)
        self.is_tracking = False

    def _button_clicked(self):
        # Update internal state and button text
        self.is_tracking = not self.is_tracking
        if self.is_tracking:
            self.toggle_btn.setText("Stop Tracking")
        else:
            self.toggle_btn.setText("Start Tracking")
        
        # Emit the signal so MainWindow can start/stop its single timer
        self.tracking_toggled.emit(self.is_tracking)

    def log_message(self, text: str):
        """Append text to the terminal display."""
        self.terminal.appendPlainText(text)