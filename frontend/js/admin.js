const who = document.querySelector("#who");
const errorBox = document.querySelector("#admin-error");
const dashboard = document.querySelector("#dashboard");

function when(value) {
  return new Date(value).toLocaleString();
}

function textCell(value) {
  const td = document.createElement("td");
  td.textContent = value ?? "—";
  return td;
}

function fill(table, rows, cells) {
  table.innerHTML = "";
  for (const row of rows) {
    const tr = document.createElement("tr");
    for (const value of cells(row)) {
      const td = document.createElement("td");
      td.textContent = value ?? "—";
      tr.appendChild(td);
    }
    table.appendChild(tr);
  }
}

document.querySelector("#logout").addEventListener("click", async () => {
  await api("/api/v1/auth/logout", { method: "POST" });
  window.location.href = "index.html";
});

async function boot() {
  let me;
  try {
    me = await api("/api/v1/users/me");
  } catch {
    window.location.href = "index.html";
    return;
  }
  who.textContent = me.user.email;
  try {
    const [users, stats] = await Promise.all([
      api("/api/v1/admin/users"),
      api("/api/v1/admin/stats"),
    ]);
    dashboard.hidden = false;
    document.querySelector("#total-users").textContent = stats.totals.users;
    document.querySelector("#total-plans").textContent = stats.totals.plans;
    document.querySelector("#total-requests").textContent = stats.totals.requests;
    const userRows = document.querySelector("#user-rows");
    userRows.innerHTML = "";
    for (const user of users.users) {
      const tr = document.createElement("tr");
      const name = document.createElement("td");
      name.textContent = user.name || user.email.split("@")[0];
      const email = document.createElement("td");
      email.textContent = user.email;
      for (const cell of [
        name,
        email,
        textCell(user.request_count),
      ]) {
        tr.appendChild(cell);
      }
      userRows.appendChild(tr);
    }
    fill(document.querySelector("#endpoint-rows"), stats.by_endpoint, (row) => [
      row.method,
      row.endpoint,
      String(row.count),
    ]);
    fill(document.querySelector("#recent-rows"), stats.recent, (row) => [
      when(row.created_at),
      row.email || messages.anonymous,
      `${row.method} ${row.endpoint}`,
      String(row.status_code),
    ]);
  } catch (error) {
    dashboard.hidden = true;
    errorBox.textContent = `${error.status || ""} ${error.message}`.trim();
  }
}

boot();
