window.AveliaRunner = {
  async postJson(url, payload) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...payload, tz: window.AveliaStorage.getTz() })
    });
    return res.json();
  },
  async downloadPost(url, payload, filename) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...payload, tz: window.AveliaStorage.getTz() })
    });
    if (!res.ok) throw new Error("Gagal mengunduh file.");
    const blob = await res.blob();
    const urlObj = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = urlObj;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(urlObj);
  },
  async copyText(text) {
    if (!text) return false;
    await navigator.clipboard.writeText(text);
    return true;
  }
};
