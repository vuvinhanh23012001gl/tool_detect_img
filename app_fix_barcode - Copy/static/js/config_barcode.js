import {
 barcodeButton,fetch_get,fetchGetSendData,io_img_and_data
} from "./show_main_status.js";




const infor_Label_check_barcode = document.getElementById("infor-Label-Check-Barcode");
const barcodeLayer = document.getElementById("overlay-new-barcode");
const close_barcodeButon = document.getElementById("close-add-barcode");
const form_add_new_barcode = document.getElementById("form-add-new-barcode");
const barcodeInput = document.querySelector('input[name="barcode"]');
const table_product_list = document.getElementById("table-product-list");
const overlay_barcode = document.getElementById("overlay_barcode");
const barcode_input_check =  document.getElementById("barcode-input");
const barcode_text_status =  document.getElementById("barcode-status-text");

barcode_input_check.addEventListener("blur", () => {
    if (overlay_barcode.style.display === "flex") {
        barcode_input_check.focus();
    }
});

barcode_input_check.addEventListener("keydown", function(e) {
    if (e.key === "Enter") {
        if (getComputedStyle(overlay_barcode).display !== "none"){
            e.preventDefault();
            let value = barcode_input_check.value.trim();
            barcode_input_check.value = "";
            console.log("Mã Barcode :", value);
            if (value !== "") {
                io_img_and_data.emit("barcode_check", {
                    barcode: value
                });
            }
        }
    }
});


// Tạo ra barcode mới .
barcodeButton.addEventListener("click",async()=>{
    barcodeLayer.style.display = "flex";
    let data_return = await fetch_get("/api_barcode/get_data_barcode");
    if (data_return?.status){
        table_product_list.innerHTML = "";
        createDataShowTable(data_return);
    }
});


io_img_and_data.on("product_status", (data) => {
    let status =  data?.status;
    let message = data?.message;
    console.log("message barcode :",message);
    if (status == "NG"){
        handlbarcodeProcess();
    }
});

io_img_and_data.on("resulte_check_barcode", (data) => {
    let status =  data?.status;
    let message = data?.message;
    if (status){
        infor_Label_check_barcode.innerHTML = "";
        barcode_text_status.textContent = "Chính xác !";
        barcode_text_status.classList.remove("NG");
        barcode_text_status.classList.add("OK");
        setTimeout(() => {
            overlay_barcode.style.display = "none";
            barcode_text_status.classList.remove("OK");
        },500);
    }
    else{
        
        infor_Label_check_barcode.innerHTML = message;
    }
});





function handlbarcodeProcess(){
    overlay_barcode.style.display = "flex";
    barcode_input_check.focus();
    // barcode_input_check.select();
    barcode_text_status.textContent =
        "Sản phẩm NG\nLiên hệ quản đốc để xác nhận !";
    barcode_text_status.classList.remove("OK");
    barcode_text_status.classList.add("NG");
}

   
close_barcodeButon.addEventListener("click",(e)=>{
    barcodeLayer.style.display = "none";
});

form_add_new_barcode.addEventListener("keydown", function(event){
    if (event.key === "Enter") {
        event.preventDefault();
    }
});

// Xử lý gửi form
form_add_new_barcode.addEventListener("submit", async function(event) {
    event.preventDefault(); // Chặn load lại trang
    const formData = new FormData(this); // 'this' chính là form_add_new_barcode
    // Lấy dữ liệu để kiểm tra (validate)
    // const factory_name = formData.get("factory_name");
    // const line_name = formData.get("line_name");
    // const manager_name = formData.get("manager_name");
    const barcode = formData.get("barcode");
    // console.log("factory_name",factory_name,"line_name",line_name,"manager_name",manager_name,"barcode",barcode);
    if (isValidBarcode(barcode)){
            fetch(this.action, {
                method: "POST",
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                let status_create = data?.status;
                let message_create = data?.message;

                if (status_create) {
                    table_product_list.innerHTML = "";
                    createDataShowTable(data);
                    this.reset();
                }
                else {
                    alert(message_create);
                    barcodeInput.value = "";
                }
            })
            .catch(err => {
                console.error("Lỗi:", err);
                alert("Lỗi kết nối server!");
                this.reset();
            });
            }
            else {
                barcodeInput.value = "";
            }
        
});

function isValidBarcode(code) {
    if (!code || code.trim() === "") {
        alert("Barcode không được để trống!");
        return false;
    }
    const alphanumericRegex = /^[a-zA-Z0-9]+$/;
    if (!alphanumericRegex.test(code)) {
        alert("Barcode không hợp lệ! Chỉ được chứa chữ cái và số (không khoảng trắng, không ký tự đặc biệt). Nhập lại mã barcode.");
        return false;
    }
    return true; // Vượt qua tất cả các bước kiểm tra
}



function createDataShowTable(data) {

    // Tạo phần thead
    const thead = document.createElement('thead');
    const headerRow = document.createElement('tr');
    const columns = ["Nhà máy", "Truyền", "Mã barcode"];
    columns.forEach(colText => {
                const th = document.createElement('th');
                th.textContent = colText;
                headerRow.appendChild(th);
    });

    thead.appendChild(headerRow);
    table_product_list.appendChild(thead);
    
    Object.values(data.data).forEach((item, index) => {

        console.log("index", index, "item", item);
        let row = document.createElement("tr");
        // usine
        let cellUsine = document.createElement("td");
        cellUsine.textContent = item.usine; // phải là item.id chứ không phải data.id

        // line
        let cellline = document.createElement("td");
        cellline.textContent = item.line;

        // fullname
        let cellFullname = document.createElement("td");
        cellFullname.textContent = item.fullname || "";

        // Image
        let cellBarcode = document.createElement("td");
        cellBarcode.textContent = item.code || "";
        // Action buttons
        let cellAction = document.createElement("td");
        let btn  = document.createElement("button");
        btn.textContent = "Xóa sản phẩm"; // an toàn hơn innerHTML
        btn.classList.add("btn_erase");
        cellAction.appendChild(btn);

        btn.addEventListener("click",async ()=>{
            let status_erase = await fetchGetSendData("/api_barcode/erase_code",{"code":item.code});
            if (status_erase?.status){
                console.log("Xóa thành công ",item.code);
            }
            else{
                let message = status_erase?.message; 
                alert(message);
            }
            row.innerHTML = "";
            return;
        });

        // Append cells to row
        row.appendChild(cellUsine);
        row.appendChild(cellline);
        row.appendChild(cellFullname);
        row.appendChild(cellBarcode);
        row.appendChild(cellAction);
        // Append row to table
        table_product_list.appendChild(row);
    });

}

