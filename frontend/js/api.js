async function api(path, options = {}) {
  const loading = document.querySelector("#loading");
  if (loading) {
    loading.hidden = false;
    loading.textContent = messages.loading;
  }
  const headers = new Headers(options.headers || {});
  if (options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  let response;
  try {
    response = await fetch(`${window.APP_CONFIG.apiBase}${path}`, {
      ...options,
      headers,
      credentials: "include",
    });
  } catch (error) {
    if (loading) loading.hidden = true;
    throw new Error(messages.network);
  }
  const exhausted = response.headers.get("X-Free-Allowance-Exhausted") === "true";
  const banner = document.querySelector("#allowance");
  if (banner && exhausted) {
    banner.hidden = false;
    banner.textContent = messages.allowance;
  }
  const text = await response.text();
  let data = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      data = { error: text };
    }
  }
  if (loading) loading.hidden = true;
  if (!response.ok) {
    const error = new Error((data && data.error) || `${messages.failed} (${response.status})`);
    error.status = response.status;
    error.data = data;
    throw error;
  }
  if (data && data.user && data.user.free_allowance_exceeded && banner) {
    banner.hidden = false;
    banner.textContent = messages.allowance;
  }
  return data;
}
