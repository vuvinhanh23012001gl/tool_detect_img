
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
from common_object import obj_config_software 

class Judget_Product:
    """Lớp này chỉ phán định sản phẩm có 
    lớp này chỉ khởi tạo 1 lần
    OK hay NG"""

    folder =  Create()
    file_path = folder.create_file_in_folder_two("best.pt","model")
    img = np.zeros((640,480,3),dtype= np.uint8)
    model = YOLO(file_path)
    model(img)

    def __init__(self):
        pass   
    def judget(self,i,atitude_z,img:np.ndarray,data_one_point_master):
            """Khi cho 1 bức ảnh vào thì nó sẽ 
            phán định ok hay ng
            hàm này để test phán định
            """
            fix_size_point_oil = obj_config_software.GetSizeAdjustPointOil()
            arr_shape_master,arr_polygon_obj = self.setting_object_master(data_one_point_master,img,Judget_Product.model)        
            object_frame_detect = Manage_Point_Oil_Detect(arr_polygon_obj,fix_size_point_oil,atitude_z)                 # Đưa vào đối tượng điểm của mô hình
            if arr_polygon_obj:
                data_send_detect,is_frame_ok,arr_erro = self.process_judment(object_frame_detect,img,arr_polygon_obj,arr_shape_master,i)
                self.draw_polylines_on_image(img,arr_polygon_obj)   
                self.draw_master(img,arr_shape_master) 
                #self.show_image(img)
                return data_send_detect,img,is_frame_ok,arr_erro
            else:
                log = f"- Master thứ {i}: Không phát hiện dầu."
                self.draw_master(img,arr_shape_master) 
                shared_queue.queue_tx_web_log.put(log)
                return None,img,False,[log]
    
    def draw_master(self,img,arr_shape_master):
         if arr_shape_master:
              for i in arr_shape_master:
                   i.draw(img)

    def setting_object_master(self,data_one_point_master,img=None, model = None):  
        """Hàm này setting các đối tượng điểm master 
        Input  :đầu vào là dữ liệu 1 frame master và tiến hành vẽ dữ liệu master trực tiếp lên ảnh
        Output :đầu ra là 1 arr hình kiểu hình vuông và hình tròn
        """
        debug_print("-----------------------Khởi tạo master-----------------------")
        arr_object_shape = [] 
        arr_polygon_obj = []
        if not data_one_point_master:
            debug_print("Dữ liệu không đúng")
            return False       
        for shape in data_one_point_master:
            type_shape = shape.get("type",-1)
            if type_shape == "circle":
                shape_object = Master_Circle_Shape(shape,model,img) #  
                polys = shape_object.get_polygon_master(target_classes = (0,))  #Lấy class 0:
                if polys:
                     arr_polygon_obj.extend(polys)
                # shape_object.draw(img)
                arr_object_shape.append(shape_object)

            elif type_shape == "rect":
                shape_object = Master_Rect_Shape(shape,model,img)
                polys = shape_object.get_polygon_master(target_classes = (0,)) #Lấy class 0:
                if polys:
                    arr_polygon_obj.extend(polys)
                # shape_object.draw(img)
                arr_object_shape.append(shape_object)
        debug_print("Khởi tạo thành công Master")
        return arr_object_shape,arr_polygon_obj
    


    def process_judment(self,object_frame_detect,img,polygons,arr_shape_master,i):
        debug_print("-----------------------Bắt đầu phán định-----------------------")
        data_send_server_judgement = {}
        is_frame_ok =  True
        arr_erro  =  [] # mang nay se luu danh sach nhung loi
        #i la index cua san buc anh dang xu ly de show log thoi
        for index,shape_master in enumerate(arr_shape_master):
                count_oil_point_avaiable = 0
                count_oil_points_inside_master = 0
                name_master = shape_master.get_name()
                index_point_detect = 0
                # print(name_master)
                arr_point_detect_send_server = []
                for poly in polygons:   
                            object_point = object_frame_detect.get_object_index_area_while(index_point_detect) #Trả về đối tượng từng điểm ảnh phát hiện đc  print(object_point)
                            index_point_detect+=1
                            dict_data_detect = shape_master.contains_polygon(poly,img)                    # Trả về các phán định thuộc tính của các điểm nhận đc 
                            status_detect_shape = dict_data_detect.get("status",-1)  
                            inside_percent = dict_data_detect.get("inside_percent",-1)
                            # print(dict_data_detect)
                            width_reality = [object_point.reality_w,object_point.reality_h]
                            take_max_width_or_height = max(width_reality[0],width_reality[1])
                            take_min_width_or_height = min(width_reality[0],width_reality[1])
                            if status_detect_shape == "inside":
                                debug_print(f"--Điểm:{index_point_detect} nằm trong khung master:{name_master}--")
                                debug_print(f"Điểm phát hiện {index_point_detect} Chiều dài {width_reality[0]} mm Chiều rộng {width_reality[1]} mm")
                                count_oil_points_inside_master += 1
                                if(take_max_width_or_height <= shape_master.size_max and  take_min_width_or_height >= shape_master.size_min):
                                    debug_print(f"Điểm phát hiện {index_point_detect} có size hợp lệ MIN:{shape_master.size_min} Thực tế:{take_max_width_or_height} MAX:{shape_master.size_max}")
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
                                debug_print(f"--Điểm phát hiện {index_point_detect} nằm trên viền khung Master {name_master}--")
                                debug_print(f"Điểm phát hiện {index_point_detect} Chiều dài {width_reality[0]} mm Chiều rộng {width_reality[1]} mm")
                                debug_print(f"Không xét size điểm {index_point_detect}")
                                properties_oil = self.create_properties_oil(index_point_detect,width_reality,inside_percent,False)
                                arr_point_detect_send_server.append(properties_oil)
                debug_print(f"----so diem ok nam trong mastsr name {shape_master}dem duoc la {count_oil_points_inside_master}---")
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
            "name": f"Điểm {index_point_detect}",
            "width_reality": width_reality[0],
            "height_reality": width_reality[1],
            "inside_percent": inside_percent,   # Phần trăm nằm trọn master
            "status_oil": "OK" if status_oil else "NG"
        }
    def check_len_list(self, number_point, list_data):
        debug_print(number_point)
        debug_print(len(list_data))
        # Kiểm tra kiểu dữ liệu và giá trị
        if not isinstance(number_point, int):
            return False
        if number_point <= 0:
            return False
        if not isinstance(list_data, list):
            return False
        return len(list_data) == number_point
    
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
    def calc_area_percentage(self,area_shape, area_frame):
        """
        Tính tỷ lệ % diện tích của hình so với diện tích khung
        - area_shape: diện tích của hình
        - area_frame: diện tích khung (lớn hơn 0)
        """
        if area_frame <= 0:
            debug_print("Diện tích khung phải lớn hơn 0")

        percent = (area_shape / area_frame) * 100
        return percent
    
    def draw_polylines_on_image(self, image, polygons_list=None, smooth=True, blur=False):
        """
        Vẽ polygon trực tiếp lên ảnh gốc (không copy)
        polygons_list: list các polygon, mỗi polygon dạng pixel [[x1,y1],[x2,y2],...]
        smooth: dùng approxPolyDP để làm mượt polygon
        blur: dùng GaussianBlur nhẹ để polygon trông liền mượt hơn
        """
        if polygons_list is None:
            return image

        for idx, polygon in enumerate(polygons_list, start=1):
            if polygon is None or len(polygon) == 0:
                continue

            # Chuyển sang np.array int32
            pts = np.array(polygon, dtype=np.int32).reshape((-1, 1, 2))

            # Smooth polygon nếu muốn
            if smooth:
                epsilon = 0.003 * cv2.arcLength(pts, True)  # càng nhỏ càng mượt
                pts = cv2.approxPolyDP(pts, epsilon, True)

            # Nếu muốn blur, vẽ lên mask trước
            if blur:
                mask = np.zeros_like(image)
                cv2.fillPoly(mask, [pts], (0, 255, 0))
                mask = cv2.GaussianBlur(mask, (3, 3), 0)
                image = cv2.addWeighted(image, 1, mask, 0.7, 0)
            else:
                # Vẽ polygon trực tiếp
                cv2.polylines(image, [pts], True, (0, 255, 0), 2, cv2.LINE_AA)

            # Vẽ số thứ tự ở centroid
            centroid = np.mean(pts.reshape(-1, 2), axis=0).astype(int)
            cx, cy = centroid
            cx = max(0, min(cx, image.shape[1] - 1))
            cy = max(0, min(cy, image.shape[0] - 1))
            cv2.putText(image, str(idx), (cx + 10, cy + 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 2, cv2.LINE_AA)
        return image
    


def pad_image_center(img, target_size):
    target_h, target_w = target_size
    h, w = img.shape[:2]

    # Tạo ảnh đen
    padded = np.zeros((target_h, target_w, 3), dtype=np.uint8)

    # Tính offset để đặt ảnh vào giữa
    y_offset = (target_h - h) // 2
    x_offset = (target_w - w) // 2

    # Paste ảnh vào
    padded[y_offset:y_offset+h, x_offset:x_offset+w] = img

    return padded

# index_picture  =  0
# PATH_MODEL = r"C:\Users\anhuv\Desktop\model\train23\train23\Train\output_1017_img_machine_1\val\images\img_260321_121242_525 - Copy.jpg"
# img_read = cv2.imread(PATH_MODEL) 
# img = pad_image_center(img_read, (1200,1920))

# from process_master import Proces_Shape_Master 
# class_regulation = Proces_Shape_Master()
# master_one_frame =  class_regulation.get_data_shape_of_location_point("01",index_picture)
# print(master_one_frame)
# judget1 = Judget_Product()
# #judget1.bounding_box_detect_output(img)
# # print(f"Phán định tại Index:{index_picture}")
# # judget1.judget(5,5,img,master_one_frame)
# import time
# t_start = time.perf_counter()
# result = judget1.judget(5, 5, img, master_one_frame)

# t_end = time.perf_counter()
# elapsed_ms = (t_end - t_start) * 1000
# print(f"[TIME] judget() mất {elapsed_ms:.2f} ms")


