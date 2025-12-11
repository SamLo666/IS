"""
气垫球识别系统
基于OpenCV的球体检测和跟踪
"""

import cv2
import numpy as np
from collections import deque
import time
from config import RED_BALL_CONFIG


class BallDetector:
    """气垫球检测器"""
    
    def __init__(self, config=None):
        """
        初始化球体检测器
        
        Args:
            config: 配置字典，包含HSV颜色范围、形态学参数等
        """
        # 默认配置 - 检测白色/浅色球体
        self.config = config or {
            'lower_hsv': np.array([0, 0, 200]),      # HSV下限（白色）
            'upper_hsv': np.array([180, 30, 255]),   # HSV上限
            'min_radius': 5,                          # 最小球半径（像素）
            'max_radius': 50,                         # 最大球半径
            'blur_kernel': (11, 11),                  # 高斯模糊核
            'morph_kernel': (5, 5),                   # 形态学操作核
            'canny_threshold1': 50,                   # Canny边缘检测阈值1
            'canny_threshold2': 150,                  # Canny边缘检测阈值2
            'min_area': 100,                          # 最小轮廓面积
        }
        
        # 球体轨迹追踪（保存最近N个位置）
        self.trajectory = deque(maxlen=30)
        
        # 速度计算
        self.last_position = None
        self.last_time = None
        self.velocity = (0, 0)
        
    def preprocess_frame(self, frame):
        """
        预处理图像帧
        
        Args:
            frame: 原始BGR图像
            
        Returns:
            处理后的二值掩码
        """
        # 高斯模糊降噪
        blurred = cv2.GaussianBlur(frame, self.config['blur_kernel'], 0)
        
        # 转换到HSV色彩空间
        hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)
        
        # 基于颜色阈值创建掩码
        mask = cv2.inRange(hsv, self.config['lower_hsv'], self.config['upper_hsv'])
        
        # 形态学操作去除噪声
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, self.config['morph_kernel'])
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        
        return mask
    
    def detect_ball_color(self, frame, mask):
        """
        基于颜色的球体检测
        
        Args:
            frame: 原始图像
            mask: 颜色掩码
            
        Returns:
            球心坐标(x, y)和半径，未检测到返回None
        """
        # 查找轮廓
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None
        
        # 找到最大轮廓（假设为球）
        largest_contour = max(contours, key=cv2.contourArea)
        
        # 检查轮廓面积
        area = cv2.contourArea(largest_contour)
        if area < self.config['min_area']:
            return None
        
        # 获取最小外接圆
        ((x, y), radius) = cv2.minEnclosingCircle(largest_contour)
        
        # 检查半径范围
        if self.config['min_radius'] < radius < self.config['max_radius']:
            return (int(x), int(y), int(radius))
        
        return None
    
    def detect_ball_hough(self, frame):
        """
        基于霍夫圆检测的球体检测
        
        Args:
            frame: 原始BGR图像
            
        Returns:
            球心坐标(x, y)和半径，未检测到返回None
        """
        # 转灰度
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # 高斯模糊
        blurred = cv2.GaussianBlur(gray, self.config['blur_kernel'], 0)
        
        # 霍夫圆检测
        circles = cv2.HoughCircles(
            blurred,
            cv2.HOUGH_GRADIENT,
            dp=1,
            minDist=50,
            param1=self.config['canny_threshold2'],
            param2=30,
            minRadius=self.config['min_radius'],
            maxRadius=self.config['max_radius']
        )
        
        if circles is not None:
            circles = np.uint16(np.around(circles))
            # 返回第一个检测到的圆
            x, y, r = circles[0][0]
            return (int(x), int(y), int(r))
        
        return None
    
    def detect_ball(self, frame, method='color'):
        """
        检测球体
        
        Args:
            frame: 原始BGR图像
            method: 检测方法 'color' 或 'hough'
            
        Returns:
            球心坐标(x, y)和半径，未检测到返回None
        """
        if method == 'color':
            mask = self.preprocess_frame(frame)
            result = self.detect_ball_color(frame, mask)
        elif method == 'hough':
            result = self.detect_ball_hough(frame)
        else:
            raise ValueError(f"未知的检测方法: {method}")
        
        # 更新轨迹和速度
        if result:
            x, y, r = result
            self.trajectory.append((x, y))
            
            # 计算速度
            current_time = time.time()
            if self.last_position and self.last_time:
                dt = current_time - self.last_time
                if dt > 0:
                    dx = x - self.last_position[0]
                    dy = y - self.last_position[1]
                    self.velocity = (dx / dt, dy / dt)
            
            self.last_position = (x, y)
            self.last_time = current_time
        
        return result
    
    def draw_detection(self, frame, detection):
        """
        在图像上绘制检测结果
        
        Args:
            frame: 原始图像
            detection: 检测结果 (x, y, radius)
            
        Returns:
            标注后的图像
        """
        output = frame.copy()
        
        if detection:
            x, y, radius = detection
            
            # 绘制球体
            cv2.circle(output, (x, y), radius, (0, 255, 0), 2)
            cv2.circle(output, (x, y), 3, (0, 0, 255), -1)
            
            # 绘制轨迹
            for i in range(1, len(self.trajectory)):
                if self.trajectory[i - 1] is None or self.trajectory[i] is None:
                    continue
                
                thickness = int(np.sqrt(len(self.trajectory) / float(i + 1)) * 2)
                cv2.line(output, self.trajectory[i - 1], self.trajectory[i], 
                        (255, 0, 0), thickness)
            
            # 显示位置和速度信息
            info_text = f"Pos: ({x}, {y})"
            speed = np.sqrt(self.velocity[0]**2 + self.velocity[1]**2)
            speed_text = f"Speed: {speed:.1f} px/s"
            
            cv2.putText(output, info_text, (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(output, speed_text, (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return output
    
    def get_trajectory(self):
        """获取球体轨迹"""
        return list(self.trajectory)
    
    def get_velocity(self):
        """获取当前速度 (vx, vy)"""
        return self.velocity
    
    def reset(self):
        """重置检测器状态"""
        self.trajectory.clear()
        self.last_position = None
        self.last_time = None
        self.velocity = (0, 0)


def main():
    """主程序 - 实时球体检测演示"""
    print("气垫球识别系统启动...")
    print("按 'q' 退出")
    print("按 's' 截图保存")
    print("按 'r' 重置轨迹")
    print("按 'f' 左右镜像")
    print("按 '1' 使用颜色检测")
    print("按 '2' 使用霍夫圆检测")
    
    # 初始化摄像头（使用DirectShow后端更稳定）
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("错误: 无法打开摄像头")
        return
    
    # 设置摄像头分辨率
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    # 初始化检测器（使用红色球配置）
    detector = BallDetector(config=RED_BALL_CONFIG)
    print("使用红色球配置")
    
    # 检测方法
    detection_method = 'color'
    
    # 镜像选项
    flip_horizontal = False
    
    frame_count = 0
    fps = 0
    fps_start_time = time.time()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("错误: 无法读取帧")
            break
        
        # 左右镜像
        if flip_horizontal:
            frame = cv2.flip(frame, 1)
        
        # 检测球体
        detection = detector.detect_ball(frame, method=detection_method)
        
        # 绘制检测结果
        output = detector.draw_detection(frame, detection)
        
        # 计算FPS
        frame_count += 1
        if frame_count % 30 == 0:
            fps = 30 / (time.time() - fps_start_time)
            fps_start_time = time.time()
        
        # 显示FPS和检测方法
        cv2.putText(output, f"FPS: {fps:.1f}", (10, output.shape[0] - 70), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv2.putText(output, f"Method: {detection_method}", (10, output.shape[0] - 40), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        mirror_status = "Mirror: ON" if flip_horizontal else "Mirror: OFF"
        cv2.putText(output, mirror_status, (10, output.shape[0] - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # 显示图像
        cv2.imshow('Air Hockey Ball Detection', output)
        
        # 键盘控制
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            # 保存截图
            filename = f"capture_{int(time.time())}.jpg"
            cv2.imwrite(filename, output)
            print(f"截图已保存: {filename}")
        elif key == ord('r'):
            # 重置轨迹
            detector.reset()
            print("轨迹已重置")
        elif key == ord('1'):
            detection_method = 'color'
            print("切换到颜色检测")
        elif key == ord('2'):
            detection_method = 'hough'
            print("切换到霍夫圆检测")
        elif key == ord('f'):
            flip_horizontal = not flip_horizontal
            print(f"镜像: {'开' if flip_horizontal else '关'}")
    
    # 清理
    cap.release()
    cv2.destroyAllWindows()
    print("程序已退出")


if __name__ == "__main__":
    main()
