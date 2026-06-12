# coding: utf-8
"""
伪三维重构示例：基于二维 JAC 结果沿 z 轴复制构造点云，
每一层的异常体都会向网格中心 (0,0) 略微移动，动态逐层叠加显示
"""

import numpy as np
import matplotlib
import pyeit.eit.bp as bp
import pyeit.eit.protocol as protocol
import pyeit.mesh as mesh
from pyeit.eit.fem import EITForward
from pyeit.mesh.wrapper import PyEITAnomaly_Circle
import pyvista as pv
import pyeit.eit.jac as jac
from pyeit.eit.interp2d import sim2pts
import time

# 使用合适的 matplotlib 后端（不会影响 PyVista 可视化）
matplotlib.use("qtagg")

# ----------------------------
# 1. 构造二维 EIT 问题及模拟
# ----------------------------
n_el = 16  # 电极数
mesh_obj = mesh.create(n_el, h0=0.1)
protocol_obj = protocol.create(n_el, dist_exc=1, step_meas=1, parser_meas="std")

# 建立 FEM 正问题求解器（背景问题）
fwd = EITForward(mesh_obj, protocol_obj)
# 计算背景电势 v0（无异常时）
v0 = fwd.solve_eit()

# 提取二维节点（仅 x, y 部分），后续每层使用相同的二维网格
pts = mesh_obj.node[:, :2]
N = pts.shape[0]

# ------------------------------------
# 2. 对每一层构造伪三维数据（异常体向 (0,0) 移动）
# ------------------------------------
n_layers = 10   # 总层数
dz = 0.1        # 每层之间的 z 间隔

# 定义初始异常中心和目标中心
start_center = np.array([0.5, 0.5])
target_center = np.array([0, 0])

pts3d_list = []  # 存储各层 3D 节点
ds3d_list = []   # 存储各层重建结果

eit = jac.JAC(mesh_obj, protocol_obj)
eit.setup(p=0.5, lamb=0.01, method="kotre", perm=1, jac_normalized=True)

for i in range(n_layers):
    # 计算插值参数 alpha，0 表示初始层，1 表示最终层
    alpha = i / (n_layers - 1)
    # 异常中心逐层线性向 (0,0) 移动
    new_center = start_center + alpha * (target_center - start_center)

    # 创建异常体（圆形），半径和异常电导率保持不变
    anomaly = PyEITAnomaly_Circle(center=new_center.tolist(), r=0.1, perm=10.0)
    # 设置异常到网格中，背景电导率为 1.0
    mesh_new = mesh.set_perm(mesh_obj, anomaly=anomaly, background=1.0)

    # 对当前异常进行正问题模拟
    v1 = fwd.solve_eit(perm=mesh_new.perm)

    # 重建
    ds = eit.solve(v1, v0, normalize=True)
    ds_layer = sim2pts(pts, mesh_obj.element, np.real(ds))

    # 当前层，将二维节点扩展到三维，z 坐标为 i * dz
    pts_layer = np.hstack([pts, np.full((N, 1), i * dz)])
    pts3d_list.append(pts_layer)
    ds3d_list.append(ds_layer)

    # 输出当前层的信息，便于调试
    print(f"Layer {i}: anomaly center = {new_center.tolist()}, ds: min = {ds_layer.min()}, max = {ds_layer.max()}")

# ------------------------------------
# 3. 利用 PyVista 可视化（动态逐层点云）
# ------------------------------------
# 创建绘图窗口
plotter = pv.Plotter()
plotter.set_background("white")  # 设置背景色
plotter.show(interactive_update=True)  # 启用交互更新

# 初始化空点云
threshold = 0.05
all_pts3d = np.vstack(pts3d_list)  # 所有层的点云
all_ds3d = np.concatenate(ds3d_list)  # 所有层的 ds 数据
mask = np.abs(all_ds3d) >= threshold
filtered_pts = []
filtered_ds = []
plotter.camera_position = (0, 0, 5), (0, 0, 0.45), (0, 1, 0)
# 逐层动态添加点云
for i in range(n_layers):
    # 获取当前层数据
    start_idx = i * N
    end_idx = (i + 1) * N
    layer_mask = mask[start_idx:end_idx]
    pts_layer = all_pts3d[start_idx:end_idx][layer_mask]
    ds_layer = all_ds3d[start_idx:end_idx][layer_mask]

    # 添加当前层到点云
    filtered_pts.append(pts_layer)
    filtered_ds.append(ds_layer)

    # 合并当前所有层的点云
    current_pts = np.vstack(filtered_pts)
    current_ds = np.concatenate(filtered_ds)

    # 创建 PolyData
    point_cloud = pv.PolyData(current_pts)
    point_cloud["ΔConductivity"] = current_ds

    # 清空绘图窗口并添加新点云
    plotter.clear()
    plotter.add_mesh(
        point_cloud,
        scalars="ΔConductivity",
        point_size=10,
        style="points",
        cmap="viridis",
        show_scalar_bar=True
    )
    plotter.add_text(f"Layer {i+1}/{n_layers}", font_size=12)

    # 更新显示
    plotter.update()
    time.sleep(0.5)  # 控制每层显示时间（秒）
# 保持窗口打开，直到用户关闭
plotter.show(interactive=True)
