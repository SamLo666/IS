# 气垫球识别系统 🏒

基于 OpenCV 的自动气垫球（Air Hockey）游戏球体识别和追踪系统。

## 功能特点

- ✅ **实时球体检测** - 支持颜色检测和霍夫圆检测两种方法
- ✅ **轨迹追踪** - 实时显示球体运动轨迹
- ✅ **速度计算** - 计算并显示球体移动速度
- ✅ **颜色校准** - 内置颜色校准工具，适配不同颜色的球
- ✅ **视频录制** - 支持录制检测过程
- ✅ **多种配置** - 预设白色、黄色、红色、蓝色球配置

## 安装

### 1. 克隆或下载项目

```bash
cd aifoosball2
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

## 快速开始

### 基本使用

运行主程序启动实时球体检测：

```bash
python ball_detector.py
```

### 键盘控制

| 按键 | 功能 |
|------|------|
| `q` | 退出程序 |
| `s` | 截图保存 |
| `r` | 重置轨迹 |
| `1` | 切换到颜色检测模式 |
| `2` | 切换到霍夫圆检测模式 |

### 颜色校准

如果默认配置无法准确识别您的球，可以使用颜色校准工具：

```bash
python utils.py
```

调整滑块直到球体被正确框选，按 `q` 保存配置，然后将输出的 HSV 值复制到 `config.py` 中。

## 项目结构

```
aifoosball2/
├── ball_detector.py    # 主程序 - 球体检测器
├── config.py          # 配置文件 - HSV参数、摄像头设置
├── utils.py           # 工具函数 - 颜色校准、视频录制
├── requirements.txt   # 依赖包
└── README.md          # 说明文档
```

## 核心类

### BallDetector

球体检测器类，提供以下主要方法：

- `detect_ball(frame, method)` - 检测球体位置
- `draw_detection(frame, detection)` - 绘制检测结果
- `get_trajectory()` - 获取轨迹数据
- `get_velocity()` - 获取速度数据
- `reset()` - 重置检测器状态

### ColorCalibrator

颜色校准工具，用于调整 HSV 阈值以适配不同的球体颜色。

### VideoRecorder

视频录制工具，用于录制检测过程。

## 配置说明

在 `config.py` 中可以调整以下参数：

### HSV 颜色范围

```python
WHITE_BALL_CONFIG = {
    'lower_hsv': np.array([0, 0, 200]),    # HSV下限
    'upper_hsv': np.array([180, 30, 255]), # HSV上限
    # ...
}
```

### 检测参数

- `min_radius` / `max_radius` - 球体半径范围（像素）
- `blur_kernel` - 高斯模糊核大小，影响降噪效果
- `morph_kernel` - 形态学操作核大小
- `min_area` - 最小轮廓面积，过滤小噪点

### 摄像头设置

```python
CAMERA_CONFIG = {
    'camera_id': 0,        # 摄像头ID
    'frame_width': 640,    # 分辨率宽度
    'frame_height': 480,   # 分辨率高度
}
```

## 检测方法

### 1. 颜色检测（推荐）

基于 HSV 色彩空间的颜色阈值分割：
- 适合光照均匀的环境
- 速度快，实时性好
- 需要根据球的颜色调整 HSV 参数

### 2. 霍夫圆检测

基于边缘检测的圆形识别：
- 适合形状规则的球体
- 对光照变化较鲁棒
- 计算量稍大

## 使用示例

### 基础检测

```python
from ball_detector import BallDetector
import cv2

# 初始化检测器
detector = BallDetector()

# 读取视频
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # 检测球体
    detection = detector.detect_ball(frame, method='color')
    
    # 绘制结果
    output = detector.draw_detection(frame, detection)
    
    cv2.imshow('Detection', output)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
```

### 使用自定义配置

```python
import numpy as np
from ball_detector import BallDetector

# 自定义配置
custom_config = {
    'lower_hsv': np.array([20, 100, 100]),  # 黄色球
    'upper_hsv': np.array([30, 255, 255]),
    'min_radius': 10,
    'max_radius': 40,
}

detector = BallDetector(config=custom_config)
```

## 常见问题

### Q: 无法检测到球？

1. 使用颜色校准工具 (`python utils.py`) 调整 HSV 参数
2. 确保光照充足且均匀
3. 尝试调整 `min_radius` 和 `max_radius` 参数
4. 尝试切换检测方法（按 `1` 或 `2`）

### Q: 检测不稳定，有抖动？

1. 增大 `blur_kernel` 值进行更强的降噪
2. 调整 `morph_kernel` 进行形态学优化
3. 增加 `min_area` 过滤小噪点

### Q: 摄像头无法打开？

1. 检查摄像头是否被其他程序占用
2. 尝试修改 `CAMERA_CONFIG` 中的 `camera_id`（0, 1, 2...）
3. 确认摄像头驱动正常安装

## 性能优化建议

- 降低摄像头分辨率可提高处理速度
- 颜色检测方法通常比霍夫圆检测更快
- 适当减小 `blur_kernel` 和 `morph_kernel` 可加快处理
- 限制检测区域（ROI）可提升性能

## 系统要求

- Python 3.7+
- OpenCV 4.8+
- NumPy 1.24+
- 摄像头（USB 或内置）

## 开发计划

- [ ] 添加多球检测
- [ ] 实现球杆检测
- [ ] 添加碰撞检测
- [ ] 游戏状态跟踪（得分、速度等）
- [ ] 机器学习模型支持

## 许可证

MIT License

## 作者

气垫球识别系统

---

**祝您使用愉快！** 如有问题，欢迎提交 Issue。
