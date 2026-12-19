const form = document.querySelector("#course-print");
const nameInput = document.querySelector("#course-name");
const code = document.querySelector("#course-print-code");
const output = document.querySelector("#course-output");

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const name = nameInput.value.trim() || nameInput.defaultValue;
  const message = `${form.dataset.greeting}, ${name}!`;
  code.textContent = `print(${JSON.stringify(message)})`;
  output.value = message;
});
