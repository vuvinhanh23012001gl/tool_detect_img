
# -*- coding: utf-8 -*-
# -----------------------------------------------------------------------------
# Title      : Check OIL bivn /  Module Function utilities
# Description: Function utilities
# Author     : Vu Vinh Anh
# Email      : anh.vu@example.com
# Created    : 2025-06-30
# Version    : 0.1
# License    : MIT
# -----------------------------------------------------------------------------
from  shared_queue import queue_accept_capture,queue_tx_web_main,queue_process_capture_detect,queue_tx_web_log
from obj_log import safe_put_queue,debug_print
import threading
import time
import queue
import cv2 
import datetime 
import numpy as np
import func
TIME_OUT_WAIT_ARM_RESEND = 4
TIME_OUT_WAIT_QUEUE_IMG =  2
def clear_queue(q):
    """Xóa tất cả các mục trong hàng đợi."""
    while not q.empty():
        try:
            q.get_nowait()
            q.task_done()
        except queue.Empty:
            break

def wait_for_specific_data(obj_manager_serial, expected_message_1, timeout=TIME_OUT_WAIT_ARM_RESEND):
    """Hàm này chờ tín hiệu cụ thể từ obj_manager_serial.Chờ thời gian timeout giây.Sau thời gian chờ k được gửi về False.Nếu nhận đúng tín hiệu trả về True"""
    debug_print(f"⏳ Đang chờ tín hiệu:{expected_message_1} trong {timeout} giây...")
    start_time = time.time()
    expected = data_format(expected_message_1)  # chỉ xử lý 1 lần
    while time.time() - start_time < timeout:
        if obj_manager_serial.get_pause_because_stop_stm32():
            obj_manager_serial.clear_rx_queue()
            obj_manager_serial.clear_tx_queue()
            return False
        data = obj_manager_serial.get_data_from_queue()
        if data:
            debug_print(f"📥 PC Nhận được: {data}")
            debug_print("📥 Sau chuyển đổi :", expected)

            if data.strip() == expected:
                now_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
                debug_print(now_str,"✅ Nhận đúng tín hiệu mong đợi.")
                return True
            else:
                debug_print("⚠️ Tín hiệu nhận sai nội dung.")
        time.sleep(0.001)  # 🔑 tránh CPU 100% + làm chương trình mượt hơn
    debug_print(f"❌ Timeout: Không nhận được tín hiệu trong {timeout} giây.")
    return False

def is_all_int_strings(lst):
    """Hàm này dùng để kiểm tra xem tất cả phần tử trong danh sách có phải là số nguyên hợp lệ hay không."""
    try:
        return all(isinstance(int(item), int) for item in lst)
    except:
        return False
    
def data_format(arr_check):

    """Kiểm tra dữ liệu có đúng định dạng không và chuyển đổi về định dạng chuẩn.
    Ví dụ: 'cmd:1,2,3' -> 'cmd:001,002,003,ok'"""
    
    if not arr_check:
        debug_print("❌ Dữ liệu bị lỗi hoặc trống, không có dữ liệu để so sánh.")
        return False
    if arr_check.startswith("cmd:"):
        raw_data = arr_check[4:].split(",")
        raw_data = [x.strip() for x in raw_data if x.strip() != ""]

        if not raw_data:
            debug_print("❌ Không có dữ liệu tọa độ sau 'cmd:'")
            return False

        arr_covert_text = ["cmd:"]
        for i in raw_data:
            try:
                padded = f"{int(i):03}"
            except ValueError:
                debug_print(f"⚠️ Không thể chuyển '{i}' thành số nguyên.")
                return False
            arr_covert_text.append(padded)

        arr_covert_text.append("ok")
        s = ",".join(arr_covert_text[1:])
        s = "cmd:"+s
        return s
    else:
        debug_print("❌ Không phải dữ liệu tọa độ (không bắt đầu bằng 'cmd:')")
        return False
    
def send_log_html(data):
        """Hàm này để gửi log lên HTML để hiển thị"""
        if not queue_tx_web_log.full():
            queue_tx_web_log.put_nowait(data)  #cho khogn
        else:
            debug_print("Luồng hàm log stm32 html đang đầy")
              
def worker_judget(queue_in,queue_out, judget_product, i, obj_arr_list_point, data_one_point_master, length,time_start):
        """Hàm luồng này  dùng để xử lý phán định sản phẩm trong đa luồng."""
        try:
            img = queue_in.get(block=True,timeout = TIME_OUT_WAIT_QUEUE_IMG)
        except queue.Empty:
            msg = f'❌Lỗi chụp ảnh tại "Ảnh master thứ {i}" : Camera không nhận được frame'
            safe_put_queue({"type":"software","level":"error","data":msg})
            send_log_html(msg)
            img = np.zeros((1200,1920, 3), dtype=np.uint8)
            img_convert = func.frame_to_jpeg_bytes(img)
            data_out = {
            'index': i,
            'length': length,
            'img': img_convert,
            'data':None,
            'status_frame': False,
            "arr_erro":[msg],
            }
            if i == length - 1:
                data_out["total_time"] = round((time.perf_counter() - time_start) + 0.3,1)
            queue_out.put(data_out)
            return
        # safe_put_queue({"type":"image_retraining","data":img}) 
        data_show_table, img_detect, is_frame_ok,arr_erro = judget_product.judget(i,
            int(obj_arr_list_point[i].z), img, data_one_point_master
        )
        now = datetime.datetime.now()       
        file_name = None
        if is_frame_ok:
            file_name = f"img_{now.strftime('%y%m%d_%H%M%S')}_{now.microsecond // 1000:03d}"
        else:
            file_name = f"NG_img_{now.strftime('%y%m%d_%H%M%S')}_{now.microsecond // 1000:03d}"
        safe_put_queue({"type":"image","data":img,"name_img":file_name,"type_file":"jpg"})
        img_convert = func.frame_to_jpeg_bytes(img_detect)   #chuyen sang roi gui thang luon
        data_out = {
            'file_name':file_name,
            'index': i,
            'length': length,
            'img': img_convert,
            'data':{f"{i}":data_show_table},
            'status_frame': is_frame_ok,
            "arr_erro":arr_erro
        }
        if i == length - 1:
            data_out["total_time"] = round((time.perf_counter() - time_start) + 0.3,1)
        queue_out.put(data_out)
  

def process_multi_thread(queue_in, queue_out, judget_product, i, obj_arr_list_point, data_one_point_master,length,time_start):
    """Hàm này dùng để tạo luồng xử lý phán định sản phẩm trong đa luồng."""
    t = threading.Thread(
        target=worker_judget,name=f"judment_product_{i}",
        args=(queue_in, queue_out, judget_product, i, obj_arr_list_point, data_one_point_master, length,time_start),
        daemon=True 
    )
    t.start()
   
def run_and_capture(ID, List_point, judget_product, object_shape_master, obj_manager_serial):
    """Trả về False nếu đã cố gắng chạy nhưng không thành công.
       Trả về True nếu chạy hoàn tất."""
    obj_manager_serial.clear_rx_queue()
    obj_manager_serial.clear_tx_queue()
    queue_tx_web_log.put("cmd_control_log:clearn_log")
    queue_tx_web_log.put("✅ Đang ở chế độ tự động.")
    time_start = time.perf_counter()
    i = 0
    while i < len(List_point):
        # Nếu đang pause vì safety sensor — đứng đợi tại chỗ
        while obj_manager_serial.get_pause_because_sensor_safety_stm32():
            time.sleep(0.02)

        # Nếu có lệnh stop từ STM32 → dừng cał
        if obj_manager_serial.get_pause_because_stop_stm32():
            obj_manager_serial.clear_rx_queue()
            obj_manager_serial.clear_tx_queue()
            return False

        # Chạy điểm i
        satus_run_ok = run_one_point(
            i, ID, List_point, judget_product,
            object_shape_master, obj_manager_serial, time_start
        )

        if satus_run_ok:
            debug_print(f"Điểm {i} chạy thành công → chuyển điểm tiếp theo")
            i += 1  # ✔ chuyển sang điểm kế tiếp
        else:
            debug_print(f"Điểm {i} bị lỗi → chạy lại điểm này...")
            time.sleep(0.1)  # tránh spam CPU
            # ❌ không tăng i → tự động chạy lại điểm đó
    return True

   
# def run_one_point(i, ID, List_point, judget_product, object_shape_master, obj_manager_serial, time_start):
#     """Chạy 1 điểm, không retry, trả về True nếu thành công, False nếu thất bại"""
#     from_data_send_run = f"cmd:{List_point[i].x},{List_point[i].y},{List_point[i].z},{List_point[i].brightness}"
#     data_one_point_master = object_shape_master.get_data_shape_of_location_point(ID, i)

#     debug_print(f"-------------------------------------Chạy điểm {i + 1}-----------------------------")
#     debug_print(from_data_send_run)
#     debug_print(f"Phán định ID{ID} tại Index:{i}")

#     # Gửi lệnh đến ARM
#     obj_manager_serial.send_data(from_data_send_run)

#     # Chờ phản hồi từ ARM
#     status_send_arm = wait_for_specific_data(obj_manager_serial, from_data_send_run)
#     if status_send_arm and data_one_point_master:
#         time.sleep(0.02) # Time slep de cam on dinh . sau do gui lenh de chup fram tiep theo 
#         queue_accept_capture.put({"training": 3, "capture_detect": 1}) # Cho phép capture và xử lý ảnh
#         global point_has_run
#         point_has_run = from_data_send_run
#         process_multi_thread(
#             queue_process_capture_detect,
#             queue_tx_web_main,
#             judget_product,
#             i,
#             List_point,
#             data_one_point_master,
#             len(List_point),
#             time_start
#         )
#         time.sleep(0.06)  # time sleep 1 khoang thoi gian de cho chup xong fram tiep theo
#         debug_print(f"✅ Điểm {i} chạy thành công")
#         return True
#     else:
#         debug_print("❌ [ERRO] Đợi tín hiệu phản hồi từ ARM lỗi!")
#         debug_print("❌ Điểm chạy không thành công")
#         queue_tx_web_log.put(f"❌ [ERRO] Điểm {i} không phản hồi hoặc dữ liệu Master bị thiếu.")
#         return False

def run_one_point(i, ID, List_point, judget_product, object_shape_master, obj_manager_serial, time_start):
    """
    Chạy 1 điểm.
    - Gửi lệnh đến ARM
    - Đợi ACK
    - Capture ảnh
    - Xử lý AI
    """

    retry = 3
    status_send_arm = False

    from_data_send_run = f"cmd:{List_point[i].x},{List_point[i].y},{List_point[i].z},{List_point[i].brightness}"
    data_one_point_master = object_shape_master.get_data_shape_of_location_point(ID, i)

    debug_print(f"-------------------------------------Chạy điểm {i + 1}-----------------------------")
    debug_print(from_data_send_run)
    debug_print(f"Phán định ID {ID} tại Index: {i}")

    if not data_one_point_master:
        debug_print("❌ [ERROR] Không có dữ liệu master")
        queue_tx_web_log.put(f"❌ [ERROR] Master data missing tại điểm {i}")
        return False

    # ================== Retry gửi lệnh ARM ==================
    for attempt in range(retry):

        try:
            obj_manager_serial.send_data(from_data_send_run)

            status_send_arm = wait_for_specific_data(
                obj_manager_serial,
                from_data_send_run
            )

        except Exception as e:
            debug_print(f"❌ [ERROR] Exception khi wait ARM: {e}")
            status_send_arm = False

        if status_send_arm:
            debug_print(f"✅ ARM ACK (lần {attempt + 1})")
            break
        else:
            debug_print(f"⚠ ARM chưa phản hồi, retry {attempt + 1}/{retry}")
            time.sleep(0.05)

    # ================== Nếu ARM không phản hồi ==================
    if not status_send_arm:
        debug_print("❌ [ERROR] ARM không phản hồi sau retry")
        queue_tx_web_log.put(f"❌ [ERROR] Điểm {i} ARM không phản hồi.")
        return False

    # ================== Capture và xử lý ảnh ==================
    try:

        time.sleep(0.02)  # chờ camera ổn định

        queue_accept_capture.put({
            "training": 3,
            "capture_detect": 1
        })

        global point_has_run
        point_has_run = from_data_send_run

        process_multi_thread(
            queue_process_capture_detect,
            queue_tx_web_main,
            judget_product,
            i,
            List_point,
            data_one_point_master,
            len(List_point),
            time_start
        )

        time.sleep(0.06)

        debug_print(f"✅ Điểm {i} chạy thành công")
        return True

    except Exception as e:

        debug_print(f"❌ [ERROR] Lỗi khi xử lý ảnh: {e}")
        queue_tx_web_log.put(f"❌ [ERROR] Lỗi xử lý ảnh tại điểm {i}")

        return False


def frame_to_jpeg_bytes(frame, quality=90) -> bytes:
    """
    Chuyển từ numpy array (frame BGR) sang JPEG bytes.
    """
    ok, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    return buffer.tobytes() if ok else None
  

def remove_vietnamese_tone(text: str) -> str:
        """Hàm này dùng để loại bỏ dấu tiếng việt trong chuỗi văn bản."""
        import unicodedata
        nfkd_form = unicodedata.normalize('NFD', text)
        without_tone = ''.join([c for c in nfkd_form if unicodedata.category(c) != 'Mn'])
        return without_tone.replace("Đ", "D").replace("đ", "d")


