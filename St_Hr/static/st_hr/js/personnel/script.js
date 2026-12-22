document.addEventListener("DOMContentLoaded", function () {
  const idNumber = document.getElementById("id_IdNumber");
  const nationalCode = document.getElementById("id_NationalCode");

  if (!idNumber || !nationalCode) {
    console.log("Personnel fields not found");
    return;
  }

  let idNumberEdited =
    idNumber.value !== "" && idNumber.value !== nationalCode.value;

  nationalCode.addEventListener("input", function () {
    if (!idNumberEdited) {
      idNumber.value = nationalCode.value;

      idNumber.dispatchEvent(
        new Event("change", {
          bubbles: true,
        }),
      );
    }
  });

  idNumber.addEventListener("input", function () {
    idNumberEdited = true;
  });
});
