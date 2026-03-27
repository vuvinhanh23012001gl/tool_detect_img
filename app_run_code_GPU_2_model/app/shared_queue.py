# -*- coding: utf-8 -*-
# -----------------------------------------------------------------------------
# Title      : Check OIL bivn / Module Queue
# Description: Create Queue 
# Author     : Vu Vinh Anh
# Email      : anh.vu@example.com
# Created    : 2025-06-30
# Version    : 0.1
# License    : MIT
# -----------------------------------------------------------------------------
import queue

SIZE_QUEUE_RX_WEB_API = 255
SIZE_QUEUE_TX_WEB_LOG = 255
SIZE_QUEUE_TX_WEB_MAIN = 255
SIZE_QUEUE_ACCEPT_CAPTURE =  255
SIZE_QUEUE_CAPTURE_DETECT =  255
SIZE_QUEUE_RX_ARM = 255
SIZE_QUEUE_TX_ARM = 255
SIZE_QUEUE_REQUEST_ARM = 255  
SIZE_QUEUE_LOG = 500 # img , excell , txt
SIZE_QUEUE_WRITE_LOG_NAME_IMG_OK_NG = 100

queue_accept_capture = queue.Queue(maxsize = SIZE_QUEUE_ACCEPT_CAPTURE) # Queue này chịu chấp nhận lệnh từ hàm func và đọc queue này để nhận lệnh chụp ảnh
queue_rx_web_api = queue.Queue(maxsize=SIZE_QUEUE_RX_WEB_API)     # Queue này chịu chấp nhận dữ liệu để tiến hành chạy nhiều điểm
queue_tx_web_log = queue.Queue(maxsize=SIZE_QUEUE_TX_WEB_LOG)     # Queue này để tổng hợp dữ liệu log gửi lên client
queue_tx_web_main = queue.Queue(maxsize=SIZE_QUEUE_TX_WEB_MAIN)   # Queue này để gửi dữ liệu ảnh và data phán định
queue_process_capture_detect = queue.Queue(maxsize = SIZE_QUEUE_CAPTURE_DETECT) # Queue nhận ảnh để phán định
queue_tx_arm = queue.Queue(maxsize = SIZE_QUEUE_TX_ARM)           # Queue gửi tín hiệu ARM
queue_rx_arm = queue.Queue(maxsize = SIZE_QUEUE_RX_ARM)           # Queue nhận tín hiệu ARM
queue_log = queue.Queue(maxsize = SIZE_QUEUE_LOG)                 # Queue lưu log hình ảnh excell log phán định
queue_request_arm  = queue.Queue(maxsize = SIZE_QUEUE_REQUEST_ARM)                 # Queue lưu dữ liệu STM32 gửi thông tin cập nhật trạng thái nút nhấn đèn
queue_write_log_name_img_ok_ng  = queue.Queue(maxsize = SIZE_QUEUE_WRITE_LOG_NAME_IMG_OK_NG)    




# from obj_log import safe_put_queue,debug_print
# def push_to_queue(q, data, name="unknown", remove_count=10):
#     """
#     Push dữ liệu vào queue. Nếu đầy, xóa remove_count phần tử cũ rồi push ngay.
#     """
#     try:
#         q.put_nowait(data)
#         debug_print(f"[{name}] Push thành công: {data}")
#         return True
#     except queue.Full:
#         safe_put_queue({"type": "software", "level": "warning",
#                         "data": f"Queue {name} đầy, xóa {remove_count} phần tử để push lại."})
#         to_remove = min(remove_count, q.qsize())
#         for _ in range(to_remove):
#             q.get_nowait()
#         debug_print(f"[{name}] Queue đầy. Đã xóa {to_remove} phần tử cũ.")
#         try:
#             q.put_nowait(data)
#             debug_print(f"[{name}] Push lại thành công: {data}")
#             return True
#         except queue.Full:
#             debug_print(f"[{name}] Không thể push dữ liệu sau khi xóa.")
#             safe_put_queue({"type": "software", "level": "warning",
#                             "data": f"Queue {name} vẫn đầy, không thể push dữ liệu sau khi xóa."})
#             return False


# def get_from_queue(q, name="unknown", default=None):
#     """
#     Lấy dữ liệu từ queue. Nếu rỗng, trả về default (mặc định None).
#     """
#     try:
#         value = q.get_nowait()
#         debug_print(f"[{name}] Lấy dữ liệu thành công: {value}")
#         return value
#     except queue.Empty:
#         debug_print(f"[{name}] Queue rỗng, trả về giá trị mặc định: {default}")
#         return default
