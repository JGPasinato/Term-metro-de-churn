const form = document.querySelector("#prediction-form");
const result = document.querySelector("#result");
const submit = form.querySelector("button");

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  submit.disabled = true;
  result.textContent = "Consultando a API…";

  const fields = new FormData(form);
  try {
    const response = await fetch(form.action, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        tenure: Number(fields.get("tenure")),
        MonthlyCharges: Number(fields.get("MonthlyCharges")),
        Contract: fields.get("Contract"),
      }),
    });
    const body = await response.json();
    result.textContent = body.error ?? "Resposta recebida.";
  } catch {
    result.textContent = "Não foi possível consultar a API. Verifique se o Flask está rodando.";
  } finally {
    submit.disabled = false;
  }
});
