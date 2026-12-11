// Flash messages 4 sec la auto-ah maraiyum
document.querySelectorAll(".flash").forEach((el) => {
  if (el.id) return; // JS kaatura error boxes-a remove panna koodadhu
  setTimeout(() => (el.style.opacity = "0"), 4000);
  setTimeout(() => el.remove(), 4500);
});

// ---------- Admin: orders table search ----------
const search = document.getElementById("search");
if (search) {
  search.addEventListener("input", () => {
    const q = search.value.toLowerCase();
    document.querySelectorAll("#ordersTable tbody tr").forEach((tr) => {
      tr.style.display = tr.innerText.toLowerCase().includes(q) ? "" : "none";
    });
  });
}

// ---------- Delivery: "Delivered" select panna confirm kekkum ----------
document.querySelectorAll(".status-form").forEach((form) => {
  form.addEventListener("submit", (e) => {
    const status = form.querySelector("select").value;
    const paid = form.querySelector("input[type=checkbox]").checked;
    if (status === "Delivered" && !paid &&
        !confirm("Payment receive pannala. Apdiye Delivered mark pannava?")) {
      e.preventDefault();
    }
  });
});

// ---------- Customer: order tracking (fetch API) ----------
const esc = (s) => String(s).replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const trackForm = document.getElementById("trackForm");
let trackTimer = null;

async function loadTracking(id) {
  const result = document.getElementById("trackResult");
  const error = document.getElementById("trackError");
  try {
    const res = await fetch(`/api/track/${id}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Something went wrong");

    error.classList.add("hidden");
    result.classList.remove("hidden");
    document.getElementById("tTitle").textContent =
      `Order #${data.id} — ${data.customer_name}`;

    const current = data.steps.indexOf(data.status);
    document.getElementById("timeline").innerHTML = data.steps
      .map((s, i) => {
        const cls = i < current ? "done" : i === current ? "current" : "";
        return `<li class="${cls}"><span class="dot"></span>${s}</li>`;
      })
      .join("");

    let info = `Amount: ₹${data.amount} · Last update: ${data.updated_at}`;
    if (data.boy_name && data.status !== "Pending") {
      info += `<br>Delivery by <b>${esc(data.boy_name)}</b> (📞 <a href="tel:${esc(data.boy_phone)}">${esc(data.boy_phone)}</a>)`;
    }
    document.getElementById("tInfo").innerHTML = info;
    return data.status;
  } catch (err) {
    result.classList.add("hidden");
    error.textContent = err.message;
    error.classList.remove("hidden");
    return null;
  }
}

if (trackForm) {
  trackForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = document.getElementById("orderId").value;
    clearInterval(trackTimer);
    const status = await loadTracking(id);
    // Deliver aagura varaikkum 15 sec ku oru vaati auto refresh
    if (status && status !== "Delivered") {
      trackTimer = setInterval(async () => {
        if ((await loadTracking(id)) === "Delivered") clearInterval(trackTimer);
      }, 15000);
    }
  });
}

// Order place pannadhum /track?id=12 ku varum - auto-ah track aagum
if (trackForm) {
  const id = new URLSearchParams(location.search).get("id");
  if (id) {
    document.getElementById("orderId").value = id;
    trackForm.requestSubmit();
  }
}

// ---------- Customer: Menu + Cart ----------
const cart = {}; // { itemId: { name, price, qty } }
const menuItems = document.querySelectorAll(".menu-item");

function renderCart() {
  const list = document.getElementById("cartList");
  const ids = Object.keys(cart);
  let total = 0, count = 0;

  list.innerHTML = ids.length
    ? ids.map((id) => {
        const c = cart[id];
        total += c.price * c.qty;
        count += c.qty;
        return `<li><span>${c.qty} × ${esc(c.name)}</span><b>₹${c.price * c.qty}</b></li>`;
      }).join("")
    : '<li class="muted">Cart empty-ah irukku</li>';

  document.getElementById("cartTotal").textContent = `₹${total}`;
  document.getElementById("placeBtn").disabled = !ids.length;

  const bar = document.getElementById("cartBar");
  bar.classList.toggle("hidden", !ids.length);
  document.getElementById("cartBarCount").textContent = `${count} item${count > 1 ? "s" : ""}`;
  document.getElementById("cartBarTotal").textContent = `₹${total}`;

  // Menu card la ADD button / − qty + stepper switch
  menuItems.forEach((el) => {
    const c = cart[el.dataset.id];
    el.querySelector(".add-btn").classList.toggle("hidden", !!c);
    el.querySelector(".stepper").classList.toggle("hidden", !c);
    el.querySelector(".qty").textContent = c ? c.qty : 0;
  });
}

function changeQty(el, delta) {
  const id = el.dataset.id;
  const c = cart[id] || { name: el.dataset.name, price: +el.dataset.price, qty: 0 };
  c.qty = Math.min(20, c.qty + delta);
  if (c.qty <= 0) delete cart[id];
  else cart[id] = c;
  renderCart();
}

menuItems.forEach((el) => {
  el.querySelector(".add-btn").onclick = () => changeQty(el, 1);
  el.querySelector(".plus").onclick = () => changeQty(el, 1);
  el.querySelector(".minus").onclick = () => changeQty(el, -1);
});

const checkoutForm = document.getElementById("checkoutForm");
if (checkoutForm) {
  checkoutForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const btn = document.getElementById("placeBtn");
    const err = document.getElementById("orderError");
    const fd = new FormData(checkoutForm);
    btn.disabled = true;
    btn.textContent = "Placing...";
    try {
      const res = await fetch("/api/order", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          customer_name: fd.get("customer_name"),
          phone: fd.get("phone"),
          address: fd.get("address"),
          items: Object.keys(cart).map((id) => ({ id: +id, qty: cart[id].qty })),
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || "Order failed");
      alert(`Order placed! 🎉\nUnga Order ID: #${data.order_id}\nIndha ID vechu track pannalam.`);
      location.href = `/track?id=${data.order_id}`;
    } catch (ex) {
      err.textContent = ex.message;
      err.classList.remove("hidden");
      btn.disabled = false;
      btn.textContent = "Place Order";
    }
  });
}
