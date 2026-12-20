const form = document.querySelector("#prediction-form");
const result = document.querySelector("#result");
const submit = form.querySelector("button");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  submit.disabled = true;
  result.textContent = "Consultando a API…";

  const fields = Object.fromEntries(new FormData(form));
  for (const name of ["tenure", "MonthlyCharges", "TotalCharges"]) {
    const input = form.elements.namedItem(name);
    fields[name] = input.value === "" ? null : input.valueAsNumber;
  }
  try {
    const response = await fetch(form.action, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(fields),
    });
    const body = await response.json();
    result.textContent = response.ok ? body.classification : (body.error ?? "Não foi possível classificar.");
  } catch {
    result.textContent = "Não foi possível consultar a API. Verifique se o Flask está rodando.";
  } finally {
    submit.disabled = false;
  }
});
