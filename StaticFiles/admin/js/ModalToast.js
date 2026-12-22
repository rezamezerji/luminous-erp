const modalOverlay = document.getElementById("modalOverlay");
const modalTitle = document.getElementById("modalTitle");
const modalBody = document.getElementById("modalBody");
const modalFooter = document.getElementById("modalFooter");
//-----------------------------------------------------------------------------------------------------------------------------------------------
let currentOkButton = null;

function showModal(title, message, btnTitle, btnCallBack) {
  modalTitle.textContent = title;
  modalBody.textContent = message;

  modalFooter.innerHTML = "";

  const okButton = document.createElement("button");
  okButton.className = "modal-btn modal-btn-ok";
  okButton.textContent = btnTitle;
  okButton.onclick = () => {
    closeModal();
    if (typeof btnCallBack === "function") {
      btnCallBack();
    }
  };
  modalFooter.appendChild(okButton);

  modalOverlay.classList.add("active");
  document.body.style.overflow = "hidden";

  currentOkButton = okButton;
  okButton.focus();
}

document.addEventListener("keydown", (e) => {
  if (
    e.key === "Enter" &&
    modalOverlay.classList.contains("active") &&
    currentOkButton
  ) {
    e.preventDefault();
    currentOkButton.click();
  }
});
//-----------------------------------------------------------------------------------------------------------------------------------------------
function showConfirm(
  title,
  message,
  btnOkTitle,
  btnOkCallBack,
  btnCanselTitle,
  btnCanselCallBack,
) {
  modalTitle.textContent = title;
  modalBody.textContent = message;

  modalFooter.innerHTML = "";

  const cancelButton = document.createElement("button");
  cancelButton.className = "modal-btn modal-btn-cancel";
  cancelButton.textContent = btnCanselTitle;
  cancelButton.onclick = () => {
    closeModal();
    if (typeof btnCanselCallBack === "function") {
      btnCanselCallBack();
    }
  };

  const confirmButton = document.createElement("button");
  confirmButton.className = "modal-btn modal-btn-ok";
  confirmButton.textContent = btnOkTitle;
  confirmButton.onclick = () => {
    closeModal();
    if (typeof btnOkCallBack === "function") {
      btnOkCallBack();
    }
  };

  modalFooter.appendChild(cancelButton);
  modalFooter.appendChild(confirmButton);

  modalOverlay.classList.add("active");
  document.body.style.overflow = "hidden";
}
//-----------------------------------------------------------------------------------------------------------------------------------------------
function closeModal() {
  modalOverlay.classList.remove("active");
  document.body.style.overflow = "auto";
  currentOkButton = null;
}
//-----------------------------------------------------------------------------------------------------------------------------------------------
modalOverlay.addEventListener("click", (e) => {
  if (e.target === modalOverlay) {
    closeModal();
  }
});
//-----------------------------------------------------------------------------------------------------------------------------------------------
function showToast(message, type = "info") {
  const toastContainer = document.getElementById("toastContainer");
  const toast = document.createElement("div");

  let toastClass = "toast";
  let icon = "ℹ️";
  let title = "";

  switch (type) {
    case "success":
      toastClass += " toast-success";
      icon = "✅";
      title = "";
      break;
    case "error":
      toastClass += " toast-error";
      icon = "❌";
      title = "";
      break;
    case "info":
      toastClass += " toast-info";
      icon = "ℹ️";
      title = "";
      break;
  }

  toast.className = toastClass;
  toast.innerHTML = `
                <span class="toast-icon">${icon}</span>
                <div class="toast-content">
                    <div class="toast-title">${title}</div>
                    <div class="toast-message">${message}</div>
                </div>
                <button class="toast-close">×</button>
            `;

  toastContainer.appendChild(toast);
  setTimeout(() => toast.classList.add("show"), 100);

  const hideToast = () => {
    toast.classList.remove("show");
    setTimeout(() => toast.remove(), 400);
  };

  toast.addEventListener("click", (e) => {
    if (e.target.closest(".toast-close")) return;
    hideToast();
  });

  const closeBtn = toast.querySelector(".toast-close");
  closeBtn.addEventListener("click", () => {
    hideToast();
  });

  setTimeout(() => hideToast(), 10000);
}
//-----------------------------------------------------------------------------------------------------------------------------------------------
