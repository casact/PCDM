// PyData restores these values before rendering. Keep both copies of the
// header button in sync, with just two choices instead of the auto cycle.
(() => {
  const root = document.documentElement;
  const buttons = document.querySelectorAll(".pcdm-color-mode");

  function apply(mode) {
    root.dataset.mode = root.dataset.theme = mode;
    buttons.forEach(button => button.setAttribute("aria-pressed", String(mode === "dark")));
  }

  const initial = root.dataset.mode === "auto"
    ? (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light")
    : root.dataset.mode;
  apply(initial);
  buttons.forEach(button => button.addEventListener("click", () => {
    const mode = root.dataset.theme === "dark" ? "light" : "dark";
    apply(mode);
    localStorage.setItem("mode", mode);
    localStorage.setItem("theme", mode);
  }));
})();
