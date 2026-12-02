// Copyright (c) 2026 Selim Birincioğlu. MIT License.
// OPERIX web pages — the desktop's pages with the same services and the same words: management dashboard, tasks and
// the task card, calendar (time line), reports, departments, lists, users, audit log.
// Data is always written with textContent (never innerHTML).
"use strict";
Object.assign(L, {
  hello: "Merhaba,", scopeAll: "tüm departmanlar", scopeDept: "departmanınız", scopeMine: "size atanan işler",
  newTask: "Yeni iş", mine: "Bana atananlar", all: "Tümü", choose: "Önce listeden bir satır seçin",
  kTotal: "Toplam iş", kDone: "Tamamlanan", kOngoing: "Devam eden", kOverdue: "Geciken", kCancelled: "İptal edilen",
  kPriority: "Öncelikli iş", recorded: "kayıtlı iş", rate: "oran", waitingN: "onay bekliyor", inPlan: "plan içinde",
  pastPlan: "plan tarihi geçti", noOverdue: "geciken iş yok", withReason: "nedeniyle kayıtlı", openHigh: "açık · öncelikli / kritik",
  attention: "Dikkat gerektiren işler", attentionSub: "Satıra tıklayınca iş açılır", vOverdue: "Geciken", vDueSoon: "Yaklaşan",
  vWaiting: "Onay bekleyen", noLate: "✓ Geciken iş yok.", noSoon: "Bitişi yaklaşan iş yok.", noWaiting: "Onayınızı bekleyen iş yok.",
  showAll: "Tümünü göster", statusCard: "İş durumu", statusSub: "Tüm işlerin dağılımı", completion: "Tamamlanma oranı",
  onTime: "Zamanında bitirme", flow: "Haftalık akış", flowSub: "Açılan ve biten işler (son 12 hafta)", opened: "Açılan",
  finished: "Biten", lateFinished: "Geç biten", depts: "Departmanlar", people: "Personel", openTasks: "Açık işler",
  lateTasks: "Geciken işler", recentCard: "Son değişen işler", recentSub: "Kim, hangi işte, ne zaman", allTasks: "Tüm işler",
  noTasksYet: "Henüz iş yok. 'Yeni iş' ile ilk işi açın.", noAssigned: "Size atanmış iş yok.", noOwner: "sorumlu yok",
  lateBy: "{n} gün gecikti", doneOn: "bitti {d}", lateFin: "{n} gün geç", cancelledW: "iptal", noDate: "tarih yok",
  dueToday: "bugün bitmeli", daysLeft: "{n} gün kaldı", onTimeW: "zamanında", lateDoneW: "{n} gün geç bitti",
  vOpen: "Açık", vMine: "Bana atanan", vDone: "Tamamlanan", vCancelled: "İptal", searchTasks: "İş no, tanım, kişi, departman ara…",
  allDepts: "Tüm departmanlar", allOwners: "Tüm sorumlular", allPrios: "Tüm öncelikler", highPlus: "Öncelikli + kritik",
  allCats: "Tüm kategoriler", colNo: "No", colTitle: "İş tanımı", colDept: "Departman", colOwner: "Sorumlu",
  colPlace: "Birim / hat", allPlaces: "Tüm birimler / hatlar", noPlace: "— birim / hat yok —", rPlace: "Birim / hat",
  places: "Birimler / hatlar", newPlace: "Yeni birim / hat", values: "Değerler", placeH: "Birim / hat",
  colPrio: "Öncelik", colStatus: "Durum", colProgress: "İlerleme", colPlanEnd: "Plan bitiş", colWhen: "Süre durumu",
  unassigned: "atanmadı", nTasks: "{n} iş", nLate: "{n} geciken", excel: "Excel'e aktar", openTask: "İşi aç",
  editTask: "İşi düzenle", fTitle: "İş tanımı", fDesc: "Açıklama", fCat: "Kategori", fStart: "Plan başlangıç",
  fEnd: "Plan bitiş", noDept: "— departman yok —", noOwnerOpt: "— sorumlu yok —", noCat: "— kategori yok —",
  titlePh: "Kısa ve açık bir iş tanımı (örn. Pres 2 kamera montajı)", descPh: "Kapsam, yapılacaklar, dikkat edilecekler (isteğe bağlı)",
  formHint: "Plan bitiş tarihi zorunludur: geçtiği hâlde biten iş kendiliğinden 'Gecikti' olur. Sorumluya atandığı bildirilir.",
  taskN: "İş #{n}", opener: "açan", tDesc: "Açıklama", tNotes: "Notlar", tFiles: "Dosyalar", tHistory: "Geçmiş",
  noDesc: "Açıklama yok.", noNotes2: "Henüz not yok.", notePh: "Not yazın: ilerleme, sorun, gecikme nedeni…", addNote: "Ekle",
  addFile: "Dosya / fotoğraf ekle", removeFile: "Kaldır", removed: "kaldırıldı", noFiles: "Dosya yok.",
  iOwner: "Sorumlu", iDept: "Departman", iPlanStart: "Plan başlangıç", iPlanEnd: "Plan bitiş", iActStart: "Gerçek başlangıç",
  iActEnd: "Gerçek bitiş", iPlanDays: "Plan süresi", iActDays: "Gerçek süre", iVariance: "Sapma", iLate: "Gecikme",
  iApproved: "Onaylayan", iProgress: "İlerleme", none: "yok", days: "{n} gün",
  aEdit: "Düzenle", aStart: "Başlat", aProgress: "İlerleme", aComplete: "Tamamlandı", aApprove: "Onayla",
  aReturn: "Geri gönder", aReopen: "Yeniden aç", aCancel: "İptal et",
  msgOverdue: "⛔ Plan bitiş tarihi {n} gün önce geçti; iş hâlâ bitmedi.",
  msgWaiting: "✔ Sorumlu işi tamamladı; departman yöneticisinin onayını bekliyor.", msgCancelled: "İptal nedeni: {x}",
  msgToday: "Bugün bitmeli.", msgLeft: "Bitişe {n} gün kaldı.",
  qStart: "İşe başladığınız tarih (bugün veya önce).", qStartDate: "Başlangıç",
  qProgress: "İşin yüzde kaçı bitti? Not eklerseniz işin notlarına yazılır.", qProgressNote: "Ne yapıldı, ne kaldı (isteğe bağlı)",
  qCompleteSelf: "İş doğrudan kapanır (onay yetkiniz var).", qCompleteMgr: "İş, departman yöneticisinin onayına gider.",
  qCompleteDate: "Gerçek bitiş tarihi zorunludur.", qEndDate: "Bitiş tarihi", qResult: "Yapılan iş, sonuç (isteğe bağlı)",
  qApprove: "İş kapanır, raporlara ve arşive geçer.", qApproveNote: "Onay notu (isteğe bağlı)",
  qReturn: "İş sorumlusuna geri döner ve yeniden 'Devam ediyor' olur.", qReturnNote: "Neyin eksik olduğunu yazın",
  qCancel: "İş silinmez; iptal nedeniyle birlikte kayıtta kalır.", qCancelNote: "İptal nedeni",
  qReopen: "İş 'Devam ediyor' olur; bitiş tarihi ve onay temizlenir (geçmişte kalır).", qReopenNote: "Yeniden açma nedeni",
  note: "Not", reason: "Neden", needReason: "Nedenini kısaca yazın", time: "Zaman", userH: "Kullanıcı", change: "Değişiklik",
  oldV: "Eski", newV: "Yeni", size: "Boyut", addedBy: "Ekleyen", fileH: "Dosya",
  calTitle: "Takvim", w2: "2 hafta", month: "Ay", q3: "3 ay", today2: "Bugün", back: "Geri", fwd: "İleri",
  openOnly: "Açık işler", allTasks2: "Tüm işler", noneInRange: "Bu aralıkta iş yok",
  legendG: "açık çubuk: plan · koyu çubuk: gerçekleşen · kesikli kırmızı: gecikme · kırmızı çizgi: bugün",
  rDept: "Departman", rOwner: "Personel", rCat: "Kategori", rVar: "Plan / gerçek süre", kRate: "Tamamlanma oranı",
  kOnTime: "Zamanında bitirme", kLateSum: "Toplam gecikme", kVar: "Ortalama sapma", inFinished: "biten işler içinde",
  nowLate: "{n} iş şu an gecikmede", varSub: "gerçek − plan (biten işler)", noVar: "biten ve planı olan iş yok",
  cTotal: "Toplam", cDone: "Tamamlanan", cOngoing: "Devam eden", cLate: "Geciken", cCancel: "İptal",
  cCompletion: "Tamamlanma", cOnTime: "Zamanında", cLateDays: "Gecikme (gün)", cPlan: "Plan (gün)", cActual: "Gerçek (gün)",
  cVar: "Sapma (gün)", cEnd: "Bitiş", groupNote: "Tamamlanma = tamamlanan ÷ (toplam − iptal). Zamanında = plan bitiş tarihinde ya da önce biten işlerin oranı.",
  varNote: "Biten ve plan başlangıcı olan işler. Sapma = gerçekleşen süre − planlanan süre.",
  newDept: "Yeni departman", deptName: "Ad", manager: "Yönetici", noManager: "— yönetici yok —", peopleH: "Kişi",
  openH: "Açık iş", lateH: "Geciken", totalH: "Toplam iş", inUse: "Kullanımda", outUse: "Kullanım dışı",
  showTasks: "İşlerini göster", deactivate: "Kullanımdan kaldır", activate: "Kullanıma al",
  mgrHint: "Yönetici, departmanın tamamlanan işlerini onaylar. Yönetici yoksa onaylar sistem yöneticilerine gider.",
  cats: "Kategoriler", similar: "Benzer yazımlar", catH: "Kategori", usesH: "İş sayısı", builtin: "Hazır", active: "Kullanımda",
  passive: "Pasif", group: "Grup", newCat: "Yeni kategori", fix: "Düzelt", makePassive: "Pasif yap", makeActive: "Aktif yap",
  merge: "Birleştir", catName: "Kategori adı", mergeHint: "Kalacak yazımı seçip Birleştir deyin: o kategoriyi kullanan işler de güncellenir.",
  noSimilar: "Benzer yazım bulunmadı. ✓", similarQ: "Benzer kategori var. Yine de eklensin mi?",
  kUsers: "Kullanıcı", kActive: "Aktif", kLocked: "Kilitli", kPw: "Parola bekleyen", accounts: "hesap", passives: "pasif",
  noLocked: "kilitli hesap yok", tempPw: "Geçici parola", accActive: "Hesap aktif", mustChange: "İlk girişte parolasını değiştirsin",
  webAccess: "Web arayüzüne girebilir", newUser: "Yeni kullanıcı", fullName: "Ad soyad", role: "Rol", email: "E-posta",
  emailPh: "ad.soyad@ornek.com · iş bildirimleri buraya gider", tUsers: "Kullanıcılar", tRoles: "Rol yetkileri",
  tAudit: "Denetim kaydı", perm: "Yetki", userSearch: "Kullanıcı adı veya ad soyad ara…", allRoles: "Tüm roller",
  detailCard: "Ayrıntı", pickUser: "Kullanıcı seçin", status: "Durum", lastLogin: "Son giriş", openTasksH: "Açık iş",
  created: "oluşturma", recentAct: "Son etkinlik", noAct: "Henüz etkinlik yok", resetPw: "Parola sıfırla", unlock: "Kilidi aç",
  passiveAct: "Pasife al / aktifleştir", delete: "Sil", auditSearch: "Kullanıcı, işlem veya ayrıntı ara…", d7: "7 gün",
  d30: "30 gün", year: "1 yıl", op: "İşlem", detail: "Ayrıntı", system: "sistem", markRead: "Tümünü okundu say",
  hSub: "size özel: yeni işleriniz, bildirimleriniz ve takip ettikleriniz", kNew: "Yeni atanan", kMyLate: "Geciken işlerim",
  kWeek: "Bu hafta bitecek", kApprove: "Onayımı bekleyen", kAssigned: "Atadığım işler", notOpened: "henüz açmadınız",
  noNew: "yeni iş yok", noMyLate: "geciken işiniz yok", weekIncl: "pazar {d} dahil", nOpenMine: "{n} açık işiniz var",
  waitsYou: "onayınızı bekliyor", noneWaiting: "bekleyen yok", nUnseen: "{n} kişi henüz görmedi", nLateA: "{n} gecikmede",
  allSeen: "hepsi görüldü", myTasks: "İşlerim", myTasksSub: "Size atanan açık işler · geciken önce · satıra tıklayınca iş açılır",
  myNotes: "Bildirimlerim", myNotesSub: "Okunmamış · tıklayınca iş açılır ve okundu sayılır",
  assignedSub: "Başkasına verdiğiniz açık işler · görmeyenler önce", approveCard: "Onayımı bekleyenler",
  approveSub: "Tamamlandı bildirilen işler", noMine: "Size atanmış açık iş yok. ✓", noNotesH: "Yeni bildirim yok. ✓",
  noAssignedH: "Başkasına verdiğiniz açık iş yok.", noApprove: "Onayınızı bekleyen iş yok. ✓", newB: "Yeni",
  atApproval: "onayda", unseen: "Henüz görmedi", seenAgo: "Gördü · {x}", finishedOn: "bitti {d}",
  justNow: "az önce", minAgo: "{n} dk önce", hourAgo: "{n} sa önce", dayAgo: "{n} gün önce",
  unitsCard: "Birimler / hatlar", pickDept: "Departman seçin", nUnits: "{n} birim", sharedWith: "Ortak olduğu",
  pickUnit: "— birim / hat seçin —", addUnit: "Ekle", newUnit: "Yeni birim / hat", removeUnit: "Departmandan çıkar",
  unitsHint: "Yeni birim bu departmana eklenir. Hiçbir departmana bağlı olmayan birim tüm departmanlarda ortak kullanılır. Çıkarmak işlere dokunmaz.",
  unitH: "Birim", deptH: "Departman", sharedAll: "Ortak (tüm departmanlar)",
  pushOn: "Masaüstü bildirimlerini aç", pushTip: "Tarayıcı açıkken yeni iş atandığında Windows bildirimi de çıkar",
});

// ---------------------------------------------------------------- shared helpers
const pill = (text, tn) => h("span", { class: "pill " + (tn || ""), text: tr(text) });
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const selRow = (tb, fn) => { const k = tb.selected()[0]; if (k === undefined) return toast(t("choose"), "err"); return fn(k); };
const fileB64 = f => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = no; r.readAsDataURL(f); });
const fill = (key, vals) => Object.entries(vals).reduce((s, [k, v]) => s.replace("{" + k + "}", v), t(key));
const PRIO_TONE = { NORMAL: "", HIGH: "warning", CRITICAL: "danger" };
const toneOf = r => r.overdue ? "danger" : r.tone === "neutral" ? "" : r.tone;
function svgEl(tag, attrs) { const e = document.createElementNS("http://www.w3.org/2000/svg", tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); return e; }
function whenText(r) {                                   // '3 gün gecikti', 'bugün bitmeli', '2 gün kaldı', 'bitti 05.12'
  if (r.overdue) return fill("lateBy", { n: r.late_days });
  if ((r.status === "DONE" || r.status === "WAITING_APPROVAL") && r.actual_end)
    return fill("doneOn", { d: day(r.actual_end) }) + (r.late_days ? " · " + fill("lateFin", { n: r.late_days }) : "");
  if (r.status === "CANCELLED") return t("cancelledW");
  if (r.days_left === null || r.days_left === undefined) return t("noDate");
  return r.days_left === 0 ? t("dueToday") : fill("daysLeft", { n: r.days_left });
}
function whenCell(r) {
  if (r.overdue) return { node: h("b", { class: "tone-danger", text: fill("lateBy", { n: r.late_days }) }), v: -r.late_days };
  if (r.status === "DONE" || r.status === "WAITING_APPROVAL")
    return { node: h("span", { class: r.late_days ? "tone-warning" : "tone-success", text: r.late_days ? fill("lateDoneW", { n: r.late_days }) : t("onTimeW") }), v: 1e5 + r.late_days };
  if (r.status === "CANCELLED" || r.days_left === null) return { t: "—", v: 1e6 };
  return { node: h("span", { class: r.due_soon ? "tone-warning" : "", text: r.days_left === 0 ? t("dueToday") : fill("daysLeft", { n: r.days_left }) }), v: r.days_left };
}
const pct = v => v === null || v === undefined ? "—" : "%" + fmt(v);
function prog(value, tone) {
  return h("div", { class: "prog", title: "%" + value }, h("i", { style: `width:${Math.max(2, value)}%;background:var(--${tone || "primary"})` }));
}
function hbars(rows) {
  if (!rows.length) return h("div", { class: "muted", text: "—" });
  const max = Math.max(1, ...rows.map(r => r[1]));
  return h("div", { class: "list" }, rows.map(([n, v]) => h("div", { class: "hbar" }, h("span", { class: "nm", text: n, title: n }),
    h("div", {}, h("div", { class: "b", style: `width:${Math.max(2, v / max * 100)}%` })), h("span", { class: "n", text: fmt(v) }))));
}
function donutChart(parts, center) {                     // [[label, value, css colour var]]
  const tot = parts.reduce((a, [, v]) => a + v, 0);
  const s = svgEl("svg", { viewBox: "0 0 120 120", width: 150, height: 150 });
  if (!tot) s.append(svgEl("circle", { cx: 60, cy: 60, r: 46, fill: "none", stroke: css("--grid"), "stroke-width": 20 }));
  let a0 = -Math.PI / 2;
  parts.filter(([, v]) => v).forEach(([, v, col]) => {
    const a1 = a0 + 2 * Math.PI * v / tot - (v === tot ? 1e-4 : 0), large = a1 - a0 > Math.PI ? 1 : 0;
    const p = (r, a) => `${60 + r * Math.cos(a)} ${60 + r * Math.sin(a)}`;
    s.append(svgEl("path", { d: `M ${p(56, a0)} A 56 56 0 ${large} 1 ${p(56, a1)} L ${p(36, a1)} A 36 36 0 ${large} 0 ${p(36, a0)} Z`, fill: css(col) }));
    a0 = a1;
  });
  const tx = svgEl("text", { x: 60, y: 66, "text-anchor": "middle", "font-size": 20, "font-weight": 700, fill: css("--text") });
  tx.textContent = fmt(tot); s.append(tx);
  return h("div", { class: "donut" }, s, h("div", { class: "list" }, parts.map(([n, v, col]) => h("div", { class: "li small" },
    h("i", { class: "sw", style: `background:${css(col)}` }), h("span", { class: "main", text: n }), h("b", { text: fmt(v) })))));
}
function weekChart(d) {                                  // opened / finished / finished late per week
  const W = 800, H = 210, pad = 26, n = d.labels.length, max = Math.max(1, ...d.created, ...d.finished);
  const s = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, class: "chart", preserveAspectRatio: "none" });
  const bw = Math.max(2, (W - pad) / n / 3.6);
  d.labels.forEach((l, i) => {
    const x = pad + i * (W - pad) / n;
    [[d.created[i], "--chart0", 0, t("opened")], [d.finished[i], "--chart5", 1, t("finished")], [d.late[i], "--danger", 2, t("lateFinished")]].forEach(([v, col, j, name]) => {
      const hh = (H - pad) * v / max, r = svgEl("rect", { x: x + j * (bw + 1), y: H - pad - hh, width: bw, height: hh, rx: 2, fill: css(col) || css("--primary") });
      const ti = svgEl("title", {}); ti.textContent = `${day(l)} · ${name}: ${fmt(v)}`; r.append(ti); s.append(r);
    });
    if (i % Math.ceil(n / 12) === 0) { const tx = svgEl("text", { x, y: H - 6, "font-size": 11, fill: css("--muted") }); tx.textContent = l.slice(8, 10) + "." + l.slice(5, 7); s.append(tx); }
  });
  return h("div", {}, s, h("div", { class: "legend" }, [["--chart0", "opened"], ["--chart5", "finished"], ["--danger", "lateFinished"]].map(([c, k]) =>
    h("span", {}, h("i", { class: "sw", style: `background:${css(c)}` }), " " + t(k)))));
}
function taskLine(r) {                                   // a clickable task row of the dashboard lists
  const who = [r.owner || t("noOwner"), r.department].filter(Boolean).join(" · ");
  const tn = r.overdue ? "danger" : r.status === "WAITING_APPROVAL" || r.due_soon ? "warning" : "muted";
  return h("a", { class: "li", href: "#/tasks/open", onclick: e => { e.preventDefault(); taskCard(r.id); } },
    h("div", { class: "main" }, h("b", { text: `#${r.id}  ${r.title}` }), h("div", { class: "muted small", text: `${who} · ${t("iPlanEnd").toLowerCase()} ${day(r.plan_end)}` })),
    r.priority !== "NORMAL" ? pill(r.priority_label, PRIO_TONE[r.priority]) : null, pill(whenText(r), tn));
}

function agoText(ts) {                                  // '5 dk önce', '3 sa önce', '2 gün önce', or the date
  if (!ts) return "";
  const m = Math.floor((Date.now() - new Date(ts).getTime()) / 60000);
  if (m < 1) return t("justNow");
  if (m < 60) return fill("minAgo", { n: m });
  if (m < 1440) return fill("hourAgo", { n: Math.floor(m / 60) });
  return m < 10080 ? fill("dayAgo", { n: Math.floor(m / 1440) }) : day(ts);
}
const NOTE_TONE = { OVERDUE: "danger", RETURNED: "warning", DUE_SOON: "warning", APPROVAL: "warning", CANCELLED: "warning", APPROVED: "success", ASSIGNED: "primary" };

// ================================================================ Panelim: the user's own home page (= desktop HomePage)
ROUTES.home = async root => {
  live(() => load());
  const first = (ME.full_name || ME.username || "").split(/\s+/)[0];
  const today = new Date().toLocaleDateString(loc(), { day: "numeric", month: "long", year: "numeric", weekday: "long" });
  const push = "Notification" in window && window.isSecureContext && Notification.permission === "default"
    ? btn(t("pushOn"), "bell", "", async () => { try { await Notification.requestPermission(); } catch (e) { /* refused */ } push.remove(); }, t("pushTip")) : null;
  header(root, "home", [can("task_create") ? btn(t("newTask"), "plus", "primary", () => taskForm(null)) : null, push,
    btn("", "refresh", "ghost", () => load(), t("refresh"))], `${t("hello")} ${first}`, `${today} · ${t("hSub")}`);
  const spec = [["new", "kNew", "inbox", "primary", "#/tasks/mine"], ["overdue", "kMyLate", "alert", "danger", "#/tasks/mine"],
    ["week", "kWeek", "calendar", "warning", "#/tasks/mine"], ["ongoing", "kOngoing", "activity", "primary", "#/tasks/mine"],
    ...(can("task_approve") ? [["approve", "kApprove", "check", "warning", "#/tasks/waiting"]] : []),
    ...(can("task_create") ? [["assigned", "kAssigned", "user-check", "primary", null]] : [])];
  const K = {};
  for (const [key, title, icon, tone, to] of spec) {
    K[key] = kpi(t(title), icon, tone);
    if (to) { K[key].classList.add("click"); K[key].tabIndex = 0; K[key].onclick = () => go(to); K[key].onkeydown = e => { if (e.key === "Enter") go(to); }; }
  }
  const mine = h("div", { class: "list" }), notes = h("div", { class: "list" }), assigned = h("div", { class: "list" }), approve = h("div", { class: "list" });
  const readAll = h("button", { type: "button", class: "btn link", text: t("markRead"), onclick: async () => {
    try { await act("notifications_read", {}); await load(); refreshShell(); } catch (e) { fail(e); } } });
  const lower = [can("task_create") ? h("div", { class: can("task_approve") ? "w3" : "grow" }, card(t("kAssigned"), t("assignedSub"), [], assigned)) : null,
    can("task_approve") ? h("div", { class: can("task_create") ? "w2" : "grow" }, card(t("approveCard"), t("approveSub"),
      [linkBtn(t("all"), null, "#/tasks/waiting", "link")], approve)) : null].filter(Boolean);
  root.append(h("div", { class: "kpis" }, Object.values(K)),
    h("div", { class: "row" }, h("div", { class: "w3" }, card(t("myTasks"), t("myTasksSub"), [linkBtn(t("all"), null, "#/tasks/mine", "link")], mine)),
      h("div", { class: "w2" }, card(t("myNotes"), t("myNotesSub"), [readAll], notes))),
    ...(lower.length ? [h("div", { class: "row" }, ...lower)] : []));
  const when = r => pill(whenText(r), r.overdue ? "danger" : r.due_soon ? "warning" : "muted");
  const line = (id, title, sub, pills, onclick) => h("a", { class: "li", href: "#/tasks/open", onclick: e => { e.preventDefault(); onclick ? onclick() : taskCard(id); } },
    h("div", { class: "main" }, h("b", { text: title }), h("div", { class: "muted small", text: sub })), ...pills);
  const list = (box, rows, make, empty, more) => box.replaceChildren(...(rows.length ? rows.slice(0, 8).map(make) : [h("div", { class: "muted", text: t(empty) })]),
    ...(rows.length > 8 && more ? [linkBtn(`${t("showAll")} (${rows.length})`, null, more, "link")] : []));
  async function load() {
    const d = await rd("home"), c = d.counts;
    K.new.set(fmt(c.new), t(c.new ? "notOpened" : "noNew"), c.new ? "primary" : "");
    K.overdue.set(fmt(c.overdue), t(c.overdue ? "pastPlan" : "noMyLate"), c.overdue ? "danger" : "success");
    K.week.set(fmt(c.week), fill("weekIncl", { d: day(d.week_end) }));
    K.ongoing.set(fmt(c.ongoing), fill("nOpenMine", { n: c.open }));
    K.approve?.set(fmt(c.approve), t(c.approve ? "waitsYou" : "noneWaiting"), c.approve ? "warning" : "");
    K.assigned?.set(fmt(c.assigned), c.unseen ? fill("nUnseen", { n: c.unseen }) : c.assigned_late ? fill("nLateA", { n: c.assigned_late }) : t("allSeen"),
      c.unseen ? "warning" : c.assigned_late ? "danger" : "");
    list(mine, d.mine, r => line(r.id, `#${r.id}  ${r.title}`, [[r.place, r.department].filter(Boolean).join(" · "), tr(r.status_label), `%${r.progress}`].filter(Boolean).join(" · "),
      [r.new ? pill(t("newB"), "primary") : null, r.priority !== "NORMAL" ? pill(r.priority_label, PRIO_TONE[r.priority]) : null,
        r.status === "WAITING_APPROVAL" ? pill(t("atApproval"), "warning") : when(r)]), "noMine", "#/tasks/mine");
    list(notes, d.notices, n => line(n.task_id, tr(n.text), agoText(n.ts), [pill(n.title, NOTE_TONE[n.kind] || "primary")], async () => {
      try { await act("notifications_read", { ids: [n.id] }); } catch (e) { /* opened anyway */ }
      refreshShell(); if (n.task_id) taskCard(n.task_id); else load();
    }), "noNotesH");
    readAll.hidden = !d.notices.length;
    list(assigned, d.assigned, r => line(r.id, `#${r.id}  ${r.title}`, [r.owner, r.place || r.department, tr(r.status_label), `%${r.progress}`].filter(Boolean).join(" · "),
      [r.seen === false ? pill(t("unseen"), "warning") : r.seen ? pill(fill("seenAgo", { x: agoText(r.seen_at) }), "success") : null, when(r)]), "noAssignedH", "#/tasks/open");
    list(approve, d.approve, r => line(r.id, `#${r.id}  ${r.title}`, `${r.owner || t("noOwner")} · ${fill("finishedOn", { d: day(r.actual_end) })}`, [when(r)]),
      "noApprove", "#/tasks/waiting");
  }
  await load();
};

// ================================================================ Management dashboard
ROUTES.dashboard = async root => {
  live(() => load());
  const first = (ME.full_name || "").split(/\s+/)[0];
  const today = new Date().toLocaleDateString(loc(), { day: "numeric", month: "long", year: "numeric", weekday: "long" });
  const scope = can("task_all") ? t("scopeAll") : can("task_create") ? t("scopeDept") : t("scopeMine");
  header(root, "dashboard", [can("task_create") ? btn(t("newTask"), "plus", "primary", () => taskForm(null)) : null,
    linkBtn(t("mine"), "user", "#/tasks/mine"), btn("", "refresh", "ghost", () => load(), t("refresh"))],
    `${t("hello")} ${first}`, `${today} · ${scope}`);
  const spec = [["total", "kTotal", "check-square", "primary", "all"], ["done", "kDone", "check", "success", "done"],
    ["ongoing", "kOngoing", "activity", "primary", "open"], ["overdue", "kOverdue", "alert", "danger", "overdue"],
    ["cancelled", "kCancelled", "x", "muted", "cancelled"], ["priority", "kPriority", "flag", "warning", "open"]];
  const K = {};
  for (const [key, title, icon, tone, view] of spec) {
    K[key] = kpi(t(title), icon, tone);
    K[key].classList.add("click");
    K[key].tabIndex = 0;
    K[key].onclick = () => go("#/tasks/" + view + (key === "priority" ? "/HIGH+" : ""));
    K[key].onkeydown = e => { if (e.key === "Enter") K[key].onclick(); };
  }
  let attView = "overdue", groupBy = "department", data = null;
  const views = [["overdue", t("vOverdue")], ["due_soon", t("vDueSoon")], ...(can("task_approve") ? [["waiting", t("vWaiting")]] : [])];
  const attSeg = seg(views, attView, v => { attView = v; drawAttention(); });
  const att = h("div", { class: "list" }), donut = h("div"), rates = h("div", { class: "row" }), trend = h("div"), groups = h("div"), rec = h("div", { class: "list" });
  const grpSeg = seg([["department", t("depts")], ["place", t("places")], ["owner", t("people")]], groupBy, v => { groupBy = v; drawGroups(); });
  root.append(h("div", { class: "kpis" }, Object.values(K)),
    h("div", { class: "row" }, h("div", { class: "w3" }, card(t("attention"), t("attentionSub"), [attSeg], att)),
      h("div", { class: "w2" }, card(t("statusCard"), t("statusSub"), [], donut, rates))),
    h("div", { class: "row" }, h("div", { class: "w3" }, card(t("flow"), t("flowSub"), [], trend)),
      h("div", { class: "w2" }, card(t("depts"), "", [grpSeg], groups))),
    card(t("recentCard"), t("recentSub"), [linkBtn(t("allTasks"), null, "#/tasks/all", "link")], rec));
  function drawAttention() {
    const rows = data.attention[attView] || [];
    attSeg.redraw(views.map(([k, l]) => [k, `${l} (${data.counts[k] || 0})`]));
    att.replaceChildren(...(rows.length ? rows.slice(0, 7).map(taskLine) :
      [h("div", { class: "muted", text: t({ overdue: "noLate", due_soon: "noSoon", waiting: "noWaiting" }[attView]) })]),
      ...(rows.length > 7 ? [linkBtn(`${t("showAll")} (${data.counts[attView]})`, null, "#/tasks/" + attView, "link")] : []));
  }
  function drawGroups() {
    const g = data.groups[groupBy] || [];
    groups.replaceChildren(h("div", { class: "muted small", text: t("openTasks") }),
      hbars(g.filter(x => x.ongoing + x.overdue).map(x => [x.name, x.ongoing + x.overdue]).sort((a, b) => b[1] - a[1]).slice(0, 8)),
      h("div", { class: "muted small", text: t("lateTasks") }),
      hbars(g.filter(x => x.overdue).map(x => [x.name, x.overdue]).sort((a, b) => b[1] - a[1]).slice(0, 8)));
  }
  async function load() {
    data = await rd("dashboard");
    const sm = data.summary;
    K.total.set(fmt(sm.total), t("recorded"));
    K.done.set(fmt(sm.done), `${t("rate")} ${pct(sm.completion_rate)}`, "success");
    K.ongoing.set(fmt(sm.ongoing), sm.waiting ? `${sm.waiting} ${t("waitingN")}` : t("inPlan"), sm.waiting ? "warning" : "");
    K.overdue.set(fmt(sm.overdue), sm.overdue ? t("pastPlan") : t("noOverdue"), sm.overdue ? "danger" : "success");
    K.cancelled.set(fmt(sm.cancelled), t("withReason"));
    K.priority.set(fmt(sm.priority), t("openHigh"), sm.priority ? "warning" : "");
    donut.replaceChildren(donutChart([[tr("Tamamlandı"), sm.done, "--success"], [tr("Devam ediyor"), sm.ongoing, "--primary"],
      [tr("Gecikti"), sm.overdue, "--danger"], [tr("İptal"), sm.cancelled, "--muted"]]));
    const rate = (title, v) => h("div", { class: "col grow" }, h("div", { class: "muted small", text: title }), h("h2", { text: pct(v) }),
      prog(v || 0, v === null ? "muted" : v >= 80 ? "success" : v >= 50 ? "warning" : "danger"));
    rates.replaceChildren(rate(t("completion"), sm.completion_rate), rate(t("onTime"), sm.on_time_rate));
    trend.replaceChildren(weekChart(data.trend));
    drawGroups(); drawAttention();
    rec.replaceChildren(...(data.recent.length ? data.recent.map(r => h("a", { class: "li", href: "#/tasks/all", onclick: e => { e.preventDefault(); taskCard(r.id); } },
      h("span", { class: "tone-" + (toneOf(r) || "muted"), text: "●" }),
      h("div", { class: "main" }, h("div", {}, h("b", { text: `#${r.id} ${r.title}` })),
        h("div", { class: "muted small", text: `${tr(r.status_label)} · ${r.owner || t("noOwner")} · ${r.department || "—"} · %${r.progress} · ${dts(r.updated_at)}` }))))
      : [h("div", { class: "muted", text: can("task_create") ? t("noTasksYet") : t("noAssigned") })]));
  }
  await load();
};

// ================================================================ Tasks
let OPTIONS = null;
async function taskOptions(fresh) {
  if (!OPTIONS || fresh) OPTIONS = await rd("task_options");
  return OPTIONS;
}
ROUTES.tasks = async (root, view = "open", arg = "") => {
  if (view === "new") { setTimeout(() => taskForm(null), 0); view = "open"; }
  if (view === "id") { setTimeout(() => taskCard(Number(arg)), 0); view = "all"; }
  const opt = await taskOptions(true);
  const VIEWS = [["open", t("vOpen")], ["mine", t("vMine")], ["overdue", t("vOverdue")], ["due_soon", t("vDueSoon")],
    ...(can("task_approve") ? [["waiting", t("vWaiting")]] : []), ["done", t("vDone")], ["cancelled", t("vCancelled")], ["all", t("all")]];
  if (!VIEWS.some(([k]) => k === view)) view = "open";
  const xl = linkBtn(t("excel"), "download", "/api/x/tasks?view=" + view);
  header(root, "tasks", [can("task_create") ? btn(t("newTask"), "plus", "primary", () => taskForm(null)) : null, xl]);
  const vSeg = seg(VIEWS, view, v => go("#/tasks/" + v));
  const s = srch(t("searchTasks"));
  const dept = sel([["", t("allDepts")], ...opt.departments.map(d => [d.id, d.name])]);
  const owner = sel([["", t("allOwners")], ...opt.users.map(u => [u.id, u.name])]);
  const prio = sel([["", t("allPrios")], ...opt.priorities.map(p => [p.key, tr(p.label)]), ["HIGH+", t("highPlus")]]);
  const cat = sel([["", t("allCats")], ...opt.categories.map(c => [c, tr(c)])]);
  const place = sel([["", t("allPlaces")], ...opt.places.map(c => [c, c])]);
  if (!opt.places.length) place.hidden = true;
  if (arg.startsWith("dept-")) dept.value = arg.slice(5);                // #/tasks/all/dept-3 (Departments page)
  if (arg.startsWith("owner-")) owner.value = arg.slice(6);
  if (arg === "HIGH+") prio.value = "HIGH+";                              // the dashboard's "Öncelikli iş" card
  const count = h("span", { class: "muted" });
  const tb = table([{ t: t("colNo") }, { t: t("colTitle"), b: 1, wrap: 1 }, { t: t("colDept") }, { t: t("colPlace") }, { t: t("colOwner") }, { t: t("colPrio") },
    { t: t("colStatus") }, { t: t("colProgress"), n: 1 }, { t: t("colPlanEnd") }, { t: t("colWhen") }], [],
    { select: "single", onOpen: id => taskCard(id) });
  root.append(h("div", { class: "bar" }, vSeg), card(null, null, null, h("div", { class: "bar" }, s, dept, place, owner, prio, cat), tb.el,
    h("div", { class: "bar" }, count, h("span", { class: "grow" }), btn(t("openTask"), "check-square", "", () => selRow(tb, id => taskCard(id))))));
  root.lastChild.classList.add("fill");
  async function load() {
    const d = await rd("tasks", { view, q: s.input.value, department_id: dept.value, owner_id: owner.value, priority: prio.value, category: cat.value, place: place.value });
    vSeg.redraw(VIEWS.map(([k, l]) => [k, d.counts[k] !== undefined ? `${l} (${d.counts[k]})` : l]));
    tb.setRows(d.rows.map(r => ({ key: r.id, cls: r.status === "CANCELLED" ? "dim" : "", cells: [{ t: "#" + r.id, v: r.id }, r.title, r.department, r.place, r.owner || { node: h("span", { class: "tone-warning", text: t("unassigned") }), v: "" },
      { node: r.priority === "NORMAL" ? h("span", { text: tr(r.priority_label) }) : pill(r.priority_label, PRIO_TONE[r.priority]), v: { CRITICAL: 0, HIGH: 1, NORMAL: 2 }[r.priority] },
      { node: pill(r.status_label, toneOf(r)), v: r.status_label }, { t: "%" + r.progress, v: r.progress },
      { t: day(r.plan_end), v: r.plan_end || "9999" }, whenCell(r)] })), true);
    const late = d.rows.filter(r => r.overdue).length;
    count.textContent = fill("nTasks", { n: d.rows.length }) + (late ? " · " + fill("nLate", { n: late }) : "");
    xl.href = "/api/x/tasks?" + new URLSearchParams({ view, q: s.input.value, department_id: dept.value, owner_id: owner.value });
  }
  live(() => load());
  s.input.addEventListener("input", debounce(load));
  for (const x of [dept, place, owner, prio, cat]) x.addEventListener("change", load);
  await load();
};

async function taskForm(task, preset = {}) {
  let opt;
  try { opt = await taskOptions(true); } catch (e) { return fail(e); }
  const x = task || {};
  const title = inp("text", x.title || "", { maxlength: 160, placeholder: t("titlePh") });
  const desc = h("textarea", { rows: 4, placeholder: t("descPh") }); desc.value = x.description || "";
  const depts = opt.form_departments.length ? opt.form_departments : opt.departments.filter(d => d.id === opt.my_department);
  const dept = sel([...(opt.admin ? [["", t("noDept")]] : []), ...depts.map(d => [d.id, d.name])],
    x.department_id ?? preset.department_id ?? opt.my_department ?? "");
  const owner = sel([]);
  const fillOwners = keep => {
    const did = Number(dept.value) || null;
    const same = opt.users.filter(u => did && u.department_id === did), other = opt.users.filter(u => !same.includes(u));
    owner.replaceChildren(h("option", { value: "", text: t("noOwnerOpt") }), ...[...same, ...other].map(u => h("option", { value: u.id, text: u.name })));
    if (keep && !opt.users.some(u => u.id === keep) && x.owner) owner.append(h("option", { value: keep, text: x.owner }));
    owner.value = keep ? String(keep) : "";
  };
  fillOwners(x.owner_id ?? preset.owner_id);
  dept.addEventListener("change", () => fillOwners(Number(owner.value) || null));
  const prio = sel(opt.priorities.map(p => [p.key, tr(p.label)]), x.priority || "NORMAL");
  const cats = [...opt.categories]; if (x.category && !cats.includes(x.category)) cats.push(x.category);
  const cat = sel([["", t("noCat")], ...cats.map(c => [c, tr(c)])], x.category || "");
  const place = sel([]);
  const fillPlaces = keep => {                         // the department's units / lines and the shared ones
    const did = Number(dept.value) || null, links = opt.place_links || {};
    const plc = opt.places.filter(n => !did || !(links[n] || []).length || links[n].includes(did));
    if (keep && !plc.includes(keep)) plc.push(keep);
    place.replaceChildren(...[["", t("noPlace")], ...plc.map(c => [c, c])].map(([v, l]) => h("option", { value: v, text: l })));
    place.value = keep || "";
  };
  fillPlaces(x.place || preset.place || "");
  dept.addEventListener("change", () => fillPlaces(place.value));
  const start = inp("date", x.plan_start || (task ? "" : iso(new Date())));
  const end = inp("date", x.plan_end || iso(new Date()), { required: true });
  dialog(task ? `${t("editTask")} · #${task.id}` : t("newTask"), h("div", { class: "col" }, form([[t("fTitle"), title], [t("fDesc"), desc],
    [t("colDept"), dept], [t("colPlace"), place], [t("colOwner"), owner], [t("colPrio"), prio], [t("fCat"), cat], [t("fStart"), start], [t("fEnd"), end]]),
    h("p", { class: "muted small", text: t("formHint") })), [{ text: t("save"), icon: "check", onclick: async () => {
      const body = { title: title.value, description: desc.value, department_id: dept.value, owner_id: owner.value, priority: prio.value,
        category: cat.value, place: place.value, plan_start: start.value, plan_end: end.value };
      const r = task ? await act("task_update", { id: task.id, ...body }) : await act("task_create", body);
      if (!task && r.id) setTimeout(() => taskCard(r.id), 0);
      if (typeof LIVE === "function") LIVE();
    } }], true);
}

function actionDialog(title, text, o = {}) {             // date / progress / note of a task action → values or null
  return new Promise(res => {
    const date = o.date ? inp("date", o.date, { max: iso(new Date()), min: o.min || null }) : null;
    let range = null, val = null;
    if (o.progress !== undefined) {
      range = inp("range", o.progress, { min: 0, max: 100, step: 5 }); val = h("b", { text: "%" + o.progress });
      range.addEventListener("input", () => (val.textContent = "%" + range.value));
    }
    const note = o.note ? h("textarea", { rows: 3, placeholder: o.note }) : null;
    let done = false;
    const d = dialog(title, h("div", { class: "col" }, text ? h("p", { class: "muted", text }) : null, form([
      date ? [o.dateLabel, date] : null, range ? [t("aProgress"), h("div", { class: "bar" }, range, val)] : null,
      note ? [o.required ? t("reason") : t("note"), note] : null])), [{ text: o.ok, icon: o.icon || "check", cls: o.cls ?? "primary", onclick: () => {
        if (o.required && (!note.value.trim() || note.value.trim().length < 3)) throw new Error(t("needReason"));
        done = true; res({ date: date ? date.value : null, progress: range ? Number(range.value) : null, note: note ? note.value.trim() : "" });
      } }]);
    d.box.addEventListener("close", () => { if (!done) res(null); }, { once: true });
  });
}

async function taskCard(id) {
  let x;
  try { x = await rd("task", { id }); } catch (e) { return fail(e); }
  let tab = "desc";
  const body = h("div", { class: "col" });
  const d = dialog(fill("taskN", { n: x.id }), body, [], true);
  const reload = async () => { try { x = await rd("task", { id }); draw(); if (typeof LIVE === "function") LIVE(); } catch (e) { fail(e); } };
  const run = async (name, data) => { try { await act(name, { id, ...data }); await reload(); } catch (e) { fail(e); } };
  function draw() {
    const c = x.can;
    const info_ = [["iOwner", x.owner || t("unassigned")], ["iDept", x.department || "—"], ["iPlanStart", day(x.plan_start)], ["iPlanEnd", day(x.plan_end)],
      ["iActStart", day(x.actual_start)], ["iActEnd", day(x.actual_end)], ["iPlanDays", x.plan_days === null ? "—" : fill("days", { n: x.plan_days })],
      ["iActDays", x.actual_days === null ? "—" : fill("days", { n: x.actual_days })],
      ["iVariance", x.variance_days === null ? "—" : (x.variance_days > 0 ? "+" : "") + fill("days", { n: x.variance_days })],
      ["iLate", x.late_days ? fill("days", { n: x.late_days }) : t("none")], ["iApproved", x.approved_by ? `${x.approved_by} · ${dt(x.approved_at)}` : "—"],
      ["iProgress", "%" + x.progress]];
    const alert_ = x.overdue ? msg("err", fill("msgOverdue", { n: x.late_days })) : x.status === "WAITING_APPROVAL" ? msg("warn", t("msgWaiting"))
      : x.status === "CANCELLED" ? msg("info", fill("msgCancelled", { x: x.cancel_reason })) : x.due_soon ? msg("warn", x.days_left === 0 ? t("msgToday") : fill("msgLeft", { n: x.days_left })) : null;
    const tabs = seg([["desc", t("tDesc")], ["notes", `${t("tNotes")} (${x.comments.length})`], ["files", `${t("tFiles")} (${x.files.filter(f => !f.removed).length})`],
      ["history", t("tHistory")]], tab, v => { tab = v; draw(); });
    let pane;
    if (tab === "desc") pane = h("p", { class: "wrap", style: "white-space:pre-wrap", text: x.description || t("noDesc") });
    else if (tab === "notes") {
      const ni = inp("text", "", { placeholder: t("notePh") });
      const add = async () => { if (ni.value.trim()) await run("task_comment", { text: ni.value.trim() }); };
      ni.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); add(); } });
      pane = h("div", { class: "col" }, c.comment ? h("div", { class: "bar" }, ni, btn(t("addNote"), "message", "primary", add)) : null,
        x.comments.length ? h("div", { class: "list scrollbox" }, x.comments.map(n => h("div", { class: "li" }, h("div", { class: "main" },
          h("div", { class: "muted small", text: `${dt(n.ts)} · ${n.username}` }), h("div", { style: "white-space:pre-wrap", text: n.text })))))
          : h("div", { class: "muted", text: t("noNotes2") }));
    } else if (tab === "files") {
      const file = h("input", { type: "file", multiple: true, hidden: true });
      file.addEventListener("change", async () => {
        for (const f of file.files) {
          try { await act("task_file", { id, name: f.name, data: await fileB64(f) }); } catch (e) { fail(e); break; }
        }
        file.value = ""; await reload();
      });
      pane = h("div", { class: "col" }, c.attach ? h("div", { class: "bar" }, btn(t("addFile"), "paperclip", "primary", () => file.click()), file) : null,
        x.files.length ? table([{ t: t("fileH"), wrap: 1 }, { t: t("size"), n: 1 }, { t: t("addedBy") }, { t: t("time") }, { t: "" }],
          x.files.map(f => ({ key: f.id, cls: f.removed ? "dim" : "", cells: [
            f.removed ? { t: `${f.name} (${t("removed")})` } : { node: h("a", { href: "/api/file?id=" + f.id, target: "_blank", rel: "noopener", text: f.name }), v: f.name },
            { t: fmt(Math.round(f.size / 1024)) + " KB", v: f.size }, f.username, { t: dt(f.ts), v: f.ts },
            { node: !f.removed && (c.attach || c.edit) ? btn("", "trash", "ghost", async () => {
              if (await ask(t("removeFile") + " · " + f.name)) await run("task_file_remove", { file_id: f.id });
            }, t("removeFile")) : h("span") }] }))).el : h("div", { class: "muted", text: t("noFiles") }));
    } else pane = table([{ t: t("time") }, { t: t("userH") }, { t: t("change") }, { t: t("oldV"), wrap: 1 }, { t: t("newV"), wrap: 1 }],
      x.history.map((r, i) => ({ key: i, cells: [{ t: dt(r.ts), v: r.ts }, r.username, tr(r.label), r.old, r.new] })), { sort: 0, desc: 1 }).el;
    const acts = [];
    const add = (key, text, icon, cls, fn) => { if (c[key]) acts.push(btn(t(text), icon, cls, fn)); };
    add("edit", "aEdit", "edit", "", async () => { d.close(); await taskForm(x); });
    add("start", "aStart", "play", "", async () => { const v = await actionDialog(t("aStart"), t("qStart"), { date: iso(new Date()), dateLabel: t("qStartDate"), ok: t("aStart") });
      if (v) await run("task_start", { date: v.date }); });
    add("progress", "aProgress", "activity", "", async () => { const v = await actionDialog(t("aProgress"), t("qProgress"), { progress: x.progress, note: t("qProgressNote"), ok: t("save") });
      if (v) await run("task_progress", { progress: v.progress, note: v.note }); });
    add("complete", "aComplete", "check", "primary", async () => {
      const self = can("task_approve") && c.edit;
      const v = await actionDialog(t("aComplete"), (self ? t("qCompleteSelf") : t("qCompleteMgr")) + " " + t("qCompleteDate"),
        { date: iso(new Date()), min: x.actual_start, dateLabel: t("qEndDate"), note: t("qResult"), ok: t("aComplete") });
      if (v) await run("task_complete", { date: v.date, note: v.note }); });
    add("approve", "aApprove", "check-square", "primary", async () => { const v = await actionDialog(t("aApprove"), t("qApprove"), { note: t("qApproveNote"), ok: t("aApprove") });
      if (v) await run("task_approve", { note: v.note }); });
    add("return", "aReturn", "rotate-ccw", "", async () => { const v = await actionDialog(t("aReturn"), t("qReturn"), { note: t("qReturnNote"), required: 1, ok: t("aReturn") });
      if (v) await run("task_return", { note: v.note }); });
    add("reopen", "aReopen", "refresh", "", async () => { const v = await actionDialog(t("aReopen"), t("qReopen"), { note: t("qReopenNote"), required: 1, ok: t("aReopen") });
      if (v) await run("task_reopen", { note: v.note }); });
    add("cancel", "aCancel", "x", "danger", async () => { const v = await actionDialog(t("aCancel"), t("qCancel"), { note: t("qCancelNote"), required: 1, ok: t("aCancel"), icon: "x", cls: "danger" });
      if (v) await run("task_cancel", { note: v.note }); });
    put(body,
      h("div", { class: "bar" }, h("div", { class: "col grow" }, h("h3", { text: `#${x.id}  ${x.title}` }),
        h("div", { class: "muted small", text: [x.department, x.place, x.category ? tr(x.category) : "", `${t("opener")} ${x.created_by} · ${dt(x.created_at)}`].filter(Boolean).join(" · ") })),
        x.priority !== "NORMAL" ? pill(x.priority_label, PRIO_TONE[x.priority]) : null, pill(x.status_label, toneOf(x))),
      prog(x.progress, x.overdue ? "danger" : x.status === "DONE" ? "success" : "primary"),
      h("div", { class: "task-info" }, info_.map(([k, v]) => h("div", {}, h("div", { class: "muted small", text: t(k) }),
        h("b", { class: k === "iLate" && x.late_days ? "tone-danger" : "", text: v })))),
      alert_, tabs, h("div", { class: "tabbody" }, pane), acts.length ? h("div", { class: "bar" }, ...acts) : null);
  }
  draw();
}

// ================================================================ Calendar (time line)
ROUTES.calendar = async root => {
  header(root, "calendar");
  const opt = await taskOptions(true);
  const SPAN = { week: 14, month: 35, quarter: 91 }, STEP = { week: 7, month: 28, quarter: 91 };
  let mode = "month", anchor = new Date();
  const range = h("b"), box = h("div", { class: "gantt" }), legend = h("div", { class: "muted small" });
  const view = sel([["open", t("openOnly")], ["all", t("allTasks2")], ["mine", t("vMine")]]);
  const dept = sel([["", t("allDepts")], ...opt.departments.map(d => [d.id, d.name])]);
  const owner = sel([["", t("allOwners")], ...opt.users.map(u => [u.id, u.name])]);
  const move = n => { anchor = new Date(anchor.getTime() + n * STEP[mode] * 864e5); load(); };
  root.append(h("div", { class: "bar" }, seg([["week", t("w2")], ["month", t("month")], ["quarter", t("q3")]], mode, v => { mode = v; load(); }),
    btn("", "chevron-left", "", () => move(-1), t("back")), btn(t("today2"), "calendar", "", () => { anchor = new Date(); load(); }),
    btn("", "chevron-right", "", () => move(1), t("fwd")), range, h("span", { class: "grow" }), view, dept, owner),
    card(null, null, null, box, legend));
  root.lastChild.classList.add("fill");
  for (const x of [view, dept, owner]) x.addEventListener("change", () => load());
  live(() => load());
  function startOf() {
    const a = new Date(anchor.getFullYear(), anchor.getMonth(), mode === "week" ? anchor.getDate() : 1);
    return new Date(a.getTime() - ((a.getDay() + 6) % 7) * 864e5);
  }
  async function load() {
    const start = startOf(), days = SPAN[mode];
    const d = await rd("calendar", { start: iso(start), days, view: view.value, department_id: dept.value, owner_id: owner.value });
    const s0 = new Date(d.start + "T00:00:00").getTime(), pos = v => (new Date(v + "T00:00:00").getTime() - s0) / 864e5 / days * 100;
    const end = new Date(s0 + (days - 1) * 864e5);
    range.textContent = `${day(d.start)} – ${end.toLocaleDateString(loc())}`;
    const head = h("div", { class: "g-head" }), now = pos(d.today);
    for (let i = 0; i < days; i++) {
      const dd = new Date(s0 + i * 864e5), wk = dd.getDay() === 0 || dd.getDay() === 6;
      const first = dd.getDate() === 1;                     // the month's name only on the 1st: never two labels on top
      const near = d2 => d2.getDate() === 1 || d2.getDay() === 1;
      const next1 = new Date(s0 + (i + 1) * 864e5);
      const show = first || (days <= 14 ? !near(next1) || i === days - 1 : dd.getDay() === 1 && !first && next1.getDate() !== 1 && new Date(s0 + (i - 1) * 864e5).getDate() !== 1);
      head.append(h("span", { class: "g-day" + (wk ? " wk" : ""), style: `left:${i / days * 100}%;width:${100 / days}%`,
        text: show ? (first ? dd.toLocaleDateString(loc(), { month: "short" }) : String(dd.getDate())) : "" }));
    }
    const clip = (a, b) => [Math.max(0, a), Math.min(100, b)];
    const rows = d.rows.map(r => {
      const track = h("div", { class: "g-track" });
      const ps = r.plan_start || r.plan_end, pe = r.plan_end;
      const tone = r.overdue ? "danger" : { DONE: "success", CANCELLED: "muted", WAITING_APPROVAL: "warning" }[r.status] || "primary";
      if (ps && pe) { const [a, b] = clip(pos(ps), pos(pe) + 100 / days); if (b > a) track.append(h("i", { class: "g-plan " + tone, style: `left:${a}%;width:${b - a}%` })); }
      const ae = r.actual_end || (r.actual_start && ["PLANNED", "IN_PROGRESS", "WAITING_APPROVAL"].includes(r.status) ? d.today : null);
      if (r.actual_start && ae) { const [a, b] = clip(pos(r.actual_start), pos(ae) + 100 / days); if (b > a) track.append(h("i", { class: "g-act " + tone, style: `left:${a}%;width:${b - a}%` })); }
      if (r.overdue && pe) { const [a, b] = clip(pos(pe) + 100 / days, now + 100 / days); if (b > a) track.append(h("i", { class: "g-late", style: `left:${a}%;width:${b - a}%` })); }
      return h("div", { class: "g-row", tabindex: 0, title: `#${r.id} ${r.title}\n${r.owner || t("noOwner")} · ${tr(r.status_label)}\n${day(r.plan_start)} → ${day(r.plan_end)}`,
        onclick: () => taskCard(r.id), onkeydown: e => { if (e.key === "Enter") taskCard(r.id); } },
        h("div", { class: "g-label" }, h("b", { text: `#${r.id} ${r.title}` }), h("span", { class: "muted small", text: `${r.owner || t("noOwner")} · ${tr(r.status_label)}` })), track);
    });
    const today_ = now >= 0 && now <= 100 ? h("i", { class: "g-today", style: `left:calc(var(--g-label) + (100% - var(--g-label)) * ${(now + 50 / days) / 100})` }) : null;
    box.replaceChildren(h("div", { class: "g-row g-top" }, h("div", { class: "g-label" }), head),
      ...(rows.length ? rows : [h("div", { class: "muted", style: "padding:16px", text: t("noneInRange") })]), today_ || "");
    legend.textContent = `${fill("nTasks", { n: d.rows.length })} · ${fill("nLate", { n: d.rows.filter(r => r.overdue).length })} · ${t("legendG")}`;
  }
  await load();
};

// ================================================================ Reports
ROUTES.reports = async (root, key = "department") => {
  const KEYS = [["department", t("rDept")], ["place", t("rPlace")], ["owner", t("rOwner")], ["category", t("rCat")], ["variance", t("rVar")]];
  if (!KEYS.some(([k]) => k === key)) key = "department";
  header(root, "reports", [linkBtn(t("excel"), "download", "/api/x/report?key=" + key)]);
  const K = [kpi(t("kRate"), "check", "success"), kpi(t("kOnTime"), "clock", "primary"), kpi(t("kLateSum"), "alert", "danger"), kpi(t("kVar"), "activity", "warning")];
  const box = h("div"), note = h("div", { class: "muted small" });
  root.append(h("div", { class: "bar" }, seg(KEYS, key, v => go("#/reports/" + v))), h("div", { class: "kpis" }, K), card(null, null, null, box, note));
  live(() => load());
  async function load() {
    const d = await rd("report", { key }), sm = d.summary;
    K[0].set(pct(sm.completion_rate), `${sm.done} / ${sm.total - sm.cancelled}`);
    K[1].set(pct(sm.on_time_rate), t("inFinished"));
    K[2].set(fill("days", { n: fmt(d.late_days) }), fill("nowLate", { n: sm.overdue }), sm.overdue ? "danger" : "");
    K[3].set(d.avg_variance === null ? "—" : (d.avg_variance > 0 ? "+" : "") + fill("days", { n: fmt(d.avg_variance) }), d.avg_variance === null ? t("noVar") : t("varSub"));
    const rate = v => ({ node: h("b", { class: v === null ? "" : v >= 80 ? "tone-success" : v >= 50 ? "tone-warning" : "tone-danger", text: pct(v) }), v: v ?? -1 });
    if (key === "variance") {
      box.replaceChildren(table([{ t: t("colNo") }, { t: t("colTitle"), wrap: 1 }, { t: t("colDept") }, { t: t("colOwner") }, { t: t("cPlan"), n: 1 },
        { t: t("cActual"), n: 1 }, { t: t("cVar"), n: 1 }, { t: t("cLateDays"), n: 1 }, { t: t("cEnd") }],
        d.rows.map(r => ({ key: r.id, cells: [{ t: "#" + r.id, v: r.id }, r.title, r.department, r.owner, r.plan_days, r.actual_days,
          { node: h("b", { class: r.variance_days > 0 ? "tone-danger" : "tone-success", text: (r.variance_days > 0 ? "+" : "") + r.variance_days }), v: r.variance_days },
          { t: r.late_days || "0", v: r.late_days }, { t: day(r.actual_end), v: r.actual_end }] })), { onOpen: id => taskCard(id) }).el);
      note.textContent = t("varNote");
    } else {
      box.replaceChildren(table([{ t: KEYS.find(k => k[0] === key)[1], b: 1 }, { t: t("cTotal"), n: 1 }, { t: t("cDone"), n: 1 }, { t: t("cOngoing"), n: 1 },
        { t: t("cLate"), n: 1 }, { t: t("cCancel"), n: 1 }, { t: t("cCompletion"), n: 1 }, { t: t("cOnTime"), n: 1 }, { t: t("cLateDays"), n: 1 }],
        d.rows.map((g, i) => ({ key: i, cells: [g.name === "—" ? "—" : tr(g.name), g.total, g.done, g.ongoing,
          { node: h("b", { class: g.overdue ? "tone-danger" : "", text: String(g.overdue) }), v: g.overdue }, g.cancelled,
          rate(g.completion_rate), rate(g.on_time_rate), g.late_days] }))).el);
      note.textContent = t("groupNote");
    }
  }
  await load();
};

// ================================================================ Departments
ROUTES.departments = async root => {
  header(root, "departments", [btn(t("newDept"), "plus", "primary", () => edit(null))]);
  let d = await rd("departments");
  let cur = null;
  const units = table([{ t: t("placeH"), b: 1 }, { t: t("openH"), n: 1 }, { t: t("sharedWith") }], [], { select: "single" });
  const uTitle = h("b", { text: t("unitsCard") }), uSub = h("div", { class: "sub", text: t("pickDept") });
  const uPick = sel([]);
  const fillPick = () => uPick.replaceChildren(...[["", t("pickUnit")], ...d.places.map(n => [n, n])].map(([v, l]) => h("option", { value: v, text: l })));
  const tb = table([{ t: t("deptName"), b: 1 }, { t: t("manager") }, { t: t("peopleH"), n: 1 }, { t: t("unitH"), n: 1 }, { t: t("openH"), n: 1 }, { t: t("lateH"), n: 1 },
    { t: t("totalH"), n: 1 }, { t: t("status") }], [], { select: "single", onOpen: id => edit(d.rows.find(x => x.id === id)), onSelect: k => showUnits(k[0]) });
  async function showUnits(id) {
    cur = d.rows.find(x => x.id === id) || null;
    uTitle.textContent = cur ? `${t("unitsCard")} · ${cur.name}` : t("unitsCard");
    const rows = cur ? await rd("department_places", { id: cur.id }).catch(e => { fail(e); return []; }) : [];
    uSub.textContent = cur ? fill("nUnits", { n: rows.length }) : t("pickDept");
    units.setRows(rows.map(r => ({ key: r.name, cells: [r.name, r.open, r.others.join(", ") || "—"] })));
  }
  const link = async (body, after) => {
    if (!cur) return fail(new Error(t("pickDept")));
    try { await act("place_link", { id: cur.id, ...body }); await reload(); } catch (e) { if (after) return after(e); fail(e); }
  };
  const newUnit = () => { const i = inp("text", "", { maxlength: 120 });
    dialog(t("newUnit"), form([[t("placeH"), i]]), [{ text: t("save"), onclick: () => link({ new: 1, name: i.value }, async e => {
      if (/Benzer|Similar/.test(e.message) && await ask(e.message + "\n\n" + t("similarQ"))) link({ new: 1, name: i.value, confirm: 1 }); else fail(e); }) }]); };
  const unitsCard = card(null, null, null, h("div", { class: "hd" }, h("div", { class: "tt" }, uTitle, uSub)), units.el,
    h("div", { class: "bar" }, uPick, btn(t("addUnit"), "plus", "primary", () => uPick.value ? link({ name: uPick.value, on: 1 }) : fail(new Error(t("pickUnit")))),
      btn("", "plus", "", newUnit, t("newUnit"))),
    h("div", { class: "bar" }, btn(t("removeUnit"), "x", "", () => selRow(units, name => link({ name, on: 0 })))),
    h("p", { class: "muted small", text: t("unitsHint") }));
  const fillT = () => tb.setRows(d.rows.map(x => ({ key: x.id, cls: x.active ? "" : "dim", cells: [x.name,
    x.manager || { node: h("span", { class: "tone-warning", text: t("none") }), v: "" }, x.people, x.places || { t: "—", v: 0 }, x.open,
    { node: h("b", { class: x.overdue ? "tone-danger" : "", text: String(x.overdue) }), v: x.overdue }, x.total,
    { node: pill(x.active ? t("inUse") : t("outUse"), x.active ? "success" : ""), v: x.active ? 0 : 1 }] })), true);
  async function reload() { d = await rd("departments"); fillT(); fillPick(); if (cur) { tb.select(cur.id); await showUnits(cur.id); } }
  live(reload);
  function edit(x) {
    const name = inp("text", x ? x.name : "", { maxlength: 80 });
    const mgr = sel([["", t("noManager")], ...d.managers.map(m => [m.id, m.name])], x ? x.manager_id ?? "" : "");
    dialog(x ? x.name : t("newDept"), h("div", { class: "col" }, form([[t("deptName"), name], [t("manager"), mgr]]),
      h("p", { class: "muted small", text: t("mgrHint") })), [{ text: t("save"), icon: "check", onclick: async () => {
        await act("department_save", { id: x ? x.id : null, name: name.value, manager_id: mgr.value }); await reload(); } }]);
  }
  const main = card(null, null, null, tb.el, h("div", { class: "bar" },
    btn(t("edit"), "edit", "", () => selRow(tb, id => edit(d.rows.find(x => x.id === id)))),
    btn(t("showTasks"), "check-square", "", () => selRow(tb, id => go("#/tasks/all/dept-" + id))),
    btn(t("deactivate") + " / " + t("activate"), "archive", "", () => selRow(tb, async id => {
      const x = d.rows.find(r => r.id === id);
      try { await act("department_active", { id, active: !x.active }); await reload(); } catch (e) { fail(e); } }))));
  root.append(h("div", { class: "row fill" }, h("div", { class: "w3" }, main), h("div", { class: "w2" }, unitsCard)));
  fillT(); fillPick();
  if (d.rows.length) { tb.select(d.rows[0].id); await showUnits(d.rows[0].id); }
};

// ================================================================ Lists (task categories)
ROUTES.picklists = async (root, tab = "values", kind = "category") => {
  if (!["category", "place"].includes(kind)) kind = "category";
  header(root, "picklists");
  const d = await rd("picklists", { kind });
  const similar = tab === "similar";
  const rows = similar ? d.similar.flatMap((g, i) => g.map(r => ({ ...r, group: i }))) : d.rows;
  const place = kind === "place";
  const tb = table([{ t: place ? t("placeH") : t("catH"), b: 1 }, { t: t("usesH"), n: 1 }, { t: t("status") }, ...(place ? [{ t: t("deptH") }] : [])],
    rows.map(r => ({ key: r.name, cells: [place ? r.name : tr(r.name), r.uses,
      similar ? `${t("group")} ${r.group + 1}` : r.builtin ? t("builtin") : r.active ? t("active") : t("passive"),
      ...(place ? [(r.departments || []).join(", ") || t("sharedAll")] : [])] })), { select: "single" });
  const ed = async (body, after) => { try { await act("picklist_edit", { kind, ...body }); render(); } catch (e) { if (after) return after(e); fail(e); } };
  const nameDialog = (title, value, onSave) => { const i = inp("text", value || ""); dialog(title, form([[t("catName"), i]]), [{ text: t("save"), onclick: () => onSave(i.value) }]); };
  const bar = similar ? [btn(t("merge"), "copy", "primary", () => selRow(tb, async name => {
    const r = rows.find(x => x.name === name), others = rows.filter(x => x.group === r.group && x.name !== name).map(x => x.name);
    if (others.length && await ask(`${others.join(", ")} → ${name}`)) ed({ action: "merge", name, others }); }))]
    : [btn(kind === "place" ? t("newPlace") : t("newCat"), "plus", "primary", () => nameDialog(kind === "place" ? t("newPlace") : t("newCat"), "", v => ed({ action: "add", name: v }, async e => {
      if (/Benzer|Similar/.test(e.message) && await ask(e.message + "\n\n" + t("similarQ"))) ed({ action: "add", name: v, confirm: true }); else fail(e); }))),
      btn(t("fix"), "edit", "", () => selRow(tb, name => { const r = rows.find(x => x.name === name); if (r.builtin) return fail(new Error(tr("Hazır seçenekler değiştirilemez")));
        nameDialog(t("fix"), name, v => ed({ action: "rename", old: name, name: v })); })),
      btn(t("makePassive") + " / " + t("makeActive"), "archive", "", () => selRow(tb, name => { const r = rows.find(x => x.name === name); ed({ action: "active", name, active: !r.active }); }))];
  root.append(h("div", { class: "bar" }, seg([["category", t("cats")], ["place", t("places")]], kind, v => go(`#/picklists/${tab}/${v}`)),
    h("span", { class: "grow" }), seg([["values", t("values")], ["similar", t("similar")]], tab, v => go(`#/picklists/${v}/${kind}`))),
    card(null, similar ? (rows.length ? t("mergeHint") : t("noSimilar")) : null, null, tb.el, can("lists") ? h("div", { class: "bar" }, ...bar) : null));
  root.lastChild.classList.add("fill");
};

// ================================================================ Audit log
ROUTES.audit_log = root => auditLog(root, true);
function auditLog(root, own) {                         // own page, or the Audit log tab of Users
  let days = "30";
  const s = srch(t("auditSearch"));
  const tb = table([{ t: t("time") }, { t: t("userH") }, { t: t("op") }, { t: t("detail"), wrap: 1 }], [], { sort: 0, desc: 1 });
  live(() => load());
  const load = async () => { const rows = await rd("audit", { days, q: s.input.value }).catch(e => { fail(e); return []; });
    tb.setRows(rows.map((r, i) => ({ key: i, cells: [{ t: dt(r.ts), v: r.ts }, { node: h("span", { class: "tone-warning", text: r.username || t("system") }), v: r.username }, tr(r.action_label), r.detail] }))); };
  s.input.addEventListener("input", debounce(load));
  if (own) header(root, "audit_log");
  root.append(h("div", { class: "bar" }, seg([["7", t("d7")], ["30", t("d30")], ["365", t("year")], ["0", t("all")]], days, v => { days = v; load(); })), s, card(null, null, null, tb.el));
  root.lastChild.classList.add("fill");
  load();
}

// ================================================================ Users
ROUTES.users = async (root, tab = "list") => {
  const d = await rd("users");
  const K = [kpi(t("kUsers"), "users", "primary"), kpi(t("kActive"), "user-check", "success"), kpi(t("kLocked"), "lock", "danger"), kpi(t("kPw"), "alert", "warning")];
  const act_ = d.rows.filter(x => x.active).length, lock = d.rows.filter(x => x.locked).length, pw = d.rows.filter(x => x.must_change).length;
  K[0].set(fmt(d.rows.length), t("accounts")); K[1].set(fmt(act_), `${d.rows.length - act_} ${t("passives")}`); K[2].set(fmt(lock), lock ? "" : t("noLocked")); K[3].set(fmt(pw), "");
  const pwShow = r => r && r.password && info(t("tempPw"), h("h2", { text: r.password }));
  const edit = x => {
    const isNew = !x; x = x || { username: "", full_name: "", role: "STAFF", active: true, must_change: true, web_access: false, department_id: null, email: "" };
    const un = inp("text", x.username, { disabled: !isNew }), fn = inp("text", x.full_name), role = sel(d.roles.map(r => [r.key, tr(r.label)]), x.role);
    const dept = sel([["", t("noDept")], ...d.departments.map(p => [p.id, p.name])], x.department_id ?? "");
    const mail = inp("email", x.email || "", { placeholder: t("emailPh") });
    const ac = chk(x.active, t("accActive")), mc = chk(x.must_change, t("mustChange")), wa = chk(x.web_access, t("webAccess"));
    dialog(isNew ? t("newUser") : x.username, form([[t("kUsers"), un], [t("fullName"), fn], [t("role"), role], [t("colDept"), dept], [t("email"), mail],
      isNew ? null : [null, ac], isNew ? null : [null, mc], [null, wa]]),
      [{ text: t("save"), icon: "check", onclick: async () => {
        const common = { full_name: fn.value, role: role.value, web_access: wa.input.checked, department_id: dept.value, email: mail.value };
        if (isNew) pwShow(await act("user_create", { username: un.value, ...common }));
        else await act("user_update", { id: x.id, active: ac.input.checked, must_change: mc.input.checked, ...common });
        render(); } }]);
  };
  header(root, "users", [btn(t("newUser"), "plus", "primary", () => edit(null))]);
  root.append(h("div", { class: "kpis" }, K), h("div", { class: "bar" }, seg([["list", t("tUsers")], ["roles", t("tRoles")], ["audit", t("tAudit")]], tab, v => go("#/users/" + v))));
  if (tab === "roles") {
    root.append(card(null, null, null, table([{ t: t("perm"), wrap: 1 }, ...d.roles.map(r => ({ t: tr(r.label), c: 1 }))],
      d.matrix.map((m, i) => ({ key: i, cells: [tr(m.perm), ...d.roles.map(r => ({ node: m.roles[r.key] ? h("b", { class: "tone-success", text: "✓" }) : h("span", { class: "faint", text: "—" }) }))] }))).el,
      ...d.roles.map(r => h("div", { class: "small" }, h("b", { text: tr(r.label) + ": " }), tr(r.info)))));
    return;
  }
  if (tab === "audit") return auditLog(root, false);
  const s = srch(t("userSearch")), role = sel([["", t("allRoles")], ...d.roles.map(r => [r.key, tr(r.label)])]);
  const detail = h("div", { class: "card" }, h("b", { text: t("detailCard") }), h("div", { class: "muted", text: t("pickUser") }));
  const tb = table([{ t: t("kUsers"), b: 1 }, { t: t("fullName") }, { t: t("role") }, { t: t("colDept") }, { t: t("status") }, { t: t("lastLogin") }, { t: t("openTasksH"), n: 1 }], [],
    { select: "single", onSelect: k => show(k[0]), detail: () => detail });
  const fillU = () => { const q = s.input.value.toLocaleLowerCase(loc());
    tb.setRows(d.rows.filter(x => (!role.value || x.role === role.value) && (!q || `${x.username} ${x.full_name}`.toLocaleLowerCase(loc()).includes(q)))
      .map(x => ({ key: x.id, cells: [x.username, x.full_name, tr(x.role_label), x.department || "—",
        { node: h("b", { class: x.status === "Aktif" ? "tone-success" : x.status === "Kilitli" ? "tone-danger" : "tone-warning", text: tr(x.status) }), v: x.status },
        dt(x.last_login), { t: x.open_tasks, v: x.open_tasks }] })), true); };
  s.input.addEventListener("input", debounce(fillU)); role.addEventListener("change", fillU);
  async function show(id) {
    const x = d.rows.find(r => r.id === id), acts = await rd("user_activity", { username: x.username }).catch(() => []);
    const ri = d.roles.find(r => r.key === x.role) || {};
    detail.replaceChildren(h("b", { text: t("detailCard") }), h("h3", { text: x.full_name }),
      h("div", { class: "muted small", text: `${x.username} · ${t("created")} ${day(x.created_at)} · ${t("lastLogin").toLowerCase()} ${dt(x.last_login)}` + (x.email ? ` · ${x.email}` : "") }),
      h("div", { class: "bar" }, pill(x.role_label, "primary"), x.department ? pill(x.department) : null, pill(x.status, x.status === "Aktif" ? "success" : "warning"), x.web_access ? pill("Web", "primary") : null),
      h("div", { class: "small", text: tr(ri.info || "") }), h("b", { text: t("recentAct") }),
      acts.length ? h("div", { class: "list small scrollbox" }, acts.map(a => h("div", {}, h("span", { class: "muted", text: dts(a.ts) + "  " }), a.text))) : h("div", { class: "muted", text: t("noAct") }));
  }
  const withSel = fn => () => selRow(tb, async id => { try { await fn(d.rows.find(r => r.id === id)); } catch (e) { fail(e); } });
  root.append(h("div", { class: "row fill" }, h("div", { class: "w3" }, card(null, null, null, h("div", { class: "bar" }, s, role), tb.el,
    h("div", { class: "bar" }, btn(t("edit"), "edit", "", withSel(edit)), btn(t("resetPw"), "lock", "", withSel(async x => pwShow(await act("user_reset", { id: x.id })))),
      btn(t("unlock"), "unlock", "", withSel(async x => { await act("user_unlock", { id: x.id }); render(); })),
      btn(t("passiveAct"), "archive", "", withSel(async x => { await act("user_update", { id: x.id, full_name: x.full_name, role: x.role, active: !x.active, must_change: x.must_change, web_access: x.web_access, department_id: x.department_id, email: x.email }); render(); })),
      h("span", { class: "grow" }), btn(t("delete"), "trash", "danger", withSel(async x => { if (await ask(t("delete") + " · " + x.username)) { await act("user_delete", { id: x.id }); render(); } }))))),
    h("div", { class: "w2" }, detail)));
  fillU();
};
