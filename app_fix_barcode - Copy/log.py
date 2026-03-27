
# -*- coding: utf-8 -*-
# -----------------------------------------------------------------------------
# Title      : Check OIL bivn / Module log
# Description: Module log
# Author     : Vu Vinh Anh
# Email      : anh.vu@example.com
# Created    : 2025-06-30
# Version    : 0.1
# License    : MIT
# -----------------------------------------------------------------------------
import threading
from datetime import datetime
from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
from obj_log import safe_put_queue,debug_print
import logging
import os


class Log:
    """Lớp này lấy thông tin của log phần mềm và thực hiện bật tắt log phần mềm"""
    from folder_create import Create
    obj_folder = Create()
    characters_check = "date_"
    def __init__(self,obj_config_software=None,name="app"):
        
        self.log_file = None
        self.name = name
        self.console_enabled = False
        self.file_enabled = False
        self.current_date  =  datetime.now().date()  # Ngày lúc mở phần mềm
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)  # Cho phép tất cả mức log
        self.logger.handlers.clear()  # Xóa handler cũ tránh bị log trùng
        self.formatter = logging.Formatter(
            "%(asctime)s [%(levelname)s]:%(message)s"
        )
        self.logger.propagate = False
        self.obj_config_software = obj_config_software
        if self.obj_config_software :
            self.delete_folder_old_log_software()
            open_log_console = self.obj_config_software.get_log_console()
            if open_log_console:
                self.enable_console()
            else:
                self.disable_console()
            self.log_file = self.create_file_log_software(self.current_date)
            if self.log_file:
                self.enable_file()
            else:
                self.disable_file()

        



    def get_time_software(self):
        """Lấy thời gian cho phép log phan mem được lưu nếu được bật"""
        return self.obj_config_software.GetTimeSaveLogSoftware()

    def get_open_log_software(self):
        """lấy quyền lưu log"""
        return self.obj_config_software.get_log_software()
    def get_open_log_console(self):
        return self.obj_config_software.get_log_console()
    def get_path_save_software(self):
        """Tra ve duong dan luu Fodel log log_software"""
        return self.obj_config_software.get_path_log_software()


    def get_list_file_in_folder_log_sofware(self)->list:
        """Hàm này trả về danh sách folder hiện có trong folder software"""
        return Log.obj_folder.get_list_folder_in_folder(self.get_path_save_software())

    def get_list_find_old_sofware(self,days_threshold):
        """Trả về đường danh sách tên folder có days_threshold không thỏa mãn để xóa """
        list_file = self.get_list_file_in_folder_log_sofware()
        debug_print("Danh sach file excell hiện có trong thư mục là:",list_file)
        if  list_file:
            arr_old_file  = Log.obj_folder.get_old_folders_by_threshold(Log.characters_check,list_file,days_threshold)
            debug_print(f"Danh sách file cũ hơn {days_threshold} ngày để xóa",arr_old_file)
            return arr_old_file
        else :
            debug_print("Danh sách trong folder excell rỗng")
            return None

    def delete_folder_old_log_software(self):
        arr_file_old = self.get_list_find_old_sofware(self.get_time_software())
        if arr_file_old:
            debug_print("---Bắt đầu xóa file quá hạn --")
            for file_delete in arr_file_old:
                path_file_delete = Log.obj_folder.find_file(self.get_path_save_software(),file_delete)
                debug_print("Thư mục cần xóa",path_file_delete)
                if path_file_delete:
                    Log.obj_folder.delete_folder(path_file_delete)
            debug_print("--Xóa thành công folder--")

    def create_file_log_software(self,today):
        if not self.get_open_log_software():
            return None
        base_path = self.get_path_save_software()
        folder_name = f"{Log.characters_check}{today}"
        folder_path = os.path.join(base_path, folder_name)
        os.makedirs(folder_path, exist_ok=True)
        file_path = os.path.join(folder_path, "software.log")
        if not os.path.exists(file_path):
            with open(file_path, "a", encoding="utf-8"):
                pass
        return file_path


    def enable_console(self):
            debug_print("Bật Log console")
            if not self.console_enabled:
                ch = logging.StreamHandler()
                ch.setLevel(logging.DEBUG)
                ch.setFormatter(self.formatter)
                self.logger.addHandler(ch)
                self.console_enabled = True

    def disable_console(self):
        debug_print("Tắt Log console")
        for h in list(self.logger.handlers):
            if isinstance(h, logging.StreamHandler) and not isinstance(h, logging.FileHandler):
                self.logger.removeHandler(h)
        self.console_enabled = False

    def enable_file(self):
            debug_print("Bật Log File")
            if not self.file_enabled:
                os.makedirs(os.path.dirname(self.log_file) or ".", exist_ok=True)
                debug_print("Đường dẫn file log:", self.log_file)
                fh = logging.FileHandler(self.log_file, encoding="utf-8")
                fh.setLevel(logging.DEBUG)
                fh.setFormatter(self.formatter)
                self.logger.addHandler(fh)
                self.file_enabled = True

    def disable_file(self):
            debug_print("Tắt Log File")
            for h in list(self.logger.handlers):
                if isinstance(h, logging.FileHandler):
                    self.logger.removeHandler(h)
            self.file_enabled = False

    def _check_date_change(self):
        today = datetime.now().date()
        if today != self.current_date:
            debug_print("📅 Sang ngày mới, tạo file log mới")
            self.current_date = today
            if self.file_enabled:
                self.disable_file()
            # Tạo file mới theo ngày mới
            if self.get_open_log_software():
                self.log_file = self.create_file_log_software(today)
                if self.log_file:
                    self.enable_file()

    # ===============================
    # Các hàm log tiện dụng
    # ===============================
    def debug(self, msg):
        self._check_date_change()
        self.logger.debug(msg)


    def info(self, msg):
        self._check_date_change()
        self.logger.info(msg)

    def warning(self, msg):
        self._check_date_change()
        self.logger.warning(msg)

    def error(self, msg):
        self._check_date_change()
        self.logger.error(msg)

    def critical(self, msg):
        self._check_date_change()
        self.logger.critical(msg)


    def update_log_state(self):
        """Kiểm tra và cập nhật trạng thái log theo obj_config_software (real-time)."""
        if not self.obj_config_software:
            return

        # --- Console log ---
        open_console = self.obj_config_software.get_log_console()
        if open_console and not self.console_enabled:
            self.enable_console()
        elif not open_console and self.console_enabled:
            self.disable_console()

        # --- File log ---
        open_file = self.obj_config_software.get_log_software()
        if open_file:
            if not self.file_enabled:
                today = datetime.now().date()
                self.log_file = self.create_file_log_software(today)
                if self.log_file:
                    self.enable_file()
        else:
            if self.file_enabled:
                self.disable_file()


#==================================Hàm chạy kiểm thử====================================================#
# from config_software import OilDetectionSystem
# obj_config_software = OilDetectionSystem()
# log = Log(obj_config_software)

# # obj_log_data.info("wewewe232323232we")
# # obj_log_data.info("wewewe232323232we")
# log.debug("1")
# log.debug("2")

# # obj_log_data.info("wewewe232323232we")
# # obj_log_data.info("wewewe232323232we")
# # obj_log_data.info("wewewe232323232we")
# # obj_log_data.info("wewewe232323232we")
# # obj_log_data.info("wewewe232323232we")
# # obj_log_data.info("wewewe232323232we")



# # path_file  = obj_log_data.create_file_log_software()
# # print(path_file)
# # print(obj_log_data.get_list_find_old_sofware(1))
# # obj_log_data.delete_folder_old_log_software()
# #lAY THOI GIAN LUU LOG SOFTWARE
# # print(obj_log_data.get_time_software())
# # print(obj_log_data.get_open_log_software())
# # print(obj_log_data.get_path_save_software())
# # print(obj_log_data.get_list_file_in_folder_log_sofware())


import uuid
from openpyxl import load_workbook

class log_excell:
    '''Lớp này mỗi khi gọi sẽ tạo ra 1 file logexcell nếu được bật log excell ở trong config nếu tắt thì sẽ không tự động tạo ra 1 file'''
    from folder_create import Create
    obj_folder = Create()
    characters_check = "date_"
    def __init__(self,obj_config_software):
        debug_print("----------------------- Init File excell------------------------")
        self.wb = None
        self.ws = None
        self.current_log_id = None

        self._time_provider = datetime.now   # mặc định dùng thời gian thật
        self.current_date = self._time_provider().date()


        self.obj_config_software = obj_config_software
        self.path_file_save_log_excell = self.create_file_excell(self.current_date)  # self.path_file_save_log_excell  se cho co the bang none neu khong duoc phep tao file
        if self.path_file_save_log_excell:
            self.delete_file_old()
        debug_print("-----------------------End Init File excell------------------------")
    
       
    def set_fake_time(self, fake_datetime):
        self._time_provider = lambda: fake_datetime

    def reset_time(self):
        self._time_provider = datetime.now

    def get_path_file_save_log_excell(self):  #ok
        """Tra ve path File luu log hien tai"""
        return self.path_file_save_log_excell
    def get_time(self): #ok
        """Lấy thời gian cho phép log được lưu nếu được bật"""
        return self.obj_config_software.GetTimeSaveLogExcell()

    def get_open_log_excell(self): #ok
        """lấy quyền lưu log"""
        return  self.obj_config_software.get_log_product()

    def get_path_folder_log_excell(self): #ok
        """Tra ve path folder luu log hien tai"""
        return self.obj_config_software.get_path_log_product()


    def get_list_folder_log_excell(self)->list: #ok
        """Hàm này trả về danh sách foder hiện có trong folder excell"""
        return log_excell.obj_folder.get_list_folder_in_folder(self.get_path_folder_log_excell())

    def create_file_excell(self,today):
        if not self.get_open_log_excell():
            return None
    
        base_path = self.get_path_folder_log_excell()
        folder_name = f"date_{today}"
        folder_path = os.path.join(base_path, folder_name)
        os.makedirs(folder_path, exist_ok=True)
        file_path = os.path.join(folder_path, "product_log.xlsx")
        # Nếu chưa tồn tại → tạo mới + header
        if not os.path.exists(file_path):
            wb = Workbook()
            ws = wb.active
            ws.title = "Log Data"
            ws.append([
                "Log ID",
                "Thời gian phán định",
                "Tên người thao tác",
                "Tên User",
                "Loại",
                "Nhà máy",
                "Truyền",
                "Thời gian chạy",
                "Tỷ lệ phán định",
                "Trạng thái phán định",
                "Người bấm mã code",
                "Mã barcode",
                "Thời gian xác nhận barcode",
                "Ghi chú lỗi",
                "Danh sách ảnh sản phẩm lỗi",
                "Danh sách ảnh sản phẩm tổng quát"
            ])
            wb.save(file_path)
        return file_path
    
    def start_log(self, row_data: list):
        """
        Tạo 1 dòng log mới.
        Trả về log_id để dùng update sau.
        """

        if not self.get_open_log_excell():
            return None

        self._check_date_change()
        file_path = self.get_path_file_save_log_excell()

        if not file_path:
            return None

        log_id = str(uuid.uuid4())   # 🔥 tạo ID duy nhất

        try:
            wb = load_workbook(file_path)
            ws = wb.active

            # Thêm log_id vào đầu dòng
            ws.append([log_id] + row_data)

            wb.save(file_path)

            return log_id

        except Exception as e:
            debug_print("❌ Lỗi start_log:", e)
        return None
    
    def update_log_by_id(self, log_id: str, column_name: str, value):
        """
        Tìm dòng theo log_id và update cột theo tên cột
        """

        file_path = self.get_path_file_save_log_excell()
        if not file_path:
            return None

        try:
            wb = load_workbook(file_path)
            ws = wb.active

            # 🔥 Lấy header để biết cột nào
            header = [cell.value for cell in ws[1]]

            if column_name not in header:
                debug_print("❌ Không tìm thấy cột:", column_name)
                return None

            column_index = header.index(column_name) + 1

            # 🔥 Tìm dòng có log_id
            for row in ws.iter_rows(min_row=2):
                if row[0].value == log_id:
                    ws.cell(row=row[0].row, column=column_index).value = value
                    break

            wb.save(file_path)

        except Exception as e:
            debug_print("❌ Lỗi update_log_by_id:", e)
        return None
    def get_list_find_old(self,days_threshold): #ok
        """Trả về đường danh sách tên folder có days_threshold không thỏa mãn để xóa """
        list_file = self.get_list_folder_log_excell()
        if  list_file:
            arr_old_file = log_excell.obj_folder.get_old_folders_by_threshold(log_excell.characters_check,list_file,days_threshold)
            debug_print(f"Danh sách file cũ hơn {days_threshold} ngày để xóa",arr_old_file)
            return arr_old_file
        else :
            debug_print("Danh sách trong folder excell rỗng hoặc không tồn tại file nào trong đó")
            return None

    def delete_file_old(self): # oke
        arr_file_old = self.get_list_find_old(self.get_time())
        if arr_file_old:
            debug_print("---Xóa File Excell quá hạn \n Bắt đầu xóa --")
            for folder_name in arr_file_old:
                path_file_delete = log_excell.obj_folder.find_file(self.get_path_folder_log_excell(),folder_name)
                debug_print("Path Folder cần xóa",path_file_delete)
                if path_file_delete:
                    log_excell.obj_folder.delete_folder(path_file_delete)
            debug_print("--Xóa thành công file--")


    def write_file_excel(self, row: list):
        """
        Ghi 1 dòng dữ liệu vào file Excel hiện tại.
        An toàn khi file đang bị mở bởi Excel (Windows lock).
        """
        if not self.get_open_log_excell():
            debug_print("⚠️ Log Excel đang tắt, bỏ qua ghi file")
            return None
        self._check_date_change()
        file_path = self.get_path_file_save_log_excell()

        if not file_path:
            debug_print("❌ Không có đường dẫn file Excel")
            return None

        try:
            # 🔹 Load hoặc tạo workbook
            if not os.path.exists(file_path):
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                self.wb = Workbook()
                self.ws = self.wb.active
                self.ws.title = "Log Data"
            else:
                self.wb = load_workbook(file_path)
                self.ws = self.wb.active

            # 🔹 Ghi dữ liệu
            self.ws.append(row)

            # 🔹 Auto resize column (safe)
            for col in self.ws.columns:
                max_length = 0
                col_letter = get_column_letter(col[0].column)
                for cell in col:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                self.ws.column_dimensions[col_letter].width = max_length + 4

            # 🔥 ĐIỂM DỄ LỖI NHẤT (FILE BỊ LOCK)
            self.wb.save(file_path)

            return file_path

        except PermissionError:
            # 🔒 File đang mở bởi Excel
            debug_print("🔒 File Excel đang được mở — bỏ qua lần ghi này:", file_path)
            return None

        except Exception as e:
            # ❌ Các lỗi khác (disk full, path sai, file corrupt...)
            debug_print(f"❌ Lỗi ghi Excel: {e}")
            return None

    def update_log_state(self):
        """Cập nhật realtime trạng thái log Excel."""
        open_log_excel = self.obj_config_software.get_log_product()

        if open_log_excel and not self.path_file_save_log_excell:
            debug_print("🟢 Bật lại log Excel, tạo file mới...")
            today = self._time_provider().date()
            self.current_date = today
            self.wb = None
            self.ws = None
            self.path_file_save_log_excell = self.create_file_excell(today)

        elif not open_log_excel and self.path_file_save_log_excell:
            debug_print("🔴 Tắt log Excel (realtime cập nhật)")
            self.path_file_save_log_excell = None
    def _check_date_change(self):
        today = self._time_provider().date()
        if today != self.current_date:
            debug_print(f"📅 Excel: Sang ngày mới ({self.current_date} → {today})")
            self.current_date = today
            self.wb = None
            self.ws = None
            self.path_file_save_log_excell = self.create_file_excell(today)
            
#==================================Hàm chạy kiểm thử====================================================#

# from config_software import OilDetectionSystem
# obj_config_software = OilDetectionSystem()
# test_obj_log_excell = log_excell(obj_config_software)
# # print("danh sach folder hien co:",test_obj_log_excell.get_list_folder_log_excell())
# # print("Đường dẫn File Excell có nếu Bật log Excell",test_obj_log_excell.get_path_file_save_log_excell())
# # test_obj_log_excell.get_time()
# # print("Cho phéo tạo file không ?",test_obj_log_excell.get_open_log_excell())
# # print("Dường dẫn lưu File excelc",test_obj_log_excell.get_path_folder_log_excell())
# # test_obj_log_excell.delete_file_old()
# # test_obj_log_excell.write_file_excel([1,3,4,5,23])
# # test_obj_log_excell.write_file_excel([1,3,4,5,23])
# # test_obj_log_excell.write_file_excel([1,3,4,5,23])


# # # Giả lập trước 00:00
# # test_obj_log_excell.set_fake_time(datetime(2025, 7, 1, 23, 59, 59))
# # test_obj_log_excell.write_file_excel(["row trước ngày mới"])


# # # Giả lập sau 00:00
# # test_obj_log_excell.set_fake_time(datetime(2025, 7, 2, 0, 0, 1))
# # test_obj_log_excell.write_file_excel(["row sau ngày mới"])

# # test_obj_log_excell.reset_time()

# log_id = test_obj_log_excell.start_log([
#     "10:00:01",   # Thời gian bắt đầu
#     "",           # Thời gian kết thúc
#     "Anh Van",
#     "user01",
#     "Type A",
#     "Factory 1",
#     "COM3",
#     "",
#     "",
#     "",
#     "",
#     "",
#     ""
# ])
# if log_id:
#     test_obj_log_excell.update_log_by_id(
#         log_id,
#         "Thời gian kết thúc",
#         "10:00:05"
#     )

#     test_obj_log_excell.update_log_by_id(
#         log_id,
#         "Trạng thái phán định",
#         "OK"
#     )

#     test_obj_log_excell.update_log_by_id(
#         log_id,
#         "Thời gian chạy",
#         "4s"
#     )
# print("LogID tạo ra:", log_id)



class log_img:
    #Kiểm thử hảm Log img Ok không cần kiểm tra lại
    from folder_create import Create
    obj_folder = Create()
    characters_check  = "date_"
    extension ="jpg"
    def __init__(self,obj_config_software):

        self._time_provider = datetime.now
        self.current_date = self._time_provider().date()


        self.obj_config_software = obj_config_software
        self.enabled = self.get_open_log_img()  # 🔹 Khởi tạo trạng thái hiện tại
        debug_print("-------Tiến hành xóa File log ảnh-----")
        self.delete_file_old_log_img()  #xoa truoc moi khi mo phan mem
        debug_print("-----------Hoàn thành xóa-----------")
    def set_fake_time(self, fake_datetime):
        self._time_provider = lambda: fake_datetime

    def reset_time(self):
        self._time_provider = datetime.now
    def _check_date_change(self):
        today = self._time_provider().date()
        if today != self.current_date:
            debug_print(f"📅 IMG: Sang ngày mới ({self.current_date} → {today})")
            self.current_date = today 





    def get_path_foldef_log_img(self):
        """Tra ve path File luu log hien tai"""
        return self.obj_config_software.get_path_log_img_oil()
    def get_time_log_img(self):
        """Lấy thời gian cho phép log được lưu nếu được bật"""
        return self.obj_config_software.GetTimeSaveLogImg()
    def get_open_log_img(self):
        """lấy quyền lưu log"""
        return self.obj_config_software.get_log_img_oil()
    
    def create_file_log_img(self, img, name_img, type):
        if not self.enabled:
            return None

        self._check_date_change()

        base_path = self.get_path_foldef_log_img()
        folder_name = f"date_{self.current_date}"
        folder_path = os.path.join(base_path, folder_name)

        _, name_file = log_img.obj_folder.create_file_log_img(
            img, folder_path, file_name=name_img, extension=type
        )
        return name_file
        

    def create_file_img_retraining(self,img):
        """Hàm này tạo lưu ảnh img khi yêu cầu bật ảnh được bật"""
        if self.obj_config_software.get_open_img_retraing():
            path_foler_img = self.obj_config_software.get_path_img_retraining()
            today = self._time_provider().date()
            name_folder = f"date_{today}"
            path_foder = os.path.join(path_foler_img,name_folder)
            log_img.obj_folder.create_file_log_img(img,path_foder,extension= log_img.extension)
        

    def get_list_find_old_img(self):
            """Trả về danh sách sau khoảng thời gian time trong cấu hình information"""
            time_set  = self.get_time_log_img()
            list_file =  self.get_list_file_in_folder_img()
            return log_img.obj_folder.get_old_folders_by_threshold(log_img.characters_check,list_file,time_set)
    def delete_file_old_log_img(self):
        """Tự lấy danh sách ảnh cũ trong đường link ảnh và tự động xóa ảnh sau thời gian quá hạn"""
        arr_file_old_img = self.get_list_find_old_img()
        if arr_file_old_img:
            for file_delete in arr_file_old_img:
                path_file_delete = log_img.obj_folder.find_file(self.get_path_foldef_log_img(),file_delete)
                if path_file_delete:
                    log_img.obj_folder.delete_folder(path_file_delete)
            debug_print("-------Xóa thành công folder-------")
        debug_print("Hiện tại không tìm thấy File quá hạn")
    def get_list_file_in_folder_img(self):
        return log_img.obj_folder.get_list_folder_in_folder(self.get_path_foldef_log_img())
    
    def update_log_state(self):
        new_state = self.get_open_log_img()
        if new_state != self.enabled:
            debug_print(
                "🟢 Bật log ảnh." if new_state else "🔴 Tắt log ảnh."
            )
            self.enabled = new_state
#==================================Hàm chạy kiểm thử====================================================#
    
# from config_software import OilDetectionSystem
# obj_config_software = OilDetectionSystem()
# obj_log_img = log_img(obj_config_software)

# print("Thời gian lưu log hình ảnh hiện tại",obj_log_img.get_time_log_img(),"ngày")
# print("Đường dẫn lưu ảnh:",obj_log_img.get_path_foldef_log_img())
# print("Danh sách ảnh cũ quá hạn",obj_log_img.get_list_find_old_img())
# print("Trạng thái lưu log hình ảnh hiện tại",obj_log_img.get_open_log_img())
# print("Danh sách Folder ảnh cũ",obj_log_img.get_list_find_old_img())

# print("Danh sách ảnh cũ quá hạn",obj_log_img.get_list_file_in_folder_img())
# import numpy as np

# img = np.zeros((480, 640, 3), dtype=np.uint8)

# file_name = obj_log_img.create_file_log_img(
#     img=img,
#     name_img="test_img_001",
#     type="jpg"
# )
# print("Ảnh vừa tạo:", file_name)

# obj_log_img.set_fake_time(datetime(2025, 7, 1, 23, 59, 59))
# obj_log_img.create_file_log_img(img, "img1", "jpg")

# obj_log_img.set_fake_time(datetime(2025, 7, 2, 0, 0, 1))
# obj_log_img.create_file_log_img(img, "img2", "jpg")


class Manager_Log:
    def __init__(self,obj_config_software,queue_log):
        self.obj_log_excell = log_excell(obj_config_software)
        self.obj_log_img  = log_img(obj_config_software)
        self.obj_log  = Log(obj_config_software)
        self.obj_config_software = obj_config_software
        self.queue_log = queue_log
        self.thread_running = False
        self.thread = None
        self.Init()
    def Init(self):
        status_log_excell = self.obj_log_excell.get_open_log_excell()
        status_log = self.obj_log.get_open_log_software()
        status_log_cosole = self.obj_log.get_open_log_console()
        status_log_img = self.obj_log_img.get_open_log_img()
        status_img_retraing  =  self.obj_config_software.get_open_img_retraing()
        # print(status_log_excell,status_log,status_log_img,satus_log_cosole)
        if any([
             status_log_excell,
             status_log,
             status_log_cosole,
             status_log_img,
             status_img_retraing
        ]):
            self.start_log_thread()
        else:
            self.stop_log_thread()            
    def start_log_thread(self):
        """
        Khởi động luồng đọc log từ queue_log.
        Mỗi phần tử trong queue sẽ được xử lý tùy loại log.
        """
        if not self.thread_running:
            self.clear_log_queue()#xoa queue du lieu truoc khi mo luong de lam rong luong truoc
            self.thread_running = True
            self.thread = threading.Thread(target=self._log_thread_loop, daemon=True)
            self.thread.start()
     
    def stop_log_thread(self):
        """
        Dừng luồng ghi log an toàn (ghi hết queue trước khi thoát).
        """
        if self.thread_running:
            self.thread_running = False
            try:
                self.queue_log.put_nowait({"type": "__shutdown__"})
            except Exception:
                pass

        if self.thread and self.thread.is_alive():
                self.thread.join(timeout=5)
    def _log_thread_loop(self):
        import queue
        while True:
            try:
                item = self.queue_log.get(timeout=0.01)
                # 🔑 PHẢI CHECK TRƯỚC
                if item.get("type") == "__shutdown__":
                    break

                self._handle_log_item(item)

            except queue.Empty:
                if not self.thread_running:
                    break

    def _handle_log_item(self, item):
        """
        Xử lý 1 phần tử log lấy ra từ queue.
        item có thể là dict chứa thông tin loại log, dữ liệu, v.v.
        """
        try:
            log_type = item.get("type","")
            data = item.get("data","")
            if log_type == "image":
                now = datetime.now()
                file_name = f"img_{now.strftime('%y%m%d_%H%M%S')}_{now.microsecond // 1000:03d}"
                name_img  = item.get("name_img",file_name)
                type_file  = item.get("type_file","jpg")
                self.obj_log_img.create_file_log_img(data,name_img,type_file)
            elif log_type == "excel":
                status_start_log = item.get("start_log",True)
                if status_start_log:
                    self.obj_log_excell.current_log_id = self.obj_log_excell.start_log(data)
                else:
                    if not self.obj_log_excell.current_log_id:
                        debug_print("Lưu log Excell sai xin vui lòng tạo Start trước khi viết thêm vào dòng cũ")  
                        return
                    person_barcode = item.get("person_barcode","")
                    code = item.get("code","")
                    time_barcode = item.get("time_barcode","")
                    self.obj_log_excell.update_log_by_id(self.obj_log_excell.current_log_id,"Người bấm mã code",person_barcode)
                    self.obj_log_excell.update_log_by_id(self.obj_log_excell.current_log_id,"Mã barcode",code)
                    self.obj_log_excell.update_log_by_id(self.obj_log_excell.current_log_id,"Thời gian xác nhận barcode",time_barcode)
                    # self.obj_log_excell.write_file_excel(data)
            elif log_type == "image_retraining":
                self.obj_log_img.create_file_img_retraining(data)
            elif log_type == "software":
                level = item.get("level",None)
                if level:
                    if level == "debug":
                            self.obj_log.debug(data)
                    elif level == "warning":
                            self.obj_log.warning(data)
                    elif level == "error":
                             self.obj_log.error(data)
                    elif level == "critical":
                             self.obj_log.critical(data)
                    elif level == "info":
                            self.obj_log.info(data)
                    else:
                        debug_print("Level Hiện tại không đúng định dạng")
                else:
                    debug_print("Log Excell hiện tại chưa có level")
            else:
                self.obj_log.logger.warning(f"⚠️ Unknown log type: {log_type}")
        except Exception as e:
            self.obj_log.logger.error(f"❌ Error handling log item: {e}")
    def update_log(self):
        """
        Cập nhật trạng thái bật/tắt log.
        Nếu tất cả đều tắt → dừng luồng & xóa sạch queue_log.
        Nếu ít nhất 1 cái bật → bật luồng.
        """
        # Gọi hàm cập nhật trạng thái của từng module log
        self.obj_log.update_log_state()
        self.obj_log_img.update_log_state()
        self.obj_log_excell.update_log_state()

        # Lấy trạng thái hiện tại
        status_log_excell = self.obj_log_excell.get_open_log_excell()
        status_log = self.obj_log.get_open_log_software()
        status_log_console = self.obj_log.get_open_log_console()
        status_log_img = self.obj_log_img.get_open_log_img()
        status_img_retraing  =  self.obj_config_software.get_open_img_retraing()
        # Nếu tất cả đều False → tắt luồng & xóa queue
        if not any([
            status_log_excell,
            status_log,
            status_log_console,
            status_log_img,
            status_img_retraing
        ]):
                
            self.stop_log_thread()
            self.clear_log_queue()
        else:
            self.start_log_thread()
    def clear_log_queue(self):
        """
        Xóa toàn bộ phần tử còn lại trong queue_log.
        """
        try:
            cleared = 0
            while not self.queue_log.empty():
                self.queue_log.get_nowait()
                cleared += 1
            if cleared > 0:
                debug_print(f"🧹 Đã xóa {cleared} phần tử trong queue_log.")
        except Exception as e:
            debug_print(f"⚠️ Lỗi khi xóa queue_log: {e}")
    def get_open_log_excell(self):
        return self.obj_log_excell.get_open_log_excell()
#==================================Hàm chạy kiểm thử====================================================#
# from config_software import OilDetectionSystem
# obj_config_software = OilDetectionSystem()
# import queue
# queue_data = queue.Queue(maxsize = 30)
# obj_manager_log = Manager_Log(obj_config_software,queue_data)
# obj_manager_log.start_log_thread()



