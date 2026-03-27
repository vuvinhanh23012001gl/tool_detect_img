
# -*- coding: utf-8 -*-
# -----------------------------------------------------------------------------
# Title      : Check OIL bivn / Module manager serial com
# Description: Manager serial com
# Author     : Vu Vinh Anh
# Email      : anh.vu@example.com
# Created    : 2025-06-30
# Version    : 0.1
# License    : MIT
# -----------------------------------------------------------------------------
from manager_stm32 import Manager_STM32
import threading
import time
import queue
import shared_queue
from obj_log import safe_put_queue,debug_print

class ManagerSerial:
    safe_put_queue({"type":"software","level":"info","data":f"COM chưa được mở"})
    def __init__(self,queue_rx_arm=None,queue_tx_arm=None):
        from serial_communication import Serial_Com 
        # Khởi tạo lớp giao tiếp Serial
        self.serial_com = Serial_Com()
        
        self.com_is_open = False
        # Hàng đợi gửi / nhận
        self.tx_queue = queue_tx_arm
        self.rx_queue = queue_rx_arm

        # Cờ chạy luồng
        self.running_tx = True
        self.running_rx = True
        self.running_check_connect = True
        
        self.obj_stm32_manager = Manager_STM32()

        self.rx_thread = threading.Thread(target=self._check_connect,daemon=True, name="check_connect_com")
        self.rx_thread.start()

        self.show_log = None # Cho phép hiên thị 1 lần log
 

        self.mode_device = "normal" 



    def open_thread_receive_and_send(self):
    
        self.running_rx = True
        self.running_tx = True

        debug_print("✅ Mở 2 luồng nhận gửi dữ liệu")
        self.rx_thread = threading.Thread(target=self._listen_serial,daemon=True, name="SerialListener")
        self.rx_thread.start()
        
        self.obj_stm32_manager.start_thread_handl_request_stm32()

        self.tx_thread = threading.Thread(target=self._send_serial,daemon = True, name="SerialSender")
        self.tx_thread.start()

    def close_thread_receive_and_send(self):
        # Dừng các luồng
        debug_print("🛑 Đang dừng luồng gửi STM32")
        self.obj_stm32_manager.stop_thread_handler_stm32() #tat luon luong stm32 di
        self.obj_stm32_manager.stop_thread_input_handler_stm32()
        debug_print("🛑 Đang dừng luồng gửi nhận dữ liệu tới COM")
        # Đặt cờ chạy về False để các luồng thoát vòng lặp
        self.running_rx = False
        self.running_tx = False
        self.serial_com.ser = None
        self.serial_com.port = None
        # Nếu luồng đang chạy, join để đảm bảo đã kết thúc
        if hasattr(self, 'rx_thread') and self.rx_thread.is_alive():
            self.rx_thread.join(timeout=1)
            debug_print("✅ Luồng nhận dữ liệu đã dừng")

        if hasattr(self, 'tx_thread') and self.tx_thread.is_alive():
            self.tx_thread.join(timeout=1)
            debug_print("✅ Luồng gửi dữ liệu đã dừng")
        self.clear_rx_queue()
        self.clear_tx_queue()
        debug_print("✅ Đã dừng thành công.")
        safe_put_queue({"type":"software","level":"info","data":f"Đóng luồng nghe nhận STM32"})

    def _check_connect(self):
        safe_put_queue({"type":"software","level":"info","data":f"Mở luồng check COM"})
        flag = False
        while self.running_check_connect:
            exists, busy = self.serial_com.is_com_busy(self.serial_com.port)
            if not exists:  # neu k ton tai 
                self.com_is_open = False #trạng thái không mở
                if flag:
                    safe_put_queue({"type":"software","level":"error","data":"Cổng COM đóng"})
                    flag = False
                    self.close_thread_receive_and_send()
                # debug_print("[Check COM] Cố gắng mở lại cổng com khi com mất kết nối")
            elif exists and busy: #neu ban
                # debug_print("[Check COM] Cổng COM đang hoạt động bình thường")
                pass
            elif exists and not busy: # tồn tại nhưng không bật
                debug_print("[Check COM] Tìm thấy cổng COM cần kết nối tiến hành mở cổng")
                if not self.serial_com.ser:
                    status = self.serial_com.open_port()
                    if status:
                        flag =  True
                        debug_print("[Check COM] Mở cổng com thành công")
                        self.com_is_open = True   #bật cờ trạng thái lên
                        self.open_thread_receive_and_send()  #mở luồng nhận gửi để nhận tín hiệu
                    else:
                        debug_print("[Check COM] Mở cổng thất bại")
            time.sleep(1)

    def update_com(self,name_port,baudrate):
        if not self.com_is_open:
            status_open_com = self.serial_com.open_config_manual(name_port,baudrate)
            if status_open_com:
                self.open_thread_receive_and_send()
                self.com_is_open =  True
                debug_print("[1]Update thành công cổng COM")
                safe_put_queue({"type":"software","level":"info","data":"Update thành công cổng COM"})
                return True
            else:
                debug_print("[1]Update thất bại cổng COM")
                safe_put_queue({"type":"software","level":"info","data":"Update thất bại cổng COM"})
                self.com_is_open =  False
                return False
        else:
            self.close_thread_receive_and_send()
            status_open_com = self.serial_com.open_config_manual(name_port,baudrate)
            if status_open_com:
                self.open_thread_receive_and_send()
                self.com_is_open =  True
                debug_print("[2]Update thành công cổng COM")
                safe_put_queue({"type":"software","level":"info","data":"Update thành công cổng COM"})
                return True
            else:
                self.com_is_open =  False
                debug_print("[2]Update thất bại")
                safe_put_queue({"type":"software","level":"info","data":"Update thất bại cổng COM"})
                return False
            
    def send_data(self, data):
        """Đưa dữ liệu vào hàng đợi gửi"""
        
        try:
            self.tx_queue.put(data)
            debug_print(f"[TX Queue] ➜ {data}")
        except queue.Full:
            debug_print("⚠️ Hàng đợi gửi đầy. Không thể gửi:", data)

    def receive_data(self):
        """Nhận dữ liệu từ serial và đưa vào hàng đợi nhận"""
        data = self.serial_com.receive_data()
        if data:
            if "cmd" not in data and  "200OK" not in data and not shared_queue.queue_request_arm.full() :
                shared_queue.queue_request_arm.put(data,block=True,timeout=0.01)
                return
            try:
                self.rx_queue.put_nowait(data)
            except queue.Full:   
                debug_print("⚠️ Hàng đợi nhận đầy serial RX  đầy. Bỏ qua dữ liệu")
                data_get_against_queue_full = self.rx_queue.get_nowait()
                debug_print("✅ Lấy ra 1 giá trị hàng đợi tránh đầy data lấy ra là: ",data_get_against_queue_full)

    def get_data_from_queue(self):   # co su dung nha
        """Lấy dữ liệu đã nhận ra khỏi hàng đợi"""
        if not self.rx_queue.empty():
            return self.rx_queue.get()
        return None
    
    def _listen_serial(self):
        safe_put_queue({"type":"software","level":"info","data":f"Mở luồng lắng nghe STM32"})
        debug_print("✅[Mở 1]:Luồng lắng nghe")
        while self.running_rx:
            try:
                self.receive_data()
                time.sleep(0.001)  # 🔑 nghỉ 1ms tránh CPU 100%
            except Exception as e:
                debug_print("[SerialListener] Lỗi:", e)
                time.sleep(2)
    def set_mode_device(self, mode):
        """Đặt chế độ thiết bị"""
        self.mode_device = mode

    def get_mode_device(self):
        """Lấy chế độ thiết bị hiện tại"""
        return self.mode_device
                
    def handler_mode_auto(self):
        self.clear_tx_queue()
        self.clear_rx_queue()

    def _send_serial(self):
        debug_print("✅[Mở 2] Luồng gửi")
        safe_put_queue({"type":"software","level":"info","data":f"Mở luồng gửi STM32"})
        while self.running_tx:
            # print("luong gui dang duoc bat")
            # time.sleep(2)
            try:
                # block tối đa 0.1s để chờ data, tránh busy-wait
                data = self.tx_queue.get(timeout=0.1)
                self.serial_com.send_data(data)
            except queue.Empty:
                continue  # không có gì để gửi, quay lại vòng lặp
            except Exception as e:
                debug_print("[SerialSender] Lỗi:", e)
                time.sleep(2)

    def get_rx_queue_size(self):
        """Trả về số lượng phần tử trong hàng đợi nhận"""
        size = self.rx_queue.qsize()
        debug_print(f"📥 Số lượng phần tử trong rx_queue: {size}")
        return size
    def get_tx_queue_size(self):
        """Trả về số lượng phần tử trong hàng đợi gửi"""
        size = self.tx_queue.qsize()
        debug_print(f"📦 Số lượng phần tử trong tx_queue: {size}")
        return size

    def clear_tx_queue(self):
        with self.tx_queue.mutex:
            size = len(self.tx_queue.queue)
            self.tx_queue.queue.clear()
            self.tx_queue.unfinished_tasks = 0
        debug_print(f"🗑️ Đã xóa {size} mục trong hàng đợi TX.")

    def clear_rx_queue(self):
        with self.rx_queue.mutex:
            size = len(self.rx_queue.queue)
            self.rx_queue.queue.clear()
            self.rx_queue.unfinished_tasks = 0
        debug_print(f"🗑️ Đã xóa {size} mục trong hàng đợi RX.")
    def  get_dict_data_send_server(self):
        dict_data = self.serial_com.to_dict()
        return dict_data 
    
    def set_is_run_stm32(self,value):
        self.obj_stm32_manager.set_is_run(value)
    def get_is_run_stm32(self,value):
        self.obj_stm32_manager.get_is_run(value)
    def set_has_decidedt_stm32(self,value):
        self.obj_stm32_manager.set_has_decidedt(value)
    def set_origin_stm32(self,value):
        self.obj_stm32_manager.set_is_origin(value)
    def set_orig_product_ng(self,value):
        self.obj_stm32_manager.set_pause_becuase_ng(value)
    def get_pause_because_sensor_safety_stm32(self):
        return  self.obj_stm32_manager.get_pause_because_sensor_safety()
    def get_pause_because_stop_stm32(self):
        return self.obj_stm32_manager.get_pause_because_stop()
    def set_status_stm32(self, value):
        self.obj_stm32_manager.set_status(value)
    def get_sensor_stm32_value(self):
        return self.obj_stm32_manager.get_sensor_values()
    
    def set_accept_barcode(self,value):
        self.obj_stm32_manager.set_barcode_accept_org(value)

    def get_status_sensor(self):
        return {
            "sensor_safety": self.obj_stm32_manager.get_sensor_safety() == 1,      # True = an toàn
            "sensor_left": self.obj_stm32_manager.get_sensor_left_distance() == 1, # True = có sản phẩm
            "sensor_right": self.obj_stm32_manager.get_sensor_right_distance() == 1
        }
     
     

   
#==================================Hàm chạy kiểm thử====================================================#
# -------------------------------
# Ví dụ chạy trực tiếp
# -------------------------------
# ms = ManagerSerial(queue_tx_web_main)
# def listen_update():
#         """Luồng phụ: chờ nhấn Enter để đổi COM"""
#         while True:
#             new_port = input("Nhập cổng mới: ")
#             new_baud = int(input("Nhập baudrate mới: "))
#             ms.update_com(new_port, new_baud)
# update_thread = threading.Thread(target=listen_update, daemon=False)
# update_thread.start()

# from shared_queue import queue_tx_web_main;
# ms = ManagerSerial(queue_tx_web_main )      


































