// Copyright (c) 2026 Selim Birincioğlu. MIT License.
// OPERIX web arayüzü — masaüstü programın aynısı (sol menü, üst çubuk, uyarı bantları, sayfalar).
// Core: the desktop widgets as web components (button, segmented, card, KPI card, table, dialog), shell and router.
// Data is always written with textContent (never innerHTML): no script can come in through task titles etc.
"use strict";

// ---------------------------------------------------------------- texts (Turkish source; English from the app)
const L = {
  toList: "Listeye dön",
  connecting: "Sunucuya bağlanılıyor…", retry: "Tekrar dene", pageUnavailable: "Sayfa yüklenemedi",
  loginWorking: "Giriş yapılıyor…", showPassword: "Parolayı göster", hidePassword: "Parolayı gizle", showShort: "Göster", hideShort: "Gizle",
  skipNavigation: "İçeriğe geç", closeMenu: "Menüyü kapat",
  shortcuts: "Klavye kısayolları", refresh: "Yenile",
  app: "OPERIX", user: "Kullanıcı adı", pass: "Parola", signIn: "Giriş yap", signOut: "Çıkış",
  changePass: "Parolamı değiştir", oldPass: "Mevcut parola", newPass: "Yeni parola", confirmPass: "Yeni parola (tekrar)",
  passMismatch: "Yeni parolalar eşleşmiyor", passChanged: "Parola değiştirildi",
  signInHint: "Masaüstü uygulamadaki kullanıcı adı ve parolanız. Web izni Kullanıcılar ekranından verilir.",
  certHelp: "Tarayıcı 'bağlantı gizli değil' mi diyor? Bu cihaza sertifikayı kurun",
  takeoverQ: "Diğer oturum kapatılıp buradan girilsin mi? (Oradaki kaydedilmemiş işlem kaybolur.)",
  takeoverOk: "Kapat ve gir",
  searchPh: "Ara: menü, iş, kişi…", collapse: "Menüyü daralt", expand: "Menüyü genişlet",
  themeDark: "Koyu tema", themeLight: "Açık tema", notes: "Bildirimler", noNotes: "Yeni bildirim yok",
  lateTop: "Gecikme:", lateTopT: "iş termini geçti", lateMine: "tanesi size atanmış", waitTop: "Onay:",
  waitTopT: "tamamlanan iş onayınızı bekliyor", lateBtn: "Geciken işler", waitBtn: "Onay bekleyenler",
  readAll: "Tümünü okundu say", help: "Bu sayfa nasıl kullanılır?",
  close: "Kapat", ok: "Tamam", cancel: "Vazgeç", sure: "Emin misiniz?", save: "Kaydet", loading: "Yükleniyor…",
  noResults: "Sonuç yok", conn: "Bağlantı hatası — sunucuya ulaşılamıyor", pages: "Sayfalar", tasksK: "İş",
  total: "Toplam", rows: "satır", records: "kayıt", edit: "Düzenle",
};
let TR = {}, LANG = "tr";
// Live sync: the open page registers how to reload its data (live(fn)); every 5 s the data version is checked and,
// when something was saved elsewhere (desktop, another browser), the shell and that page are refreshed.
let LIVE = null, SEEN = null;
function live(fn) { LIVE = fn; }
// The user is in the middle of something: a dialog or typing in a field — a redraw now would lose it.
const busy = () => !!document.querySelector(".dlg") ||
  (document.activeElement && document.activeElement.matches("#app input, #app textarea, #app select"));
async function checkVersion() {
  if (document.hidden || !ME) return;
  try {
    const r = await api("version");
    if (SEEN !== null && r.v !== SEEN) {
      if (busy()) return;                          // not now: SEEN stays, so it is done on a later check
      refreshShell();
      if (typeof LIVE === "function") {
        const y = $("app").scrollTop;
        await LIVE();
        requestAnimationFrame(() => { $("app").scrollTop = y; });   // the page stays where it was (#app scrolls, not the window)
      }
    }
    SEEN = r.v;
  } catch (e) { /* offline for a moment: try again next time */ }
}
const t = k => TR[L[k]] || L[k] || k;          // UI text by key
const tr = s => (s && TR[s]) || s;             // a Turkish data word (status, priority, category…)

// ---------------------------------------------------------------- helpers
function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "class") el.className = v;
    else if (k === "text") el.textContent = v;
    else if (k === "value") el.value = v;
    else if (k === "style") el.style.cssText = v;   // CSSOM (the CSP blocks style attributes, not CSSOM)
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const c of kids.flat(3)) if (c !== null && c !== undefined && c !== false)
    el.append(c instanceof Node ? c : document.createTextNode(String(c)));
  return el;
}
const put = (el, ...kids) => el.replaceChildren(...h("div", {}, ...kids).childNodes);   // like replaceChildren, but null prints nothing
const narrow = () => matchMedia("(max-width: 900px)").matches;        // phone / tablet: the columns are stacked
// Stacked columns: the detail of a tapped row is below the whole list, out of sight — go there, with a way back.
function reveal(detail, list) {
  if (!detail?.isConnected || !narrow()) return;
  let back = detail.previousElementSibling;
  if (!back?.classList.contains("to-list")) {
    back = btn(t("toList"), "chevrons-left", "to-list", () => (list.querySelector("tr.sel") || list).scrollIntoView({ block: "center" }));
    detail.before(back);
  }
  back.scrollIntoView({ block: "start" });
}
function ic(name, cls) {                         // the desktop's line icons (ui/icons.PATHS via meta.js)
  const s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("class", "i " + (cls || ""));
  const tmp = new DOMParser().parseFromString(`<svg xmlns="http://www.w3.org/2000/svg">${META.icons[name] || ""}</svg>`, "image/svg+xml");
  for (const n of [...tmp.documentElement.childNodes]) s.append(document.importNode(n, true));
  return s;
}
const $ = id => document.getElementById(id);
const loc = () => (LANG === "tr" ? "tr-TR" : "en-GB");
const fmt = n => Number(n || 0).toLocaleString(loc(), { maximumFractionDigits: 3 });
const dt = s => s ? new Date(s).toLocaleString(loc(), { day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit" }) : "—";
const dts = s => s ? new Date(s).toLocaleString(loc(), { day: "2-digit", month: "2-digit", year: "2-digit", hour: "2-digit", minute: "2-digit" }) : "—";
const day = s => s ? new Date(/^\d{4}-\d{2}-\d{2}$/.test(s) ? s + "T00:00:00" : s).toLocaleDateString(loc()) : "—";
const iso = d => new Date(d.getTime() - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10);
const u = x => tr(x);
function debounce(fn, ms = 250) { let tm; return (...a) => { clearTimeout(tm); tm = setTimeout(() => fn(...a), ms); }; }
const isObj = c => c !== null && typeof c === "object" && !(c instanceof Node);

async function api(path, data) {
  const owner = ME;
  const opt = data === undefined ? { credentials: "same-origin" } : {
    method: "POST", credentials: "same-origin", headers: { "Content-Type": "application/json", "X-OPERIX": "1" }, body: JSON.stringify(data) };
  const controller = data === undefined || path === "i18n" ? new AbortController() : null;
  const timeout = controller ? setTimeout(() => controller.abort(), 15000) : null;
  if (controller) opt.signal = controller.signal;
  let r, j;
  try {
    r = await fetch("/api/" + path, opt);
    j = await r.json();
  } catch (e) { throw new Error(t("conn")); }
  finally { if (timeout !== null) clearTimeout(timeout); }
  if (r.status === 401 && path !== "login" && ME === owner && owner) {
    ME = null;
    showLogin(j.error);
  }
  if (!r.ok) throw Object.assign(new Error(j.error || r.statusText), { status: r.status });
  return j;
}
const rd = (name, params = {}) => api("r/" + name + "?" + new URLSearchParams(Object.entries(params).filter(([, v]) => v !== undefined && v !== null)));
async function act(name, data) {
  const r = await api("w/" + name, data || {});
  if (r && r.text) toast(r.text, "ok");
  refreshShell();
  return r;
}
const can = p => !!(ME && ME.can && ME.can[p]);
function toast(text, kind) {
  const el = $("toast");
  el.textContent = text; el.className = "toast " + (kind || ""); el.hidden = false;
  clearTimeout(toast.tm); toast.tm = setTimeout(() => (el.hidden = true), kind === "err" ? 9000 : 4500);
}
const fail = e => toast(e && e.message ? e.message : String(e), "err");
function msg(kind, text, ...extra) { return h("div", { class: "msg " + kind, role: kind === "err" ? "alert" : null }, text, ...extra); }

function loadingState(text = t("loading")) {
  return h("div", { class: "page-feedback", role: "status" }, h("span", { class: "loader", "aria-hidden": "true" }), text);
}
function retryState(title, detail, retry) {
  return h("div", { class: "page-feedback fail", role: "alert" },
    h("b", { text: title }), h("p", { text: detail }), btn(t("retry"), "refresh", "primary", retry));
}

// ---------------------------------------------------------------- desktop widgets
function btn(text, icon, variant, onclick, tip) {
  return h("button", { class: "btn " + (variant || "") + (text ? "" : " icon"), type: "button", title: tip, onclick }, icon ? ic(icon) : null, text || null);
}
function linkBtn(text, icon, href, variant) { return h("a", { class: "btn " + (variant || ""), href }, icon ? ic(icon) : null, text); }
function seg(options, current, onChange, group) {       // Segmented (separate rounded buttons, like the desktop)
  const box = h("div", { class: "seg" + (group ? " group" : "") });
  box.value = current;
  const mark = () => [...box.children].forEach((item, index) => {
    const active = options[index][0] === box.value;
    item.classList.toggle("on", active);
    item.setAttribute("aria-pressed", String(active));
  });
  const draw = () => {
    box.replaceChildren(...options.map(([v, label]) => h("button", { type: "button", text: label,
      onclick: () => { box.value = v; mark(); onChange?.(v); } })));
    mark();
  };
  box.redraw = opts => { if (opts) options = opts; draw(); };
  draw();
  return box;
}
function card(title, sub, actions, ...body) {
  return h("div", { class: "card" }, title || sub || (actions && actions.length) ? h("div", { class: "hd" },
    h("div", { class: "tt" }, title ? h("b", { text: title }) : null, sub ? h("div", { class: "sub", text: sub }) : null),
    ...(actions || [])) : null, ...body);
}
function kpi(title, icon, tone) {                       // KpiCard: title, icon bubble, value, sub line
  const v = h("div", { class: "v", text: "—" }), s = h("div", { class: "s" });
  const el = h("div", { class: "kpi" }, h("div", { class: "kh" }, h("div", { class: "l", text: title }),
    h("span", { class: "bub " + (tone || "primary") }, ic(icon))), v, s);
  el.set = (value, sub, subTone) => { v.textContent = value; s.textContent = sub || ""; s.className = "s" + (subTone ? " tone-" + subTone : ""); };
  return el;
}
function inp(type, value, attrs = {}) { return h("input", { type, value: value ?? "", ...attrs }); }
function sel(options, value, attrs = {}) {
  const e = h("select", attrs, options.map(o => { const [v, l] = Array.isArray(o) ? o : [o, o]; return h("option", { value: v, text: l }); }));
  if (value !== undefined && value !== null) e.value = String(value);
  return e;
}
function srch(ph, oninput) {
  const i = inp("search", "", { placeholder: ph || "" });
  if (oninput) i.addEventListener("input", debounce(() => oninput(i.value)));
  const box = h("div", { class: "srch" }, ic("search"), i);
  box.input = i;
  return box;
}
function chk(checked, label) {
  const c = inp("checkbox"); c.checked = !!checked;
  if (!label) return c;
  const l = h("label", { class: "bar" }, c, label); l.input = c; return l;
}
let nextFieldId = 0;
function form(rows) {                                    // QFormLayout: label | field
  return h("div", { class: "form" }, rows.filter(Boolean).flatMap(([label, field]) => {
    if (label === null) return [h("div", { class: "full" }, field)];
    const selector = "input,select,textarea";
    const control = field instanceof Element && (field.matches(selector) ? field : field.querySelector(selector));
    if (control && !control.id) control.id = "field-" + ++nextFieldId;
    return [h("label", { text: label, for: control?.id }), field];
  }));
}

// Table (QTableWidget look): sortable headers, single / multi selection, double-click to open, footer row.
// cols: [{t, n (number, right), c (center), b (bold), wrap}]; rows: [{cells: [text | {t, v, node, cls}], key, cls}]
// opts.detail: () => the element that shows the selected row (scrolled to on a phone)
function table(cols, rows, opts = {}) {
  const tb = h("tbody"), wrap = h("div", { class: "tbl" + (opts.cap ? " cap" : "") });
  let sortCol = opts.sort ?? -1, asc = !opts.desc, selected = new Set();
  const val = c => isObj(c) ? (c.v ?? c.t) : c;
  const sorted = () => sortCol < 0 ? rows : [...rows].sort((a, b) => {
    const x = val(a.cells[sortCol]), y = val(b.cells[sortCol]);
    const r = (typeof x === "number" && typeof y === "number") ? x - y : String(x ?? "").localeCompare(String(y ?? ""), LANG, { numeric: true });
    return asc ? r : -r;
  });
  const api_ = {};
  const rowKeys = new WeakMap();
  const draw = () => {
    if (!rows.length) { tb.replaceChildren(h("tr", {}, h("td", { colspan: cols.length, class: "empty", text: opts.empty || t("noResults") }))); return; }
    tb.replaceChildren(...sorted().map(r => {
      const row = h("tr", { class: [r.cls, selected.has(r.key) ? "sel" : "", opts.onOpen || opts.select ? "click" : ""].filter(Boolean).join(" ") },
        r.cells.map((c, i) => {
          const o = isObj(c) ? c : { t: c }, col = cols[i] || {};
          return h("td", { class: [col.n ? "n" : "", col.c ? "c" : "", col.b ? "b" : "", col.wrap ? "wrap" : "", o.cls].filter(Boolean).join(" "), title: o.tip,
            "data-label": col.t || "" },                    // phone: the row is a card, each cell "label  value"
            o.node || (o.t === "" || o.t === null || o.t === undefined ? "—" : String(o.t)));
        }));
      rowKeys.set(row, r.key);
      if (opts.onOpen || opts.select) {
        row.tabIndex = 0;
        row.addEventListener("keydown", e => {
          if (e.target !== row) return;
          if (e.key === "Enter" && opts.onOpen) { e.preventDefault(); opts.onOpen(r.key); }
          else if (e.key === " ") { e.preventDefault(); row.click(); }
          else if (e.key === "ArrowDown" || e.key === "ArrowUp") {
            e.preventDefault(); (e.key === "ArrowDown" ? row.nextElementSibling : row.previousElementSibling)?.focus();
          }
        });
      }
      row.addEventListener("click", e => {
        if (!opts.select || e.target.closest("button,a,input,select")) return;
        if (opts.select === "multi" && (e.ctrlKey || e.metaKey || matchMedia("(pointer: coarse)").matches)) { if (selected.has(r.key)) selected.delete(r.key); else selected.add(r.key); }
        else if (opts.select === "multi" && e.shiftKey && selected.size) {
          const list = sorted().map(x => x.key), last = [...selected].pop(), a = list.indexOf(last), b = list.indexOf(r.key);
          list.slice(Math.min(a, b), Math.max(a, b) + 1).forEach(k => selected.add(k));
        } else selected = new Set([r.key]);
        for (const tr of tb.rows) tr.classList.toggle("sel", selected.has(rowKeys.get(tr)));
        const shown = opts.onSelect?.(api_.selected());
        if (opts.detail && selected.size) Promise.resolve(shown).then(() => reveal(opts.detail(), wrap));
      });
      if (opts.onOpen) row.addEventListener("dblclick", () => opts.onOpen(r.key));
      return row;
    }));
  };
  const ths = cols.map((c, i) => {
    const sort = () => { asc = sortCol === i ? !asc : true; sortCol = i; mark(); draw(); };
    return h("th", { text: c.t, scope: "col", tabindex: c.t ? 0 : null, onclick: sort, onkeydown: e => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); sort(); }
    } });
  });
  const mark = () => ths.forEach((x, j) => {
    x.classList.toggle("sorted", j === sortCol); x.classList.toggle("desc", j === sortCol && !asc);
    if (j === sortCol) x.setAttribute("aria-sort", asc ? "ascending" : "descending");
    else x.removeAttribute("aria-sort");
  });
  mark();
  const foot = opts.foot ? h("tfoot", {}, h("tr", {}, opts.foot.map((c, i) => h("td", { class: cols[i] && cols[i].n ? "n" : "", text: c ?? "", "data-label": (cols[i] && cols[i].t) || "" })))) : null;
  wrap.append(h("table", {}, h("thead", {}, h("tr", {}, ths)), tb, foot));
  Object.assign(api_, {
    el: wrap,
    selected: () => [...selected],
    selectedRows: () => rows.filter(r => selected.has(r.key)),
    sync: () => opts.onSelect?.(api_.selected()),        // after setRows(rows, true): buttons follow what is still selected
    setRows: (nr, keep) => { rows = nr; selected = keep ? new Set([...selected].filter(k => rows.some(r => r.key === k))) : new Set(); draw(); },
    selectAll: on => { selected = on ? new Set(rows.map(r => r.key)) : new Set(); draw(); if (opts.onSelect) opts.onSelect(api_.selected()); },
    select: (key, fire) => { selected = new Set([key]); draw(); if (fire && opts.onSelect) opts.onSelect(api_.selected()); },
  });
  draw();
  return api_;
}
function dialog(title, body, buttons, wide) {           // QDialog: title, body, buttons on the right
  const previous = document.activeElement;
  const box = h("div", { class: "dlg", role: "dialog", "aria-modal": "true", "aria-label": title });
  let pending = false;
  const close = () => {
    if (!box.isConnected) return;
    box.remove();
    box.dispatchEvent(new Event("close"));
    if (previous?.isConnected) previous.focus();
  };
  const cancel = () => { if (!pending) close(); };
  const closeButton = btn(t("close"), null, "", cancel);
  const feedback = h("div", { class: "dialog-feedback" });
  box.addEventListener("dismiss", close);
  box.append(h("div", { class: "box" + (wide ? " wide" : "") }, h("h2", { text: title }), body, feedback,
    h("div", { class: "bar dlg-actions" }, h("span", { class: "grow" }), closeButton,
      ...(buttons || []).map(b => btn(b.text, b.icon, b.cls ?? "primary", async e => {
        if (pending) return;
        pending = true;
        feedback.replaceChildren();
        const button = e.currentTarget;
        button.disabled = closeButton.disabled = true;
        try { if ((await b.onclick?.()) !== false) close(); }
        catch (error) {
          feedback.replaceChildren(msg("err", error.message));
          feedback.scrollIntoView({ block: "nearest" });
        }
        finally {
          pending = false;
          button.disabled = closeButton.disabled = false;
          if (button.isConnected && document.activeElement === document.body) button.focus();
        }
      })))));
  box.addEventListener("mousedown", e => { if (e.target === box) cancel(); });
  box.addEventListener("keydown", e => {
    if (e.key === "Escape") { e.preventDefault(); cancel(); }
    if (e.key !== "Tab") return;
    const controls = [...box.querySelectorAll("button,input,select,textarea,a[href],[tabindex='0']")].filter(el => !el.disabled && el.getClientRects().length);
    const edge = e.shiftKey ? controls[0] : controls.at(-1);
    if (document.activeElement === edge) { e.preventDefault(); (e.shiftKey ? controls.at(-1) : controls[0])?.focus(); }
  });
  document.body.append(box);
  (box.querySelector("input:not([disabled]),select,textarea") || box.querySelector("button"))?.focus();
  return { close, box };
}
function ask(text, okText) {
  return new Promise(res => {
    const d = dialog(t("sure"), h("p", { text }), [{ text: okText || t("ok"), onclick: () => res(true) }]);
    d.box.addEventListener("close", () => res(false), { once: true });
  });
}
function info(title, body) { return dialog(title, body, []); }

// ---------------------------------------------------------------- shell + router
let ME = null, SHELL = null;
const ROUTES = {};
const ALIAS = { task: "tasks", report: "reports" };
function go(hash) { if (location.hash === hash) render(); else location.hash = hash; }
window.addEventListener("hashchange", () => render());
let CUR = "";
function render() {
  if (!ME) return showLogin();
  const home = ME.home || "home";
  const [, page = home, ...rest] = (location.hash || "#/" + home).split("/");
  $("alerts").hidden = page !== "dashboard";            // the banners belong to the dashboard
  const key = ALIAS[page] || page;
  if ((ME.hosted || {})[key]) { location.replace(ME.hosted[key]); return; }   // a page inside another page (old links)
  const allowed = (ME.nav || []).map(n => n.key);
  const k = allowed.includes(key) ? key : home;
  document.querySelectorAll("nav a").forEach(a => {
    a.classList.toggle("on", a.dataset.key === k);
    if (a.dataset.key === k) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
  });
  const m = META.pages[k] || {}, nav = ME.nav.find(n => n.key === k) || {};
  $("crumb-group").textContent = nav.group || ""; $("title").textContent = nav.title || tr(m.menu) || "";
  setDrawer(false);
  document.querySelectorAll(".dlg").forEach(x => x.dispatchEvent(new Event("dismiss")));
  document.querySelectorAll(".pop").forEach(x => x.remove());
  LIVE = null;                                       // the new page registers its own reload
  const root = $("app").cloneNode(false); $("app").replaceWith(root); CUR = k;
  root.setAttribute("aria-busy", "true");
  const indicator = loadingState();
  root.append(indicator);
  const view = allowed.includes(key) ? ROUTES[page] || ROUTES[k] : ROUTES[home];
  return Promise.resolve().then(() => view(root, ...(allowed.includes(key) ? rest.map(decodeURIComponent) : [])))
    .catch(error => {
      if (root.isConnected) root.replaceChildren(retryState(t("pageUnavailable"), error.message, render));
    }).finally(() => { indicator.remove(); root.removeAttribute("aria-busy"); });
}
// Page header: title + subtitle (the desktop Page's own) + (i) help + actions on the right
function header(root, key, actions, title, subtitle) {
  const m = META.pages[key] || {};
  const help = m.help && m.help.length ? btn("", "info", "ghost", () => info(tr(m.title),
    h("div", {}, m.help.map(([a, b]) => h("p", {}, h("b", { text: tr(a) + ": " }), tr(b)))))) : null;
  if (help) { help.title = t("help"); help.classList.add("help"); }
  const el = h("div", { class: "ph" }, h("div", { class: "tt" }, h("h1", { text: title || tr(m.title) }),
    h("div", { class: "sub", text: subtitle ?? tr(m.subtitle) })), h("div", { class: "acts" }, help, ...(actions || []).filter(Boolean)));
  root.append(el);
  return el;
}
function buildShell() {
  $("side").hidden = false; $("top").hidden = false;
  $("brand").textContent = t("app"); document.title = t("app");
  $("company").textContent = ME.company || "";
  $("who-name").textContent = ME.full_name; $("who-role").textContent = ME.role_label;
  $("avatar").textContent = (ME.full_name || "?").split(/\s+/).map(x => x[0]).join("").slice(0, 2).toUpperCase();
  $("gsearch").placeholder = t("searchPh");
  $("gsearch").setAttribute("aria-label", t("searchPh"));
  $("search-open").replaceChildren(ic("search"));
  $("search-open").setAttribute("aria-label", t("searchPh"));
  $("today").textContent = new Date().toLocaleDateString(loc(), { day: "numeric", month: "long", year: "numeric", weekday: "long" });
  const nav = $("nav"); nav.replaceChildren();
  let grp = "";
  for (const n of ME.nav) {
    if (n.group !== grp) { grp = n.group; nav.append(h("div", { class: "sec", text: grp })); }
    const m = META.pages[n.key] || {};
    nav.append(h("a", { href: "#/" + n.key, "data-key": n.key, title: n.title }, ic(m.icon || "box"), h("span", { class: "lbl", text: n.title }),
      h("span", { class: "badge", hidden: true, "data-badge": n.key })));
  }
  let mini = false;
  try { mini = localStorage.getItem("operix-mini") === "1"; } catch (e) { /* private mode */ }
  setMini(mini);
  refreshShell();
  clearInterval(buildShell.tm); buildShell.tm = setInterval(refreshShell, 60000);
  clearInterval(buildShell.vt); buildShell.vt = setInterval(checkVersion, 5000);
}
function setMini(on) {
  $("side").classList.toggle("mini", on);
  $("collapse").replaceChildren(ic(on ? "chevrons-right" : "chevrons-left"), h("span", { class: "lbl", text: t(on ? "expand" : "collapse") }));
  try { localStorage.setItem("operix-mini", on ? "1" : "0"); } catch (e) { /* private mode */ }
}
const hideKey = k => { try { return localStorage.getItem("operix-hide-" + k); } catch (e) { return null; } };
async function refreshShell() {
  if (!ME) return;
  const owner = ME;
  let current;
  try { current = await rd("shell"); } catch (e) { return; }
  if (ME !== owner) return;
  SHELL = current;
  announce(SHELL.notifications || []);
  for (const [k, n] of Object.entries(SHELL.badges)) {
    const b = document.querySelector(`[data-badge="${k}"]`);
    if (b) {
      b.textContent = n > 999 ? "999+" : n;
      b.title = String(n);
      b.setAttribute("aria-label", `${n} ${t("records")}`);
      b.hidden = !n;
    }
  }
  const n = SHELL.unread;
  $("bell").replaceChildren(...[ic("bell"), n ? h("span", { class: "dot", text: n > 99 ? "99+" : n }) : null].filter(Boolean));
  const al = $("alerts"); al.replaceChildren();
  if (SHELL.overdue)
    al.append(h("div", { class: "alert danger" }, h("span", { class: "t" }, h("b", { text: "⛔ " + t("lateTop") + " " }),
      h("b", { text: SHELL.overdue }), " " + t("lateTopT") + (SHELL.overdue_mine ? ` · ${SHELL.overdue_mine} ${t("lateMine")}` : "")),
      linkBtn(t("lateBtn"), "alert", "#/tasks/overdue")));
  if (SHELL.waiting)
    al.append(h("div", { class: "alert warning" }, h("span", { class: "t" }, h("b", { text: "✔ " + t("waitTop") + " " }),
      h("b", { text: SHELL.waiting }), " " + t("waitTopT")), linkBtn(t("waitBtn"), "check", "#/tasks/waiting")));
}

// New notifications since the last look: a card at the bottom right (and a Windows notification when the user allowed
// it in Panelim and the tab is in the background). The first look after signing in only remembers what is there.
let NOTE_SEEN = null;
function announce(items) {
  const fresh = NOTE_SEEN === null ? [] : items.filter(x => !NOTE_SEEN.has(x.id));
  NOTE_SEEN = new Set([...(NOTE_SEEN || []), ...items.map(x => x.id)]);
  for (const x of fresh.slice(0, 3).reverse()) {
    const box = $("ncards") || document.body.appendChild(h("div", { id: "ncards", class: "ncards", "aria-live": "polite" }));
    const open = async () => {
      el.remove();
      try { await act("notifications_read", { ids: [x.id] }); } catch (e) { /* opened anyway */ }
      refreshShell();
      if (x.task_id && typeof taskCard === "function") taskCard(x.task_id);
    };
    const el = h("div", { class: "ncard " + (x.kind || "").toLowerCase() },
      h("div", { class: "main" }, h("b", { text: tr(x.title) }), h("div", { text: tr(x.text) })),
      x.task_id ? h("button", { type: "button", class: "btn primary", text: t("openTask"), onclick: open }) : null,
      h("button", { type: "button", class: "btn ghost icon", title: t("close"), onclick: () => el.remove() }, ic("x")));
    box.append(el);
    setTimeout(() => el.remove(), 20000);
    if ("Notification" in window && Notification.permission === "granted" && document.hidden) {
      try {
        const n = new Notification(tr(x.title), { body: tr(x.text), tag: "operix-" + x.id, icon: "/icon.svg" });
        n.onclick = () => { window.focus(); n.close(); open(); };
      } catch (e) { /* not available here */ }
    }
  }
}

function popup(anchor, ...items) {
  document.querySelectorAll(".pop").forEach(p => p.remove());
  const r = anchor.getBoundingClientRect();
  const p = h("div", { class: "pop" }, ...items);
  document.body.append(p);
  p.style.top = Math.max(8, Math.min(window.innerHeight - p.offsetHeight - 8, r.bottom + 6)) + "px";
  p.style.left = Math.max(8, Math.min(window.innerWidth - p.offsetWidth - 8, r.right - p.offsetWidth)) + "px";
  setTimeout(() => document.addEventListener("mousedown", function off(e) { if (!p.contains(e.target)) { p.remove(); document.removeEventListener("mousedown", off); } }), 0);
  return p;
}
// theme: the desktop's light / dark palettes; remembered per browser, the device's setting by default
function applyTheme(name, accent = document.documentElement.dataset.accent || "mavi", remember = false) {
  if (!META.themes.some(([id]) => id === name)) name = "light";
  if (!META.accents.some(([id]) => id === accent)) accent = "mavi";
  const dark = name === "dark" || name === "vs_dark";
  document.documentElement.dataset.theme = name;
  document.documentElement.dataset.accent = accent;
  $("theme").replaceChildren(ic(dark ? "sun" : "moon"));
  $("theme").title = t(dark ? "themeLight" : "themeDark");
  if (remember) {
    try { localStorage.setItem("operix-theme", name); localStorage.setItem("operix-accent", accent); } catch (e) { /* private mode */ }
  }
  $("settings-theme")?.dispatchEvent(new Event("operix-theme-change"));
}
function initTheme() {
  let th = null, accent = null;
  try { th = localStorage.getItem("operix-theme"); accent = localStorage.getItem("operix-accent"); } catch (e) { /* ignore */ }
  applyTheme(th || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"), accent);
}
$("theme").addEventListener("click", () => {
  applyTheme(META.counterpart[document.documentElement.dataset.theme], undefined, true);
});
$("collapse").addEventListener("click", () => setMini(!$("side").classList.contains("mini")));
const mobileMenu = matchMedia("(max-width: 900px)");
function setDrawer(open, restore = false) {
  const active = open && mobileMenu.matches;
  $("side").classList.toggle("open", active);
  $("side").inert = mobileMenu.matches && !active;
  $("menu").setAttribute("aria-expanded", String(active));
  $("scrim").hidden = !active;
  $("app").closest(".main").inert = active;
  $("skip-nav").inert = active;
  if (active) $("menu-close").focus();
  else if (restore && mobileMenu.matches) $("menu").focus();
}
$("menu-close").replaceChildren(ic("x"));
$("menu").addEventListener("click", () => setDrawer(true));
$("menu-close").addEventListener("click", () => setDrawer(false, true));
$("scrim").addEventListener("click", () => setDrawer(false, true));
mobileMenu.addEventListener("change", () => setDrawer(false));
$("side").addEventListener("keydown", e => {
  if (e.key === "Escape" && $("side").classList.contains("open")) { e.preventDefault(); setDrawer(false, true); }
});
$("skip-nav").addEventListener("click", e => { e.preventDefault(); $("app").focus(); });
$("who-more").addEventListener("click", e => popup(e.currentTarget,
  h("div", { class: "note" }, h("b", { text: ME.full_name }), h("div", { class: "muted small", text: `${ME.username} · ${ME.role_label}` })),
  h("button", { type: "button", onclick: () => passwordDialog() }, ic("lock"), t("changePass")),
  h("a", { href: "/api/guide", target: "_blank", rel: "noopener" }, ic("list"), t("guideOpen")),
  h("button", { type: "button", onclick: () => $("theme").click() }, ic("moon"), t("themeDark") + " / " + t("themeLight")),
  h("button", { type: "button", onclick: async () => { await api("logout", {}).catch(() => {}); ME = null; showLogin(); } }, ic("logout"), t("signOut"))));
$("bell").addEventListener("click", e => {
  const items = SHELL ? SHELL.notifications : [];
  const tone = { OVERDUE: "danger", RETURNED: "warning", DUE_SOON: "warning", APPROVAL: "warning", CANCELLED: "warning", APPROVED: "success" };
  const p = popup(e.currentTarget, h("div", { class: "note bar" }, h("b", { class: "grow", text: t("notes") }),
    items.length ? h("button", { type: "button", class: "link", text: t("readAll"), onclick: async () => {
      p.remove(); try { await act("notifications_read", {}); } catch (err) { fail(err); } } }) : null),
    ...(items.length ? items.map(x => h("a", { href: "#/tasks/all", onclick: async ev => {
      ev.preventDefault(); p.remove();
      try { await act("notifications_read", { ids: [x.id] }); } catch (err) { /* opened anyway */ }
      if (x.task_id && typeof taskCard === "function") taskCard(x.task_id);
    } }, h("span", { class: "pill " + (tone[x.kind] || "primary"), text: tr(x.title) }), h("span", { text: x.text })))
      : [h("div", { class: "note muted", text: t("noNotes") })]));
});
// global search (desktop: Ctrl+K) — pages and products
(function () {
  const box = $("gsearch"), res = $("gres");
  const focusSearch = () => { $("top").classList.add("search-open"); box.focus(); };
  $("search-open").addEventListener("click", focusSearch);
  let items = [], idx = 0;
  const show = () => {
    res.hidden = !items.length;
    res.replaceChildren(...items.map((x, i) => h("a", { href: x.href, class: i === idx ? "sel" : "", onclick: ev => {
      res.hidden = true; box.value = "";
      if (x.task) { ev.preventDefault(); taskCard(x.task); } } },
      ic(x.icon), h("span", { text: x.text }), h("span", { class: "k", text: x.kind }))));
  };
  const fold = text => text.toLocaleLowerCase("tr").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ı/g, "i");
  const run = debounce(async input => {
    const owner = ME;
    if (!owner) return;
    const q = fold(input.trim());
    const commands = META.commands.filter(c => (!c.perm || can(c.perm)) && (owner.nav.some(n => n.key === c.page) || (owner.hosted || {})[c.page])
      && (q ? fold([c.title, tr(c.title), tr(c.desc), c.keywords || ""].join(" ")).includes(q) : c.quick))
      .map(c => ({ href: c.href, text: tr(c.title), icon: c.icon, kind: tr(META.pages[c.page].menu) }));
    const pages = owner.nav.filter(n => q && fold(n.title + " " + (META.pageWords[n.key] || "")).includes(q))
      .map(n => ({ href: "#/" + n.key, text: n.title, icon: (META.pages[n.key] || {}).icon || "box", kind: t("pages") }));
    let found = [];
    if (q.length >= 2) {
      const res_ = await rd("tasks", { view: "all", q: input.trim() }).catch(() => ({ rows: [] }));
      found = res_.rows.slice(0, 8).map(r => ({ task: r.id, href: "#/tasks/all", text: `#${r.id} · ${r.title}`, icon: "check-square", kind: tr(r.status_label) }));
    }
    if (ME !== owner || box.value !== input || document.activeElement !== box) return;
    items = [...found, ...commands, ...pages]; idx = 0; show();
  }, 200);
  box.addEventListener("input", () => run(box.value));
  box.addEventListener("focus", () => run(box.value));
  box.addEventListener("keydown", e => {
    if (e.key === "ArrowDown") { idx = Math.min(items.length - 1, idx + 1); show(); e.preventDefault(); }
    else if (e.key === "ArrowUp") { idx = Math.max(0, idx - 1); show(); e.preventDefault(); }
    else if (e.key === "Enter" && items[idx]) {
      const x = items[idx]; res.hidden = true; box.value = "";
      if (x.task) taskCard(x.task); else go(x.href);
    }
    else if (e.key === "Escape") { res.hidden = true; box.blur(); }
  });
  box.addEventListener("blur", () => setTimeout(() => {
    if (document.activeElement !== box) { res.hidden = true; $("top").classList.remove("search-open"); }
  }, 200));
  document.addEventListener("keydown", e => {
    if (!ME || document.querySelector(".dlg")) return;
    const mod = e.ctrlKey || e.metaKey, key = e.key.toLowerCase();
    if (mod && key === "k") { e.preventDefault(); focusSearch(); }
    else if (mod && /^[1-9]$/.test(key) && ME.nav[Number(key) - 1]) { e.preventDefault(); go("#/" + ME.nav[Number(key) - 1].key); }
    else if (mod && key === "b") { e.preventDefault(); $("collapse").click(); }
    else if (key === "f5") { e.preventDefault(); render(); }
    else if (key === "f1") { e.preventDefault(); info(t("shortcuts"), form([["Ctrl+K", t("searchPh")], ["Ctrl+B", t("collapse")], ["Ctrl+1…9", t("pages")], ["F5", t("refresh")]])); }
  });
})();

// ---------------------------------------------------------------- sign in
function showLogin(error) {
  clearInterval(buildShell.tm); SHELL = null;
  document.querySelectorAll(".dlg").forEach(x => x.dispatchEvent(new Event("dismiss")));
  document.querySelectorAll(".pop").forEach(el => el.remove());
  $("gres").hidden = true; $("gsearch").value = ""; setDrawer(false);
  $("side").hidden = true; $("top").hidden = true; $("alerts").replaceChildren();
  const root = $("app"); root.replaceChildren();
  const user = inp("text", "", { id: "login-user", autocomplete: "username", autocapitalize: "none", required: true });
  const pass = inp("password", "", { id: "login-pass", autocomplete: "current-password", required: true });
  const toggle = btn(t("showShort"), null, "ghost", () => {
    const shown = pass.type === "password";
    pass.type = shown ? "text" : "password";
    toggle.setAttribute("aria-pressed", String(shown));
    toggle.setAttribute("aria-label", t(shown ? "hidePassword" : "showPassword"));
    toggle.title = t(shown ? "hidePassword" : "showPassword");
    toggle.textContent = t(shown ? "hideShort" : "showShort");
  }, t("showPassword"));
  toggle.setAttribute("aria-label", t("showPassword"));
  toggle.setAttribute("aria-pressed", "false");
  const out = h("div");
  if (error) out.append(msg("err", error));
  root.append(h("form", { class: "card login", onsubmit: async e => {
    e.preventDefault(); out.replaceChildren();
    const submit = e.currentTarget.querySelector("button[type=submit]");
    if (submit.disabled) return;
    submit.disabled = true;
    submit.textContent = t("loginWorking");
    try {
      let result;
      try { result = await api("login", { username: user.value, password: pass.value }); }
      catch (err) {                                          // open on another platform: close that one and sign in here?
        if (err.status !== 409 || !(await ask(err.message + "\n\n" + t("takeoverQ"), t("takeoverOk")))) throw err;
        result = await api("login", { username: user.value, password: pass.value, takeover: true });
      }
      if (result.must_change) passwordDialog({ username: user.value, password: pass.value });
      else { ME = result; buildShell(); render(); }
    }
    catch (err) { out.replaceChildren(msg("err", err.message)); pass.select(); }
    finally { submit.disabled = false; submit.textContent = t("signIn"); }
  } }, h("div", { class: "brand" }, h("img", { class: "logo", src: "icon.svg", alt: "" }), h("div", {}, h("b", { text: t("app") }))),
    h("div", { class: "fld" }, h("label", { for: user.id, text: t("user") }), user),
    h("div", { class: "fld" }, h("label", { for: pass.id, text: t("pass") }), h("div", { class: "password-field" }, pass, toggle)), out,
    h("button", { class: "btn primary big", type: "submit", text: t("signIn") }), h("div", { class: "muted small", text: t("signInHint") }),
    h("a", { class: "small", href: "/ca", text: t("certHelp") })));
  setTimeout(() => { if (user.isConnected && !root.contains(document.activeElement)) user.focus(); }, 50);
}

function passwordDialog(login) {
  const old = inp("password", "", { autocomplete: "current-password" });
  const next = inp("password", "", { autocomplete: "new-password" });
  const repeat = inp("password", "", { autocomplete: "new-password" });
  const error = h("div", { role: "alert" });
  const field = (key, input) => h("label", { class: "fld" }, t(key), input);
  dialog(t("changePass"), h("div", { class: "col" }, login ? null : field("oldPass", old),
    field("newPass", next), field("confirmPass", repeat), error), [{ text: t("save"), onclick: async () => {
      try {
        if (next.value !== repeat.value || !next.value) throw new Error(t("passMismatch"));
        if (login) {
          ME = await api("login", { ...login, new_password: next.value });
          buildShell(); render();
        } else await api("password", { password: old.value, new_password: next.value });
        toast(t("passChanged"), "ok");
      } catch (e) { error.replaceChildren(msg("err", e.message)); return false; }
    } }]);
}
