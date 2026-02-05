let time = 60;
setInterval(() => {
    if (time > 0) {
        time--;
        document.getElementById("time").innerText = time;
    } else {
        alert("⏰ Time Up! Exam Auto Submitted");
        document.forms[0].submit();
    }
}, 1000);