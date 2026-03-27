# -*- coding: utf-8 -*-
# -----------------------------------------------------------------------------
# Title      : Check OIL bivn / Module oil detect
# Description: Macro oil detect
# Author     : Vu Vinh Anh
# Email      : anh.vu@example.com
# Created    : 2025-06-30
# Version    : 0.1
# License    : MIT
# -----------------------------------------------------------------------------
import cv2
import numpy as np

class point_oil_detect:
    def __init__(self,contourn_polygon=None):
        """
        lớp này được tạo nhiều lần mỗi khi có dữ liệu mới cần kiểm tra
        - xywh: [x_center, y_center, width, height] (pixel)
        - xyxy: [x1, y1, x2, y2] (pixel)
        - xyxyn: [x1/W, y1/H, x2/W, y2/H]
        - xywhn: [x_center/W, y_center/H, width/W, height/H]
        - conf: độ tin cậy (float)
        """
        self.contourn_polygon = contourn_polygon
        self.reality_w = None             # Giá trị khung điểm dầu ngoài thực tế cùng
        self.reality_h = None             # Giá trị khung điểm dầu ngoài thực tế cùng

    def check_condition_contourn_polygon(self):
        return self.contourn_polygon is not None and len(self.contourn_polygon) > 0
    
    def count_mask_max_pixels(self):
        if not self.check_condition_contourn_polygon():
            return 0,0,0,0
        contour = np.array(self.contourn_polygon, dtype=np.int32)
        x, y, w, h = cv2.boundingRect(contour)
        return x, y, w, h
    
    def estimate_area_with_calib(self, Z: int, calib_Z: list, calib_scale: list,fix_adjust_size:float):
        """
        Tính diện tích thật (tương đối) từ mask và Z
        Trả về kích thước (w, h) với 1 chữ số thập phân
        """
        x, y, w, h = self.count_mask_max_pixels()
        scale = np.interp(Z, calib_Z, calib_scale)
        reality_w = round(w * scale, 1) + fix_adjust_size
        reality_h = round(h * scale, 1) + fix_adjust_size
        return reality_w , reality_h



        
        
        
        