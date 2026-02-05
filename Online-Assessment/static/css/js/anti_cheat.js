document.addEventListener("visibilitychange", function () {
    if (document.hidden) {
        alert("🚫 Tab Switching Detected!");
    }
});