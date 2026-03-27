
# -*- coding: utf-8 -*-
# -----------------------------------------------------------------------------
# Title      : Check OIL bivn /Module Value common
# Description: File này để lưu những đối tượng chung được sử dụng trong toàn bộ phần mềm
# Author     : Vu Vinh Anh
# Email      : anh.vu@example.com
# Created    : 2025-06-30
# Version    : 0.1
# License    : MIT
# -----------------------------------------------------------------------------

from producttypemanager import ProductTypeManager
from process_master import Proces_Shape_Master
from shared_queue import queue_tx_arm,queue_rx_arm,queue_accept_capture,queue_log
from manager_serial import ManagerSerial
from config_software import OilDetectionSystem
from user import Manage_User
from flask_socketio import SocketIO
from flask import Flask
from connect_camera import BaslerCamera
from count_product_ok_ng import Count
from barcode import BarcodeManager,BarCode

obj_manage_user = Manage_User()
obj_config_software = OilDetectionSystem()
from log import Manager_Log
obj_manager_log = Manager_Log(obj_config_software,queue_log)

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")
cam_basler = BaslerCamera(queue_accept_capture,socketio,config_file="Camera_25129678.pfs")
obj_manager_serial = ManagerSerial(queue_rx_arm=queue_rx_arm,queue_tx_arm=queue_tx_arm)
manage_product = ProductTypeManager()
shape_master = Proces_Shape_Master()
obj_count = Count()
obj_barcodeManager = BarcodeManager()






