const localHost = location.hostname === "localhost" || location.hostname === "127.0.0.1";
window.APP_CONFIG = {
  apiBase: localHost
    ? "http://localhost:5001"
    : "https://rajansidhu-comp4537.duckdns.org/motionfighter",
};
