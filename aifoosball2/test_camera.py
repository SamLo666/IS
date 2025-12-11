"""测试摄像头是否正常工作"""
import cv2

print("测试摄像头...")
print("尝试打开不同的摄像头ID...")

for camera_id in range(5):
    print(f"\n尝试摄像头 {camera_id}...")
    cap = cv2.VideoCapture(camera_id, cv2.CAP_DSHOW)  # 使用DirectShow
    
    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            print(f"✓ 摄像头 {camera_id} 工作正常!")
            print(f"  分辨率: {frame.shape[1]}x{frame.shape[0]}")
            
            # 显示测试画面
            cv2.imshow(f'Camera {camera_id} Test', frame)
            print("按任意键继续测试下一个摄像头...")
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        else:
            print(f"✗ 摄像头 {camera_id} 无法读取帧")
        cap.release()
    else:
        print(f"✗ 摄像头 {camera_id} 无法打开")

print("\n测试完成")
