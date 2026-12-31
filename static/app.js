const form = document.querySelector("#entry");
const result = document.querySelector("#result");

// Send data to the backend and show its reply
async function send(url, values) {
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify(values)
    });
    if (!response.ok) throw new Error("Request failed");
    result.textContent = (await response.json()).message;
    await loadInside();
  } catch {
    result.textContent = "Could not contact the server. Try again.";
  }
}

// Ask the backend who is still inside
async function loadInside() {
  const people = await (await fetch("/inside")).json();
  const list = document.querySelector("#inside");
  list.textContent = "";
  for (const p of people) {
    const item = document.createElement("li");
    item.textContent = `${p.reference}: ${p.name}, visiting ${p.host}, arrived ${p.arrived}`;
    list.appendChild(item);
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  send("/visits", Object.fromEntries(new FormData(form)));
});

document.querySelector("#signout").addEventListener("click", () => {
  send("/signout", {reference: document.querySelector("#ref").value});
});

loadInside();
