# -*- coding: utf-8 -*-
# -----------------------------------------------------------------------------
# Title      : Check OIL bivn / Module draw master circle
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
from shapely.geometry import Point, Polygon
from obj_log import safe_put_queue,debug_print
class Master_Circle_Shape():
    def __init__(self,shape,model,img):
        self.model = model
        self.img =  img.copy()

        self.size_text = 2
        self.thickness = 4
        self.shape =  shape

        self.name = None
        self.x = None
        self.y = None
        self.r = None
        self.size_max = None
        self.size_min = None
        self.number_point =  None 

        self.init()


    def set_name(self, name: str):
        self.name = name
    # getter
    def get_name(self) -> str:
        return self.name
    def init(self):
         self.name = self.shape.get("ten_hinh_min",-1)
         debug_print(f"--Khởi tạo master tên {self.name} type:circle--")
         self.x = self.shape.get("cx",-1)
         self.y = self.shape.get("cy",-1)
         self.r = self.shape.get("r",-1)
         self.size_max = self.shape.get("kich_thuoc_max",-1)
         self.size_min = self.shape.get("kich_thuoc_min",-1)
         self.number_point = self.shape.get("so_diem_dau",-1)
         if( self.name  == -1 or self.x ==-1 or self.y == -1 or self.r == -1 or self.size_max == -1 or  self.size_min == -1 or self.number_point == -1):
            debug_print("Lỗi init dũ liệu hình tròn không đúng")
         else:
             debug_print(f"--Init thành công điểm {self.name}--\n")
    def draw(self, img, color=(255, 0, 0)):
        """
        Vẽ hình tròn trực tiếp từ chính object này chỉ vẽ thôi không làm thay đổi dữ liệu
        """
        # Vẽ hình tròn
        h, w = img.shape[:2]
        cx, cy, rx = int(self.x * w), int(self.y * h),(int(self.r * w))
        cv2.circle(img,(cx,cy),rx, color, 2)
        if self.name:
            cv2.putText(img,func.remove_vietnamese_tone(self.name),
                        (cx, cy - rx - 5),
                        cv2.FONT_HERSHEY_SIMPLEX,
                         self.size_text, color,self.thickness)
        return img
 

    def contains_polygon(self, polygon, img_shape):
        """
        Kiểm tra polygon nằm trong / ngoài / một phần trong hình tròn
        - polygon: list hoặc np.ndarray Nx2 (tọa độ pixel)
        - img_shape: (H, W) hoặc numpy.ndarray (ảnh)
        Trả về dict:
        {
            "status": "inside" | "partial" | "outside",
            "inside_percent": float (0-100 % diện tích polygon nằm trong)
        }
        """
        # Lấy kích thước ảnh
        if isinstance(img_shape, np.ndarray):
            h, w = img_shape.shape[:2]
        else:
            h, w = img_shape

        # Tâm & bán kính theo pixel
        cx, cy = self.x * w, self.y * h
        r_pixel = self.r * w

        # polygon đã ở dạng pixel, không cần scale
        poly_pts = np.array(polygon, dtype=np.float64)
        poly = self.safe_polygon(poly_pts)
        if poly is None:
            return {"status": "outside", "inside_percent": 0.0}

        # Tạo hình tròn
        circle = Point(cx, cy).buffer(r_pixel, resolution=256)

        # Diện tích giao nhau
        inter_area = poly.intersection(circle).area
        poly_area = poly.area
        inside_percent = (inter_area / poly_area * 100) if poly_area > 0 else 0

        # Xác định trạng thái
        if np.isclose(inside_percent, 100, atol=1e-3):
            status = "inside"
        elif inside_percent == 0:
            status = "outside"
        else:
            status = "partial"

        return {
            "status": status,
            "inside_percent": inside_percent
        }

    def safe_polygon(self, poly_pts):
        """
        Chuyển poly_pts (list of points) thành Polygon hợp lệ
        """
        poly = Polygon(poly_pts)
        if not poly.is_valid:
            poly = poly.buffer(0)  # sửa topology
        if poly.is_empty or poly.area == 0:
            return None
        return poly
    def get_center_and_radius(self):
        """
        Lấy tọa độ tâm và bán kính của hình tròn
        Trả về:
            {
                "x": float (normalized 0-1),
                "y": float (normalized 0-1),
                "r": float (normalized 0-1)
            }
        """
        return {
            "x": self.x,
            "y": self.y,
            "r": self.r
        }
    

    def crop_image_by_coordinates(self):
        if self.img is None:
            debug_print("Circle crop -> img None")
            return None

        h, w = self.img.shape[:2]

        if self.x in (None, -1) or self.y in (None, -1) or self.r in (None, -1):
            debug_print("Circle crop -> dữ liệu không hợp lệ")
            return None

        cx = int(self.x * w)
        cy = int(self.y * h)

        r = int(self.r * w)

        x1 = cx - r
        y1 = cy - r
        x2 = cx + r
        y2 = cy + r

        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(w, x2)
        y2 = min(h, y2)

        if x2 <= x1 or y2 <= y1:
            debug_print(f"[ERROR] Circle crop fail x1={x1} y1={y1} x2={x2} y2={y2}")
            return None

        roi = self.img[y1:y2, x1:x2]
        if roi.size > 0:
            roi.setflags(write=False)

        return roi, (x1, y1, x2, y2)
         
    def get_contourn_polygon_standardization(self,data):
        try:
            """Trả về đường bao xung quanh nhiều điểm dầu chuẩn hóa để quyết định vi phạm hay không"""
            return  data[0].masks.xyn if data else  None
        except:
            return None
    
    def get_polygon_master(self, target_classes=None):
        result = self.crop_image_by_coordinates()
        if result is None:
            return None

        roi, (x1, y1, x2, y2) = result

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
    def show_image(self,img, window_name="Processing IMG"):
        """
        Hiển thị một ảnh và chờ nhấn phím bất kỳ để đóng cửa sổ.
        :param img: Ảnh dạng numpy array (BGR).
        :param window_name: Tên cửa sổ hiển thị.
        """
        cv2.imshow(window_name, img)
        cv2.waitKey(0)           # 0 nghĩa là chờ vô hạn cho tới khi nhấn phím
        cv2.destroyAllWindows()  # Đóng tất cả cửa sổ

    def convert_polygon_roi_to_global(self, poly, x1, y1, x2, y2):
        """
        poly: polygon normalized trong ROI (0-1)
        x1,y1,x2,y2: bounding box pixel của ROI trên ảnh gốc
        """
        roi_w = x2 - x1
        roi_h = y2 - y1

        pts = []
        for x, y in poly:
            gx = int(x * roi_w + x1)
            gy = int(y * roi_h + y1)
            pts.append((gx, gy))

        return pts
    
    def draw_polygons_global(self, polygons, color=(0,255,0), thickness=2):
        if self.img is None or polygons is None:
            return

        for poly in polygons:
            pts = np.array(poly, dtype=np.int32)
            # Vẽ trực tiếp pixel
            cv2.polylines(self.img, [pts], True, color, thickness)
            # Nếu muốn fill đặc:
            # cv2.fillPoly(self.img, [pts], color)

            