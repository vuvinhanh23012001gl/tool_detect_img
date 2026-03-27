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
from obj_log import debug_print

class Manage_Point_Oil_Detect: 
    # lớp này được tạo nhiều lần mỗi khi có dữ liệu mới cần kiểm tra

    calib_Z = [0,1,2,3,4,5,6,7,8,9,10,11,12]         #Z (mm)
    calib_scale =[0.02803687, 0.02819555, 0.02781955, 0.02737275, 0.02645114, 0.02617547, 0.02583149, 0.0253135, 0.02422303, 0.02326263, 0.02251462, 0.02176587, 0.02129404] #scale (mm/pixel)
    def __init__(self,arr_polygon,size_adjust_point,Z=None):
        self.polygons = arr_polygon
        self.list_object_point = []  #danh sach doi tuong diem
        self.number_point = 0 #nhieu ham can 
        self.size_adjust_point =  size_adjust_point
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

    def get_contourn_polygon(self):
        """Trả về đường bao xung quanh nhiều điểm dầu để quyết định vi phạm hay không"""
        try:
            return self.data[0].masks.xy if self.data else  None
        except:
            return None

    
    def Init_Object_Oil(self,z)->bool:
            if self.polygons :
                debug_print("---------------------------- Tiến hành khởi tạo danh sách các điểm mô hình phát hiện ----------------------------")
                self.number_point= len(self.polygons)
                if self.number_point != 0:
                    for i in range(0,self.number_point):
                        debug_print(f"--------Khởi tạo điểm thứ {i+1}----------")
                        point = point_oil_detect(contourn_polygon = self.polygons[i])
                        reality_w , reality_h  = point.estimate_area_with_calib(z,Manage_Point_Oil_Detect.calib_Z,Manage_Point_Oil_Detect.calib_scale,self.size_adjust_point)
                        point.reality_w = reality_w 
                        point.reality_h = reality_h  
                        self.list_object_point.append(point)
                        debug_print(f"Chiều dài thực tế :{point.reality_w}mm \r\nChiều cao thực tế :{point.reality_h}mm \r\n")
                    debug_print("Khởi tạo thành công danh sách điểm dầu")
                    return True
                else:
                    debug_print("Giá trị điểm Number point không tồn tại")
                    return False
            else:
                debug_print("Init Point Thất bại")
                return False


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
# manager.get_speed_detect_and_time_total()






















# manager  = Manage_Point_Oil_Detect(results)
# print(manager.get_contourn_polygon())


# print(mark_data)

# manager  = Manage_Point_Oil_Detect(results)
# manager.draw_all()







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
