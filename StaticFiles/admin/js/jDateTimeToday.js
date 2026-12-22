document.addEventListener("DOMContentLoaded", function () {
  const setTodayLinks = document.querySelectorAll(".set-today-date");

  setTodayLinks.forEach((link) => {
    link.addEventListener("click", function (event) {
      event.preventDefault();

      const fieldId = this.dataset.fieldId;
      const dateInput = document.getElementById(fieldId);

      if (dateInput) {
        $.ajax({
          url: `/App_Settings/Now_Date/Get`,
          method: "GET",
          headers: {
            "X-Requested-With": "XMLHttpRequest",
          },
          success: function (data) {
            const formattedDate = data.Now_Date;
            dateInput.value = formattedDate;

            const event = new Event("change", { bubbles: true });
            dateInput.dispatchEvent(event);
          },
          error: function (xhr, status, error) {
            alert("errorrrrrrr");
          },
        });
      }
    });
  });
});
