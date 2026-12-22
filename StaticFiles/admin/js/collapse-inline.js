document.addEventListener("DOMContentLoaded", function () {
  const modules = document.querySelectorAll(".module");
  modules.forEach((module) => {
    if (module.classList.contains("collapse")) {
      const contents = module.querySelectorAll(".module > div");
      contents.forEach((content) => {
        content.classList.add("collapse");
      });
    }
  });

  modules.forEach((module) => {
    if (module.classList.contains("collapse")) {
      try {
        const tables = module.querySelectorAll(".module > table");
        tables.forEach((table) => {
          table.classList.add("collapse");
        });
      } catch (error) {}
    }
  });

  document.querySelectorAll(".inline-group .module").forEach((module) => {
    module.classList.add("collapse");
    const contents = module.querySelectorAll(".module > div, .module > table");
    contents.forEach((content) => content.classList.add("collapse"));
  });

  const change_form_headers = document.querySelectorAll(".module > h2");
  change_form_headers.forEach((header) => {
    const arrowSpan = document.createElement("span");
    arrowSpan.classList.add("arrow");
    arrowSpan.textContent = "";

    mod = header.parentNode;
    if (mod.classList.contains("collapse")) {
      arrowSpan.textContent = "";
    }

    header.appendChild(arrowSpan);

    header.addEventListener("click", function () {
      const module = this.parentNode;
      const contents = module.querySelectorAll(".module > div");
      contents.forEach((content) => {
        content.classList.toggle("collapse");
      });

      try {
        const tables = module.querySelectorAll(".module > table");
        tables.forEach((table) => {
          table.classList.toggle("collapse");
        });
      } catch (erorr) {}

      if (arrowSpan.textContent === "") {
        arrowSpan.textContent = "";
      } else {
        arrowSpan.textContent = "";
      }
    });
  });

  const app_list_headers = document.querySelectorAll(".module table caption");

  app_list_headers.forEach((app_list_headers) => {
    const app_list_arrowSpan = document.createElement("span");
    app_list_arrowSpan.classList.add("arrow");

    app_list_arrowSpan.textContent = "";

    mod = app_list_headers.parentNode;
    mod = mod.parentNode;
    if (mod.classList.contains("current-app")) {
      app_list_arrowSpan.textContent = "";
    }
    app_list_headers.appendChild(app_list_arrowSpan);

    app_list_headers.addEventListener("click", function () {
      const table = this.closest("table");
      const tbodies = table.querySelectorAll("tbody");
      if (app_list_arrowSpan.textContent === "") {
        app_list_arrowSpan.textContent = "";
      } else {
        app_list_arrowSpan.textContent = "";
      }
      if (tbodies) {
        tbodies.forEach((tbody) => {
          tbody.classList.toggle("collapse");
        });
      }
    });
  });

  const tbody = document.querySelector(".current-app > table > tbody");

  if (tbody) {
    tbody.classList.add("collapse");
  }
});
