# -*- coding: utf-8 -*-
# -----------------------------------------------------------------------------
# Title      : Check OIL bivn / Module draw master shape
# Description: Master shape 
# Author     : Vu Vinh Anh
# Email      : anh.vu@example.com
# Created    : 2025-06-30
# Version    : 0.1
# License    : MIT
# -----------------------------------------------------------------------------
import cv2
import func
import numpy as np
from obj_log import safe_put_queue,debug_print

class Master_Rect_Shape:
    def __init__(self,shape,model,img):
        """
        Đại diện 1 hình chữ nhật
        - (x1, y1): góc trên trái
        - (x2, y2): góc dưới phải
        """
        self.model = model
        self.img = img

        self.size_text = 2
        self.thickness = 4
        self.shape = shape
        self.x1 = None
        self.y1 = None
        self.x2 = None
        self.y2 = None
        self.corners = None
        self.name = None
        self.rotation =  None
        self.size_max = None
        self.size_min = None
        self.compatible_max = None
        self.compatible_min = None
        self.Init()

    def set_name(self, name: str):
        self.name = name
    # getter
    def get_name(self) -> str:
        return self.name
    def draw(self, img, color=(255, 0, 0)):
        if img is None:
            return img

        h, w = img.shape[:2]

        # ----------- Case 1: Có polygon xoay -----------
        if self.corners and self.corners != -1:
            pts = np.array([[int(c["x"] * w), int(c["y"] * h)] for c in self.corners], dtype=np.int32)

            # Vẽ polygon
            cv2.polylines(img, [pts], isClosed=True, color=color, thickness=2)

            # Tìm điểm cao nhất (y nhỏ nhất)
            top_idx = np.argmin(pts[:, 1])
            tx, ty = pts[top_idx]

            # Vẽ text tại điểm cao nhất
            cv2.putText(
                img,
                func.remove_vietnamese_tone(self.name if self.name else "rect"),
                (tx, ty - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                self.size_text,
                color,
                self.thickness
            )
            return img

        # ----------- Case 2: Không corners -> bounding box -----------
        if self.x1 is None or self.y1 is None or self.x2 is None or self.y2 is None:
            return img

        x1, y1 = int(self.x1 * w), int(self.y1 * h)
        x2, y2 = int(self.x2 * w), int(self.y2 * h)

        cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)

        cv2.putText(
            img,
            func.remove_vietnamese_tone(self.name if self.name else "rect"),
            (x1, y1 - 5 if y1 - 5 > 0 else y1 + 20),
            cv2.FONT_HERSHEY_SIMPLEX,
            self.size_text,
            color,
            self.thickness
        )

        return img
    def Init(self):
        self.name = self.shape.get("ten_hinh_min",-1)
        debug_print(f"--Khởi tạo master tên {self.name} type:rect--")
        self.x1 = self.shape.get("x1",-1)
        self.y1 = self.shape.get("y1",-1)
        self.x2 = self.shape.get("x2",-1)
        self.y2 = self.shape.get("y2",-1)
        self.corners = self.shape.get("corners",-1)
        
        self.rotation = self.shape.get("rotation",None)

        self.size_max = self.shape.get("kich_thuoc_max",-1)
        self.size_min = self.shape.get("kich_thuoc_min",-1)

        self.number_point = self.shape.get("so_diem_dau",-1)

        if(self.corners == -1):
            debug_print(f"Không xoay")
        else:
            debug_print(f"Bị xoay hình")
        if( self.name  == -1 or self.x1 ==-1 or self.y1 == -1 or self.x2  == -1 or self.y2   == -1 or self.size_max  == -1 or self.size_min  == -1 or  self.number_point == -1):
            debug_print("Lỗi init dũ liệu hình vuông không đúng")
        else:
            debug_print(f"--Init thành công điểm {self.name}--\n")
                
    def contains_polygon(self, polygon, img_shape):
        """
        Kiểm tra polygon nằm trong / ngoài / một phần trong hình chữ nhật
        - polygon: list hoặc np.ndarray Nx2 (tọa độ PIXEL của ảnh)
        - img_shape: (H, W) hoặc numpy.ndarray (ảnh)

        Trả về dict:
        {
            "status": "inside" | "partial" | "outside",
            "inside_percent": float  (0-100 % polygon nằm trong)
        }
        """

        # Lấy kích thước ảnh
        if isinstance(img_shape, np.ndarray):
            h, w = img_shape.shape[:2]
        else:
            h, w = img_shape

        # Lấy polygon của rect (vẫn từ normalized → pixel)
        if self.corners and self.corners != -1:
            rect_pts = np.array(
                [[int(c["x"] * w), int(c["y"] * h)] for c in self.corners],
                dtype=np.int32
            ).reshape((-1, 1, 2))
        else:
            x1, y1 = int(self.x1 * w), int(self.y1 * h)
            x2, y2 = int(self.x2 * w), int(self.y2 * h)
            rect_pts = np.array(
                [[x1, y1], [x2, y1], [x2, y2], [x1, y2]],
                dtype=np.int32
            ).reshape((-1, 1, 2))

        # polygon đầu vào đã là PIXEL
        poly_pts = np.array(polygon, dtype=np.int32)

        # Kiểm tra từng điểm của polygon có nằm trong rect không
        inside_count = 0
        for pt in poly_pts:
            inside = cv2.pointPolygonTest(
                rect_pts,
                (float(pt[0]), float(pt[1])),
                False
            )
            if inside >= 0:
                inside_count += 1

        inside_percent = inside_count / len(poly_pts) * 100

        # Quyết định trạng thái
        if inside_percent == 100:
            status = "inside"
        elif inside_percent == 0:
            status = "outside"
        else:
            status = "partial"

        return {
            "status": status,
            "inside_percent": inside_percent
        }


        
    def crop_image_by_coordinates(self):
        if self.img is None:
            return None

        h, w = self.img.shape[:2]

        # --- Validate data ---
        if (
            self.x1 in (None, -1) or
            self.y1 in (None, -1) or
            self.x2 in (None, -1) or
            self.y2 in (None, -1)
        ):
            return None

        # Convert normalized -> pixel
        x1, x2 = sorted([int(self.x1 * w), int(self.x2 * w)])
        y1, y2 = sorted([int(self.y1 * h), int(self.y2 * h)])

        # Clamp về trong ảnh
        x1 = max(0, min(x1, w - 1))
        x2 = max(0, min(x2, w))
        y1 = max(0, min(y1, h - 1))
        y2 = max(0, min(y2, h))

        if x2 <= x1 or y2 <= y1:
            return None

        roi = self.img[y1:y2, x1:x2]

        # 🔒 Không cho sửa ROI => bảo vệ ảnh gốc
        
        if roi.size > 0:
            roi.setflags(write=False)

        return roi, (x1, y1, x2, y2)


        
         
    def get_contourn_polygon_standardization(self,data):
        try:
            """Trả về đường bao xung quanh nhiều điểm dầu chuẩn hóa để quyết định vi phạm hay không"""
            return  data[0].masks.xyn if data else  None
        except:
            return None

    def show_image(self,img, window_name="Processing IMG"):
        """
        Hiển thị một ảnh và chờ nhấn phím bất kỳ để đóng cửa sổ.
        :param img: Ảnh dạng numpy array (BGR).
        :param window_name: Tên cửa sổ hiển thị.
        """
        cv2.imshow(window_name, img)
        cv2.waitKey(0)           # 0 nghĩa là chờ vô hạn cho tới khi nhấn phím
        cv2.destroyAllWindows()  # Đóng tất cả cửa sổ

    def get_polygon_master(self, target_classes=None):
        roi, (x1, y1, x2, y2) = self.crop_image_by_coordinates()
        if roi is None:
            return None

        safe_put_queue({"type": "image_retraining", "data": roi})

        data_output = self.model(roi, conf=0.4)
        if not data_output or len(data_output) == 0:
            return None

        polys = self.get_contourn_polygon_standardization(data_output)
        classes = self.get_class_yolo(data_output)

        if polys is None or classes is None or len(polys) != len(classes):
            return None

        classes = list(map(int, classes))

        if target_classes is None:
            target_classes = set(classes)
        else:
            target_classes = set(target_classes)

        polygons_global = [
            self.convert_polygon_roi_to_global(poly, x1, y1, x2, y2)
            for poly, cls in zip(polys, classes)
            if cls in target_classes
        ]

        return polygons_global if polygons_global else None
          
    def get_class_yolo(self,results):
        try:
            """Trả về danh sách class id của các object detect được"""
            if results and len(results) > 0:
                return results[0].boxes.cls.tolist()
            return None
        except Exception as e:
            print("Error get_class_yolo:", e)
            return None
        
    def convert_polygon_roi_to_global(self, poly_roi_norm, x1, y1, x2, y2):
        """
        poly_roi_norm: list [[x_norm, y_norm], ...] (YOLO masks.xyn)
        x1,y1,x2,y2: bounding box crop trong ảnh gốc
        return: polygon global pixel
        """
        if poly_roi_norm is None:
            return None

        h, w = self.img.shape[:2]
        roi_w = x2 - x1
        roi_h = y2 - y1

        polygon_global = []

        for x_norm, y_norm in poly_roi_norm:
            xg = int(x1 + x_norm * roi_w)
            yg = int(y1 + y_norm * roi_h)
            polygon_global.append([xg, yg])

        return np.array(polygon_global, dtype=np.int32)
    
    def draw_polygons_global(self, polygons_global, color=(0,255,0)):
        """
        polygons_global: list các polygon pixel [[(x,y)...], ...]
        Vẽ trực tiếp lên self.img
        """
        if polygons_global is None:
            return

        for poly in polygons_global:
            if poly is None or len(poly) == 0:
                continue
            pts = np.array(poly, dtype=np.int32)
            cv2.polylines(self.img, [pts], isClosed=True, color=color, thickness=2)

        
