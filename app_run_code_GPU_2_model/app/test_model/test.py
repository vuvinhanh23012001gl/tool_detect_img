import time
import numpy as np
from ultralytics import YOLO
import cv2

model_detect_point = YOLO(
    r"C:\Disk D\Project\Python_Check_Oil\code_orther_machine\try_sua_anh\code_python_sua_phan_log_anh\code python\app\model\best_detect_point.pt"
)

img = cv2.imread(
    r"C:\Users\anhuv\Desktop\tool\labels\images\img_251208_162541_701_crop_0.jpg"
)

# Warmup để CPU ổn định
for _ in range(3):
    model_detect_point(img, device="cpu")

times = []

for i in range(10):
    t0 = time.perf_counter()
    model_detect_point(img, device="cpu")
    t1 = time.perf_counter()

    elapsed = (t1 - t0) * 1000   # ms
    times.append(elapsed)
    print(f"Run {i+1}: {elapsed:.2f} ms")

print("\n==== SUMMARY ====")
print(f"Min: {min(times):.2f} ms")
print(f"Max: {max(times):.2f} ms")
print(f"Average: {np.mean(times):.2f} ms")
