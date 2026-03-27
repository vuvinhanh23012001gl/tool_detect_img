# -*- coding: utf-8 -*-
# -----------------------------------------------------------------------------
# Title      : Check OIL bivn / Module oil detect
# Description: Manager oil detect
# Author     : Vu Vinh Anh
# Email      : anh.vu@example.com
# Created    : 2025-06-30
# Version    : 0.1
# License    : MIT
# -----------------------------------------------------------------------------
from point_oil_detected import point_oil_detect
from obj_log import safe_put_queue,debug_print
import numpy as np
import time
import cv2


class Manage_Point_Oil_Detect: 

    # lớp này được tạo nhiều lần mỗi khi có dữ liệu mới cần kiểm tra
    calib_Z = [0,1,2,3,4,5,6,7,8,9,10,11,12]         #Z (mm)
    calib_scale =[0.02803687, 0.02819555, 0.02781955, 0.02737275, 0.02645114, 0.02617547, 0.02583149, 0.0253135, 0.02422303, 0.02326263, 0.02251462, 0.02176587, 0.02129404] #scale (mm/pixel)

    def __init__(self, data=None, Z=None, img = None, model =  None, conf = 0.7):
        self.model_yolo_detect_point =  model
        self.model = model
        self.padding_crop =  20 
        self.confidence = conf
        self.img = img 
        self.data = data
        self.list_object_point = []  #danh sach doi tuong diem
        self.number_point = None # nhieu ham can
        self.contourn_polygon_data  = self.Init_contourn_polygon()
        self.Init_Object_Oil(Z) #cu co danh sach diem dau duoc tao thi se tao ngay ra cac diem # Chạy luôn thuộc tính diện tích để đối tượng từng khung master 1 có luôn diện tích

    def get_object_index_area_while(self,index):
        """Trả về đối tượng điểm thứ index"""
        if self.list_object_point:
            quanlity_object_oil =  len(self.list_object_point)
            if quanlity_object_oil <= index:
                debug_print("Không tồn tại object tại index")
                return None
            else:
                return  self.list_object_point[index]
        else:
            debug_print("Không tìm thấy dữ liệu nào")
            return None

    def Init_contourn_polygon(self):
        """Trả về đường bao xung quanh nhiều điểm dầu để quyết định vi phạm hay không"""
        if self.data:
            boxes = self.data[0].boxes
            xyxy = boxes.xyxy.tolist()
            confs = boxes.conf.tolist()
            xyxy_filtered = [
                        [int(c) for c in box]
                        for box, c in zip(xyxy, confs)
                        if c > self.confidence
                    ]
            polygons = self.detect_polygon_full_image(self.img,xyxy_filtered, confidence = self.confidence, delta = self.padding_crop)
            print("✅ Init ROI thành công !")
            return polygons
        else:
            print("❌ Init ROI Thất bại !")
            return False


    def Init_Object_Oil(self,z)->bool:
            """Hàm này trả True nếu khởi tạo thành công danh sách các điểm dầu, ngược lại trả False"""
            if self.data:
                if self.contourn_polygon_data:
                    debug_print("---------------------------- Tiến hành khởi tạo danh sách các điểm mô hình phát hiện ----------------------------")
                    self.number_point = len(self.contourn_polygon_data)
                    if self.number_point:
                        debug_print("Số lượng điểm phát hiện:",self.number_point)
                        for i in range(0,self.number_point):
                            debug_print(f"--------Khởi tạo điểm thứ {i+1}----------")
                            point = point_oil_detect(contourn_polygon = self.contourn_polygon_data[i])
                            reality_w , reality_h  = point.estimate_area_with_calib(z,Manage_Point_Oil_Detect.calib_Z,Manage_Point_Oil_Detect.calib_scale)
                            print("reality_w",reality_w)
                            print("reality_h",reality_h)
                            point.reality_w = reality_w  #  Gia tri ngoai doi ngoài cùng
                            point.reality_h = reality_h  #  Gia tri ngoai doi khung bên ngoài cùng
                            self.list_object_point.append(point)
                        # debug_print(f"Chiều dài thực tế :{point.reality_w}mm \r\nChiều cao thực tế :{point.reality_h}mm \r\nDiện tích thực tế :{point.reality_area}mm")
                        debug_print("Khởi tạo thành công danh sách điểm dầu")
                        return True
                    else:
                        debug_print("Giá trị điểm Number point không tồn tại")
                        return False
                else:
                    debug_print("Không tìm thấy Polygons các điểm")
                    return False
            else:
                debug_print("Dữ liệu Data Không Tồn Tại")
                return False
            
    # def detect_polygon_full_image(self,img,boxes,confidence=0.7, delta=0):
    #         """
    #         Trả về polygon đã được quy đổi về tọa độ ảnh gốc
    #         """
           
    #         start_total = time.perf_counter()
    #         all_polygons = []
    #         for box in boxes:
    #             x1, y1, x2, y2 = box
    #             # Crop ROI
    #             roi = self.crop_from_box(img, box, delta)
    #             if roi is None:
    #                 continue
    #             # Detect polygon trên ROI
    #             results = self.model_yolo_detect_point(
    #                 roi,
    #                 conf=confidence
    #             )
    #             if results[0].masks is None:
    #                 continue
    #             # Quy đổi polygon về ảnh gốc
    #             for poly in results[0].masks.xy:
    #                 poly_full = [
    #                     [int(x + x1 - delta), int(y + y1 - delta)]
    #                     for x, y in poly
    #                 ]
    #                 all_polygons.append(poly_full)
    #         total = (time.perf_counter() - start_total) * 1000
    #         print(f"⏱ LOOP total: {total:.2f} ms")
    #         return all_polygons


    def show_image(self,img, window_name="Processing IMG"):
        """
        Hiển thị một ảnh và chờ nhấn phím bất kỳ để đóng cửa sổ.
        :param img: Ảnh dạng numpy array (BGR).
        :param window_name: Tên cửa sổ hiển thị.
        """
        cv2.imshow(window_name, img)
        cv2.waitKey(0)           # 0 nghĩa là chờ vô hạn cho tới khi nhấn phím
        cv2.destroyAllWindows()  # Đóng tất cả cửa sổ
    def draw_polygons_full_image(self,
        img,
        color=(0, 255, 0),
        thickness=2,
        draw_index=True
    ):
        """
        Vẽ các polygon (tọa độ ảnh gốc) lên ảnh

        Args:
            img (np.ndarray): ảnh gốc (BGR)
            polygons (list): [
                [[x,y], [x,y], ...],
                ...
            ]
            color (tuple): màu vẽ (B, G, R)
            thickness (int): độ dày đường viền
            draw_index (bool): vẽ số thứ tự polygon (debug)
        """
        if self.contourn_polygon_data:
            for idx, poly in enumerate(self.contourn_polygon_data):
                if len(poly) < 3:
                    continue

                pts = np.array(poly, dtype=np.int32)

                # Vẽ đường viền polygon
                cv2.polylines(
                    img,
                    [pts],
                    isClosed=True,
                    color=color,
                    thickness=thickness
                )

                # Vẽ index (tuỳ chọn)
                if draw_index:
                    cx = int(np.mean(pts[:, 0]))
                    cy = int(np.mean(pts[:, 1]))
                    cv2.putText(
                        img,
                        str(idx+1),
                        (cx, cy),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1.8,
                        (0, 0, 255),
                        4,
                        cv2.LINE_AA
                    )

    def crop_from_box(self,img, box, delta=0):
        """
        Crop ảnh từ bounding box xyxy với delta mở rộng/thu hẹp.

        Args:
            img (np.ndarray): Ảnh gốc (H, W, C)
            box (list | tuple): [x1, y1, x2, y2]
            delta (int): số pixel mở rộng (+) hoặc thu hẹp (-)

        Returns:
            crop_img (np.ndarray | None): ảnh đã crop hoặc None nếu box không hợp lệ
        """
        h, w = img.shape[:2]
        x1, y1, x2, y2 = map(int, box)

        # Áp dụng delta
        x1_d = x1 - delta
        y1_d = y1 - delta
        x2_d = x2 + delta
        y2_d = y2 + delta

        # Chặn biên ảnh
        x1_d = max(0, x1_d)
        y1_d = max(0, y1_d)
        x2_d = min(w, x2_d)
        y2_d = min(h, y2_d)

        # Kiểm tra hợp lệ
        if x2_d <= x1_d or y2_d <= y1_d:
            return None

        # Crop ảnh
        crop_img = img[y1_d:y2_d, x1_d:x2_d].copy()
        return crop_img


    @staticmethod
    def get_calib_scale():
            # File này để tìm ra con số scale point cho từng zoom level
            # Dữ liệu đầu vào là kích thước pixel đo được ở từng zoom level và kích thước thực tế của vật mẫu
            # Kết quả là con số scale point (mm/pixel) cho từng zoom level
            # calib_Z = [0,1,2,3,4,5,6,7,8,9,10,11,12]         #Z (mm)
            # calib_scale =[0.02803687, 0.02819555, 0.02781955, 0.02737275, 
            #                   0.02645114, 0.02617547, 0.02583149, 0.0253135, 0.02422303, 0.02326263, 0.02251462, 0.02176587, 0.02129404] #scale (mm/pixel)
            W_pixel = [136,132,133,134,139,141,143,147,154,163,171,178,183]
            H_pixel = [146,149,152,156,161,162,164,166,173,177,180,185,188]
            W_real = 3.9  # mm
            H_real = 4.0  # mm
            scale_w = [W_real / w for w in W_pixel]
            scale_h = [H_real / h for h in H_pixel]
            scale_avg = [(sw + sh)/2 for sw, sh in zip(scale_w, scale_h)]
            debug_print(scale_avg)
            arr_scale_avg  = []
            for i, (sw, sh, sa) in enumerate(zip(scale_w, scale_h, scale_avg)):
                debug_print(f"Z={i}: scale_w={sw:.4f}, scale_h={sh:.4f}, scale_avg={sa:.4f} mm/pixel")
                arr_scale_avg.append(f"{sa:.8f}")
            arr_int = [(float(x)) for x in arr_scale_avg]
            debug_print(arr_int)





            

    # def detect_polygon_full_image(self, img, boxes, confidence=0.7, delta=0):
    #     """
    #     Trả về polygon đã được quy đổi về tọa độ ảnh gốc
    #     """
    #     start_total = time.perf_counter()
    #     all_polygons = []

    #     def process_box(box):
    #         x1, y1, x2, y2 = box

    #         # Crop ROI
    #         roi = self.crop_from_box(img, box, delta)
    #         if roi is None:
    #             return None

    #         # Detect polygon trên ROI
    #         results = self.model_yolo_detect_point(
    #             roi,
    #             conf=confidence
    #         )
    #         if results[0].masks is None:
    #             return None

    #         polys = []
    #         # Quy đổi polygon về ảnh gốc
    #         for poly in results[0].masks.xy:
    #             poly_full = [
    #                 [int(x + x1 - delta), int(y + y1 - delta)]
    #                 for x, y in poly
    #             ]
    #             polys.append(poly_full)

    #         return polys

    #     # ---------- RUN THREAD ----------
    #     with ThreadPoolExecutor(max_workers=8) as executor:   # chỉnh 4 → 2, 6 tùy máy
    #         results = executor.map(process_box, boxes)

    #     for r in results:
    #         if r:
    #             all_polygons.extend(r)

    #     total = (time.perf_counter() - start_total) * 1000
    #     print(f"⏱ LOOP total (multi-thread): {total:.2f} ms")

    #     return all_polygons

    def detect_polygon_full_image(self, img, boxes, confidence=0.7, delta=0):
            all_polygons = []
            rois = []
            box_infos = []
            t_start = time.perf_counter()
            # Crop ROI
            t_crop_start = time.perf_counter()
            for box in boxes:
                x1, y1, x2, y2 = box

                roi = self.crop_from_box(img, box, delta)
                if roi is None:
                    continue
                rois.append(roi)
                box_infos.append((x1, y1))
            t_crop_end = time.perf_counter()
            if not rois:
                print("⏱ BATCH total: 0 ms (no ROI)")
                return all_polygons
            t_model_start = time.perf_counter()
            results = self.model_yolo_detect_point(rois, conf=confidence)
            t_model_end = time.perf_counter()
            # Map polygon
            t_map_start = time.perf_counter()
            for idx, res in enumerate(results):
                if res.masks is None:
                    continue
                x1, y1 = box_infos[idx]
                for poly in res.masks.xy:
                    poly_full = [
                        [int(x + x1 - delta), int(y + y1 - delta)]
                        for x, y in poly
                    ]
                    all_polygons.append(poly_full)
            t_map_end = time.perf_counter()
            # Tổng thời gian
            t_end = time.perf_counter()
            # In log chi tiết
            print(f"⏱ BATCH total: {(t_end - t_start) * 1000:.2f} ms | "
                f"crop: {(t_crop_end - t_crop_start) * 1000:.2f} ms | "
                f"model: {(t_model_end - t_model_start) * 1000:.2f} ms | "
                f"map: {(t_map_end - t_map_start) * 1000:.2f} ms")

            return all_polygons

    

























































































#==================================Hàm chạy kiểm thử====================================================#                   

# manager = Manage_Point_Oil_Detect()
# manager.area_correction(1)
# manager.read_interp_file()

# file_path = Manage_Point_Oil_Detect.folder.create_file_in_folder_two("best.pt","model")
# img = cv2.imread(r"C:\Disk D\Project\Project\Training\img.png")
# model = YOLO(file_path)
# results = model(img)
# manager  = Manage_Point_Oil_Detect(results) 

# print("Dữ liệu nhận được")
# print("=====================boxes====================")
# print(results[0].boxes)
# print("=====================masks====================")
# print(results[0].masks)


# manager  = Manage_Point_Oil_Detect(results)
# print(manager.get_boxes_data())

# manager  = Manage_Point_Oil_Detect(results)
# print(manager.get_data_tensor())



# manager  = Manage_Point_Oil_Detect(results)
# print(manager.get_xywh_data())

# manager  = Manage_Point_Oil_Detect(results)
# print(manager.get_xywhn_data())

# manager  = Manage_Point_Oil_Detect(results)
# print(manager.get_xyxy_data())

# manager  = Manage_Point_Oil_Detect(results)


# manager  = Manage_Point_Oil_Detect(results)
# print(manager.get_masks())






# manager  = Manage_Point_Oil_Detect(results)
# print(manager.get_masks())




# print("Số lượng điểm phát hiện:", mark_data_circurt)   #danh sach mask
# data = manager.get_border_point_oil_object_xy()
# print(data[1]) # In ra danh sách các điểm biên
# print(mark_data)
# data = manager.get_border_point_oil_object_xyn()
# print(data[1])
# data  = manager.Init_Object_Oil()

# cv2.imshow("Test point_oil_detect", img)
# cv2.waitKey(0)
# cv2.destroyAllWindows()
