document.addEventListener("submit", function (event) {
  const form = event.target;
  if (form.matches(".confirm-form")) {
    const message = form.dataset.confirm || "Continue with this action?";
    if (!window.confirm(message)) event.preventDefault();
  }
});