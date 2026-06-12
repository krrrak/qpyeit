from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QFormLayout,
    QComboBox, QLineEdit, QPushButton, QLabel, QHBoxLayout,
)
from PySide6.QtCore import Signal, Qt, QProcess
from core.config import ALGORITHMS


class ControlPanel(QWidget):
    config_changed = Signal(dict)
    data_source_connected = Signal(str)
    data_source_disconnected = Signal()
    bridge_status_changed = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumWidth(260)
        self.setMaximumWidth(320)
        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        self._bridge_process = None
        self._source_connected = False

        self._build_imaging_group(layout)
        self._build_data_source_group(layout)
        self._build_advanced_group(layout)
        layout.addStretch()

    def _build_imaging_group(self, parent_layout):
        group = QGroupBox("成像设置")
        form = QFormLayout(group)

        self.method_combo = QComboBox()
        self.method_combo.addItems(["绝对成像", "差分成像"])
        self.method_combo.currentIndexChanged.connect(self._on_method_changed)
        form.addRow("方法", self.method_combo)

        self.algorithm_combo = QComboBox()
        self.algorithm_combo.addItems(ALGORITHMS["absolute"])
        form.addRow("算法", self.algorithm_combo)

        self.n_el_combo = QComboBox()
        self.n_el_combo.addItems(["8", "16", "32", "64"])
        self.n_el_combo.setCurrentText("16")
        form.addRow("电极数", self.n_el_combo)

        self.baseline_button = QPushButton("选择基线文件")
        self.baseline_button.setVisible(False)
        form.addRow("基线数据", self.baseline_button)

        parent_layout.addWidget(group)

    def _build_data_source_group(self, parent_layout):
        group = QGroupBox("数据来源")
        form = QFormLayout(group)

        addr_row = QHBoxLayout()
        self.zmq_address = QLineEdit("tcp://127.0.0.1:5555")
        self.connect_btn = QPushButton("连接")
        self.connect_btn.clicked.connect(self._on_connect_toggle)
        addr_row.addWidget(self.zmq_address)
        addr_row.addWidget(self.connect_btn)
        form.addRow("地址", addr_row)

        self.source_status = QLabel("未连接")
        self.source_status.setStyleSheet("color: gray")
        form.addRow("状态", self.source_status)

        sep = QLabel("── 或启动本地转发 ──")
        sep.setAlignment(Qt.AlignCenter)
        sep.setStyleSheet("color: gray; margin: 4px 0")
        form.addRow(sep)

        relay_row = QHBoxLayout()
        self.relay_status = QLabel("未运行")
        self.relay_status.setStyleSheet("color: gray")
        self.relay_btn = QPushButton("启动本地桥接器转发")
        self.relay_btn.clicked.connect(self._on_relay_toggle)
        relay_row.addWidget(self.relay_status)
        relay_row.addWidget(self.relay_btn)
        form.addRow(relay_row)

        parent_layout.addWidget(group)

    def _build_advanced_group(self, parent_layout):
        group = QGroupBox("高级设置")
        form = QFormLayout(group)

        self.dist_exc = QLineEdit("1")
        self.dist_exc.setValidator(self._int_validator(1, 32))
        form.addRow("激励间距", self.dist_exc)

        self.step_meas = QLineEdit("1")
        self.step_meas.setValidator(self._int_validator(1, 32))
        form.addRow("测量步长", self.step_meas)

        self.mesh_size = QLineEdit("0.1")
        form.addRow("单元尺寸", self.mesh_size)

        self.start_el_combo = QComboBox()
        self.start_el_combo.addItems(["第一个电极", "电流源流入电极"])
        form.addRow("起始编号", self.start_el_combo)

        parent_layout.addWidget(group)

    def _int_validator(self, bottom, top):
        from PySide6.QtGui import QIntValidator
        return QIntValidator(bottom, top)

    def _on_method_changed(self, index):
        key = "absolute" if index == 0 else "differential"
        self.algorithm_combo.clear()
        self.algorithm_combo.addItems(ALGORITHMS[key])
        self.baseline_button.setVisible(index == 1)

    def _on_connect_toggle(self):
        if self._source_connected:
            self._disconnect_source()
        else:
            self._connect_source()

    def _connect_source(self):
        addr = self.zmq_address.text().strip()
        if not addr:
            self.source_status.setText("地址无效")
            self.source_status.setStyleSheet("color: red")
            return
        self._source_connected = True
        self.connect_btn.setText("断开")
        self.source_status.setText("已连接")
        self.source_status.setStyleSheet("color: green")
        self.zmq_address.setEnabled(False)
        self.data_source_connected.emit(addr)

    def _disconnect_source(self):
        self._source_connected = False
        self.connect_btn.setText("连接")
        self.source_status.setText("未连接")
        self.source_status.setStyleSheet("color: gray")
        self.zmq_address.setEnabled(True)
        self.data_source_disconnected.emit()

    def _on_relay_toggle(self):
        if self._bridge_process is not None:
            self._stop_relay()
        else:
            self._start_relay()

    def _start_relay(self):
        self._bridge_process = QProcess(self)
        self._bridge_process.finished.connect(self._on_relay_finished)

        bridge_path = self._find_bridge_script()
        if not bridge_path:
            self.relay_status.setText("错误: 找不到脚本")
            self.relay_status.setStyleSheet("color: red")
            self._bridge_process = None
            return

        addr = self.zmq_address.text()
        self._bridge_process.start("python3", [bridge_path, "--zmq", addr])

        self.relay_btn.setText("停止转发")
        self.relay_status.setText("运行中")
        self.relay_status.setStyleSheet("color: green")
        self.bridge_status_changed.emit(True)

    def _stop_relay(self):
        if self._bridge_process is None:
            return
        self._bridge_process.terminate()
        if not self._bridge_process.waitForFinished(3000):
            self._bridge_process.kill()
        self._bridge_process = None

        self.relay_btn.setText("启动本地桥接器转发")
        self.relay_status.setText("未运行")
        self.relay_status.setStyleSheet("color: gray")
        self.bridge_status_changed.emit(False)

    def _on_relay_finished(self, exit_code, exit_status):
        self._bridge_process = None
        self.relay_btn.setText("启动本地桥接器转发")
        self.relay_status.setText("已停止")
        self.relay_status.setStyleSheet("color: red")
        self.bridge_status_changed.emit(False)

    def _find_bridge_script(self):
        import os
        candidates = [
            os.path.join(os.path.dirname(__file__), "..", "bridge", "bridge_main.py"),
            os.path.join(os.getcwd(), "bridge", "bridge_main.py"),
        ]
        for p in candidates:
            if os.path.isfile(p):
                return os.path.abspath(p)
        return None

    def get_params(self) -> dict:
        return {
            "method": "absolute" if self.method_combo.currentIndex() == 0 else "differential",
            "algorithm": self.algorithm_combo.currentText(),
            "n_el": int(self.n_el_combo.currentText()),
            "dist_exc": int(self.dist_exc.text() or 1),
            "step_meas": int(self.step_meas.text() or 1),
            "mesh_size": float(self.mesh_size.text() or 0.1),
            "start_el": self.start_el_combo.currentIndex(),
            "zmq_address": self.zmq_address.text(),
            "baseline_file": self.baseline_button.text(),
        }
