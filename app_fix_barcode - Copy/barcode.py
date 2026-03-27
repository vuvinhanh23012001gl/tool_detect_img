import re
from folder_create import Create
import common_value
from obj_log import safe_put_queue
import datetime
class BarCode:
    def __init__(self, code,
                 line="line_default",
                 usine="usine_default",
                 fullname="fullname_default"):

        self._line = None
        self._usine = None
        self._fullname = None
        self._code = None

        self.line = line
        self.usine = usine
        self.fullname = fullname
        self.code = code



    # ================= PROPERTY =================
    @property
    def code(self):
        return self._code

    @code.setter
    def code(self, value):
            self._code = value
      

    @property
    def line(self):
        return self._line

    @line.setter
    def line(self, value):
        self._line = value.strip() if value else "line_default"

    @property
    def usine(self):
        return self._usine

    @usine.setter
    def usine(self, value):
        self._usine = value.strip() if value else "usine_default"

    @property
    def fullname(self):
        return self._fullname

    @fullname.setter
    def fullname(self, value):
        self._fullname = value.strip() if value else ""

    def to_dict(self):
        return {
            "code": self.code,
            "line": self.line,
            "usine": self.usine,
            "fullname": self.fullname
        }
    
class BarcodeManager:
    object_folder = Create()
    NAME_FILE_JSON_BARCODE = "manager_barcode.json"

    path_barcode = object_folder.get_path_grandaugter(
        NAME_FILE_JSON_BARCODE,
        common_value.NAME_FOLDER_BARCODE,
        common_value.NAME_FILE_STATIC
    )

    def __init__(self):
        self.obj_barcode = {}
        self.Init()

    # ================= LOAD =================
    def Init(self):
        data = BarcodeManager.object_folder.read_json_from_file(
            BarcodeManager.path_barcode
        )

        if data:
            self.obj_barcode = data
        else:
            self.obj_barcode = {}

    # ================= SAVE =================
    def save(self):
        BarcodeManager.object_folder.write_json_to_file(
            BarcodeManager.path_barcode,
            self.obj_barcode
        )
        # ================= VALIDATE =================
    def validate_code(self, value):
        if value is None:
            safe_put_queue({"type":"software","level":"info","data":f"Check Barcode:{value}.Thất bại! Do Barcode không được None"})
            return False, "Barcode không được None"

        value = value.strip()

        if value == "":
            safe_put_queue({"type":"software","level":"info","data":f"Check Barcode:{value}.Thất bại! Do Barcode không được rỗng"})
            return False, "Barcode không được rỗng"

        if len(value) < 5:
            safe_put_queue({"type":"software","level":"info","data":f"Check Barcode:{value}.Thất bại! Barcode phải >= 5 ký tự"})
            return False, "Barcode phải >= 5 ký tự"

        if " " in value:
            safe_put_queue({"type":"software","level":"info","data":f"Check Barcode:{value}.Thất bại! Barcode không được chứa khoảng trắng"})
            return False, "Barcode không được chứa khoảng trắng"

        if not re.fullmatch(r"[A-Za-z0-9]+", value):
            safe_put_queue({"type":"software","level":"info","data":f"Check Barcode:{value}.Thất bại! Barcode chỉ được chứa chữ và số"})
            return False, "Barcode chỉ được chứa chữ và số"

        return True, "OK"
    # ================= ADD =================
    
    def add_barcode(self, barcode: BarCode):
        if barcode.code in self.obj_barcode:
            safe_put_queue({"type":"software","level":"info","data":f" Thêm Barcode thất bại. Mã barcode chưa add thành công:{barcode.code}.Barcode đã tồn tại"})
            return False, "Barcode đã tồn tại"
        status, message = self.validate_code(barcode.code)
        if status :
            self.obj_barcode[barcode.code] = barcode.to_dict()
            self.save()
            safe_put_queue({"type":"software","level":"info","data":f" Thêm Barcode thành công. Mã barcode: {barcode.code}. Tên quản lý:{barcode.fullname}, truyền: {barcode.line}, nhà máy:{barcode.usine}"})
        else:
            safe_put_queue({"type":"software","level":"info","data":f" Thêm Barcode thất bại. Mã barcode chưa add thành công:{barcode.code}. Lỗi do:{message}"})
        return status, message


    # ================= DELETE =================
    def delete_barcode(self, code):
        if code not in self.obj_barcode:
            safe_put_queue({"type":"software","level":"info","data":f" Xóa Barcode: {code}. Thất bại!.Do barcode không tồn tại."})
            return False, "Barcode không tồn tại"

        del self.obj_barcode[code]
        self.save()
        safe_put_queue({"type":"software","level":"info","data":f" Xóa Barcode: {code} .Thành công!"})
        return True, "Xóa thành công"

    # ================= GET =================
    def get_barcode(self, code):
        return self.obj_barcode.get(code, None)

    # ================= GET ALL =================
    def get_all(self):
        return self.obj_barcode
    

    def find_barcode(self, code):
        # 1️⃣ Kiểm tra None
        if code is None:
            safe_put_queue({"type":"software","level":"info","data":f"Tìm Barcode:{code}.Thất bại! Do barcode rỗng"})
            return False, "Barcode rỗng",None,None

        # 2️⃣ Kiểm tra kiểu dữ liệu
        if not isinstance(code, str):
            safe_put_queue({"type":"software","level":"info","data":f"Tìm Barcode:{code}.Thất bại! Do barcode nhập vào không phải string"})
            return False, "Barcode không hợp lệ (không phải chuỗi)",None,None

        # 3️⃣ Xử lý chuỗi
        code = code.strip()

        if not code:
            safe_put_queue({"type":"software","level":"info","data":f"Tìm Barcode:{code}.Thất bại! Do barcode rỗng"})
            return False, "Barcode rỗng",None,None

        # 4️⃣ Validate format
        status_check, message = self.validate_code(code)
        if not status_check:
            return False, message,None,None

        # 5️⃣ Tìm trong hệ thống
        data = self.obj_barcode.get(code)
        if data is None:
            safe_put_queue({"type":"software","level":"info","data":f"Tìm Barcode:{code}.Thất bại! Do không tìm thấy Barcode trong danh sách mã"})
            return False, "Không tìm thấy tên trong danh sách !",None,None
        safe_put_queue({"type":"software","level":"info","data":f"Tìm Barcode:{code}.Thành công!"})
        full_name =  data.get("fullname","default_name")
        time_now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return data, "OK",full_name,time_now

# bm = BarcodeManager()
# b1 = BarCode("ABC1323223", line="201", usine="US01")
# # ok, msg = bm.add_barcode(b1)
# bm.delete_barcode("ABC1323223")
# print(msg)
# print(bm.get_all())
# print(bm.find_barcode("ABC123"))