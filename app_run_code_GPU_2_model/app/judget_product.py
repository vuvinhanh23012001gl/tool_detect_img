
# -*- coding: utf-8 -*-
# -----------------------------------------------------------------------------
# Title      : Check OIL bivn /  Module Judment product
# Description: Module Judment product
# Author     : Vu Vinh Anh
# Email      : anh.vu@example.com
# Created    : 2025-06-30
# Version    : 0.1
# License    : MIT
# -----------------------------------------------------------------------------
from point_oil_detected_manage import Manage_Point_Oil_Detect
from master_circle_shape import  Master_Circle_Shape
from master_rect_shape import  Master_Rect_Shape
from obj_log import safe_put_queue,debug_print
from folder_create import Create
from ultralytics import YOLO
import shared_queue
import numpy as np
import cv2
from datetime import datetime


class Judget_Product:

    """Lớp này chỉ phán định sản phẩm có 
    lớp này chỉ khởi tạo 1 lần
    OK hay NG"""

    folder =  Create()
    file_path_detect_obj = folder.create_file_in_folder_two("best_detect_object.pt","model")
    file_path_detect_point = folder.create_file_in_folder_two("best_detect_point.pt","model")
    img = np.zeros((640,480,3),dtype= np.uint8)
    model_detect_obj  = YOLO(file_path_detect_obj)
    model_detect_point =  YOLO(file_path_detect_point)
    model_detect_obj(img)
    model_detect_point(img)
    CONFIDENCE_DETECT_OBJ = 0.7
    CONFIDENCE_DETECT_POINT = 0.7
    
    def __init__(self):
        pass

    def judget(self,i,atitude_z,img:np.ndarray,data_one_point_master):
            """Khi cho 1 bức ảnh vào thì nó sẽ 
            phán định ok hay ng
            hàm này để test phán định
            """
            #data_model_output =  Judget_Product.model(img)
            if any(v is None for v in (i, atitude_z, img, data_one_point_master)):
                return False   
            data_model_output = Judget_Product.model_detect_obj(
                img,
                conf = Judget_Product.CONFIDENCE_DETECT_OBJ,
            )                       
            object_frame_detect = Manage_Point_Oil_Detect(data_model_output,atitude_z,img,Judget_Product.model_detect_point,Judget_Product.CONFIDENCE_DETECT_POINT)                 # Đưa vào đối tượng điểm của mô hình
            arr_shape_master = self.setting_object_master(data_one_point_master,img)
            self.draw_polylines_on_image(object_frame_detect,img)   
            self.send_img_queue_log(img)
            # self.show_image(img)
            data_send_detect,is_frame_ok,arr_erro = self.process_judment(object_frame_detect,img,atitude_z,arr_shape_master,i)
            return data_send_detect,img,is_frame_ok,arr_erro
    
    def send_img_queue_log(self,img):   
            now = datetime.now()
            file_name = f"img_{now.strftime('%y%m%d_%H%M%S')}_{now.microsecond // 1000:03d}"
            safe_put_queue({"type":"image","data":img,"name_img":file_name,"type_file":"jpg"})
         
    def setting_object_master(self,data_one_point_master,img=None):  
        """Hàm này setting các đối tượng điểm master 
        Input  :đầu vào là dữ liệu 1 frame master và tiến hành vẽ dữ liệu master trực tiếp lên ảnh
        Output :đầu ra là 1 arr hình kiểu hình vuông và hình tròn
        """
        debug_print("-----------------------Khởi tạo master-----------------------")
        arr_object_shape = [] 
        if not data_one_point_master:
            debug_print("Dữ liệu không đúng")
            return False       
        for shape in data_one_point_master:
            type_shape = shape.get("type",-1)
            if type_shape == "circle":
                shape_object = Master_Circle_Shape(shape) #  
                img  = shape_object.draw(img)
                arr_object_shape.append(shape_object)
            elif type_shape == "rect":
                shape_object = Master_Rect_Shape(shape)
                arr_object_shape.append(shape_object)   # 
                img  = shape_object.draw(img)
        debug_print("Khởi tạo thành công Master")
        return arr_object_shape
    
    def process_judment(self,object_frame_detect,img,atitude_z,arr_shape_master,i):
        debug_print("-----------------------Bắt đầu phán định-----------------------")
        data_send_server_judgement = {}
        is_frame_ok =  True
        arr_erro  =  [] #mang nay se luu danh sach nhung loi
        #i la index cua san buc anh dang xu ly de show log thoi
        for index,shape_master in enumerate(arr_shape_master):
                count_oil_point_avaiable = 0
                count_oil_points_inside_master = 0
                # area_master = shape_master.area(img)
                name_master = shape_master.get_name()
                index_point_detect = 0
                # print(name_master)
                arr_point_detect_send_server = []
                for poly in object_frame_detect.contourn_polygon_data:   
                            object_point = object_frame_detect.get_object_index_area_while(index_point_detect) #Trả về đối tượng từng điểm ảnh phát hiện đc  print(object_point)
                            index_point_detect+=1
                            dict_data_detect = shape_master.contains_polygon(poly,img)                    # Trả về các phán định thuộc tính của các điểm nhận đc 
                            print(dict_data_detect)
                            status_detect_shape = dict_data_detect.get("status",-1)  
                            inside_percent = dict_data_detect.get("inside_percent",-1)
                            # print(dict_data_detect)
                            if status_detect_shape == "inside":
                                # print(f"Số px trắng phát hiện là :{object_point.count_mask_white_pixels()} px")
                                # print(f"Tỷ lệ chiếm trong khung master:{occupancy_rate} %")
                                width_reality = object_point.estimate_area_with_calib(atitude_z,object_frame_detect.calib_Z,object_frame_detect.calib_scale)
                                take_max_width_or_height = max(width_reality[0],width_reality[1])
                                take_min_width_or_height = min(width_reality[0],width_reality[1])
                                # debug_print(f"--Điểm:{index_point_detect} nằm trong khung master:{name_master}--")
                                # debug_print(f"Điểm phát hiện {index_point_detect} Chiều dài {width_reality[0]} mm Chiều rộng {width_reality[1]} mm")
                                count_oil_points_inside_master += 1
                                if(take_max_width_or_height <= shape_master.size_max and  take_min_width_or_height >= shape_master.size_min):
                                    # debug_print(f"Điểm phát hiện {index_point_detect} có size hợp lệ MIN:{shape_master.size_min} Thực tế:{take_max_width_or_height} MAX:{shape_master.size_max}")
                                    properties_oil = self.create_properties_oil(index_point_detect,width_reality,inside_percent,True)
                                    arr_point_detect_send_server.append(properties_oil)
                                    count_oil_point_avaiable += 1
                                elif (take_max_width_or_height > shape_master.size_max):
                                    properties_oil = self.create_properties_oil(index_point_detect,width_reality,inside_percent,False)
                                    arr_point_detect_send_server.append(properties_oil)
                                    shared_queue.queue_tx_web_log.put(f"[Ảnh master {i}][{name_master}][Điểm:{index_point_detect}]<br>->Điểm dầu lớn hơn quy định")
                                    arr_erro.append(f"Master thứ:{i},Khung {name_master},điểm{index_point_detect} -> Quy định kích thước điểm dầu lớn nhất : {shape_master.size_max}mm Thực tế {take_max_width_or_height}mm")
                                elif (take_min_width_or_height < shape_master.size_min):
                                     properties_oil = self.create_properties_oil(index_point_detect,width_reality,inside_percent,False)
                                     arr_point_detect_send_server.append(properties_oil)
                                     shared_queue.queue_tx_web_log.put(f"[Ảnh master {i}]--[{name_master}]--[Điểm:{index_point_detect}]<br>->Điểm dầu nhỏ hơn quy định")
                                     arr_erro.append(f"Master thứ: {i},Khung {name_master},điểm{index_point_detect} -> Quy định kích thước điểm dầu nhỏ nhất : {shape_master.size_min}mm Thực tế {take_min_width_or_height}mm")
                            elif status_detect_shape == "partial":
                                width_reality = object_point.estimate_area_with_calib(atitude_z,object_frame_detect.calib_Z,object_frame_detect.calib_scale)
                                take_max_width_or_height = max(width_reality[0],width_reality[1])
                                # debug_print(f"--Điểm phát hiện {index_point_detect} nằm trên viền khung Master {name_master}--")
                                # debug_print(f"Điểm phát hiện {index_point_detect} Chiều dài {width_reality[0]} mm Chiều rộng {width_reality[1]} mm")
                                # debug_print(f"Không xét size điểm {index_point_detect}")
                                properties_oil = self.create_properties_oil(index_point_detect,width_reality,inside_percent,False)
                                arr_point_detect_send_server.append(properties_oil)
                # debug_print(f"----so diem ok nam trong mastsr name {shape_master}dem duoc la {count_oil_points_inside_master}---")
                data_send_server_judgement.update({ 
                    f"{index}":{
                    "name_master":name_master,
                    "number_point":shape_master.number_point,
                    "max_point":shape_master.size_max,
                    "min_point":shape_master.size_min,
                    "arr_pointr":arr_point_detect_send_server
                    }
                })
                check_all_point = False
                check_size_point = False
                statuse_check_number_oil_in_master = self.check_number_oil_inside_master(shape_master.number_point,count_oil_points_inside_master)
                if not statuse_check_number_oil_in_master :
                    debug_print(f"Tổng số điểm nằm trong master quy định {shape_master.number_point},Tổng số điểm nằm trong hợp lệ {count_oil_points_inside_master}==>NG")
                    shared_queue.queue_tx_web_log.put(f"[Ảnh master {i}]--[{name_master}]<br>->Quy định: {shape_master.number_point} điểm. Thực tế: {count_oil_points_inside_master} điểm")
                    shared_queue.queue_tx_web_log.put("--> Thiếu điểm dầu.")if(shape_master.number_point  > count_oil_points_inside_master) else   shared_queue.queue_tx_web_log.put(f"--> Thừa điểm dầu.")
                    arr_erro.append(f"Master thứ:{i}, Khung {name_master}.Số điểm nằm trong quy định {shape_master.number_point}- Điểm thực tế {count_oil_points_inside_master}")
                else :
                    check_all_point = True
                debug_print("count_oil_points_inside_master",count_oil_points_inside_master,"count_oil_point_avaiable", )
                statuse_check_size_oil_in_master  = self.check_number_oil_inside_master(count_oil_points_inside_master,count_oil_point_avaiable)
                if not statuse_check_size_oil_in_master:
                    debug_print(f"Tổng số size đúng master {shape_master.number_point},Tổng số size đúng hợp lệ{count_oil_point_avaiable}==>NG")
                else :
                    check_size_point = True
                if check_all_point and check_size_point:
                     debug_print(f"Master {name_master} OK")
                else:
                    if not  check_all_point:
                            is_frame_ok = False
                            debug_print(f"Master {name_master} lỗi do số điểm")
                    if not check_size_point :
                            is_frame_ok = False
                            debug_print(f"Master {name_master} lỗi do size ")
                    debug_print(f"Master {name_master} NG")
                     
        # print(data_send_server_judgement)
        # import json
        # json_str = json.dumps(data_send_server_judgement, ensure_ascii=False, indent=4,
        #               default=lambda x: float(x) if isinstance(x, np.floating) else x)
        # print(json_str)
        if is_frame_ok:
            debug_print("=====>>  OK") 
        else:
            debug_print("=====>>  NG")  
        debug_print("-----------------------Kết thúc phán định-----------------------")
        return data_send_server_judgement,is_frame_ok,arr_erro
    
    def create_properties_oil(self,index_point_detect, width_reality, inside_percent, status_oil: bool):
        """
        Trả về dict properties_oil.
        - status_oil: True => "OK", False => "NG"
        """
        return {
            "name": f"Point{index_point_detect}",
            "width_reality": width_reality[0],
            "height_reality": width_reality[1],
            "inside_percent": inside_percent,   # Phần trăm nằm trọn master
            "status_oil": "OK" if status_oil else "NG"
        }
    

    def check_number_oil_inside_master(self, number_point, master_point):
        # Kiểm tra kiểu dữ liệu và giá trị > 0
        """Kiểm tra 2 số int có bằng nhau hay không nếu khác nhau trả về False nếu bằng nhau tra về True"""
        if not (isinstance(number_point, int) and isinstance(master_point, int)):
            return False
        if number_point < 0 or master_point < 0:
            return False

        # So sánh
        return number_point == master_point
    
   
    def show_image(self,img, window_name="Processing IMG"):
        """
        Hiển thị một ảnh và chờ nhấn phím bất kỳ để đóng cửa sổ.
        :param img: Ảnh dạng numpy array (BGR).
        :param window_name: Tên cửa sổ hiển thị.
        """
        cv2.imshow(window_name, img)
        cv2.waitKey(0)           # 0 nghĩa là chờ vô hạn cho tới khi nhấn phím
        cv2.destroyAllWindows()  # Đóng tất cả cửa sổ

    def show_infor_send_server(self,object_point:None,atitude_z:None,calib_Z:None,calib_scale:None,inside_percent:None,status_point:None,name_master=None):
        dict_data_send = {}
        shape_obj_reality = object_point.estimate_area_with_calib(atitude_z,calib_Z,calib_scale)
        dict_data_send["shape_obj_detect"] = shape_obj_reality
        dict_data_send["inside_percent"] = inside_percent
        dict_data_send["status_point"] = status_point
        dict_data_send["name_master"] =  name_master
        debug_print(dict_data_send)
    
    def draw_polylines_on_image(self,object_frame_detect:Manage_Point_Oil_Detect,img):
        object_frame_detect.draw_polygons_full_image(img)
       


#==================================Hàm chạy kiểm thử====================================================#
 
# index_picture  =  4
# PATH_MODEL = r"C:\Users\anhuv\Desktop\26_08\25-08\app\app\static\Master_Photo\Master_SP01\img_4.png"  
# img = cv2.imread(PATH_MODEL)  
# class_regulation = Proces_Shape_Master()
# master_one_frame =  class_regulation.get_data_shape_of_location_point("SP01",index_picture)
# print(master_one_frame)
# judget1 = Judget_Product()
# print(f"Phán định tại Index:{index_picture}")
# judget1.judget(2,img,master_one_frame)







# index_picture  =  2
# PATH_MODEL = r"C:\Disk D\Project\Python_Check_Oil\code_orther_machine\code python sua phan cat anh_update_tu_code_phan_sua_log_anh\code_python_sua_phan_log_anh\code python\app\static\Master_Photo\Master_SP02\img_2.png"
# img = cv2.imread(PATH_MODEL) 
# from process_master import Proces_Shape_Master 
# class_regulation = Proces_Shape_Master()
# master_one_frame =  class_regulation.get_data_shape_of_location_point("SP02",index_picture)
# print(master_one_frame)
# judget1 = Judget_Product()
# #judget1.bounding_box_detect_output(img)
# # print(f"Phán định tại Index:{index_picture}")
# judget1.judget(2,5,img,master_one_frame)


