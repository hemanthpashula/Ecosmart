async function ecosmartFetchJson(url) {
  const res = await fetch(url, { headers: { "X-Requested-With": "XMLHttpRequest" } });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}

function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(";").shift();
  return null;
}

async function ecosmartPostJson(url, body) {
  const csrf = getCookie("csrftoken");
  const res = await fetch(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-Requested-With": "XMLHttpRequest",
      ...(csrf ? { "X-CSRFToken": csrf } : {}),
    },
    body: JSON.stringify(body || {}),
  });
  const text = await res.text();
  let data;
  try { data = JSON.parse(text); } catch (_) { data = { raw: text }; }
  if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
  return data;
}

function ecosmartToast(message, variant = "primary") {
  const el = document.getElementById("ecosmartToast");
  if (!el) return;
  el.className = `toast align-items-center text-bg-${variant} border-0`;
  el.querySelector("[data-ecosmart-toast-body]").textContent = message;
  bootstrap.Toast.getOrCreateInstance(el, { delay: 2500 }).show();
}

function bindKpiHoverGlow() {
  document.querySelectorAll(".kpi-card").forEach((card) => {
    card.addEventListener("mousemove", (e) => {
      const r = card.getBoundingClientRect();
      card.style.setProperty("--mx", `${e.clientX - r.left}px`);
      card.style.setProperty("--my", `${e.clientY - r.top}px`);
    });
  });
}

window.ecosmart = {
  fetchJson: ecosmartFetchJson,
  postJson: ecosmartPostJson,
  toast: ecosmartToast,
  bindKpiHoverGlow,
};

document.addEventListener("DOMContentLoaded", () => {
  bindKpiHoverGlow();
});

