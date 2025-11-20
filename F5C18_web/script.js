// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('Page loaded successfully!');
    
    // Clock functionality
    function updateClock() {
        const now = new Date();
        const hours = String(now.getHours()).padStart(2, '0');
        const minutes = String(now.getMinutes()).padStart(2, '0');
        const seconds = String(now.getSeconds()).padStart(2, '0');
        
        const timeString = `${hours}:${minutes}:${seconds}`;
        document.getElementById('clock').textContent = timeString;
    }
    
    // Update clock immediately and then every second
    updateClock();
    setInterval(updateClock, 1000);
});

window.onload = () => {

    document.getElementById("btn").onclick = () => {
        document.getElementById("result").innerText = "按鈕已被按下！";
    };

let arr = [];

    document.getElementById("add").onclick = () => {
        const value = Number(document.getElementById("num").value);
        arr.push(value);

        // 更新顯示
        document.getElementById("list").innerText = JSON.stringify(arr);

        // 計算平均
        const avg = arr.reduce((a, b) => a + b, 0) / arr.length;
        document.getElementById("avg").innerText = avg.toFixed(2);
    };

let fake = [24, 26, 25, 28, 27, 20];

function drawChart() {
    const max = Math.max(...fake);
    let str = "";

    fake.forEach(v => {
        const bar = "▇".repeat((v / max) * 20);
        str += `${v}°C  ${bar}\n`;
    });

    document.getElementById("chartArea").innerText = str;
}

const url = "https://script.googleusercontent.com/macros/echo?user_content_key=AehSKLjNw9g4IKN4XTj6lqj-2STmoeFHCjFLcKeqfkpqO73Q_M3T2tSFQrufhC0pgixal547uJDF7UVMdUsQdkwiFUh_sGsuzZBov322wXumBnBBmc70yQ2JKZB_1kcXp-FjSseWL6dAfH1IkMGM2Wze4kGoaaSW3gLHvWyRmwA4bBS0jEzzrivqGH-JxKH0hH30klLpnoIBLarrZXMH67hS-XTaJSCnBzwc7z77DBaCDt1eONu2s5EZsJ0aDZRo_Z4UKbIqlFlAy_qrXEkYupIM25tFtvWXOMK4C_R4pj9E&lib=MERu6C_6Tm9MDYQKm27tj7LNhfMatbK3U";

fetch(url)
  .then(r => r.json())
  .then(data => {
      console.log(data);
  });

drawChart();
};

