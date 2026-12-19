window.AveliaStorage = {
  pushHistory(key, item) {
    const k = "avelia_hist_" + key;
    const list = JSON.parse(localStorage.getItem(k) || "[]");
    list.unshift({ ...item, at: new Date().toISOString() });
    localStorage.setItem(k, JSON.stringify(list.slice(0, 15)));
  },
  getHistory(key) {
    return JSON.parse(localStorage.getItem("avelia_hist_" + key) || "[]");
  },
  clearHistory(key) {
    localStorage.removeItem("avelia_hist_" + key);
  },
  getTz() {
    const saved = localStorage.getItem("avelia_tz");
    if (saved) return saved;
    const iana = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
    if (iana.includes("Jayapura")) return "WIT";
    if (iana.includes("Makassar")) return "WITA";
    return "WIB";
  },
  setTz(code) {
    localStorage.setItem("avelia_tz", code);
  }
};
