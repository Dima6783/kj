function api(path, options = {}) {
  const token = localStorage.getItem("token");
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  return fetch(path, { ...options, headers });
}

async function login(email, password) {
  const res = await fetch("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) throw new Error("invalid_credentials");
  const data = await res.json();
  localStorage.setItem("token", data.access_token);
  return data;
}

function logout() {
  localStorage.removeItem("token");
  showLogin();
}

async function loadMe() {
  const res = await api("/api/auth/me");
  if (!res.ok) throw new Error("unauthorized");
  return res.json();
}

function showLogin() {
  document.getElementById("login-screen").classList.remove("hidden");
  document.getElementById("dashboard-screen").classList.add("hidden");
}

function showDashboard() {
  document.getElementById("login-screen").classList.add("hidden");
  document.getElementById("dashboard-screen").classList.remove("hidden");
}

async function renderDashboard(user) {
  document.getElementById("welcome-name").textContent = user.full_name;
  document.getElementById("welcome-role").textContent = t(`role.${user.role}`);
  await setLang(user.preferred_lang);

  const coursesRes = await api("/api/courses");
  const listEl = document.getElementById("courses-list");
  listEl.innerHTML = "";
  if (coursesRes.ok) {
    const courses = await coursesRes.json();
    if (courses.length === 0) {
      listEl.innerHTML = `<tr><td colspan="3">-</td></tr>`;
    }
    for (const c of courses) {
      const tr = document.createElement("tr");
      tr.innerHTML = `<td>${c.name}</td><td>${c.teacher_id ?? "-"}</td><td>${c.class_group_id ?? "-"}</td>`;
      listEl.appendChild(tr);
    }
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  await initI18n();

  document.getElementById("login-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = document.getElementById("login-email").value;
    const password = document.getElementById("login-password").value;
    const errorEl = document.getElementById("login-error");
    errorEl.classList.add("hidden");
    try {
      await login(email, password);
      const user = await loadMe();
      showDashboard();
      await renderDashboard(user);
    } catch (err) {
      errorEl.textContent = t("auth.invalid_credentials");
      errorEl.classList.remove("hidden");
    }
  });

  document.getElementById("logout-btn").addEventListener("click", logout);

  document.getElementById("export-pdf-btn").addEventListener("click", () => {
    const token = localStorage.getItem("token");
    const studentId = document.getElementById("report-student-id").value || "1";
    window.open(`/api/reports/student/${studentId}/pdf?token=${token}`, "_blank");
  });

  const token = localStorage.getItem("token");
  if (token) {
    try {
      const user = await loadMe();
      showDashboard();
      await renderDashboard(user);
    } catch {
      showLogin();
    }
  } else {
    showLogin();
  }
});
