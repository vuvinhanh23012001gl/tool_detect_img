
import {
    instruct_setting_software
} from "./show_main_status.js";
instruct_setting_software.addEventListener("click", () => {
    window.open("/api_inf_software/instruct_setting", "_blank"); 
});

const instruct_used_software = document.getElementById("instruct-used-software");
instruct_used_software.addEventListener("click", () => {
    window.open("/api_inf_software/instruct_used", "_blank"); 
});