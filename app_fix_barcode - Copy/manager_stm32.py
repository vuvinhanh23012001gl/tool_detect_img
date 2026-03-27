
from shared_queue  import queue_tx_arm,queue_tx_web_log,queue_rx_arm
from obj_log import safe_put_queue,debug_print
import shared_queue 
import threading
import time
from enum import Enum

class ModeState(Enum):
    NORMOL = 0
    PAUSE = 1  # pause khi nhan dung
    STOP = 2   # stop khi nhan stop
    WAIT_ORG = 3
    WAIT_ORIGIN_SENSOR =16
    RETURNED_OR = 4
    WAIT_AUTO = 5
    AUTO = 6
    TOUCH_SAFETY = 8
    WAIT_TAKE_PRODUCT  = 9   
    PUT_PRODUCT = 10
    RUN_STEP = 11
    RUN_STEP_1 = 12    
    RUN_STEP_3 = 14
    RUN_STEP_4 = 15

   
class Manager_STM32:
    def __init__(self):

        self.led_out_red = None
        self.led_out_blue = None
        self.led_out_yellow = None
        self.led_out_btn_reset = None
        self.buzzer_out = None

        self.btn_inp_start = None
        self.btn_inp_reset = None
        self.btn_inp_stop = None
        self.sensor_safety = None
        self.sensor_left_distance = None
        self.sensor_right_distance = None

        self.lock_btn_start = threading.Lock()
        self.lock_btn_stop = threading.Lock()
        self.lock_btn_reset = threading.Lock()
        self.lock_sensor_safety = threading.Lock()
        self.lock_sensor_left = threading.Lock()
        self.lock_sensor_right = threading.Lock()

        self.allow_button_thread =  True
        self.allow_open_thread = False
        self.show_product_ng  = False
        self.thread = None
        self.button_thread = None
        

        self.last_blink_time = 0
        self.last_blink_time_blue_and_yellow = 0
        self.last_blink_time_red = 0 

        self.has_decidedt  = False  #sản phẩm đã phán định hay chưa mặc định là chưa
        self.lock_has_decidedt  = threading.Lock()
        
        self.is_origin = False
        self.lock_is_origin = threading.Lock()

        
        self.status_current = ModeState.NORMOL
        self.lock_status = threading.Lock()
        
        
        self.is_run = False  # xet xem thiet bi da chay chua, chay roi thi bat len chua chay thi de nguyen
        self.lock_is_run = threading.Lock()
        
        self.ready_run = False  # xet xem thiet bi da chay chua, chay roi thi bat len chua chay thi de nguyen
        self.lock_ready_run = threading.Lock()
        
        self.pause =  False
        self.lock_pause = threading.Lock()

        self.pause_because_sensor_safety =  False
        self.lock_pause_because_sensor_safety = threading.Lock()

        self.pause_because_stop=  False
        self.lock_pause_because_stop = threading.Lock()
    
        self.pause_on_the_way_back_org = False
        self.machine_run = False

        self.barcode_accept_org = False  # Biến này bằng True nếu Barcode đúng nếu sai bằng False
        self.lock_barcode_accept_org = threading.Lock()



        self._prev_state = {
            'led_out_red': None,
            'led_out_blue': None,
            'led_out_yellow': None,
            'led_out_btn_reset': None,
            'buzzer_out': None,
            'btn_inp_start': None,
            'btn_inp_reset': None,
            'btn_inp_stop': None,
            'sensor_safety': None,
            'sensor_left_distance': None,
            'sensor_right_distance': None,
        }

    
    def get_btn_inp_start(self) -> int:
        with self.lock_btn_start:
            return self.btn_inp_start

    def get_btn_inp_stop(self) -> int:
        with self.lock_btn_stop:
            return self.btn_inp_stop

    def get_btn_inp_reset(self) -> int:
        with self.lock_btn_reset:
            return self.btn_inp_reset

    def get_sensor_left_distance(self) -> int:
        with self.lock_sensor_left:
            return self.sensor_left_distance

    def get_sensor_right_distance(self) -> int:
        with self.lock_sensor_right:
            return self.sensor_right_distance

    def get_sensor_safety(self) -> int:
        with self.lock_sensor_safety:
            return self.sensor_safety
        # Setter
    def set_pause_because_sensor_safety(self, value: bool):
        with self.lock_pause_because_sensor_safety:  # đảm bảo thread-safe
            self.pause_because_sensor_safety= value

    # Getter
    def get_pause_because_sensor_safety(self) -> bool:
        #False la goc true la khong o goc
        with self.lock_pause_because_sensor_safety:
            return self.pause_because_sensor_safety
        
    def set_pause_because_stop(self, value: bool):
        with self.lock_pause_because_stop :
            self.pause_because_stop= value
    # ----
        # Getter

    def get_barcode_accept_org(self) -> bool:
        #False la goc true la khong o goc
        with self.lock_barcode_accept_org:
            return self.barcode_accept_org
        
    def set_barcode_accept_org(self, value: bool): 
        with self.lock_barcode_accept_org :
            self.barcode_accept_org = value

    # ----
    # Getter
    def get_pause_because_stop(self) -> bool:
        #False la goc true la khong o goc
        with self.lock_pause_because_stop:
            return self.pause_because_stop
    
    # Setter
    def set_is_origin(self, value: bool):
        with self.lock_is_origin:  # đảm bảo thread-safe
            self.is_origin = value

    # Getter
    def get_is_origin(self) -> bool:
        #False la goc true la khong o goc
        with self.lock_is_origin:
            return self.is_origin


    def set_pause_becuase_ng(self, value: bool):
        with self.lock_pause:  
            self.pause = value

   
    def get_pause_becuase_ng(self) -> bool:
        with self.lock_pause:
            return self.pause

    # ====== SET ======
    def set_status(self, value):
        with self.lock_status:
            self.status_current = value

    def set_is_run(self, value):
        with self.lock_is_run:
            self.is_run = value
            
    def set_ready_run(self, value):
        with self.lock_ready_run:
            self.ready_run = value

    def set_has_decidedt(self, value):
        with self.lock_has_decidedt:
            self.has_decidedt  = value
    # ====== GET ======
    def get_has_decided(self):
        with self.lock_has_decidedt:
            return self.has_decidedt 
    def get_ready_run(self):
        with self.lock_ready_run:
            return self.ready_run 

    def get_status(self):
        with self.lock_status:
            return self.status_current
    def get_is_run(self):
        with self.lock_is_run:
            return self.is_run

    def update_var_input(self, name, value):
            """Cập nhật biến input với lock, thread-safe"""
            input_locks = {
                "btn_inp_start": self.lock_btn_start,
                "btn_inp_stop": self.lock_btn_stop,
                "btn_inp_reset": self.lock_btn_reset,
                "sensor_left_distance": self.lock_sensor_left,
                "sensor_right_distance": self.lock_sensor_right,
                "sensor_safety": self.lock_sensor_safety,
            }

            if name not in self._prev_state:
                debug_print(f"⚠️ Unknown variable: {name}")
                return False
            lock = input_locks.get(name)
            if lock:
                with lock:
                    if self._prev_state[name] != value:
                        self._prev_state[name] = value
                        setattr(self, name, value)
                        debug_print(f"✅ Cập nhật {name} = {value}")
                        return True
            else:
                if self._prev_state[name] != value:
                    self._prev_state[name] = value
                    setattr(self, name, value)
                    debug_print(f"✅ Cập nhật {name} = {value} (no lock)")
                    return True
            return False

    def update_status_from_string(self, data: str):
        """
        Cập nhật trạng thái tất cả các biến từ chuỗi STM32, thread-safe
        data: chuỗi dạng 'status_all:1,0,1,1,0,0,1,0,0,1,1'
        """
        try:
            if not data.startswith("status_all:"):
                return 

            raw_values = data.replace("status_all:", "").strip()
            values = list(map(int, raw_values.split(",")))

            if len(values) < 11:
                debug_print("⚠️ Dữ liệu không đủ số trạng thái:", values)
                return
            var_names = [
                'led_out_yellow', 'led_out_red', 'led_out_blue', 'buzzer_out', 'led_out_btn_reset',
                'btn_inp_reset', 'btn_inp_stop', 'btn_inp_start',
                'sensor_left_distance', 'sensor_right_distance', 'sensor_safety'
            ]

            # Gán giá trị từng biến, dùng hàm thread-safe update_var_input cho input
            for i, var_name in enumerate(var_names):
                value = values[i]
                if var_name in ['btn_inp_reset','btn_inp_stop','btn_inp_start',
                                'sensor_left_distance','sensor_right_distance','sensor_safety']:
                    # Cập nhật input có lock
                    self.update_var_input(var_name, value)
                else:
                    setattr(self, var_name, value)
                    self._prev_state[var_name] = value
            debug_print("✅ Cập nhật trạng thái thành công (thread-safe).")
        except Exception as e:
            debug_print("❌ Lỗi khi parse chuỗi:", e)

    def show_states(self):
        """show trạng thái hiện tại của của các Input Output"""
        debug_print("--------------- TRẠNG THÁI OUT ---------------")
        debug_print("=== Trạng thái hệ thống hiện tại ===")
        debug_print("LED vàng          :", "active" if self.led_out_yellow else "non active")
        debug_print("LED đỏ            :", "active" if self.led_out_red else "non active")
        debug_print("LED xanh          :", "active" if self.led_out_blue else "non active")
        debug_print("Còi buzzer        :", "active" if self.buzzer_out else "non active")
        debug_print("LED nút Reset     :", "active" if self.led_out_btn_reset else "non active")
        debug_print("--------------- TRẠNG THÁI INPUT ---------------")
        ACTIVE_LOW = {
            "sensor_safety": 0,
            "btn_inp_stop": 0,
        }
        ACTIVE_HIGH = {
            "sensor_right_distance": 1,
            "sensor_left_distance": 1,
            "btn_inp_start": 1,
            "btn_inp_reset": 1,
        }
        # In trạng thái nút và cảm biến theo loại active
        debug_print("Nút Reset         :", "active" if self.btn_inp_reset == ACTIVE_HIGH["btn_inp_reset"] else "non active")
        debug_print("Nút Start         :", "active" if self.btn_inp_start == ACTIVE_HIGH["btn_inp_start"] else "non active")
        debug_print("Cảm biến trái     :", "active" if self.sensor_left_distance == ACTIVE_HIGH["sensor_left_distance"] else "non active")
        debug_print("Cảm biến phải     :", "active" if self.sensor_right_distance == ACTIVE_HIGH["sensor_right_distance"] else "non active")
        debug_print("Cảm biến an toàn  :", "active" if self.sensor_safety == ACTIVE_LOW["sensor_safety"] else "non active")
        debug_print("Nút Stop          :", "active" if self.btn_inp_stop == ACTIVE_LOW["btn_inp_stop"] else "non active")
        debug_print("===================================")
        debug_print("btn_inp_reset",self.btn_inp_reset)

    def stop_thread_handler_stm32(self):
        """Hàm này dùng để dừng luồng này dùng để khi giải phóng phần mềm"""
        self.allow_open_thread = False
        if self.thread and self.thread.is_alive():
            self.thread.join(timeout=2)
    def stop_thread_input_handler_stm32(self):
        """Hàm này dùng để dừng luồng này dùng để khi giải phóng phần mềm"""
        self.allow_button_thread = False
        if  self.button_thread  and  self.button_thread.is_alive():
            self.button_thread.join(timeout=2)

    def start_input_thread(self):
        self.allow_button_thread = True
        self.button_thread = threading.Thread(target=self._input_thread, daemon=True)
        self.button_thread.start()
        debug_print("✅ Input thread started")

    def start_thread_handl_request_stm32(self):
        """Hàm này để mở luồng xử lý STM32"""
        debug_print("Mở luồng lắng nghe sự kiện nhấn của client")
        self.allow_open_thread = True
        self.thread = threading.Thread(target=self._handler_request_stm32, daemon=True)
        self.thread.start()


    def _input_thread(self):
        while self.allow_button_thread:
            self.fuc_update_input_queue_request_arm()# Hàm này để cập nhật các input từ nút nhấn
            time.sleep(0.05)


    def _handler_request_stm32(self):
        """Luồng này đọc trạng thái từ các nút nhấn.Xủ lý Input và cập nhật trạng thái gửi trạng thái cho STM32"""
        debug_print("--- Đã vào luồng STM32 ---")
        self.show_states()
        self.send_command_stm32("status_all:")   # Gui lệnh Update trạng thái
        time.sleep(0.1)
        self.start_input_thread()
        while self.allow_open_thread:
            self.process_request_arm()                  # Hàm này để xử lý logic
            self.fuc_update_output_queue_request_arm()  # Hàm này gửi và cập nhật Output
            time.sleep(0.05)   
                                     # Delay tránh xử lý nhiểu dữ liệu

    def send_command_stm32(self,data):
        """Luồng này gửi dữ liệu vào Queue để gửi xuống STM32"""
        if not queue_tx_arm.full():
            # debug_print("Data push queue STM32 : ",data)
            queue_tx_arm.put_nowait(data) 
        else:
            debug_print("Không gửi được dữ liệu tới STM32 vì  Queue hiện đầy")


    def put_rx_stm32(self,data):
        """Gửi lệnh Ready vào RX moniter để sẵn sàng chạy"""
        if not queue_rx_arm.full():
            debug_print("Data push RX monitor:",data)
            queue_rx_arm.put_nowait(data)  #cho khogn
        else:
            debug_print("Không truyền được dữ liệu vì Queue gửi RX đầy")




    def fuc_update_output_queue_request_arm(self):
        """Gửi lệnh xuống STM32 khi trạng thái output thay đổi"""
        output_mapping = {
            "led_out_red": "led_red_",   
            "led_out_blue": "led_blue_",
            "led_out_yellow": "led_yellow_",
            "led_out_btn_reset": "btn_led_reset_",
            "buzzer_out": "buzzer_",
        }
        for var_name, command in output_mapping.items():
            current_value = getattr(self, var_name)
            prev_value = self._prev_state.get(var_name)
        
            if current_value != prev_value:
                # debug_print("Cập nhật thành công",command)
                self._prev_state[var_name] = current_value  # cập nhật trạng thái cũ
                data_send = f"{command}{'on' if current_value else 'off'}:\n"
                self.send_command_stm32(data_send)
                time.sleep(0.05)


            
    def fuc_update_input_queue_request_arm(self):
           """  Khi có sự that đổi ở nút nhấn STM32 thì cập nhật lại các biến"""
           if shared_queue.queue_request_arm.qsize() > 0 :
                data_request_arm  = shared_queue.queue_request_arm.get(block=True,timeout=0.01)  
                if "status_all:"in data_request_arm:
                    self.update_status_from_string(data_request_arm)
                    debug_print("Trạng thái sau khi update")
                    self.show_states()

                elif "btn_reset:" in data_request_arm:
                    debug_print("Cap nhat bien rst")
                    value = int(data_request_arm.split(":")[1].strip())
                    self.update_var_input('btn_inp_reset', value)

                elif "btn_stop:" in data_request_arm:
                    debug_print("Cap nhat bien stop")
                    value = int(data_request_arm.split(":")[1].strip())
                    self.update_var_input('btn_inp_stop', value)

                elif "btn_start:" in data_request_arm:
                    debug_print("Cap nhat bien start")
                    value = int(data_request_arm.split(":")[1].strip())
                    self.update_var_input('btn_inp_start', value)

                elif "sensor_left:" in data_request_arm:
                    debug_print("Cap nhat bien san pham trai")
                    value = int(data_request_arm.split(":")[1].strip())
                    self.update_var_input('sensor_left_distance', value)

                elif "sensor_right:" in data_request_arm:
                    debug_print("Cap nhat bien san pham phai")
                    value = int(data_request_arm.split(":")[1].strip())
                    self.update_var_input('sensor_right_distance', value)
      
                elif "sensor_safety:" in data_request_arm:
                    value = int(data_request_arm.split(":")[1].strip())
                    self.update_var_input('sensor_safety', value)

                elif "has_returned_org:" in data_request_arm:
                    if self.get_status() !=  ModeState.RETURNED_OR and not self.get_is_origin():
                        self.send_log_html("cmd_control_log:clearn_log")
                        self.send_log_html("✔️ Đã về gốc.")
                        self.send_log_html("✅ Nhấn Start để thiết lập chế độ tự động.")
                        self.set_is_origin(True)
                        self.set_status(ModeState.RETURNED_OR)

                elif "erro:x" in data_request_arm:
                    self.send_log_html("❌ Lỗi dữ liệu trục X bị quá hạn.")
                    self.send_log_html("❌ Có phải bạn đã tắt thiết bị điều khiển.")
                    self.send_log_html("✅ Reset lại toàn bộ thiết bị và ứng dụng.")
                    time.sleep(2)
                    
                elif "erro:y" in data_request_arm:
                    self.send_log_html("❌ Lỗi dữ liệu trục Y bị quá hạn.")
                    self.send_log_html("❌ Có phải bạn đã tắt thiết bị điều khiển.")
                    self.send_log_html("✅ Reset lại toàn bộ thiết bị và ứng dụng.")
                    time.sleep(2)
                elif "erro:y" in data_request_arm:
                    self.send_log_html("❌ Lỗi dữ liệu trục Y bị quá hạn.")
                    self.send_log_html("❌ Có phải bạn đã tắt thiết bị điều khiển.")
                    self.send_log_html("✅ Reset lại toàn bộ thiết bị và ứng dụng.")
                    time.sleep(2)
            


    def process_request_arm(self):
        """Hàm này để xử lý logic mflow với biến input thread-safe"""
        if self.get_btn_inp_stop() == 0:
            if self.get_status() != ModeState.STOP:
                self.send_log_html("cmd_control_log:clearn_log")
                self.clear_tx_queue(queue_tx_arm)
                self.send_command_stm32("stop:")
                self.send_log_html("cmd_control:press_stop")
                time.sleep(0.05)
                self.machine_run = False
                self.handler_stop()
                self.set_pause_because_stop(True)
                self.set_status(ModeState.STOP)
                return
            return

        elif self.get_btn_inp_stop() == 1 and self.get_status() == ModeState.STOP and self.get_btn_inp_reset():
            self.send_command_stm32("refesh_stop:")
            time.sleep(0.05)
            self.release_stop()
            self.set_pause_because_stop(False)
            self.set_is_run(False)
            self.set_status(ModeState.WAIT_ORG)
 

        elif self.get_btn_inp_start() and self.get_btn_inp_stop() == 1 and self.get_status() == ModeState.WAIT_ORG:
            self.set_status(ModeState.WAIT_ORIGIN_SENSOR)
            self.press_start_stop_processing_complete()
            self.send_log_html("✔️ Đang về gốc .")
            time.sleep(0.1)
            debug_print("hiển thị đang về gốc")
            return

        elif self.get_status() == ModeState.WAIT_ORIGIN_SENSOR:
            if not self.get_sensor_safety():
                self.send_log_html("❌ Cảnh báo chạm cảm biến an toàn khi về gốc.<br>✅ Nhấn Start tiếp tục về gốc.")
                self.send_log_html("status_show_warning:touch_sensor_safety")
                self.send_log_html("")
                self.clear_tx_queue(queue_tx_arm)
                self.send_command_stm32("pause:")
                time.sleep(0.05)
                self.pause_on_the_way_back_org = True
            elif self.get_btn_inp_start() and self.pause_on_the_way_back_org:
                self.handler_mode_auto()
                self.send_command_stm32("refesh_pause:")
                self.send_log_html("status_show_warning:sensor_safety_ok")
                time.sleep(0.05)
                self.pause_on_the_way_back_org = False
                return
            if self.pause_on_the_way_back_org:
                self.handler_touch_sensor_safety()
                return

        elif self.get_btn_inp_stop() == 1 and self.get_status() == ModeState.RETURNED_OR:
            self.set_status(ModeState.WAIT_AUTO)
            if not self.get_is_run():
                self.set_is_origin(True)
                self.send_log_html("✅ Nhấn Start để thiết lập chế độ tự động.")
                return
            debug_print("Chính thức vào về gốc nhé")
            return

        elif self.get_btn_inp_start() and self.get_btn_inp_stop() == 1 and self.get_status() == ModeState.WAIT_AUTO:
            self.set_status(ModeState.AUTO)
            self.send_log_html("✔️ Đã vào chế độ tự động.")
            self.handler_mode_auto()
            return

        elif self.get_btn_inp_stop() == 1 and self.get_status() == ModeState.WAIT_AUTO and not self.get_btn_inp_start():
            self.handler_wait_auto()
            return

        elif self.get_btn_inp_start() and self.get_status() == ModeState.NORMOL and not self.get_is_run():
            self.the_first_connect()
            self.set_status(ModeState.WAIT_ORG)
            return

        elif self.get_status() == ModeState.AUTO and self.get_sensor_left_distance() and self.get_sensor_right_distance() and self.get_sensor_safety() and not self.get_is_run():
            if self.show_product_ng:
                self.send_log_html("✅ Hãy lấy sản phẩm NG ra.")
                self.show_product_ng = False
            else:
                self.send_log_html("✅ Hãy lấy sản phẩm cũ ra.")
            self.set_status(ModeState.WAIT_TAKE_PRODUCT)

        elif self.get_status() == ModeState.WAIT_TAKE_PRODUCT and not self.get_sensor_left_distance() and not self.get_sensor_right_distance() and self.get_sensor_safety() and not self.get_is_run():
            self.send_log_html("✅ Cho sản phẩm mới vào.")
            self.send_log_html("cmd_control:reset_status_judment_product")
            self.set_status(ModeState.RUN_STEP)

        elif self.get_status() == ModeState.RUN_STEP and self.get_sensor_left_distance() and self.get_sensor_right_distance() and self.get_sensor_safety() and not self.get_is_run():
            time.sleep(0.3)
            if  self.get_status() == ModeState.RUN_STEP and self.get_sensor_left_distance() and self.get_sensor_right_distance() and self.get_sensor_safety() and not self.get_is_run():
                # debug_print("Sản phẩm đã sẵn sàng để chạy.")
                self.put_rx_stm32("ready")
                self.machine_run = True
                self.send_log_html("cmd_control_log:clearn_log")
            
        elif self.get_status() == ModeState.AUTO and not self.get_sensor_left_distance() and not self.get_sensor_right_distance() and self.get_sensor_safety() and not self.get_is_run():
            self.send_log_html("✅ Cho sản phẩm mới vào.")
            self.send_log_html("cmd_control:reset_status_judment_product")
            self.set_status(ModeState.PUT_PRODUCT)

        elif self.get_status() == ModeState.PUT_PRODUCT and self.get_sensor_left_distance() and self.get_sensor_right_distance() and self.get_sensor_safety() and not self.get_is_run():
            # debug_print("✔️ Đã cho sản phẩm mới vào.")
            self.send_log_html("✔️ Đã cho sản phẩm mới vào.")
            self.set_status(ModeState.RUN_STEP)

        else:
            match self.get_status():
                case ModeState.RUN_STEP:
                    if self.machine_run and not self.get_sensor_safety() and self.get_sensor_right_distance() and self.get_sensor_left_distance():
                        self.set_status(ModeState.RUN_STEP_3)
                        self.send_log_html("❌ Cảnh báo chạm cảm biến an toàn.")
                        self.send_log_html("status_show_warning:touch_sensor_safety")
                        self.send_log_html("✅ Bỏ tay ra khỏi vùng cảm biến an toàn.")
                        self.send_log_html("✅ Nhấn Start để tiếp tục chạy.")
                    if  self.get_sensor_left_distance() and self.get_sensor_right_distance() and self.get_sensor_safety() and self.get_is_run() and not self.get_is_origin():
                        # debug_print("San pham dang phan dinh")
                        self.machine_run = True
                        if not self.get_sensor_safety():
                            self.set_status(ModeState.RUN_STEP_3)
                            self.send_log_html("❌ Cảnh báo chạm cảm biến an toàn.")
                            self.send_log_html("status_show_warning:touch_sensor_safety")
                            self.send_log_html("✅ Bỏ tay ra khỏi vùng cảm biến an toàn.")
                            self.send_log_html("✅ Nhấn Start để tiếp tục chạy.")
                        # phan nay se uncomment neu hoan thien xong san pham 
                        if self.get_pause_becuase_ng():
                            # if self.get_btn_inp_reset():
                            if self.get_barcode_accept_org():
                                self.set_barcode_accept_org(False)
                                self.set_pause_becuase_ng(False)
                                self.send_command_stm32("cmd:0,0,0,0")
                                self.set_is_origin(True)
                                self.handler_mode_auto()
                                self.machine_run = False
                                self.set_is_run(False)
                                self.set_status(ModeState.AUTO)
                                self.show_product_ng = True
                            else:
                                self.handler_product_ng()
                        time.sleep(0.05)
                    elif self.get_sensor_left_distance() and self.get_sensor_right_distance() and self.get_sensor_safety() and self.get_is_run() and self.get_is_origin() and not self.get_has_decided():
                        time.sleep(0.3)
                        if self.get_sensor_left_distance() and self.get_sensor_right_distance() and self.get_sensor_safety() and self.get_is_run() and self.get_is_origin() and not self.get_has_decided():
                            self.put_rx_stm32("ready")
                            self.machine_run = True
                    elif self.get_sensor_left_distance() and self.get_sensor_right_distance() and self.get_sensor_safety() and self.get_is_run() and self.get_is_origin() and self.get_has_decided():
                        self.set_pause_becuase_ng(False)
                        self.machine_run = False
                    if not self.get_sensor_left_distance() and not self.get_sensor_right_distance() and self.get_sensor_safety() and self.get_is_run() and self.get_is_origin() and self.get_has_decided():
                        self.set_has_decidedt(False)
                        self.send_log_html("cmd_control:reset_status_judment_product")
                        self.set_status(ModeState.RUN_STEP_1)

                case ModeState.RUN_STEP_1:
                    if self.get_sensor_left_distance() and self.get_sensor_right_distance() and self.get_sensor_safety() and self.get_is_run() and self.get_is_origin():
                        time.sleep(0.3)
                        if self.get_sensor_left_distance() and self.get_sensor_right_distance() and self.get_sensor_safety() and self.get_is_run() and self.get_is_origin():
                            self.send_log_html("status_show_warning:balance")
                            self.put_rx_stm32("ready")
                            self.machine_run = True
                    if not self.get_sensor_left_distance() or not self.get_sensor_right_distance() and self.get_sensor_safety() and self.get_is_run() and self.get_is_origin():
                        pass
                    if (self.get_sensor_left_distance() != self.get_sensor_right_distance()) and self.get_is_origin() and not self.machine_run  and self.get_sensor_safety():
                        # sản phẩm đặt kênh
                        self.send_log_html("status_show_warning:unbalanced")
                    if not self.get_is_origin():
                        self.set_status(ModeState.RUN_STEP)

                case ModeState.RUN_STEP_3:
                    self.send_command_stm32("pause:")
                    self.set_pause_because_sensor_safety(True)
                    self.set_status(ModeState.RUN_STEP_4)

                case ModeState.RUN_STEP_4:
                    debug_print("Tạm dừng vì người thao tác chạm cảm biến an toàn")
                    self.handler_touch_sensor_safety()
                    if self.machine_run and self.get_sensor_safety() and self.get_sensor_right_distance() and self.get_sensor_left_distance() and self.get_btn_inp_start():
                        self.send_command_stm32("refesh_pause:")
                        status_wait = self.wait_for_specific_data(shared_queue.queue_request_arm, "refesh_pause_ok", 1)
                        if status_wait:
                            self.send_log_html("status_show_warning:sensor_safety_ok")
                            self.set_pause_because_sensor_safety(False)
                            self.handler_mode_auto()
                            self.set_status(ModeState.RUN_STEP)


    def clear_tx_queue(self, queue):
        """Xóa sạch toàn bộ hàng đợi gửi (an toàn 100%)"""
        with queue.mutex:
            size = len(queue.queue)
            queue.queue.clear()
            queue.unfinished_tasks = 0  # tránh block nếu có join()
            queue.all_tasks_done.notify_all()
        debug_print(f"🗑️ Đã xóa {size} mục trong hàng đợi gửi (clear sạch).")      

    def handler_product_ng(self):
        blink_interval = 0.3
        current_time  = time.time()
        if current_time  -  self.last_blink_time_red  > blink_interval:
            self.last_blink_time_red = current_time
            self.led_out_red = 1 - self.led_out_red
            self.led_out_blue = 0
            self.led_out_yellow = 0
            self.buzzer_out = 1
    
    def release_stop(self):
        """Hàm này xử lý khi nhả stop"""
        self.send_log_html("✔️ Đã nhả nút Stop và nhấn Reset.")
        self.send_log_html("✅ Nhấn Start để về gốc.")
        self.send_log_html("cmd_control:refesh_stop")
        # debug_print("Hủy Stop")
        self.led_out_red = 0
        self.led_out_blue = 0
        self.led_out_yellow = 0
        self.buzzer_out = 0
        self.led_out_btn_reset = 0
        # debug_print("Hiệu ứng hủy stop kích hoạt")

    def handler_wait_auto(self):
        """Hàm này xử lý khi đợi Auto"""
        blink_interval = 0.3
        current_time  = time.time()
        if current_time  - self.last_blink_time > blink_interval:
            self.last_blink_time = current_time
            self.led_out_red = 0
            self.led_out_blue = 1 - self.led_out_blue
            self.led_out_yellow = 0
            self.buzzer_out = 0
            self.led_out_btn_reset = 0

    def send_log_html(self,data):
        """Hàm này để gửi log lên HTML để hiển thị"""
        if not queue_tx_web_log.full():
            queue_tx_web_log.put_nowait(data)  #cho khogn
        else:
            debug_print("Luồng hàm log stm32 html đang đầy")

    def handler_stop(self):
        """ Hàm này xử lý khi có người nhấn nút Start"""
        # debug_print("Đang dừng khẩn cấp")
        self.send_log_html("❌ Đang dừng khẩn cấp !")
        self.send_log_html("✅Thả Stop -> Nhấn Reset -> Nhấn Start để về gốc.")
        self.led_out_red = 1
        self.led_out_blue = 0
        self.led_out_yellow = 0
        self.buzzer_out = 1
        self.led_out_btn_reset = 1
        # debug_print("Hiệu ứng dừng khẩn kích hoạt")
    
    def handler_mode_auto(self):
        """Hàm này xừ lý khi người dùng vào chế độ Auto"""
        self.led_out_red = 0
        self.led_out_blue = 1
        self.led_out_yellow = 0
        self.buzzer_out = 0
        debug_print("Hiệu ứng Mode auto")
    

    def press_start_stop_processing_complete(self):
        """Hàm này xử lý khi người dùng nhấn nút nhấn về gốc"""
        self.led_out_red = 0
        self.led_out_blue = 1
        self.led_out_yellow = 0
        self.led_out_btn_reset= 0
        self.send_command_stm32("move_to_org:")
        
    def the_first_connect(self):
        """Hàm này xử lý đèn khi lần đầu chạy"""
        self.led_out_red = 0
        self.led_out_blue = 1
        self.led_out_yellow = 0
        self.led_out_btn_reset= 0
 

    def handler_touch_sensor_safety(self):
        """Hàm này nhấp nháy led vì chạm cảm biến an toàn"""
        blink_interval = 0.3
        current_time  = time.time()
        if current_time  - self.last_blink_time_blue_and_yellow > blink_interval:
            self.last_blink_time_blue_and_yellow = current_time
            if self.led_out_yellow != self.led_out_blue:
                self.led_out_yellow = self.led_out_blue
            self.buzzer_out = 1
            self.led_out_red = 0
            self.led_out_blue = 1 - self.led_out_blue
            self.led_out_yellow = 1 - self.led_out_yellow
            self.led_out_btn_reset = 0
    def wait_for_specific_data(self,queue_check_in_1, expected_signal, timeout = 1):
        """
        Chờ tín hiệu cụ thể từ queue_check_in_1.
        - expected_signal: tín hiệu mong đợi (chuỗi)
        - timeout: thời gian chờ tối đa (giây)
        Trả về True nếu nhận đúng tín hiệu, False nếu hết thời gian chờ.
        """
        debug_print(f"⏳ Đang chờ tín hiệu: {expected_signal} trong {timeout} giây...")
        start_time = time.time()
        while time.time() - start_time < timeout:
            try:
                data = queue_check_in_1.get(timeout=0.01)  # tránh block lâu
            except:
                data = None
            if data:
                debug_print(f"📥 PC Nhận được: {data}")
                if expected_signal in data.strip():
                    now_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
                    debug_print(now_str, "✅ Nhận đúng tín hiệu mong đợi.")
                    return True
                else:
                    debug_print("⚠️ Tín hiệu nhận sai nội dung.")
            time.sleep(0.001)  # tránh CPU 100%
        debug_print(f"❌ Timeout: Không nhận được tín hiệu trong {timeout} giây.")
        return False
    
    def get_sensor_values(self):
        return {
            "left_distance": self.sensor_left_distance,
            "right_distance": self.sensor_right_distance,
            "safety": self.sensor_safety,
        }




#---------------------------------- Chỗ này tạo luồng để test ------------------------------------

# stm32 = Manager_STM32()
# def terminal_input_thread(queue_request):
#     """Luồng nhận dữ liệu từ terminal để đưa vào queue_request_arm"""
#     while True:
#         data = input("Nhập dữ liệu STM32: ")
#         if data.strip():  # bỏ qua chuỗi rỗng
#             queue_request.put(data)
#             print(f"💾 Đưa vào queue_request_arm: {data}")

# #Khởi tạo luồng
# term_thread = threading.Thread(target=terminal_input_thread, args=(queue_request_arm,), daemon=False)
# term_thread.start()

# try:
#     while True:
#         pass
#         time.sleep(2)
# except KeyboardInterrupt:
#     print("Stop bằng Ctrl + C")
#     stm32.stop_thread_handler_stm32()

#--------------------------------------------------------- END ---------------------------------------


