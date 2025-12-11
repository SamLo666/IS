"""
工具函数模块 - 气垫球识别系统
包含颜色校准、视频录制等辅助功能
"""

import cv2
import numpy as np
import os
from datetime import datetime


class ColorCalibrator:
    """颜色校准工具 - 用于调整HSV阈值"""
    
    def __init__(self, window_name="Color Calibrator"):
        self.window_name = window_name
        self.lower_h = 0
        self.lower_s = 0
        self.lower_v = 0
        self.upper_h = 180
        self.upper_s = 255
        self.upper_v = 255
        
    def _create_trackbars(self):
        """创建调节滑块"""
        cv2.namedWindow(self.window_name)
        cv2.createTrackbar('Lower H', self.window_name, self.lower_h, 180, lambda x: None)
        cv2.createTrackbar('Lower S', self.window_name, self.lower_s, 255, lambda x: None)
        cv2.createTrackbar('Lower V', self.window_name, self.lower_v, 255, lambda x: None)
        cv2.createTrackbar('Upper H', self.window_name, self.upper_h, 180, lambda x: None)
        cv2.createTrackbar('Upper S', self.window_name, self.upper_s, 255, lambda x: None)
        cv2.createTrackbar('Upper V', self.window_name, self.upper_v, 255, lambda x: None)
    
    def calibrate(self, camera_id=0):
        """
        启动颜色校准
        
        Args:
            camera_id: 摄像头ID
            
        Returns:
            校准后的HSV范围 (lower, upper)
        """
        print("颜色校准工具启动...")
        print("调整滑块以框选目标球体")
        print("白色区域 = 检测到的物件（球体）")
        print("黑色区域 = 背景")
        print("按 'q' 保存并退出")
        print("按 'ESC' 取消并退出")
        print("按 'f' 左右镜像")
        
        cap = cv2.VideoCapture(camera_id, cv2.CAP_DSHOW)
        if not cap.isOpened():
            print("错误: 无法打开摄像头")
            return None
        
        self._create_trackbars()
        
        # 等待窗口创建完成
        cv2.waitKey(100)
        
        flip_horizontal = False
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # 左右镜像
            if flip_horizontal:
                frame = cv2.flip(frame, 1)
            
            # 获取当前滑块值
            self.lower_h = cv2.getTrackbarPos('Lower H', self.window_name)
            self.lower_s = cv2.getTrackbarPos('Lower S', self.window_name)
            self.lower_v = cv2.getTrackbarPos('Lower V', self.window_name)
            self.upper_h = cv2.getTrackbarPos('Upper H', self.window_name)
            self.upper_s = cv2.getTrackbarPos('Upper S', self.window_name)
            self.upper_v = cv2.getTrackbarPos('Upper V', self.window_name)
            
            # 创建HSV掩码
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            lower = np.array([self.lower_h, self.lower_s, self.lower_v])
            upper = np.array([self.upper_h, self.upper_s, self.upper_v])
            mask = cv2.inRange(hsv, lower, upper)
            
            # 应用掩码
            result = cv2.bitwise_and(frame, frame, mask=mask)
            
            # 显示结果
            combined = np.hstack([frame, result])
            
            # 添加提示文字
            status = "镜像: 开" if flip_horizontal else "镜像: 关"
            cv2.putText(combined, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (0, 255, 0), 2)
            cv2.putText(combined, "[f] Toggle Mirror", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            cv2.imshow(self.window_name, combined)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                # 保存并退出
                lower_hsv = np.array([self.lower_h, self.lower_s, self.lower_v])
                upper_hsv = np.array([self.upper_h, self.upper_s, self.upper_v])
                print(f"\n校准完成!")
                print(f"lower_hsv = {lower_hsv}")
                print(f"upper_hsv = {upper_hsv}")
                cap.release()
                cv2.destroyAllWindows()
                return (lower_hsv, upper_hsv)
            elif key == ord('f'):
                flip_horizontal = not flip_horizontal
                print(f"镜像: {'开' if flip_horizontal else '关'}")
            elif key == 27:  # ESC
                break
        
        cap.release()
        cv2.destroyAllWindows()
        return None


class VideoRecorder:
    """视频录制工具"""
    
    def __init__(self, output_dir='./output/video'):
        self.output_dir = output_dir
        self.writer = None
        self.is_recording = False
        self.filename = None
        
        # 创建输出目录
        os.makedirs(output_dir, exist_ok=True)
    
    def start(self, frame_shape, fps=30.0):
        """
        开始录制
        
        Args:
            frame_shape: 视频帧尺寸 (height, width, channels)
            fps: 帧率
        """
        if self.is_recording:
            print("警告: 已在录制中")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.filename = os.path.join(self.output_dir, f"recording_{timestamp}.mp4")
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        height, width = frame_shape[:2]
        self.writer = cv2.VideoWriter(self.filename, fourcc, fps, (width, height))
        
        if self.writer.isOpened():
            self.is_recording = True
            print(f"开始录制: {self.filename}")
        else:
            print("错误: 无法创建视频文件")
    
    def write(self, frame):
        """写入一帧"""
        if self.is_recording and self.writer:
            self.writer.write(frame)
    
    def stop(self):
        """停止录制"""
        if self.is_recording and self.writer:
            self.writer.release()
            self.is_recording = False
            print(f"录制完成: {self.filename}")
            self.writer = None


def perspective_transform(frame, src_points, dst_size=(640, 480)):
    """
    透视变换 - 将倾斜的桌面矫正为矩形
    
    Args:
        frame: 输入图像
        src_points: 源图像四个角点坐标 [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
        dst_size: 目标图像尺寸 (width, height)
        
    Returns:
        变换后的图像和变换矩阵
    """
    src = np.float32(src_points)
    dst = np.float32([
        [0, 0],
        [dst_size[0], 0],
        [dst_size[0], dst_size[1]],
        [0, dst_size[1]]
    ])
    
    matrix = cv2.getPerspectiveTransform(src, dst)
    warped = cv2.warpPerspective(frame, matrix, dst_size)
    
    return warped, matrix


def calculate_distance(point1, point2):
    """计算两点间距离"""
    return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)


def predict_position(trajectory, steps=5):
    """
    基于轨迹预测未来位置（线性外推）
    
    Args:
        trajectory: 轨迹点列表 [(x1,y1), (x2,y2), ...]
        steps: 预测步数
        
    Returns:
        预测位置 (x, y) 或 None
    """
    if len(trajectory) < 2:
        return None
    
    # 使用最近的两个点计算方向
    last_point = np.array(trajectory[-1])
    prev_point = np.array(trajectory[-2])
    
    velocity = last_point - prev_point
    predicted = last_point + velocity * steps
    
    return tuple(predicted.astype(int))


def draw_table_boundary(frame, corners, color=(0, 255, 0), thickness=2):
    """
    绘制桌面边界
    
    Args:
        frame: 图像
        corners: 四个角点 [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
        color: 线条颜色
        thickness: 线条粗细
        
    Returns:
        标注后的图像
    """
    pts = np.array(corners, np.int32)
    pts = pts.reshape((-1, 1, 2))
    cv2.polylines(frame, [pts], True, color, thickness)
    return frame


def save_detection_data(filepath, detections):
    """
    保存检测数据到文件
    
    Args:
        filepath: 输出文件路径
        detections: 检测结果列表 [(frame_id, x, y, radius, timestamp), ...]
    """
    with open(filepath, 'w') as f:
        f.write("frame_id,x,y,radius,timestamp\n")
        for data in detections:
            f.write(f"{data[0]},{data[1]},{data[2]},{data[3]},{data[4]}\n")
    print(f"数据已保存: {filepath}")


def load_detection_data(filepath):
    """
    从文件加载检测数据
    
    Args:
        filepath: 输入文件路径
        
    Returns:
        检测结果列表
    """
    detections = []
    with open(filepath, 'r') as f:
        lines = f.readlines()[1:]  # 跳过标题行
        for line in lines:
            parts = line.strip().split(',')
            if len(parts) == 5:
                frame_id, x, y, radius, timestamp = parts
                detections.append((
                    int(frame_id),
                    int(x),
                    int(y),
                    int(radius),
                    float(timestamp)
                ))
    return detections


if __name__ == "__main__":
    # 测试颜色校准工具
    print("启动颜色校准工具...")
    calibrator = ColorCalibrator()
    result = calibrator.calibrate()
    
    if result:
        lower, upper = result
        print("\n请将以下配置添加到 config.py:")
        print(f"'lower_hsv': np.array({list(lower)}),")
        print(f"'upper_hsv': np.array({list(upper)}),")
