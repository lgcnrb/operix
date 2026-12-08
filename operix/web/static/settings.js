// Copyright (c) 2026 Selim Birincioğlu. MIT License.
"use strict";

Object.assign(L, {
  excelOut: "Excel'e aktar",
  guideOpen: "Kullanım kılavuzunu aç", packagedBuild: "Windows paketi", devBuild: "Geliştirme sürümü",
  schemaVersion: "Veritabanı şeması", developerName: "Geliştirici", systemName: "İşletim sistemi",
  generalSettings: "Genel", rulesSettings: "İş kuralları ve güvenlik", dataSettings: "Veri ve yedek",
  notifySettings: "Bildirim ve arka plan", supportSettings: "Destek", aboutSettings: "Hakkında",
  myAccount: "Hesabım", myPassword: "Parolamı değiştir", appearance: "Görünüm", themeName: "Tema",
  accentName: "Vurgu rengi", companyName: "Firma adı", dueSoonName: "Yaklaşan iş uyarısı",
  daysBefore: "iş günü önce", evidenceName: "Kapanış kanıtı (fotoğraf / belge)", workWeek: "Çalışma günleri", holidaysName: "Tatil günleri (iş günü sayılmaz)",
  holidaysPh: "Her satıra bir tarih: 01.01.2027", escalateName: "Birim yöneticisine gecikme uyarısı",
  escalateTopName: "Bütün yöneticilere gecikme uyarısı", lateWorkDays: "iş günü gecikince (0 = kapalı)", idleName: "Oturum zaman aşımı", minutes: "dk", stockChecks: "Veri tutarlılığı",
  backupName: "Yedek al", manualBackup: "Yedek sunucudaki backups/manual klasörüne kaydedilir.",
  weeklyReport: "Haftalık Excel raporu", reportDay: "Gönderim günü", enabled: "Açık", disabled: "Kapalı",
  mon: "Pazartesi", tue: "Salı", wed: "Çarşamba", thu: "Perşembe", fri: "Cuma", sat: "Cumartesi", sun: "Pazar",
  versionName: "Sürüm", webSessions: "Açık oturumlar", accessLog: "Erişim kaydı", webConnection: "Bağlantı",
  serverStart: "Başlangıç", certFingerprint: "Sertifika parmak izi", certExpires: "Sertifika bitişi",
  webDevice: "Cihaz", webIp: "IP adresi", lastSeen: "Son etkinlik", requestCount: "İstek",
  requestToday: "Bugün istek", operationsToday: "Bugün işlem", loginFailures: "Hatalı giriş",
  endSession: "Oturumu kapat", endAll: "Tüm oturumları kapat", detailsName: "Ayrıntı",
  allUsers: "Tüm kullanıcılar", loginsOnly: "Girişler", errorsOnly: "Hatalar", importantOnly: "Önemli",
  searchLog: "IP, cihaz, ayrıntı ara…", latency: "Süre (ms)", statusName: "Sonuç",
  noIssues: "Sorun bulunamadı", refreshSettings: "Yenile", allItems: "Tümü", started: "Açık oturum",
  todayName: "Bugün", dateRange7: "7 gün", dateRange30: "30 gün", dateRange90: "90 gün",
  appInfo: "Uygulama bilgileri", serverPage: "İstatistikler", otherCards: "Diğer ağ kartları (sanal ağ veya VPN olabilir):", auditPage: "Denetim kaydı",
  consistencyCheck: "Tutarlılığı kontrol et", ledgerName: "İş geçmişi", taskRules: "İş kuralları",
  techTitle: "Teknik bilgi", appName2: "Uygulama", runtimeName: "Çalışma ortamı", componentsTitle: "Açık kaynak bileşenler",
  componentsSub: "Bu uygulama aşağıdaki açık kaynak yazılımlarla geliştirilmiştir",
  legalTitle: "Lisans ve sözleşmeler", legalSub: "Kurulumda gösterilen metinler",
  legal_terms: "Lisans ve Kullanım Bilgileri", legal_privacy: "Kişisel Veriler (KVKK)",
  legalMissing: "Metin bulunamadı. Uygulamayı yeniden kurun.",
  systemInfo: "Sistem bilgisi", copyInfo: "Sistem bilgisini kopyala", copiedInfo: "Sistem bilgisi panoya kopyalandı"
});

ROUTES.settings = async (root, section = "general", sub = "") => {
  header(root, "settings");
  const d = await rd("settings");
  const sections = [["general", "generalSettings"], ["rules", "rulesSettings"], ["data", "dataSettings"],
    ["notify", "notifySettings"], ["web", "serverPage"], ["support", "supportSettings"], ["about", "aboutSettings"]];
  if (!sections.some(([key]) => key === section)) section = "general";
  const body = h("div", { class: "settings-body" });
  root.append(h("div", { class: "settings-layout" }, h("div", { class: "settings-menu" },
    sections.map(([key, label]) => h("a", { href: "#/settings/" + key, text: t(label), class: section === key ? "active" : "" }))), body));

  function setting(title, key, input, suffix = "") {
    const submit = h("button", { class: "btn primary", type: "submit" }, ic("check"), t("save"));
    const row = h("form", { class: "bar", onsubmit: async event => {
      event.preventDefault(); submit.disabled = true;
      try {
        const result = await act("setting_save", { key, value: input.value });
        input.value = result.value;
        if (key === "company_name") { ME.company = result.value; $("company").textContent = result.value; }
      } catch (e) { fail(e); } finally { submit.disabled = false; }
    } }, input, suffix, submit);
    input.setAttribute("aria-label", t(title));
    return card(t(title), "", [], row);
  }
  if (section === "general") {
    const dataset = document.documentElement.dataset;
    const theme = sel(META.themes.map(([key, title]) => [key, tr(title)]), dataset.theme, { id: "settings-theme" });
    const accent = sel(META.accents.map(([key, title]) => [key, tr(title)]), dataset.accent);
    const sync = () => { theme.value = dataset.theme; accent.value = dataset.accent; accent.disabled = !["light", "dark"].includes(theme.value); };
    sync();
    theme.onchange = accent.onchange = () => applyTheme(theme.value, accent.value, true);
    theme.addEventListener("operix-theme-change", sync);
    body.append(card(t("myAccount"), ME.full_name + " · " + ME.role_label, [btn(t("myPassword"), "lock", "", () => passwordDialog())]),
      card(t("appearance"), "", [], form([[t("themeName"), theme], [t("accentName"), accent]])));
  } else if (section === "rules") {
    const consistency = btn(t("consistencyCheck"), "shield", "primary", async () => {
      consistency.disabled = true;
      try {
        const v = await api("integrity");
        const status = chain => chain.ok ? "✓ " + fmt(chain.checked) : "✕ #" + chain.first_bad;
        info(t("stockChecks"), h("div", {}, form([[t("ledgerName"), status(v.history)], [t("auditPage"), status(v.audit)],
          [t("taskRules"), v.tasks.length ? "✕ " + v.tasks.length : "✓"]]),
          [...v.problems, ...v.tasks].map(problem => msg("err", tr(problem))), !v.problems.length && !v.tasks.length ? msg("ok", t("noIssues")) : null));
      } catch (e) { fail(e); } finally { consistency.disabled = false; }
    });
    body.append(setting("companyName", "company_name", inp("text", d.company_name, { maxlength: 60 })),
      setting("dueSoonName", "due_soon_days", inp("number", d.due_soon_days, { min: 0, max: 30, required: true }), t("daysBefore")),
      h("p", { class: "muted small", text: tr(d.production_schedule) }),
      setting("workWeek", "work_week", sel(d.work_weeks.map(([k, v]) => [k, tr(v)]), d.work_week)),
      setting("evidenceName", "evidence_rule", sel(d.evidence_rules.map(([k, v]) => [k, tr(v)]), d.evidence_rule)),
      setting("holidaysName", "holidays", h("textarea", { rows: 4, placeholder: t("holidaysPh"), text: d.holidays })),
      setting("escalateName", "escalate_days", inp("number", d.escalate_days, { min: 0, max: 60, required: true }), t("lateWorkDays")),
      setting("escalateTopName", "escalate_top_days", inp("number", d.escalate_top_days, { min: 0, max: 120, required: true }), t("lateWorkDays")),
      setting("idleName", "session_idle_min", inp("number", d.session_idle_min, { min: 0, max: 480, required: true }), t("minutes")),
      card(t("stockChecks"), "", [consistency]));
  } else if (section === "data") {
    const result = h("div", { role: "status" });
    const backup = btn(t("backupName"), "database", "primary", async () => {
      backup.disabled = true;
      try { result.replaceChildren(msg("ok", (await api("backup", {})).file)); }
      catch (e) { fail(e); } finally { backup.disabled = false; }
    });
    body.append(card(t("dataSettings"), t("manualBackup"), [backup], result));
  } else if (section === "notify") {
    body.append(setting("weeklyReport", "report_weekly", sel([["0", t("disabled")], ["1", t("enabled")]], d.report_weekly)),
      setting("reportDay", "report_weekday", sel(["mon", "tue", "wed", "thu", "fri", "sat", "sun"].map((x, i) => [i, t(x)]), d.report_weekday)));
  } else if (section === "web") {
    await webAdmin(body, sub || "statistics");
  } else if (section === "support") {
    const {rows} = await api("support_info");
    body.append(card(t("systemInfo"), "", [copyInfoButton(rows)], table([{ t: t("systemInfo") }, { t: t("detailsName"), wrap: true }],
      rows.map(([k, v]) => ({ cells: [tr(k), tr(v)] }))).el), card(t("supportSettings"), "", [], h("div", { class: "bar" },
      linkBtn(t("serverPage"), "database", "#/settings/web"), linkBtn(t("auditPage"), "shield", "#/audit_log"))));
  } else {
    const about = await api("about");
    if (!root.isConnected) return;
    const guide = linkBtn(t("guideOpen"), "list", "/api/guide", "primary");
    guide.target = "_blank"; guide.rel = "noopener";
    const author = h("a", { href: about.author_url, target: "_blank", rel: "noopener", text: about.author });
    const hero = h("div", { class: "about-hero" }, h("img", { src: "icon.svg", alt: "" }),
      h("div", { class: "col" }, h("h2", { text: t("app") }), h("div", { class: "muted", text: about.tagline }),
        h("div", { class: "bar" }, pill(`${t("versionName")} ${about.version}`, "primary"),
          pill(t(about.packaged ? "packagedBuild" : "devBuild"), "muted")),
        h("div", { class: "bar" }, guide, copyInfoButton(), linkBtn(t("supportSettings"), "activity", "#/settings/support"))));
    body.append(hero,
    card(t("techTitle"), "", [], form([[t("appName2"), `${t("app")} ${about.version}`], [t("schemaVersion"), String(about.schema)],
      [t("developerName"), author], [t("runtimeName"), about.runtime], [t("systemName"), about.system], [t("companyName"), d.company_name || "—"]])),
    card(t("componentsTitle"), t("componentsSub"), [], h("table", { class: "kv" }, h("tbody", {}, about.components.map(([name, use, lic]) =>
      h("tr", {}, h("td", {}, h("b", { text: name })), h("td", { class: "muted wrap", text: use }), h("td", { class: "muted wrap", text: lic })))))),
    card(t("legalTitle"), t("legalSub"), [], h("div", { class: "bar" }, about.legal.map(x =>
      btn(t("legal_" + x.key), x.key === "privacy" ? "shield" : "list", "", () => dialog(t("legal_" + x.key),
        h("div", { class: "legal-text", text: (loc().startsWith("en") ? x.en : x.tr) || t("legalMissing") })))))),
    h("div", { class: "muted small", text: about.copyright }));
  }
};

function copyInfoButton(rows) {                         // Support and About (About loads the rows on the first click)
  return btn(t("copyInfo"), "copy", "", async () => {
    try {
      rows = rows || (await api("support_info")).rows;
      await navigator.clipboard.writeText(rows.map(([k, v]) => tr(k) + " · " + v).join("\n"));
      toast(t("copiedInfo"), "ok");
    } catch (e) { fail(e); }
  });
}

// Web server (a section of Settings): connection, open sessions, access log
async function webAdmin(root, tab) {
  if (!["statistics", "sessions", "log"].includes(tab)) tab = "statistics";
  root.append(seg([["statistics", t("serverPage")], ["sessions", t("webSessions")], ["log", t("accessLog")]], tab,
    key => go(key === "statistics" ? "#/settings/web" : "#/settings/web/" + key)));
  if (tab === "statistics") return statisticsView(root);
  const [server, logs] = await Promise.all([api("web_admin"), rd("access_log")]);
  root.append(h("div", { class: "bar" }, h("span", { class: "grow" }), btn(t("refreshSettings"), "refresh", "", render)));
  const metrics = [["started", "users", server.sessions.length], ["requestToday", "activity", logs.summary.requests],
    ["operationsToday", "repeat", logs.summary.operations], ["loginFailures", "lock", logs.summary.failed_logins]];
  root.append(h("div", { class: "kpis" }, metrics.map(([label, icon, value]) => {
    const box = kpi(t(label), icon, label === "loginFailures" ? "warning" : "primary"); box.set(fmt(value)); return box;
  })), card(t("webConnection"), "", [], form([["HTTPS", server.urls.join(" · ")], server.other_urls.length ? [t("otherCards"), server.other_urls.join(" · ")] : null,
    [t("serverStart"), dt(server.started_at)],
    [t("certFingerprint"), h("code", { class: "cert-fingerprint", text: server.fingerprint })], [t("certExpires"), server.cert_until]])));
  if (tab !== "log") {
    let selected = "";
    const end = async all => {
      if (!all && !selected) return;
      if (!await ask(t(all ? "endAll" : "endSession") + "?")) return;
      try { await api("end_sessions", all ? { all: true } : { sid: selected }); render(); } catch (e) { fail(e); }
    };
    const one = btn(t("endSession"), "lock", "", () => end(false)); one.disabled = true;
    const all = btn(t("endAll"), "lock", "", () => end(true));
    const list = table(["userH", "webIp", "webDevice", "serverStart", "lastSeen", "requestCount"].map(k => ({ t: t(k) })),
      server.sessions.map(r => ({ key: r.sid, cells: [r.username, r.ip, r.device, dt(r.created), dt(r.seen), r.requests] })),
      { select: "single", onSelect: keys => { selected = keys[0]; one.disabled = !selected; } });
    root.append(card(t("webSessions"), "", [one, all], list.el)); return;
  }
  const days = sel([[1, t("todayName")], [7, t("dateRange7")], [30, t("dateRange30")], [90, t("dateRange90")]]);
  const kind = sel([["important", t("importantOnly")], ["all", t("allItems")], ["logins", t("loginsOnly")], ["errors", t("errorsOnly")]]);
  const users = sel([["", t("allUsers")], ...logs.users.map(u => [u, u])]);
  const search = srch(t("searchLog"), load);
  const excel = linkBtn(t("excelOut"), "download", "/api/x/access_log");
  const filters = () => ({ days: days.value, kind: kind.value, user: users.value, q: search.input.value });
  excel.addEventListener("click", () => { excel.href = "/api/x/access_log?" + new URLSearchParams(filters()); });
  const list = table(["date", "userH", "webIp", "webDevice", "op", "statusName", "latency", "detailsName"].map(k => ({ t: t(k) })), []);
  const show = rows => list.setRows(rows.map(r => ({ key: r.id, cells: [dt(r.ts), r.username, r.ip, r.device, tr(r.action_label), r.status, r.ms, r.detail] })));
  let version = 0;
  async function load() {
    const ticket = ++version;
    try { const value = await rd("access_log", filters());
      if (ticket === version) show(value.rows);
    } catch (e) { fail(e); }
  }
  for (const input of [days, kind, users]) input.onchange = load;
  show(logs.rows);
  root.append(card(t("accessLog"), "", [excel], h("div", { class: "bar" }, days, kind, users, search), list.el));
}
