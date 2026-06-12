# QPy-EIT 架构设计文档

## 一、总体架构

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│  ┌──────────────┐    ZeroMQ PUB tcp://*:5555                │
│  │    Bridge    │ ──────────────────────────┐               │
│  │  (独立进程)   │     原始测量数据           │               │
│  │              │                           │               │
│  │ ·Serial适配  │                           ▼               │
│  │ ·USB适配     │                   ┌───────────────┐       │
│  │ ·TCP适配     │                   │  主应用        │       │
│  │ ·文件回放     │                   │  (PySide6)    │       │
│  └──────────────┘                   │               │       │
│       ▲                             │ ControlPanel  │       │
│       │ QProcess 启动                │  (参数配置)    │       │
│       └─────────────────────────────┤               │       │
│                                     │ 工具栏:       │       │
│                                     │ 开始/停止/保存 │       │
│                                     └───────┬───────┘       │
│                                             │               │
│                                     QProcess 启动           │
│                                             │               │
│                               ┌─────────────▼──────────┐    │
│                               │  Python 渲染进程         │    │
│                               │  (独立 PyVista 窗口)     │    │
│                               │                         │    │
│                               │  ZMQ SUB :5555          │    │
│                               │    → pyEIT 重建          │    │
│                               │    → PyVista 3D 动画     │    │
│                               │    → File I/O 写盘       │    │
│                               └─────────────────────────┘    │
│                                                             │
│  数据目录: saved_data/<timestamp>/                           │
│    ├── metadata.json                                        │
│    ├── setting.json                                         │
│    ├── frame_000001.bin                                     │
│    └── ...                                                  │
└─────────────────────────────────────────────────────────────┘
```

### 核心原则

| 原则 | 说明 |
|------|------|
| ZeroMQ 范围 | 仅 Bridge ↔ 应用之间传输原始测量数据 |
| 计算+渲染 | 合并在独立 Python 进程中（PyVista 自管窗口），无 QT 内嵌 |
| pyEIT | 不重构，直接 import |
| 渲染方式 | PyVista 独立顶层窗口，通过 QProcess 启动/停止 |
| File I/O | 只存原始测量数据，不存重建结果 |
| Bridge | 可从控制面板通过 QProcess 启动本地桥接器转发 |

---

## 二、进程模型

```
┌─ PySide6 主进程 ─────────────────────┐    ┌─ Python 渲染进程 ─────────────┐
│                                      │    │                              │
│  ControlPanel (参数配置)              │    │  ZMQ SUB :5555                │
│  ├─ 成像设置 (方法/算法/电极)          │    │     ↓                        │
│  ├─ 数据来源 (地址/连接/桥接器转发)     │ Q  │  pyEIT 重建                   │
│  ├─ 高级设置 (间距/步长/单元/起始)     │ P  │     ↓  同进程直接传 numpy      │
│  └─ get_params() → 启动时传给渲染进程   │ r  │  PyVista 3D 渲染              │
│                                      │ o  │     │  (独立窗口，可旋转缩放)    │
│  QToolBar: 开始成像 / 停止 / 保存数据   │ c  │  ┌─ Pseudo3DStack (层叠缓冲)  │
│                                      │ e  │  ├─ Delaunay3D (仅初始化一次) │
│                                      │ s  │  ├─ Contour 等值面            │
│                                      │ s  │  └─ RenderWindow.Render()    │
│                                      │    │     ↓                        │
│                                      │    │  File I/O 写盘 (原始数据)     │
│                                      │    │     ↓                        │
│                                      │    │  saved_data/<timestamp>/      │
└──────────────────────────────────────┘    └──────────────────────────────┘
```

**关键原则：**
- 计算→渲染：**零 IPC** — 同一 Python 进程内，numpy 数组直接传给 PyVista
- PyVista 自管窗口 — 无 Qt 嵌入，无 X11 冲突
- 主进程通过 QProcess 启动/终止渲染进程
- ZeroMQ 仅在 Bridge → 渲染进程之间传输原始数据

---

## 三、目录结构

```
qpy-eit/
├── app/                           # PySide6 控制面板
│   ├── __init__.py
│   ├── main.py                    # 入口
│   ├── main_window.py             # 主窗口（工具栏+控制面板+状态栏）
│   ├── control_panel.py           # 参数配置面板 + 数据来源 + 桥接器控制
│   └── settings.py                # QSettings 持久化
│
├── core/                          # 计算引擎 (在渲染进程中使用)
│   ├── __init__.py
│   ├── engine.py                  # ZMQ SUB 循环 + pyEIT 重建 + PyVista 渲染
│   ├── reconstructor.py           # pyEIT 封装
│   └── config.py                  # 默认参数常量
│
├── render/                        # 渲染模块 (在渲染进程中使用)
│   ├── __init__.py
│   └── pseudo3d_stack.py          # 伪 3D 层叠缓冲 + VTK 管线
│
├── bridge/                        # 独立桥接器
│   ├── bridge_main.py             # 入口
│   ├── adapters/
│   │   ├── __init__.py
│   │   ├── base_adapter.py
│   │   ├── serial_adapter.py
│   │   ├── usb_adapter.py
│   │   ├── tcp_adapter.py
│   │   └── file_replay.py
│   └── config.yaml
│
├── file_io/                       # 文件存储 (在渲染进程中使用或独立运行)
│   ├── recorder.py                # 原始数据写磁盘
│   └── replayer.py                # 读磁盘 → PUB 回放
│
├── proto/
│   └── messages.py                # ZMQ 消息格式
│
├── deps/
│   └── pyEIT/                     # git submodule
│
├── saved_data/                    # 默认数据存储目录
│
├── requirements.txt
├── pyproject.toml
├── run.sh
└── scheme.md
```

---

## 四、模块接口设计

### 4.1 main.py — 入口

```python
import sys
from PySide6.QtWidgets import QApplication
from app.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("QPy-EIT")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
```

### 4.2 main_window.py — 主窗口布局

```
┌────────────────────────────┐
│ [开始成像] [停止] [保存数据] │  ← QToolBar
├────────────────────────────┤
│                            │
│  成像设置                   │
│  ┌──────────────────────┐  │
│  │ 方法: [▼]             │  │
│  │ 算法: [▼]             │  │
│  │ 电极数: [▼]           │  │
│  │ 基线数据: [...]       │  │
│  └──────────────────────┘  │
│                            │
│  数据来源                   │
│  ┌──────────────────────┐  │
│  │ 地址: [...][连接]     │  │
│  │ 状态: 未连接          │  │
│  │ ─── 或启动本地转发 ─── │  │
│  │ 未运行 [启动转发]     │  │
│  └──────────────────────┘  │
│                            │
│  高级设置                   │
│  ┌──────────────────────┐  │
│  │ 激励间距: [...]       │  │
│  │ 测量步长: [...]       │  │
│  │ 单元尺寸: [...]       │  │
│  │ 起始编号: [▼]         │  │
│  └──────────────────────┘  │
│                            │
├────────────────────────────┤
│ 就绪                        │  ← QStatusBar
└────────────────────────────┘
  (360 × 700)
```

### 4.3 control_panel.py — 控制面板

**分区：**

- **成像设置**：方法（绝对/差分）、算法（随方法动态切换）、电极数（8/16/32/64）、基线文件（差分成像时显示）
- **数据来源**：ZMQ 地址输入 + 连接/断开按钮 + 状态指示 + 本地桥接器转发按钮（QProcess 启动 bridge_main.py）
- **高级设置**：激励间距、测量步长、单元尺寸、起始编号

关键信号：
- `data_source_connected(str)` — 连接数据源时发出
- `data_source_disconnected()` — 断开数据源时发出
- `bridge_status_changed(bool)` — 本地桥接器启动/停止时发出

### 4.4 engine.py — 计算+渲染引擎（独立 QProcess）

```python
# 独立 Python 脚本，由 PySide6 通过 QProcess 启动
# 命令行: python3 engine.py --zmq tcp://127.0.0.1:5555 --config <json>

import zmq
import numpy as np
from core.reconstructor import Reconstructor
from render.pseudo3d_stack import Pseudo3DStack

# ZMQ SUB 接收原始数据
ctx = zmq.Context()
sub = ctx.socket(zmq.SUB)
sub.connect(zmq_address)
sub.setsockopt(zmq.SUBSCRIBE, b"")

# pyEIT 重建
reconstructor = Reconstructor(params)
stack = Pseudo3DStack(max_layers=50, dz=0.1)

# PyVista 渲染循环
while True:
    raw = sub.recv()
    nodes, elements, ds = reconstructor.solve(raw)
    stack.push(nodes, elements, ds)
    # PyVista 更新 3D 场景
```

### 4.5 reconstructor.py — pyEIT 封装

```python
class Reconstructor:
    def __init__(self, params: dict):
        self.n_el = params["n_el"]
        self.mesh_obj = mesh.create(self.n_el, h0=params.get("mesh_size", 0.1))
        self.protocol_obj = protocol.create(...)
        self.fwd = EITForward(self.mesh_obj, self.protocol_obj)
        self.v0 = ...  # 绝对成像/差分成像
        self.solver = self._create_solver(params)
        self.pts = self.mesh_obj.node[:, :2]
        self.tri = self.mesh_obj.element

    def solve(self, raw_bytes: bytes) -> tuple:
        v1 = np.frombuffer(raw_bytes)
        ds = self.solver.solve(v1, self.v0, normalize=True)
        ds_pts = sim2pts(self.pts, self.tri, np.real(ds))
        return self.pts, self.tri, ds_pts
```

---

## 五、ZeroMQ 消息格式（`proto/messages.py`）

```python
MEASUREMENT_SCHEMA = {
    "type": "measurement",
    "timestamp": 1718123456.789,
    "n_el": 16,
    "protocol": "adjacent",
    "dist_exc": 1,
    "step_meas": 1,
    "source_id": "serial_ttyUSB0",
}
```

**优化：** 原始数据直接发送 `float32` 字节流（`numpy.tobytes()`），元数据通过启动时配置协商。

---

## 六、Bridge 桥接器（`bridge/`）

### 6.1 base_adapter.py

```python
class BaseAdapter(ABC):
    @abstractmethod
    def open(self) -> None: ...
    @abstractmethod
    def read_frame(self) -> dict: ...
    @abstractmethod
    def close(self) -> None: ...
```

### 6.2 config.yaml

```yaml
zmq:
  pub_address: "tcp://*:5555"

adapter:
  type: "serial"          # serial | usb | tcp | file_replay
  serial:
    port: "/dev/ttyUSB0"
    baudrate: 115200
    timeout: 1.0
  file_replay:
    data_dir: "./saved_data/2024-06-12_14-30-00"
    speed: 1.0
  usb:
    vid: 0x1234
    pid: 0x5678
  tcp:
    host: "192.168.1.100"
    port: 8100
```

---

## 七、File I/O（`file_io/`）

只保存原始测量数据。目录结构：

```
saved_data/
└── 2024-06-12_14-30-00/
    ├── metadata.json        # n_el, protocol, start_time, end_time, total_frames
    ├── setting.json         # 保存时的成像参数
    ├── frame_000001.bin     # float32 原始测量数据
    ├── frame_000002.bin
    └── ...
```

---

## 八、依赖清单

```
PySide6>=6.6
pyzmq>=25
numpy>=1.24
scipy>=1.10
pyvista>=0.42
pyserial>=3.5
pyyaml>=6.0
# pyEIT: pip install -e deps/pyEIT
```

---

## 九、实施阶段

| 阶段 | 内容 | 状态 |
|------|------|------|
| **P1** | PySide6 控制面板骨架：MainWindow + ControlPanel + 工具栏 + 状态栏 | ✅ 完成 |
| **P2** | 渲染进程骨架：ZMQ SUB + pyEIT 重建 + PyVista 3D 动画 | 待实施 |
| **P3** | File I/O 集成：原始数据录制 + 设定保存 | 待实施 |
| **P4** | Bridge 独立程序：serial + file_replay 适配器 | 待实施 |
| **P5** | 联调 + 远端部署测试 | 待实施 |

---

## 十、启动流程

```
1. 启动 Bridge（或 File I/O Replayer）
   $ python bridge/bridge_main.py --config bridge/config.yaml

2. 启动 PySide6 控制面板
   $ ./run.sh

3. 在界面配置参数
   选择方法/算法/电极数/数据来源地址...

4. 点击"开始成像"
   → QProcess 启动独立渲染进程（pyEIT + PyVista）
   → PyVista 独立窗口打开，显示 3D 重建动画
   → 同时开始录制原始数据（如果点击了"保存数据"）

5. 点击"停止"
   → QProcess 终止渲染进程
   → 如果正在保存则自动停止录制
```

---

## 十一、P1 交付物总览

```
qpy-eit/
├── app/                         # PySide6 控制面板
│   ├── main.py                  # ✅ 入口
│   ├── main_window.py           # ✅ 主窗口 (360×700)
│   └── control_panel.py         # ✅ 成像设置 + 数据来源 + 高级设置
├── core/
│   └── config.py                # ✅ 默认参数 + 算法列表
├── proto/
│   └── messages.py              # ✅ ZMQ 消息格式定义
├── .venv/                       # ✅ 虚拟环境 (PySide6, numpy, pyzmq)
├── requirements.txt             # ✅ 依赖清单
├── run.sh                       # ✅ 一键启动
└── scheme.md                    # ✅ 本文件
```
