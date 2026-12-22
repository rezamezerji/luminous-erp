document.addEventListener("DOMContentLoaded", function () {
    const modulerows = document.querySelectorAll(".module table tbody tr");
    modulerows.forEach(row => {
        row.setAttribute("tabindex", "0");
        row.classList.add("focusable-row");
    });

    modulerows.forEach((row) => {

        row.addEventListener("dblclick", function () {
            const editLink = row.querySelector("a[href]");

            canopen = true
            row.classList.forEach((cls) => {
                if (cls == "form-row")
                    canopen = false

            });

            if (editLink && canopen) {
                window.location.href = editLink.href;
            }

        });
    });
});