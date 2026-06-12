from PySide6.QtWidgets import (
    QMainWindow, QToolBar, QStatusBar, QSplitter, QLabel,
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from app.control_panel import ControlPanel
from render.vtk_widget import VtkWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("QPy-EIT")
        self.resize(1200, 750)

        self._create_ui()
        self._create_toolbar()
        self._create_statusbar()

        self._running = False
        self._saving = False

    def _create_ui(self):
        splitter = QSplitter(Qt.Horizontal)
        self.control_panel = ControlPanel()
        self.vtk_widget = VtkWidget()
        splitter.addWidget(self.control_panel)
        splitter.addWidget(self.vtk_widget)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([300, 900])
        self.setCentralWidget(splitter)

    def _create_toolbar(self):
        toolbar = QToolBar("控制")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        self.start_action = QAction("开始成像", self)
        self.start_action.triggered.connect(self._on_start)
        toolbar.addAction(self.start_action)

        self.stop_action = QAction("停止", self)
        self.stop_action.setEnabled(False)
        self.stop_action.triggered.connect(self._on_stop)
        toolbar.addAction(self.stop_action)

        self.save_action = QAction("保存数据", self)
        self.save_action.setEnabled(False)
        self.save_action.triggered.connect(self._on_save_toggle)
        toolbar.addAction(self.save_action)

    def _create_statusbar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_label = QLabel("就绪")
        self.status_bar.addWidget(self.status_label)

    def _update_status(self, text):
        self.status_label.setText(text)

    def _on_start(self):
        self.vtk_widget.activate()
        params = self.control_panel.get_params()
        self._running = True
        self.start_action.setEnabled(False)
        self.stop_action.setEnabled(True)
        self.save_action.setEnabled(True)
        self._update_status("● 运行中")
        print(f"[Start] params={params}")

    def _on_stop(self):
        if self._saving:
            self._stop_save()
        self.vtk_widget.deactivate()
        self._running = False
        self.start_action.setEnabled(True)
        self.stop_action.setEnabled(False)
        self.save_action.setEnabled(False)
        self.save_action.setText("保存数据")
        self._update_status("已停止")
        print("[Stop]")

    def _on_save_toggle(self):
        if self._saving:
            self._stop_save()
        else:
            self._start_save()

    def _start_save(self):
        self._saving = True
        self.save_action.setText("停止保存")
        self._update_status("● 保存中")
        print("[Save Start]")

    def _stop_save(self):
        self._saving = False
        self.save_action.setText("保存数据")
        self._update_status("● 运行中")
        print("[Save Stop]")
