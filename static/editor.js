(function () {
    var form = document.getElementById("editor-form");
    var area = document.getElementById("note-content");
    var stats = document.getElementById("editor-stats");
    if (!form || !area) return;

    function updateStats() {
        if (!stats) return;
        var text = area.value.trim();
        var words = text ? text.split(/\s+/).length : 0;
        stats.textContent = words + (words === 1 ? " word" : " words");
    }

    document.addEventListener("keydown", function (event) {
        if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "s") {
            event.preventDefault();
            if (typeof form.requestSubmit === "function") {
                form.requestSubmit();
            } else {
                form.submit();
            }
        }
    });

    area.addEventListener("keydown", function (event) {
        if (event.key !== "Tab" || event.ctrlKey || event.metaKey || event.altKey) return;
        event.preventDefault();
        var start = area.selectionStart;
        var end = area.selectionEnd;
        var insert = "    ";
        area.value = area.value.slice(0, start) + insert + area.value.slice(end);
        area.selectionStart = area.selectionEnd = start + insert.length;
        updateStats();
    });

    area.addEventListener("input", updateStats);
    updateStats();
})();
