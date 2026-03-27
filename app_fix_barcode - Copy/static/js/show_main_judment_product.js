
import {logSocket,canvas_img_show_oke,ctx_oke,scroll_content,enableButtons,disableButtons,overlay_login,getAcceptPowerByUser,postData,io_img_and_data} from "./show_main_status.js";
console.log("đã vào Hàm phán định")

const progressRow = document.getElementById('progress-row');
const productCount = document.getElementById('product-count');

const label_status_connect_com = document.getElementById("header-show-status");
const circle_status_connect_com =  document.getElementById("element-circle-status-com");
const circle_status_connect_camera =  document.getElementById("element-circle-status-camera");
const label_status_connect_camera = document.getElementById("status-connect-cam");
const current_product_choose = document.getElementById("current-product-text");

const btn_reset_count_total =  document.getElementById("btn_reset_count_total");
const time_total = document.getElementById("time-display");
const table_show_point_detect = document.getElementById("table-show-point-detect");
const toggleBtn = document.getElementById("toggleBtn");
const status_judment = document.querySelector(".paner-main-status-product");
const log_judment   = document.getElementById("log_judment");


const status_sensor_safety = document.getElementById("status-sensor-safety");
const status_sensor_left = document.getElementById("status-sensor-left");
const status_sensor_right = document.getElementById("status-sensor-right");







// const run_btn = document.getElementById("api-run");
let has_adjudicated = false; // Trang thai da phan dinh 
let result_has_adjudicated  = false;
let index_current_click =  0;  //Nơi lưu nhấn vào div
let imgPath_current = null;   // nơi lưu link ảnh show hiện tại
let length_data = 0;
let status_view_master = true   //để xác định trạng thái nút nhấn đang ở chế độ xem master hay chế độ xem ảnh
let data_table_browse = {}; // key = index
let capturedImages = [];  // Mảng chứa nhiều ảnh
let divCreateList = []; // biến toàn cục luu mang div
let lastLog = "";

let expectedLength = null;
let receivedIndexes = new Set();
let isBatchInitialized = false;

logSocket.on("log_message_judment", (data) => {
    const data_log = data?.log_data;
    if (!data_log) return;
    if (data_log === "cmd_control_log:clearn_log") {
        log_judment.innerHTML = "";
        lastLog = ""; // reset lại
        return;
    }
    let status_check = isShowWarning(data_log);
    if (status_check) return;
    let status_reset_judment = isResetJudment(data_log);
    if (status_reset_judment)return;
    let status_stop = isShowStop(data_log);
    if (status_stop)return;
    if (data_log === lastLog) return;
    lastLog = data_log;
    log_judment.innerHTML += `${data_log}<br>`;
    
});
logSocket.on("status_connect_com_arm",(data)=>{
    let status_connect  = data?.status;
    isConect(status_connect,circle_status_connect_com,label_status_connect_com,"COM");
});
logSocket.on("status_connect_sensor",(data)=>{
    process_signal_senser(data);
});
logSocket.on("status_connect_camera",(data)=>{
    let status_connect  = data?.status;
    isConect(status_connect,circle_status_connect_camera,label_status_connect_camera,"Camera");
});

function updateSensorUI(element, value) {
    // 1. Xóa tất cả các class trạng thái trước
    element.classList.remove("OK", "NG", "error");
    // 2. Kiểm tra điều kiện theo thứ tự ưu tiên
    if (value === undefined) {
        element.classList.add("error");
    } else if (value) {
        element.classList.add("OK");
    } else {
        element.classList.add("NG");
    }
}

function process_signal_senser(data) {
    // Sử dụng Destructuring để lấy dữ liệu gọn hơn
    const { sensor_left, sensor_right, sensor_safety } = data || {};

    // Cập nhật từng cảm biến thông qua hàm dùng chung
    updateSensorUI(status_sensor_left, sensor_left);
    updateSensorUI(status_sensor_right, sensor_right);
    updateSensorUI(status_sensor_safety, sensor_safety);
}

function isConect(isconect,element_circle,element_lable,str_lable){
    if (isconect) {
        element_circle.classList.remove("off");
        element_circle.classList.add("on");
        element_lable.innerText = `${str_lable} đã kết nối`;
        } else {
        element_circle.classList.add("off");
        element_circle.classList.remove("on");
        element_lable.innerText = `${str_lable} mất kết nối`;
    }  
}
function isShowStop(data){
    if (data === "cmd_control:press_stop"){
          status_judment.classList.add("ERRO");
          status_judment.innerHTML ="❌ Dừng khẩn cấp !!!";
          status_judment.classList.remove("OK");
          status_judment.classList.remove("NG");
          status_judment.classList.remove("WARNING");
          return true;
    }
    else if (data == "cmd_control:refesh_stop"){   
      createProgressBoxes(length_data);
      status_judment.classList.remove("ERRO");
      status_judment.classList.remove("NG");
      status_judment.classList.remove("OK");
      status_judment.classList.remove("WARNING");
      status_judment.innerHTML ="--";
      clearn_div(divCreateList);
      return true;
    }
}
function isResetJudment(data){
    if (data === "cmd_control:reset_status_judment_product"){
      console.log("da vao day nha ",data)
      createProgressBoxes(length_data);
      has_adjudicated = false;
      status_judment.innerHTML ="--";
      status_judment.classList.remove("WARNING");
      status_judment.classList.remove("NG");
      status_judment.classList.remove("OK");
      clearn_div(divCreateList);
      log_judment.innerHTML = "✔️ Đã lấy sản phẩm cũ ra.<br>✅ Cho sản phẩm mới vào";
      return true;
    }
}
function isShowWarning(data){
    if (data === "status_show_warning:touch_sensor_safety"){
         status_judment.classList.add("WARNING");
          console.log("Trang thai canh bao ahihih ");
          status_judment.innerHTML ="❌CẢNH BÁO<br>Chạm cảm biến an toàn !";
          status_judment.classList.remove("OK");
          status_judment.classList.remove("NG");
          return true;
      
    }
    else if (data == "status_show_warning:sensor_safety_ok"){  
      status_judment.classList.remove("NG");
      status_judment.classList.remove("OK");
      status_judment.classList.remove("WARNING");
      status_judment.innerHTML ="--";
      if(has_adjudicated){
        if (result_has_adjudicated){
            status_judment.innerHTML ="OK";
            status_judment.classList.add("OK");
            status_judment.classList.remove("NG");
            status_judment.classList.remove("WARNING");
        }
        else{
           status_judment.innerHTML = "NG";
            status_judment.classList.remove("OK");
            status_judment.classList.add("NG");
            status_judment.classList.remove("WARNING");
        }

      }
      return true;
    }
    else if(data === "status_show_warning:unbalanced" ) {
          log_judment.innerHTML = "✅ Hãy đặt lại sản phẩm đúng cách.";
          status_judment.classList.add("WARNING");
          console.log("Đặt sản phẩm bị kênh lệch");
          status_judment.innerHTML ="❌CẢNH BÁO<br>Đặt sản phẩm bị lệch!";
          status_judment.classList.remove("OK");
          status_judment.classList.remove("NG");
          return true;
    }
    else if(data === "status_show_warning:balance" ) {
          status_judment.innerHTML ="--";
          status_judment.classList.remove("WARNING");
          status_judment.classList.remove("NG");
          status_judment.classList.remove("OK");
          return true;
    }
}


// run_btn.addEventListener('click',()=>{
//      capturedImages = [];
//      log_judment.innerHTML = "";
//       status_judment.innerHTML = "--"
//       status_judment.classList.remove("OK");
//       status_judment.classList.remove("NG");
//       clearn_div(divCreateList);
//        status_judment.innerHTML = "--";
//       fetch('/api_run_application/run_application')
//       .then(response => response.json())
//       .then(data => {
//         console.log("Dữ liệu nhận sau click Run"+ data);
//         if(data.status  == "OK"){
//           console.log("Gửi dữ liệu Run Thành công đến Server"+ data);
//         }
//         if(data.status  == "NG"){
//           console.log("Chưa thể nhấn nút chạy");
//         }
//       })
//       .catch(err => {
//         console.error('❌ Lỗi khi gửi Run GET:', err);
//       });
// });

btn_reset_count_total.addEventListener("click",function(){
    console.log("Bạn vừa nhấn vào btn_reset_count_total");
    postData("api_reset_count_product/click_reset", { "command": "reset" }).then(data => {
    // console.log("du lieu nhan lai duoc",data)
      if (data?.status == "OK")
        {
          let   product_ok =  0;
          let   product_ng  = 0;
            productCount.innerHTML = `OK: ${product_ok} | NG: ${product_ng} | Tổng: ${product_ok + product_ng}`;


        }
  });

});
toggleBtn.addEventListener("click", () => {
  if (status_view_master) {
    // 👉 Chuyển sang ẢNH PHÁN ĐỊNH
    toggleBtn.innerHTML = "Ảnh master";
    status_view_master = false;

    const imgData = capturedImages[index_current_click];
    if (!imgData?.blob) {
      console.warn("Ảnh phán định chưa sẵn sàng");
      return;
    }

    drawImageFromBlob(imgData.blob);

  } else {
    // 👉 Chuyển về ẢNH MASTER
    toggleBtn.innerHTML = "Ảnh phán định";
    status_view_master = true;

    if (!imgPath_current) return;

    const img = new Image();
    img.onload = () => {
      canvas_img_show_oke.width = 1328;
      canvas_img_show_oke.height = 830;
      ctx_oke.drawImage(img, 0, 0, 1328, 830);
    };
    img.src = imgPath_current;
  }
});

import { get_user_or_admin } from "/static/js/user_role.js";
document.addEventListener("DOMContentLoaded", () => {
  

const product_current = JSON.parse(current_product_choose.dataset.path);
if (product_current.name_product ==""){
  current_product_choose.innerHTML = `Sản phẩm hiện tại: chưa chọn sản phẩm`;
}
else{
   current_product_choose.innerHTML = `Sản phẩm hiện tại: ${product_current.name_product}`;
}
  
 console.log("accept_power_by_user",getAcceptPowerByUser());
  if (getAcceptPowerByUser()){
        overlay_login.style.display = "none";
    }
  else{
          overlay_login.style.display = "flex";
  }


  if (!get_user_or_admin()){
     disableButtons();
     console.log("Đây là tài khoản User nên không được vào cấu hình")
  }
  else{
    console.log("Đây là tài khoản admin nên  được vào cấu hình")
    enableButtons();
  }
  const counts = JSON.parse(productCount.dataset.path);
  let product_ok = Number(counts.ok) || 0;
  let product_ng = Number(counts.ng) || 0;
  productCount.innerHTML = `OK: ${product_ok} | NG: ${product_ng} | Tổng: ${product_ok + product_ng}`;
  status_view_master = true  //ban đầu cho xuất hiện ảnh chụp master
  const dataImg = scroll_content.dataset.img;
  const imgList = JSON.parse(dataImg);
  if(!imgList){
    console.log("Hiện tại chưa có sản phẩm nào");
    return;
  }
  console.log("Danh sách ảnh:", imgList);
  // console.log("imgList.length",imgList.length);
  createProgressBoxes(imgList.length) //De hien thi thanh dem o duoi
  length_data = imgList.length;
 

  imgList.forEach((imgPath, index) => {

    const div_create = document.createElement("div");
    div_create.className = "div-index-img-mater";
    const h_create = document.createElement("p");
    h_create.innerText = `Ảnh master ${index}`;
    h_create.className = "p-index-img-master";

    const img = document.createElement("img");
    img.src = imgPath;
    img.alt = "Ảnh sản phẩm";
    img.style.width = "200px";
    img.style.margin = "10px";
    console.log("imgPath:",imgPath);
    div_create.appendChild(img);
    div_create.appendChild(h_create);
    scroll_content.appendChild(div_create);
    divCreateList.push(div_create);

    div_create.addEventListener("click", () => {
      clearn_div_click(index,divCreateList)
      index_current_click = index;
      imgPath_current  = imgPath;
      const du_lieu_bang = data_table_browse[index];
      if (status_view_master){
      canvas_img_show_oke.width = 1328;
      canvas_img_show_oke.height = 830;
      const show_img = new Image();
      show_img.src = imgPath;
      show_img.onload = () => {
        ctx_oke.drawImage(show_img, 0, 0, 1328, 830);
      };
    }
   else {
  const imgData = capturedImages[index_current_click];
  if (imgData?.blob) {
    drawImageFromBlob(imgData.blob);
  } else {
    console.warn("Ảnh chưa sẵn sàng", index_current_click);
  }
}
    show_table(du_lieu_bang)
    });
  });
});

function show_table(data){
      //  console.log("du_lieu_bang",data);
      table_show_point_detect.innerHTML = "";
      if (data) {
      // Duyệt qua từng Master
      Object.values(data).forEach(master=>{
          // Bảng master
          const masterTable = document.createElement("table");
          masterTable.className = "master-table";

          // Tiêu đề Master
          const headerRow = masterTable.insertRow();
          const masterCell = headerRow.insertCell();
          masterCell.className = "master-header";
          masterCell.textContent = `Tên master: ${master.name_master}`;

          const pointCell = headerRow.insertCell();
          pointCell.className = "master-header";
          pointCell.textContent = "Chi tiết điểm phát hiện";

          // Hàng thông tin Master
          const infoRow = masterTable.insertRow();
          const masterInfo = infoRow.insertCell();
          masterInfo.innerHTML = `
            SL: ${master.number_point} điểm<br>
            Lớn: ${master.max_point} mm <br>Nhỏ: ${master.min_point} mm
          `;
          // console.log("master.arr_pointreeqweqwewwewewq",master.arr_pointr)

          const pointInfo = infoRow.insertCell();
          pointInfo.appendChild(createPointTable(master.arr_pointr));

          table_show_point_detect.appendChild(masterTable);
      });
      // === Hàm tạo bảng con Point ===
      function createPointTable(points){
          const table = document.createElement("table");
          table.className = "point-table";

          // Header
          const head = table.insertRow();
          ["Tên","Chiều ngang","Chiều dọc","%Chiếm","Trạng thái"].forEach(t=>{
              const th = document.createElement("th");
              th.textContent = t;
              head.appendChild(th);
          });

          // Dữ liệu
          points.forEach(p=>{
              const row = table.insertRow();
              [
                p.name,
               Number(p.width_reality).toFixed(1),
               Number(p.height_reality).toFixed(1),
                p.inside_percent.toFixed(2),
                p.status_oil
              ].forEach(val=>{
                  const td = document.createElement("td");
                  td.textContent = val;
                  row.appendChild(td);
              });
          });
          return table;
      }
    };
  }



io_img_and_data.on("connect", () => {
            console.log("Đã kết nối server namespace /video");
});

io_img_and_data.on("photo_taken", (data) => {
  
if (!isBatchInitialized && typeof data?.length === "number") {
  expectedLength = data.length;
  length_data = data.length;

  receivedIndexes.clear();
  capturedImages = [];
  data_table_browse = {};

  createProgressBoxes(expectedLength);
  isBatchInitialized = true;

  console.log("🟢 Init batch mới, expectedLength =", expectedLength);
}


  const index = data?.index;
  const length = data?.length;
  if (typeof data?.total_time === "number") {
    time_total.innerHTML = `Thời gian chạy: ${data.total_time}s`;
  }
    const data_show_table = data?.data;

  if (data_show_table && Object.keys(data_show_table).length > 0) {

      if (
        typeof index === "number" &&
        data_show_table &&
        data_show_table[index]
      ) {
        data_table_browse[index] = data_show_table[index];
        show_table(data_show_table[index]);
      }
  }




  // ===============================
  // KHỞI TẠO BATCH MỚI (CHỈ 1 LẦN)
  // ===============================
  if (!isBatchInitialized && typeof length === "number") {
    expectedLength = length;
    receivedIndexes.clear();
    capturedImages = [];
    createProgressBoxes(expectedLength);
    isBatchInitialized = true;
  }

  // ===============================
  // GHI NHẬN FRAME ĐÃ NHẬN
  // ===============================
  if (typeof index === "number") {
    receivedIndexes.add(index);
  }

  // ===============================
  // VẼ PROGRESS + DIV
  // ===============================
  RunProgressBoxes(index, data.status_frame);
  Run_div(index, data.status_frame, divCreateList);

  // ===============================
  // XỬ LÝ ẢNH
  // ===============================
  let arrayBuffer;
  if (data.img instanceof ArrayBuffer) {
    arrayBuffer = data.img;
  } else if (data.img && data.img.data) {
    arrayBuffer = new Uint8Array(data.img.data).buffer;
  } else {
    console.error("Ảnh không hợp lệ", data);
    return;
  }

  const blob = new Blob([arrayBuffer], { type: "image/jpeg" });
  const imgUrl = URL.createObjectURL(blob);

  const img = new Image();
  img.onload = () => {
    canvas_img_show_oke.width = 1328;
    canvas_img_show_oke.height = 830;
    ctx_oke.drawImage(img, 0, 0, 1328, 830);
    URL.revokeObjectURL(imgUrl);
  };
  img.src = imgUrl;

  capturedImages[index] = {
    index,
    blob,
    status_frame: data.status_frame
  };
  // ===============================
  // KHI ĐÃ NHẬN ĐỦ FRAME → KẾT THÚC BATCH
  // ===============================


  if (
    expectedLength !== null &&
    receivedIndexes.size === expectedLength
  ) {
    const product_ok = Number(data?.total_product_ok) || 0;
    const product_ng = Number(data?.total_product_ng) || 0;

    productCount.innerHTML =
      `OK: ${product_ok} | NG: ${product_ng} | Tổng: ${product_ok + product_ng}`;

    productCount.dataset.path = JSON.stringify({
      ok: product_ok,
      ng: product_ng
    });

console.log("📊 Đã update counter sau khi kết thúc batch");
    console.log("✅ Đã nhận đủ frame:", [...receivedIndexes]);

    has_adjudicated = true;

    // 👉 Quy tắc phán định:
    // Nếu có ít nhất 1 frame lỗi → NG
    const hasError = [...receivedIndexes].some(
      i => !capturedImages[i] || !capturedImages[i].status_frame
    );

    result_has_adjudicated = !hasError;

    if (result_has_adjudicated) {
      status_judment.innerHTML = "OK";
      status_judment.classList.add("OK");
      status_judment.classList.remove("NG", "WARNING");
    } else {
      status_judment.innerHTML = "NG";
      status_judment.classList.add("NG");
      status_judment.classList.remove("OK", "WARNING");
    }

    // reset batch
    expectedLength = null;
    receivedIndexes.clear();
    isBatchInitialized = false;
  }

});



function drawImageFromBlob(blob) {
  if (!blob) return;

  const url = URL.createObjectURL(blob);
  const img = new Image();

  img.onload = () => {
    canvas_img_show_oke.width = 1328;
    canvas_img_show_oke.height = 830;
    ctx_oke.drawImage(img, 0, 0, 1328, 830);
    URL.revokeObjectURL(url);
  };

  img.src = url;
}






//--------------------------------------------------------------------- Load process------------------------------------------------------//
// Tạo ô vuông tương ứng số ảnh của 1 sản phẩm (lặp lại cho toàn bộ sản phẩm)
function createProgressBoxes(totalImages) {
  progressRow.innerHTML = '';
  for (let i = 0; i < totalImages; i++) {
    const box = document.createElement('div');
    box.className = 'progress-box';
    progressRow.appendChild(box);
  }
}


function RunProgressBoxes(index, status_frame) {
  const boxes = document.querySelectorAll('.progress-box');

  // 🛡️ Chặn crash
  if (
    typeof index !== "number" ||
    index < 0 ||
    index >= boxes.length
  ) {
    console.warn("RunProgressBoxes: index không hợp lệ", index);
    return;
  }

  boxes[index].classList.remove('done', 'error');

  if (status_frame) {
    boxes[index].classList.add('done');
  } else {
    boxes[index].classList.add('error');
  }
}


function Run_div(index, status_frame, div_card) {
  if (!div_card || !div_card[index]) return; // tránh lỗi nếu index sai

  // Xóa class cũ (nếu có)
  div_card[index].classList.remove('ok', 'erro');

  // Thêm class tương ứng
  if (status_frame) {
    div_card[index].classList.add('ok');
  } else {
    div_card[index].classList.add('erro');
  }
}

function clearn_div(div_card) {
  if (!div_card) return;
  for (let i = 0; i < div_card.length; i++) {
    div_card[i].classList.remove('ok', 'erro');
  }
}
function clearn_div_click(index,div_card) {
  if (!div_card) return;
  for (let i = 0; i < div_card.length; i++) {
    div_card[i].classList.remove('div_click');
    if(index == i){
      div_card[i].classList.add('div_click');
    }
  }
}





//---------------------------------------------------------------------End Load process------------------------------------------------------//
