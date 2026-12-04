// Copyright (c) 2026 Selim Birincioğlu. MIT License.
// Report preview (/api/x/report?fmt=html): the print button. A file of its own: the page allows no inline script.
document.getElementById("print")?.addEventListener("click", () => window.print());
