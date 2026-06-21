/* Shared API helper for the Bus Ticketing frontend.
   Change API_BASE if the backend runs on a different host/port. */

const API_BASE = "http://127.0.0.1:8000";

const Auth = {
  getToken() {
    return localStorage.getItem("bts_token");
  },
  setSession(token, user) {
    localStorage.setItem("bts_token", token);
    localStorage.setItem("bts_user", JSON.stringify(user));
  },
  getUser() {
    const raw = localStorage.getItem("bts_user");
    return raw ? JSON.parse(raw) : null;
  },
  clear() {
    localStorage.removeItem("bts_token");
    localStorage.removeItem("bts_user");
  },
  requireLogin() {
    if (!this.getToken()) {
      window.location.href = "index.html";
    }
  },
};

async function api(path, { method = "GET", body = null, auth = true } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth && Auth.getToken()) {
    headers["Authorization"] = `Bearer ${Auth.getToken()}`;
  }

  const res = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : null,
  });

  let data = null;
  try {
    data = await res.json();
  } catch (e) {
    data = null;
  }

  if (!res.ok) {
    const message = (data && (data.detail || data.message)) || `Request failed (${res.status})`;
    throw new Error(typeof message === "string" ? message : JSON.stringify(message));
  }

  return data;
}

function showAlert(el, message, type = "error") {
  el.textContent = message;
  el.className = `alert show ${type}`;
}

function hideAlert(el) {
  el.className = "alert";
}

function renderNav(activePage) {
  const user = Auth.getUser();
  if (!user) return "";

  const links = [
    { href: "dashboard.html", label: "Dashboard" },
    { href: "schedules-view.html", label: "Search & Book" },
    { href: "history.html", label: "My Bookings" },
  ];

  if (user.role === "admin" || user.role === "staff") {
    links.push(
      { href: "buses.html", label: "Buses" },
      { href: "routes.html", label: "Routes" },
      { href: "schedules.html", label: "Schedules" },
      { href: "reports.html", label: "Reports" },
    );
  }

  const linkHtml = links
    .map(
      (l) =>
        `<a href="${l.href}" class="${activePage === l.href ? "active" : ""}">${l.label}</a>`
    )
    .join("");

  return `
    <div class="topbar">
      <div class="brand">🚌 ICT BD Bus <span class="tag">Services Ltd.</span></div>
      <div class="nav-links">
        ${linkHtml}
        <span class="role-badge">${user.full_name} · ${user.role}</span>
        <button class="logout-btn" id="logoutBtn">Logout</button>
      </div>
    </div>
  `;
}

async function doLogout() {
  try {
    await api("/api/auth/logout", { method: "POST" });
  } catch (e) {
    /* ignore — we clear the local session regardless */
  }
  Auth.clear();
  window.location.href = "index.html";
}

function mountNav(activePage) {
  document.getElementById("nav-mount").innerHTML = renderNav(activePage);
  const btn = document.getElementById("logoutBtn");
  if (btn) btn.addEventListener("click", doLogout);
}
