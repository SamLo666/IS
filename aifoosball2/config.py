"""
配置文件 - 气垫球识别系统
可根据实际情况调整参数
"""

import numpy as np

# ============ 球体检测配置 ============

# 白色球配置（默认）
WHITE_BALL_CONFIG = {
    'lower_hsv': np.array([0, 0, 200]),      # HSV下限
    'upper_hsv': np.array([180, 30, 255]),   # HSV上限
    'min_radius': 5,                          # 最小半径（像素）
    'max_radius': 50,                         # 最大半径
    'blur_kernel': (11, 11),                  # 高斯模糊核大小
    'morph_kernel': (5, 5),                   # 形态学操作核大小
    'canny_threshold1': 50,
    'canny_threshold2': 150,
    'min_area': 100,                          # 最小轮廓面积
}

# 黄色球配置
YELLOW_BALL_CONFIG = {
    'lower_hsv': np.array([20, 100, 100]),
    'upper_hsv': np.array([30, 255, 255]),
    'min_radius': 5,
    'max_radius': 50,
    'blur_kernel': (11, 11),
    'morph_kernel': (5, 5),
    'canny_threshold1': 50,
    'canny_threshold2': 150,
    'min_area': 100,
}

# 红色球配置
RED_BALL_CONFIG = {
    'lower_hsv': np.array([0, 120, 70]),
    'upper_hsv': np.array([10, 255, 255]),
    'min_radius': 5,
    'max_radius': 50,
    'blur_kernel': (11, 11),
    'morph_kernel': (5, 5),
    'canny_threshold1': 50,
    'canny_threshold2': 150,
    'min_area': 100,
}

# 蓝色球配置
BLUE_BALL_CONFIG = {
    'lower_hsv': np.array([100, 150, 0]),
    'upper_hsv': np.array([140, 255, 255]),
    'min_radius': 5,
    'max_radius': 50,
    'blur_kernel': (11, 11),
    'morph_kernel': (5, 5),
    'canny_threshold1': 50,
    'canny_threshold2': 150,
    'min_area': 100,
}

# ============ 摄像头配置 ============

CAMERA_CONFIG = {
    'camera_id': 0,           # 摄像头ID（0为默认摄像头）
    'frame_width': 640,       # 视频宽度
    'frame_height': 480,      # 视频高度
    'fps': 30,                # 帧率
}

# ============ 显示配置 ============

DISPLAY_CONFIG = {
    'show_trajectory': True,      # 显示轨迹
    'trajectory_length': 30,      # 轨迹点数量
    'show_velocity': True,        # 显示速度
    'show_fps': True,             # 显示FPS
    'ball_color': (0, 255, 0),    # 球体标记颜色（绿色）
    'center_color': (0, 0, 255),  # 球心标记颜色（红色）
    'trajectory_color': (255, 0, 0),  # 轨迹颜色（蓝色）
}

# ============ 游戏桌面配置 ============

TABLE_CONFIG = {
    'use_perspective': False,     # 是否使用透视变换
    'table_corners': [            # 桌面四角坐标（顺时针）
        [100, 100],               # 左上
        [540, 100],               # 右上
        [540, 380],               # 右下
        [100, 380],               # 左下
    ],
}

# ============ 文件路径配置 ============

PATHS = {
    'output_dir': './output',     # 输出目录
    'video_output': './output/video',  # 视频输出目录
    'image_output': './output/images', # 图片输出目录
}
