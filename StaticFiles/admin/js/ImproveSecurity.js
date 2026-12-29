document.addEventListener(
  "contextmenu",
  function (e) {
    e.preventDefault();
  },
  false,
);

document.addEventListener(
  "keydown",
  function (e) {
    if (e.key === "F12" || e.keyCode === 123) {
      e.preventDefault();
    }
    if (e.ctrlKey && e.shiftKey && e.key === "I") {
      e.preventDefault();
    }
    if (e.ctrlKey && e.shiftKey && e.key === "J") {
      e.preventDefault();
    }
    if (e.ctrlKey && e.shiftKey && e.key === "C") {
      e.preventDefault();
    }
    if (e.ctrlKey && e.shiftKey && e.key === "K") {
      e.preventDefault();
    }
    if (e.ctrlKey && e.key === "u") {
      e.preventDefault();
    }
  },
  false,
);

try {
  if (typeof console !== "undefined" && console.firebug) {
    console.firebug.close();
  }
} catch (e) {}

document.documentElement.className =
  document.documentElement.className.replace(/\bno-js\b/, "") + " js-enabled";
