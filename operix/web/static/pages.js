// Copyright (c) 2026 Selim Birincioğlu. MIT License.
// OPERIX web pages — the desktop's pages with the same services and the same words: management dashboard, tasks and
// the task card, calendar (time line), reports, departments, lists, users, audit log.
// Data is always written with textContent (never innerHTML).
"use strict";
Object.assign(L, {
  hello: "Merhaba,", scopeAll: "tüm birimler", scopeDept: "biriminiz", scopeMine: "size atanan işler",
  newTask: "Yeni iş", mine: "Bana atananlar", all: "Tümü", choose: "Önce listeden bir satır seçin",
  kTotal: "Toplam iş", kDone: "Tamamlanan", kOngoing: "Devam eden", kOverdue: "Geciken", kCancelled: "İptal edilen",
  kPriority: "Yüksek / kritik", recorded: "kayıtlı iş", rate: "oran", waitingN: "onay bekliyor", inPlan: "plan içinde",
  pastPlan: "termin geçti", noOverdue: "geciken iş yok", withReason: "nedeniyle kayıtlı", openHigh: "açık · yüksek / kritik",
  attention: "Dikkat gerektiren işler", attentionSub: "Satıra tıklayınca iş açılır", vOverdue: "Geciken", vDueSoon: "Yaklaşan",
  vWaiting: "Onay bekleyen", noLate: "✓ Geciken iş yok.", noSoon: "Bitişi yaklaşan iş yok.", noWaiting: "Onayınızı bekleyen iş yok.",
  showAll: "Tümünü göster", statusCard: "İş durumu", statusSub: "Tüm işlerin dağılımı", completion: "Tamamlanma oranı",
  onTime: "Zamanında bitirme", flow: "Haftalık akış", flowSub: "Açılan ve biten işler (son 12 hafta)", opened: "Açılan",
  finished: "Biten", lateFinished: "Geç biten", depts: "Birimler", people: "Personel", openTasks: "Açık işler",
  lateTasks: "Geciken işler", recentCard: "Son değişen işler", recentSub: "Kim, hangi işte, ne zaman", allTasks: "Tüm işler",
  noTasksYet: "Henüz iş yok. 'Yeni iş' ile ilk işi açın.", noAssigned: "Size atanmış iş yok.", noOwner: "sorumlu yok",
  lateBy: "{n} iş günü gecikti", doneOn: "bitti {d}", lateFin: "{n} iş günü geç", cancelledW: "iptal", noDate: "tarih yok",
  dueToday: "bugün bitmeli", daysLeft: "{n} iş günü kaldı", onTimeW: "zamanında", lateDoneW: "{n} iş günü geç bitti",
  vOpen: "Açık", vMine: "Bana atanan", vDone: "Tamamlanan", vCancelled: "İptal", searchTasks: "İş no, tanım, kişi, birim ara…",
  allDepts: "Tüm birimler", allOwners: "Tüm sorumlular", allPrios: "Tüm öncelikler", highPlus: "Yüksek + kritik",
  allCats: "Tüm kategoriler", colNo: "No", colTitle: "İş tanımı", colDept: "Birim", colOwner: "Sorumlu",
  colPlace: "Hat / bölge", allPlaces: "Tüm hatlar / bölgeler", noPlace: "— hat / bölge yok —", rPlace: "Hat / bölge",
  places: "Hatlar / bölgeler", newPlace: "Yeni hat / bölge", values: "Değerler", placeH: "Hat / bölge",
  colPrio: "Öncelik", colStatus: "Durum", colProgress: "İlerleme", colPlanEnd: "Termin", colWhen: "Süre durumu",
  unassigned: "atanmadı", nTasks: "{n} iş", nLate: "{n} geciken", excel: "Excel'e aktar", openTask: "İşi aç",
  editTask: "İşi düzenle", fTitle: "İş tanımı", fDesc: "Açıklama", fCat: "Kategori", fStart: "Plan başlangıç",
  fEnd: "Termin", noDept: "— birim yok —", noOwnerOpt: "— sorumlu yok —", noCat: "— kategori yok —",
  titlePh: "Kısa ve açık bir iş tanımı (örn. Pres 2 kamera montajı)", descPh: "Kapsam, yapılacaklar, dikkat edilecekler (isteğe bağlı)",
  formHint: "Termin zorunludur: geçtiği hâlde biten iş kendiliğinden 'Gecikti' olur. Sorumluya atandığı bildirilir.",
  taskN: "İş #{n}", opener: "açan", tDesc: "Açıklama", tNotes: "Notlar", tFiles: "Dosyalar", tHistory: "Geçmiş",
  noDesc: "Açıklama yok.", noNotes2: "Henüz not yok.", notePh: "Not yazın: ilerleme, sorun, gecikme nedeni…", addNote: "Ekle",
  addFile: "Dosya / fotoğraf ekle", removeFile: "Kaldır", removed: "kaldırıldı", noFiles: "Dosya yok.",
  iOwner: "Sorumlu", iDept: "Birim", iPlanStart: "Plan başlangıç", iPlanEnd: "Plan bitiş", iActStart: "Gerçek başlangıç",
  iActEnd: "Gerçek bitiş", iPlanDays: "Plan süresi", iActDays: "Gerçek süre", iVariance: "Sapma", iLate: "Gecikme",
  iApproved: "Onaylayan", iProgress: "İlerleme", none: "yok", days: "{n} gün",
  aEdit: "Düzenle", aStart: "Başlat", aProgress: "İlerleme", aComplete: "Tamamlandı", aApprove: "Onayla",
  aReturn: "Geri gönder", aReopen: "Yeniden aç", aCancel: "İptal et",
  msgOverdue: "⛔ Termin {n} iş günü önce geçti; iş hâlâ bitmedi.",
  msgWaiting: "✔ Sorumlu işi tamamladı; birim yöneticisinin onayını bekliyor.", msgCancelled: "İptal nedeni: {x}",
  msgToday: "Bugün bitmeli.", msgLeft: "Bitişe {n} gün kaldı.",
  qStart: "İşe başladığınız tarih (bugün veya önce).", qStartDate: "Başlangıç",
  qProgress: "İşin yüzde kaçı bitti? Not eklerseniz işin notlarına yazılır.", qProgressNote: "Ne yapıldı, ne kaldı (isteğe bağlı)",
  qCompleteSelf: "İş doğrudan kapanır (onay yetkiniz var).", qCompleteMgr: "İş, birim yöneticisinin onayına gider.",
  qCompleteDate: "Gerçek bitiş tarihi zorunludur.", qEndDate: "Bitiş tarihi", qResult: "Yapılan iş, sonuç (isteğe bağlı)",
  qApprove: "İş kapanır, raporlara ve arşive geçer.", qApproveNote: "Onay notu (isteğe bağlı)",
  qReturn: "İş sorumlusuna geri döner ve yeniden 'Devam ediyor' olur.", qReturnNote: "Neyin eksik olduğunu yazın",
  qCancel: "İş silinmez; iptal nedeniyle birlikte kayıtta kalır.", qCancelNote: "İptal nedeni",
  qReopen: "İş 'Devam ediyor' olur; bitiş tarihi ve onay temizlenir (geçmişte kalır).", qReopenNote: "Yeniden açma nedeni",
  todoCard: "Yapmanız gerekenler", todoSub: "Sizi bekleyen işler, önce yapılacaklar üstte · satıra tıklayınca ilgili sayfa açılır",
  todoNone: "Şu an sizi bekleyen bir şey yok. ✓", todoGo: "Aç", nLateTodo: "{n} gecikmiş",
  qReopenDue: "Termin geçmiş: yeniden yapılacak iş için yeni termin seçin.", qReopenTell: "Sorumluya bildirilir.",
  note: "Not", reason: "Neden", needReason: "Nedenini kısaca yazın", time: "Zaman", userH: "Kullanıcı", change: "Değişiklik",
  oldV: "Eski", newV: "Yeni", size: "Boyut", addedBy: "Ekleyen", fileH: "Dosya",
  calTitle: "Takvim", w2: "2 hafta", month: "Ay", q3: "3 ay", today2: "Bugün", back: "Geri", fwd: "İleri",
  w1: "1 hafta", m6: "6 ay", y1: "1 yıl", rangeFrom: "Başlangıç tarihi", rangeTo: "Bitiş tarihi",
  backHalf: "Geri (görünen aralığın yarısı)", fwdHalf: "İleri (görünen aralığın yarısı)", lgDrag: "sürükleyerek kaydırın · Ctrl + tekerlek: yakınlaştır",
  openOnly: "Açık işler", allTasks2: "Tüm işler", noneInRange: "Bu aralıkta iş yok",
  gNone: "Gruplama yok", gDept: "Birime göre", gOwner: "Sorumluya göre", gPlace: "Hat / bölgeye göre",
  lateWd: "{n} iş günü gecikti", lateG: "Termin geçti (0 iş günü)", leftWd: "Termine {n} iş günü kaldı.", passedG: "geçti",
  delayMissingG: "gecikme nedeni eksik", planG: "Plan", actualG: "Gerçek",
  lgRun: "devam ediyor", lgWait: "beklemede / onay bekliyor", lgHold: "askıda", lgDone: "tamamlandı", lgLate: "gecikti",
  lgProg: "çubuğun içi: ilerleme", lgAct: "alttaki ince çizgi: gerçekleşen", lgFu: "takip tarihi", lgFirst: "ilk termin",
  lgDelay: "gecikme", lgClick: "tıklayınca ya da Enter ile iş açılır",
  rDept: "Birim", rOwner: "Personel", rCat: "Kategori", rVar: "Plan / gerçek süre", kRate: "Tamamlanma oranı",
  saveVersion: "Sürüm kaydet", saveVersionTip: "Raporun bu hâlini değişmez bir sürüm olarak sakla", versions: "Kayıtlı sürümler",
  versionsNote: "Kaydedildiği andaki hâliyle; sonradan değişen veriler kayıtlı sürümü değiştirmez. Açmak için satıra çift tıklayın.",
  noVersions: "Kayıtlı sürüm yok.", formulaV: "formül sürümü", nRowsWd: "süreler iş günü · {n} satır", rKindR: "Rapor", rows2: "Satır",
  rFlow: "Akış ve darboğaz", rClosing: "Kapanış kalitesi", cfdT: "Kümülatif akış", cfdSub: "Hafta sonlarında durumlara göre iş sayısı (son 12 hafta)",
  stagesT: "Aşamalar", stagesSub: "Şu an bekleyen işler ve bekleme süreleri (iş günü) · ayrıntı için kartın üzerine gelin",
  mainLane: "Ana akış", sideLane: "Engeller ve kararlar", bottleneckTag: "Darboğaz", waitingNow: "iş bekliyor",
  noneWaiting: "bekleyen yok", spNow: "ort. {a} · en uzun {m}", spDone: "biten: {n} · ort. {a}", noRecord: "kayıt yok",
  spTip: "Biten bekleme: {n} · ort. {a} · medyan {m} · %85 sınırı {p}", weeksT: "Gelen ve biten iş",
  weeksSub: "Haftalık: açılan işler ve gerçek bitişi olan işler", arrivedW: "Gelen", diffW: "Fark", inProcess: "Süreçte",
  gPeople: "Kişiler", gDates: "Tarihler", gDurations: "Süreler", gFollow: "Takip",
  verdictB: "Darboğaz: {s} — şu an {n} iş bekliyor, ortalama {a}.", verdictNone: "Şu an hiçbir aşamada bekleyen iş yok.",
  rMachine: "Makine / ekipman", rDelays: "Gecikmeler", rPareto: "Gecikme nedenleri", rQuality: "Veri kalitesi",
  paretoSub: "Geciken iş sayısına göre, en çok görülen önce", rSlips: "Geç başlama ve hedefler", qSlipWhy: "Ne oldu, neden kaydı (zorunlu)", qLateStart: "Plan başlangıcı {d} idi: geç başlamanın nedenini girin.",
  qLateStartUpd: "Plan başlangıcı geçti: ilerleme girince iş başlar, geç başlamanın nedenini girin.",
  qTargetMissed: "Takip tarihi ({d}) geçti: nedenini girin", qDueMissed: "Termin ({d}) geçti: nedenini, sıradaki adımı ve takip tarihini girin",
  needNextFollow: "Termin geçti: sıradaki adımı ve takip tarihini girin", qComplete: "eksiksizlik: dolu zorunlu alanlar",
  qValid: "geçerlilik: bulgusuz işler", qChecked: "bulgulu iş · {n} iş denetlendi", qFindings: "bulgu (bir işte birden çok olabilir)",
  kOnTime: "İlk termin başarısı", kLateSum: "Toplam gecikme", kVar: "Ortalama sapma", inFinished: "biten işler içinde",
  nowLate: "{n} iş şu an gecikmede", varSub: "gerçek − plan (biten işler)", noVar: "biten ve planı olan iş yok",
  cTotal: "Toplam", cDone: "Tamamlanan", cOngoing: "Devam eden", cLate: "Geciken", cCancel: "İptal",
  cCompletion: "Tamamlanma", cOnTime: "Zamanında", cLateDays: "Gecikme (gün)", cPlan: "Plan (gün)", cActual: "Gerçek (gün)",
  cVar: "Sapma (gün)", cEnd: "Bitiş", groupNote: "Tamamlanma = tamamlanan ÷ (toplam − iptal). Zamanında = plan bitiş tarihinde ya da önce biten işlerin oranı.",
  varNote: "Biten ve plan başlangıcı olan işler. Sapma = gerçekleşen süre − planlanan süre.",
  newDept: "Yeni birim", deptName: "Ad", manager: "Yönetici", noManager: "— yönetici yok —", peopleH: "Kişi",
  openH: "Açık iş", lateH: "Geciken", totalH: "Toplam iş", inUse: "Kullanımda", outUse: "Kullanım dışı",
  showTasks: "İşlerini göster", deactivate: "Kullanımdan kaldır", activate: "Kullanıma al",
  mgrHint: "Yönetici, birimin tamamlanan işlerini onaylar. Yönetici yoksa onaylar sistem yöneticilerine gider.",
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
  allSeen: "hepsi görüldü", myTasks: "Öncelikli işlerim", myTasksSub: "Önce yapılacaklar: gecikme nedeni eksik, takibi gelen, geciken, bugün biten, yeni · satıra tıklayınca iş açılır",
  myNotes: "Bildirimlerim", myNotesSub: "Okunmamış · tıklayınca iş açılır ve okundu sayılır",
  assignedSub: "Başkasına verdiğiniz açık işler · görmeyenler önce", approveCard: "Onayımı bekleyenler",
  approveSub: "Tamamlandı bildirilen işler", noMine: "Size atanmış açık iş yok. ✓", noNotesH: "Yeni bildirim yok. ✓",
  noAssignedH: "Başkasına verdiğiniz açık iş yok.", noApprove: "Onayınızı bekleyen iş yok. ✓", newB: "Yeni",
  atApproval: "onayda", unseen: "Henüz görmedi", seenAgo: "Gördü · {x}", finishedOn: "bitti {d}",
  justNow: "az önce", minAgo: "{n} dk önce", hourAgo: "{n} sa önce", dayAgo: "{n} gün önce",
  unitsCard: "Hatlar / bölgeler", pickDept: "Birim seçin", nUnits: "{n} hat / bölge", sharedWith: "Ortak olduğu",
  pickUnit: "— hat / bölge seçin —", addUnit: "Ekle", newUnit: "Yeni hat / bölge", removeUnit: "Birimden çıkar",
  unitsHint: "Yeni hat / bölge bu birime eklenir. Hiçbir birime bağlı olmayan hat tüm birimlerde ortak kullanılır. Çıkarmak işlere dokunmaz.",
  unitH: "Hat", deptH: "Birim", sharedAll: "Ortak (tüm birimler)",
  vHold: "Beklemede", proposeTask: "İş öner", proposeTip: "Kendi işinizi açın; plan yöneticinin onayına gider",
  colMachine: "Makine", fMachine: "Makine / ekipman", noMachine: "— makine / ekipman yok —",
  fDue: "Termin", fApproval: "Kapanış", approvalMine: "Tamamlanınca onayıma gelsin", fReason: "Neden",
  reasonPh: "Termin değiştiyse nedeni (ilk termin geçmişte kalır)", sendForApproval: "Onaya gönder",
  proposeHint: "Planınız birim yöneticisinin onayına gider; onaylanınca termin ilk termin olarak sabitlenir. İş bitince kapanışı da onaylanır.",
  preview: "Ön izleme", previewTip: "Raporun yazdırılacak hâli: yazdırın ya da PDF kaydedin", exportTo: "Dışa aktar",
  reportsH: "Raporlar", unitW: "Birim",
  planApprovalH: "Plan onayı", closeApprovalH: "Kapanış onayı", requested: "İstenen", finishedLate: "geç bitti",
  iFirstDue: "İlk termin", iDue: "Güncel termin", iRequester: "Açan", iNext: "Sonraki aksiyon", iFollow: "Takip tarihi",
  iApproval: "Kapanış onayı", needed: "gerekli", notNeeded: "gerekmez", unknownW: "bilinmiyor", nRev: "{n} revizyon",
  iLateFirst: "Gecikme (ilk termine göre)", wd: "{n} iş günü",
  tDelays: "Gecikme ve bekleme", tRequests: "Talepler", delayRecs: "Gecikme kayıtları", holdRecs: "Bekleme ve askı dönemleri",
  noDelays: "Gecikme kaydı yok.", noHolds: "Bekleme dönemi yok.", noRequests: "Talep yok.", resolved: "çözüldü", openW: "açık",
  ongoingW: "sürüyor", reqOpen: "karar bekliyor", reqOk: "onaylandı", reqNo: "reddedildi", hStart: "Başladı", hKind: "Tür",
  hParty: "Beklenen", hEnd: "Bitti", hDays: "İş günü", dReason: "Neden", dNote: "Açıklama", dSource: "Kaynak",
  dAction: "Aksiyon", dFollow: "Takip", dState: "Durum", rKind: "Talep", rValue: "Değer", rReason: "Gerekçe", rBy: "İsteyen",
  rDecision: "Karar", aPlanOk: "Planı onayla", aUpdate: "Güncelle", aHold: "Beklet", aResume: "Devam ettir",
  aSuspend: "Askıya al", aDelay: "Gecikme bildir", aRequest: "Talep", aReject: "Reddet",
  qPlanOk: "İş planlanmış iş olur; termin ilk termin olarak sabitlenir.",
  qUpdate: "İlerleme, yapılanlar ve sıradaki adım. Not eklerseniz işin notlarına yazılır.",
  qNext: "Sıradaki adım (örn. Parça montajı ve test)",
  qHold: "İş ilerleyemiyorsa (parça, servis, başka birim…) bekletin. Termin durmaz; bekleme süresi ayrıca kayıtlı kalır.",
  qHoldReason: "Neden bekliyor (örn. Yedek parça bekleniyor)", qParty: "Kimi / neyi bekliyor (örn. Tedarikçi, Satın alma)",
  qResume: "İş yeniden 'Devam ediyor' olur; bekleme dönemi kapanır.", qResumeNote: "Engel nasıl çözüldü",
  qSuspend: "Yönetici kararıyla durdurulur; ilk termin silinmez, gecikme sayılmaya devam eder.", qSuspendNote: "Askıya alma nedeni",
  qDelay: "Gecikme kendiliğinden görünür; burada nedenini, kaynağını ve ne yapılacağını kaydedersiniz.",
  qDelayMgr: "Revize termin hemen uygulanır.", qDelayStaff: "Revize termin yöneticinin onayına talep olarak gider.",
  qDelayNote: "Ne oldu, neden gecikti (zorunlu)", qSourceName: "Hangi birim / tedarikçi", qImpact: "Etkisi (örn. Hat 1 planlı duruşa kaydı)",
  qAction: "Gecikmeyi gidermek için ne yapılacak (zorunlu)", qActionOwner: "Aksiyon sorumlusu", qRevised: "Revize termin",
  noSource: "— kaynak —", qImpactL: "Etki",
  qCompleteDirect: "İş doğrudan kapanır.", qResultReq: "Yapılan iş, sonuç (zorunlu)", qSolution: "Çözüm", noSolution: "— çözüm türü —",
  qLate: "İş ilk terminden ({d}) sonra bitiyor: gecikme nedenini girin.", qLateWhy: "Neden geç bitti (zorunlu)",
  qRequest: "Termin ve sorumlu değişikliğine birim yöneticisi karar verir. Karar verilene kadar iş olduğu gibi kalır.",
  qNewDue: "Yeni termin", qNewOwner: "Yeni sorumlu", qWhy: "Gerekçe (zorunlu)", send: "Gönder",
  qDecideOk: "Talebi onayla", qDecideNo: "Talebi reddet", qRejectNote: "Reddetme gerekçesi",
  qRejectPlan: "Öneriyi reddet", msgProposed: "Bu iş önerildi; birim yöneticisinin plan onayını bekliyor.",
  msgHold: "{s}: {r}", msgParty: " · bekleniyor: {p}", msgFollow: "Takip tarihi ({d}) geçti; durumu güncelleyin.",
  msgNoReason: " Gecikme nedeni ve aksiyonu girilmedi — 'Gecikme bildir' ile kaydedin.", msgOverdueNoDays: "⛔ Termin geçti; iş hâlâ bitmedi.",
  needResult: "Yapılan işi / sonucu yazın", needAction: "Yapılacak aksiyonu yazın", needNote: "Açıklamayı yazın",
  lateNoReason: " · neden yok", lateW: "Termin geçti (0 iş günü)", lateDoneNoDays: "geç bitti", tResult: "Sonuç", tQuality: "Veri kalitesi",
  wkDays: "Pzt,Sal,Çar,Per,Cum,Cmt,Paz", kMyOpen: "Açık işlerim",
  iSupport: "Destek", aSupport: "Destek personeli", current: "Şu an",
  qSupport: "Destek verenler işi görür, not ve dosya ekler; iş sorumlusunun kalır, destek verenin iş sayısına eklenmez.",
  qRequest2: "Birim yöneticisi karar verir; karar verilene kadar iş olduğu gibi kalır. Parça, servis ve duruş talepleri onaylanınca yöneticiye aksiyon açılır.",
  qDate: "Tarih", qPerson: "Kişi", qNewPrio: "Yeni öncelik", qWhatL: "Ne gerekiyor", qWhat: "Ne gerekiyor (örn. 6205 rulman, 2 adet)",
  tRisk: "Risk ve aksiyon", risksH: "Riskler", actionsH: "Aksiyonlar", decisionsH: "Kararlar", linksH: "Bağımlılıklar",
  addRisk: "Risk ekle", updRisk: "Güncelle", addAction: "Aksiyon ekle", actDone: "Yapıldı", actVerify: "Doğrula",
  askDecision: "Karar talebi", saveDecision: "Kararı kaydet", addLink: "Bağımlılık ekle", noRisks: "Risk kaydı yok.",
  noActions: "Aksiyon yok.", noDecisions: "Karar talebi yok.", noLinks: "Bağımlılık yok.", riskT: "Risk", catT: "Kategori",
  probT: "Olasılık", impT: "Etki", levelT: "Seviye", prevT: "Önlem", fallbackT: "Alternatif", whyT: "Gerekçe",
  noPrev: "önlem yok", riskPh: "Risk (örn. Yedek parça tedarikinde gecikme)", prevPh: "Önleyici aksiyon (örn. İkinci tedarikçiden teklif)",
  fallbackPh: "Alternatif plan (isteğe bağlı)", whyPh: "Gerekçe: neden bu olasılık ve etki (isteğe bağlı)",
  qRisk: "Henüz gerçekleşmemiş olası bir olay. Seviye nitel matristen gelir (puan değildir); kritik riskte yöneticiye hemen bildirim gider.",
  qRiskState: "Durum ve önlem sonrası kalan risk", residP: "Kalan olasılık", residI: "Kalan etki", noResid: "— kalan risk değerlendirilmedi —",
  qRiskNote: "Ne oldu / neden (gerçekleşti ve kapatıldı için zorunlu)", actionT: "Aksiyon", actionPh: "Aksiyon (örn. Duruş tarihini üretimle teyit et)",
  qAction2: "Düzeltici / önleyici aksiyon: kim, neyi, ne zamana kadar yapacak. Yapılınca yönetici doğrular.", dueT: "Termin",
  noRiskLink: "— bir riske bağlı değil —", qActNote: "Ne yapıldı / kanıt (isteğe bağlı)", qActCancel: "İptal nedeni",
  decisionT: "Beklenen karar", authorityT: "Yetkili", targetT: "Hedef", decidedT: "Karar", waitingW: "bekleniyor",
  qDecision: "İşin ilerlemesi için beklenen yönetim kararı; yönetici karar verene kadar açık kalır.",
  decisionPh: "Beklenen karar (örn. Revizyon mu, yeni parça mı?)", authorityPh: "Yetkili (örn. Birim yöneticisi, Satın alma)",
  decisionGiven: "Verilen karar", qLink: "Bu iş, seçilen işe bağlıdır (ön koşul). Döngü oluşturan bağımlılık eklenmez; tarihler kendiliğinden değişmez.",
  beforeT: "Ön koşul işi", kindT: "Tür", lagT: "Gecikme / örtüşme (iş günü)", dirT: "Yön", waitsFor: "bekliyor (ön koşul)",
  waitedBy: "bunu bekliyor", notDone: "bitmedi", doneW: "tamam", remove: "Kaldır", needRisk: "Riskin tanımını yazın",
  needActionT: "Aksiyonu yazın", needDecision: "Beklenen kararı yazın", needWhat: "Ne olduğunu kısaca yazın",
  rkOpen: "Açık risk", rkCritical: "Kritik risk", rkActLate: "Geciken aksiyon", rkDecisions: "Bekleyen karar",
  rkWarnings: "Erken uyarı", rkCritPath: "Kritik yoldaki iş", vRisks: "Riskler", vActions: "Aksiyonlar", vDecisions: "Kararlar",
  vWarnings: "Erken uyarılar", vCritical: "Kritik yol", matrixT: "Risk matrisi", matrixSub: "Açık riskler · olasılık × etki · hücreye tıklayınca liste süzülür",
  probImp: "Olasılık \\ Etki", noPrevN: "{n} riskte önlem yok", allPrev: "hepsinde önlem var", critLevel: "kritik seviyede",
  nOpenActs: "{n} açık aksiyon", decisionWait: "yönetim kararı bekleniyor", signalNote: "sinyal, kesin gecikme değil",
  estEnd: "tahmini bitiş {d}", noDeps: "bağımlı iş yok", signalT: "Sinyal", esT: "En erken başlangıç", efT: "En erken bitiş",
  floatT: "Bolluk", estT: "Tahmini bitiş", verifyWait: " · doğrulama bekliyor", askerT: "İsteyen", plusWd: "+{n} iş günü",
  riskNote: "Seviye nitel matristen gelir (puan değildir). Kritik güvenlik riskinde matris beklenmeden İSG prosedürü uygulanır.",
  actNote: "Açık ve doğrulama bekleyen aksiyonlar; termini geçen kırmızı. Yapıldı / doğrulama iş kartının 'Risk ve aksiyon' sekmesinden.",
  decNote: "Haftalık toplantıda karar gerektiren işler ayrı gündemdir; hedef tarihi geçen kırmızı.",
  warnNote: "Erken uyarılar risk sinyalidir, kesin gecikme tahmini değildir.",
  cpNote: "Bağımlı açık işler, bugünden itibaren iş günüyle: bolluk = geç başlangıç − erken başlangıç; 0 kritik yoldur, eksi değer termine plana göre yetişilemeyeceğini gösterir. Tarihler kendiliğinden değiştirilmez.",
  kOpenAll: "Açık işler", kSoon7: "Yaklaşan terminler", kDecideAll: "Karar bekleyen", kMissing: "Gecikme nedeni eksik",
  allMachines: "Tüm makineler", weekFlow: "Haftalık faaliyet", weekFlowSub: "Açılan ve biten işler (son 12 hafta)",
  openNow: "Hafta sonunda açık iş: {n}", loadCard: "İş yükü dağılımı", loadSub: "Dönemde biten + bugün açık işler, duruma göre",
  ganttCard: "Gantt özeti", ganttSub: "Açık yüksek / kritik işler · gri: ilk plan · kırmızı: gecikme", noGantt: "Açık yüksek / kritik iş yok",
  perfCard: "Dönem performansı", kAvgFinish: "Ort. tamamlama süresi", kAvgDelay: "Ort. gecikme süresi", kComplete: "Veri eksiksizliği",
  qCard: "Veri kalitesi", qSub: "Düzeltilmesi gereken kayıtlar", details: "Ayrıntı", openToday: "bugün açık", doneInPeriod: "dönemde biten",
  next7: "önümüzdeki 7 gün", decideKinds: "plan, kapanış, talep", missingSub: "geciken işte neden yok", allRecorded: "hepsi kayıtlı",
  prevSame: "önceki dönem: {n} · değişmedi", prevDelta: "önceki dönem: {n} · {a} {d}", inNFinished: "{n} biten iş içinde",
  wdFinished: "iş günü (biten işler)", wdLate: "iş günü (geciken işler)", validityN: "geçerlilik {x}",
  qHead: "Eksiksizlik {x} · {n} / {m} işte bulgu", noFindings: "✓ Bulgu yok.", kToday: "Bugünkü termin", kHold: "Bekleyen", kDecide: "Kararımı bekleyen",
  nOngoing: "{n} devam ediyor", assignedToMe: "bana atanan", nNoReason: "{n} işte neden eksik", weekN: "bu hafta {n} iş",
  holdOrSuspended: "beklemede / askıda", decideCard: "Kararımı bekleyenler", decideSub: "Plan onayı, kapanış onayı ve talepler",
  noDecide: "Kararınızı bekleyen bir şey yok. ✓", planApproval: "plan onayı", closeApproval: "kapanış onayı",
  proposedBy: "{n} önerdi · termin {d}", weekLoad: "Bu haftaki iş yoğunluğum", weekLoadSub: "Termini bu hafta olan açık işlerim, güne göre",
  myStates: "İşlerimin durum dağılımı", myStatesSub: "Bana atanan bütün işler", reasonMissing: "neden eksik",
  followLate: "takip geçti", atPlanApproval: "plan onayında", nextShort: "sıradaki:",
  pushOn: "Masaüstü bildirimlerini aç", pushTip: "Tarayıcı açıkken yeni iş atandığında Windows bildirimi de çıkar",
});

// ---------------------------------------------------------------- shared helpers
const pill = (text, tn) => h("span", { class: "pill " + (tn || ""), text: tr(text) });
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const selRow = (tb, fn) => { const k = tb.selected()[0]; if (k === undefined) return toast(t("choose"), "err"); return fn(k); };
const fileB64 = f => new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = no; r.readAsDataURL(f); });
const fill = (key, vals) => Object.entries(vals).reduce((s, [k, v]) => s.replace("{" + k + "}", v), t(key));
const PRIO_TONE = { LOW: "", NORMAL: "", HIGH: "warning", CRITICAL: "danger" };
const PRIO_ORDER = { CRITICAL: 0, HIGH: 1, NORMAL: 2, LOW: 3 };
const toneOf = r => r.overdue ? "danger" : r.tone === "neutral" ? "" : r.tone;
function svgEl(tag, attrs) { const e = document.createElementNS("http://www.w3.org/2000/svg", tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); return e; }
const lateText = r => r.late_days ? fill("lateBy", { n: r.late_days }) : t("lateW");
function remainingText(r) {
  if (r.due_today) return t("dueToday");
  if (r.days_left === 0) return t("iDue") + ": " + day(r.plan_end);
  return fill("daysLeft", { n: r.days_left });
}
function whenText(r) {                                   // work days: '3 iş günü gecikti', 'bugün bitmeli', '2 iş günü kaldı'
  if (r.overdue) return lateText(r);
  if ((r.status === "DONE" || r.status === "WAITING_APPROVAL") && r.actual_end)
    return fill("doneOn", { d: day(r.actual_end) }) + (r.late_first ? " · " + fill("lateFin", { n: r.late_first }) : "");
  if (r.status === "CANCELLED") return t("cancelledW");
  if (r.days_left === null || r.days_left === undefined) return t("noDate");
  return remainingText(r);
}
function whenCell(r) {
  if (r.overdue) return { node: h("b", { class: "tone-danger", text: lateText(r) + (r.delay_missing ? t("lateNoReason") : "") }), v: -r.late_days - 1 };
  if (r.status === "DONE" || r.status === "WAITING_APPROVAL")
    return { node: h("span", { class: r.on_time === false ? "tone-warning" : "tone-success",
      text: r.late_first ? fill("lateDoneW", { n: r.late_first }) : r.on_time === false ? t("lateDoneNoDays") : t("onTimeW") }), v: 1e5 + (r.late_first || 0) };
  if (r.status === "CANCELLED" || r.status === "PROPOSED" || r.days_left === null) return { t: "—", v: 1e6 };
  return { node: h("span", { class: r.due_soon ? "tone-warning" : "", text: remainingText(r) }), v: r.days_left };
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
  const who = [r.owner || t("noOwner"), r.machine || r.department].filter(Boolean).join(" · ");
  const tn = r.overdue ? "danger" : r.status === "WAITING_APPROVAL" || r.due_soon ? "warning" : "muted";
  return h("a", { class: "li", href: "#/tasks/open", onclick: e => { e.preventDefault(); taskCard(r.id); } },
    h("div", { class: "main" }, h("b", { text: `#${r.id}  ${r.title}` }), h("div", { class: "muted small", text: `${who} · ${t("fDue").toLowerCase()} ${day(r.plan_end)}` })),
    r.delay_missing ? pill(t("reasonMissing"), "danger") : null,
    r.priority === "HIGH" || r.priority === "CRITICAL" ? pill(r.priority_label, PRIO_TONE[r.priority]) : null,
    pill(r.status === "PROPOSED" ? t("planApproval") : whenText(r), tn));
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
  header(root, "home", [newTaskBtn(), push, btn("", "refresh", "ghost", () => load(), t("refresh"))], `${t("hello")} ${first}`, `${today} · ${t("hSub")}`);
  let D0 = await rd("home");
  const works = D0.works;                     // staff / someone with tasks of their own: personal tiles and charts
  const spec = !works ? [] : [["open", "kMyOpen", "check-square", "primary", "#/tasks/mine"], ["done", "kDone", "check", "success", "#/tasks/done"],
    ["overdue", "kMyLate", "alert", "danger", "#/tasks/mine"], ["today", "kToday", "calendar", "warning", "#/tasks/mine"],
    ["hold", "kHold", "clock", "warning", "#/tasks/hold"], ["new", "kNew", "inbox", "primary", "#/tasks/mine"],
    ...(can("task_approve") && works ? [["approve", "kDecide", "check", "warning", "#/tasks/waiting"]] : []),
    ...(can("task_create") && works ? [["assigned", "kAssigned", "user-check", "primary", null]] : [])];
  const K = {};
  for (const [key, title, icon, tone, to] of spec) {
    K[key] = kpi(t(title), icon, tone);
    if (to) { K[key].classList.add("click"); K[key].tabIndex = 0; K[key].onclick = () => go(to); K[key].onkeydown = e => { if (e.key === "Enter") go(to); }; }
  }
  const mine = h("div", { class: "list" }), notes = h("div", { class: "list" }), assigned = h("div", { class: "list" }), approve = h("div", { class: "list" });
  const week = h("div"), state = h("div");
  const readAll = h("button", { type: "button", class: "btn link", text: t("markRead"), onclick: async () => {
    try { await act("notifications_read", {}); await load(); refreshShell(); } catch (e) { fail(e); } } });
  const lower = [can("task_create") ? h("div", { class: can("task_approve") ? "w3" : "grow" }, card(t("kAssigned"), t("assignedSub"), [], assigned)) : null,
    can("task_approve") ? h("div", { class: can("task_create") ? "w2" : "grow" }, card(t("decideCard"), t("decideSub"),
      [linkBtn(t("all"), null, "#/tasks/waiting", "link")], approve)) : null].filter(Boolean);
  const charts = h("div", { class: "row" }, h("div", { class: "w3" }, card(t("weekLoad"), t("weekLoadSub"), [], week)),
    h("div", { class: "w2" }, card(t("myStates"), t("myStatesSub"), [], state)));
  const todo = h("div", { class: "list todo-grid" });
  const notesCard = card(t("myNotes"), t("myNotesSub"), [readAll], notes);
  root.append(card(t("todoCard"), t("todoSub"), [], todo));
  if (works) root.append(h("div", { class: "kpis" }, Object.values(K)),
    h("div", { class: "row" }, h("div", { class: "w3" }, card(t("myTasks"), t("myTasksSub"), [linkBtn(t("all"), null, "#/tasks/mine", "link")], mine)),
      h("div", { class: "w2" }, notesCard)),
    ...(lower.length ? [h("div", { class: "row" }, ...lower)] : []), charts);
  else {                                      // a manager: decisions next to the notifications, then the tasks given
    const dec = can("task_approve") ? h("div", { class: "w3" }, card(t("decideCard"), t("decideSub"), [linkBtn(t("all"), null, "#/tasks/waiting", "link")], approve)) : null;
    root.append(h("div", { class: "row atop" }, dec, h("div", { class: (dec ? "w2" : "grow") + " col" }, notesCard,
      ...(can("task_create") ? [card(t("kAssigned"), t("assignedSub"), [], assigned)] : []))));
  }
  const when = r => pill(whenText(r), r.overdue ? "danger" : r.due_soon ? "warning" : "muted");
  const line = (id, title, sub, pills, onclick, note) => h("a", { class: "li", href: "#/tasks/open", onclick: e => { e.preventDefault(); onclick ? onclick() : taskCard(id); } },
    h("div", { class: "main" }, h("b", { text: title }), h("div", { class: "muted small", text: sub }), note ? h("div", { class: "quote", text: note }) : null), ...pills);
  const list = (box, rows, make, empty, more, n = 8) => box.replaceChildren(...(rows.length ? rows.slice(0, n).map(make) : [h("div", { class: "muted", text: t(empty) })]),
    ...(rows.length > n && more ? [linkBtn(`${t("showAll")} (${rows.length})`, null, more, "link")] : []));
  const DAYS = t("wkDays").split(",");
  async function load() {
    const d = D0 || await rd("home"), c = d.counts;
    D0 = null;
    todo.replaceChildren(...(d.todo.length ? d.todo.map(x => h("a", { class: "li", href: x.web },
      pill(fmt(x.count), x.tone), h("div", { class: "main" }, h("b", { text: tr(x.title) + (x.late ? " · " + fill("nLateTodo", { n: x.late }) : "") }),
        h("div", { class: "muted small", text: tr(x.hint) })), h("span", { class: "muted", text: t("todoGo") }))) : [h("div", { class: "muted", text: t("todoNone") })]));
    const plans = d.approve.filter(r => r.status === "PROPOSED"), closings = d.approve.filter(r => r.status !== "PROPOSED");
    const decisions = [[t("planApprovalH"), plans.map(r => ["task", r])], [t("closeApprovalH"), closings.map(r => ["task", r])],
      [t("tRequests"), d.requests.map(r => ["req", r])]].flatMap(([head, rows]) => rows.length ? [["head", `${head} (${rows.length})`], ...rows] : []);
    list(notes, d.notices, n => line(n.task_id, tr(n.text), agoText(n.ts), [pill(n.title, NOTE_TONE[n.kind] || "primary")], async () => {
      try { await act("notifications_read", { ids: [n.id] }); } catch (e) { /* opened anyway */ }
      refreshShell(); if (n.task_id) taskCard(n.task_id); else load();
    }), "noNotesH");
    readAll.hidden = !d.notices.length;
    list(assigned, d.assigned, r => line(r.id, `#${r.id}  ${r.title}`, [r.owner, r.place || r.department, tr(r.status_label), `%${r.progress}`].filter(Boolean).join(" · "),
      [r.seen === false ? pill(t("unseen"), "warning") : r.seen ? pill(fill("seenAgo", { x: agoText(r.seen_at) }), "success") : null, when(r)]), "noAssignedH", "#/tasks/open");
    list(approve, decisions, ([kind, r]) => kind === "head" ? h("div", { class: "list-head", text: r })
      : kind === "req"
      ? line(r.task_id, `#${r.task_id}  ${r.title}`, [r.shown && r.shown !== "—" ? `${t("requested")}: ${r.shown}` : "", r.requester || r.username, dt(r.ts)].filter(Boolean).join(" · "),
        [pill(tr(r.label), "warning")], null, r.reason)
      : r.status === "PROPOSED" ? line(r.id, `#${r.id}  ${r.title}`, fill("proposedBy", { n: r.owner || "—", d: day(r.plan_end) }), [pill(t("planApproval"), "primary")])
      : line(r.id, `#${r.id}  ${r.title}`, `${r.owner || t("noOwner")} · ${fill("finishedOn", { d: day(r.actual_end) })}`,
        [pill(t("closeApproval"), "warning"), r.actual_end && r.plan_end && r.actual_end > r.plan_end ? pill(t("finishedLate"), "danger") : null]),
      "noDecide", "#/tasks/waiting", 11);
    if (!works) return;
    K.open.set(fmt(c.open), fill("nOngoing", { n: c.ongoing }));
    K.done.set(fmt(c.done), t("assignedToMe"), "success");
    K.overdue.set(fmt(c.overdue), c.overdue ? (c.delay_missing ? fill("nNoReason", { n: c.delay_missing }) : t("pastPlan")) : t("noMyLate"), c.overdue ? "danger" : "success");
    K.today.set(fmt(c.today), fill("weekN", { n: c.week }), c.today ? "warning" : "");
    K.hold.set(fmt(c.hold), c.hold ? t("holdOrSuspended") : t("noneWaiting"), c.hold ? "warning" : "");
    K.new.set(fmt(c.new), t(c.new ? "notOpened" : "noNew"), c.new ? "primary" : "");
    K.approve?.set(fmt(c.approve), t(c.approve ? "waitsYou" : "noneWaiting"), c.approve ? "warning" : "");
    K.assigned?.set(fmt(c.assigned), c.unseen ? fill("nUnseen", { n: c.unseen }) : c.assigned_late ? fill("nLateA", { n: c.assigned_late }) : t("allSeen"),
      c.unseen ? "warning" : c.assigned_late ? "danger" : "");
    list(mine, d.mine, r => line(r.id, `#${r.id}  ${r.title}`, [[r.machine, r.category ? tr(r.category) : "", r.place].filter(Boolean).join(" · "), tr(r.status_name), `%${r.progress}`,
      r.next_action ? `${t("nextShort")} ${r.next_action}` : ""].filter(Boolean).join(" · "),
      [r.new ? pill(t("newB"), "primary") : null, r.delay_missing ? pill(t("reasonMissing"), "danger") : r.follow_up_late ? pill(t("followLate"), "warning") : null,
        r.priority === "HIGH" || r.priority === "CRITICAL" ? pill(r.priority_label, PRIO_TONE[r.priority]) : null,
        r.status === "WAITING_APPROVAL" ? pill(t("atApproval"), "warning") : r.status === "PROPOSED" ? pill(t("atPlanApproval"), "warning") : when(r)]), "noMine", "#/tasks/mine");
    const ws = new Date(d.week_start + "T00:00:00");
    week.replaceChildren(hbars(d.week.map((n, i) => [`${DAYS[i]} ${day(new Date(ws.getFullYear(), ws.getMonth(), ws.getDate() + i)).slice(0, 5)}`, n])));
    const st = d.status;
    state.replaceChildren(st.done + st.ongoing + st.hold + st.overdue ? donutChart([[t("kDone"), st.done, "--success"], [t("kOngoing"), st.ongoing, "--primary"],
      [t("vHold"), st.hold, "--warning"], [t("kOverdue"), st.overdue, "--danger"]]) : h("div", { class: "muted", text: "—" }));
  }
  await load();
};

// ================================================================ Management dashboard
const BAND_COL = { "Tamamlandı": "--success", "Onay bekliyor": "--warning", "Devam / bekleme": "--primary", "Başlanmamış": "--faint" };
function cfdChart(d) {                                   // cumulative flow: one stacked column per week end (done at the bottom)
  const W = 480, H = 210, bot = 22, n = d.labels.length, cols = d.bands.map(([name]) => BAND_COL[name] || "--muted");
  const tot = d.labels.map((_, i) => d.bands.reduce((a, [, v]) => a + v[i], 0)), max = Math.max(1, ...tot);
  const s = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, class: "chart", preserveAspectRatio: "none" }), slot = W / n, bw = slot * 0.64;
  for (let k = 0; k <= 4; k++) s.append(svgEl("line", { x1: 0, x2: W, y1: H - bot - (H - bot - 8) * k / 4, y2: H - bot - (H - bot - 8) * k / 4, stroke: css("--grid") }));
  d.labels.forEach((l, i) => {
    let y = H - bot;
    const x = slot * i + (slot - bw) / 2;
    d.bands.forEach(([name, v], j) => {
      const hh = (H - bot - 8) * v[i] / max; y -= hh;
      if (!hh) return;
      const r = svgEl("rect", { x, y: y + (j ? 1 : 0), width: bw, height: Math.max(0, hh - (j ? 1 : 0)), fill: css(cols[j]) });
      const ti = svgEl("title", {}); ti.textContent = `${day(l)} · ${tr(name)}: ${v[i]} · ${t("inProcess")}: ${tot[i] - d.bands[0][1][i]}`; r.append(ti); s.append(r);
    });
    if (i % 2 === 0) { const tx = svgEl("text", { x: x + bw / 2, y: H - 6, "font-size": 11, "text-anchor": "middle", fill: css("--muted") }); tx.textContent = String(l).slice(8, 10) + "." + String(l).slice(5, 7); s.append(tx); }
  });
  return h("div", {}, h("div", { class: "legend" }, d.bands.map(([name, v], j) => [name, v, j]).reverse().map(([name, v, j]) =>
    h("span", {}, h("i", { class: "sw", style: `background:${css(cols[j])}` }), ` ${tr(name)} (${fmt(v[n - 1])})`))), s);
}
const wdT = v => v === null || v === undefined ? "—" : fill("wd", { n: fmt(v) });
function stagePipe(stages) {                             // the flow's stages: the main line with arrows, the stops below
  const cardOf = x => h("div", { class: "sp-card" + (x.bottleneck ? " bad" : ""),
    title: tr(x.hint) + "\n" + fill("spTip", { n: x.done, a: wdT(x.avg), m: wdT(x.median), p: wdT(x.p85) }) },
    h("div", { class: "sp-t" }, h("span", { text: tr(x.key) }), x.bottleneck ? h("span", { class: "sp-tag", text: t("bottleneckTag") }) : null),
    h("div", { class: "sp-n" }, h("b", { text: fmt(x.now) }), h("span", { text: t(x.now ? "waitingNow" : "noneWaiting") })),
    h("div", { class: "muted small", text: x.now ? fill("spNow", { a: wdT(x.now_avg), m: wdT(x.now_max) })
      : x.done ? fill("spDone", { n: x.done, a: wdT(x.avg) }) : t("noRecord") }),
    h("div", { class: "sp-bar" }, h("i", { style: `width:${x.share ? Math.max(3, x.share) : 0}%` })));
  return h("div", { class: "sp" }, [["main", "mainLane"], ["side", "sideLane"]].map(([lane, k]) =>
    h("div", {}, h("div", { class: "sp-h", text: t(k) }), h("div", { class: "sp-row sp-" + lane }, stages.filter(x => x.lane === lane).map(cardOf)))));
}
function flowWeeks(w) {                                  // arrived and finished tasks per week, side by side
  const W = 330, H = 210, bot = 22, n = w.labels.length, max = Math.max(1, ...w.arrived, ...w.finished);
  const s = svgEl("svg", { viewBox: `0 0 ${W} ${H}`, class: "chart", preserveAspectRatio: "none" }), slot = W / n, bw = Math.min(10, slot * 0.32);
  for (let k = 0; k <= 4; k++) s.append(svgEl("line", { x1: 0, x2: W, y1: H - bot - (H - bot - 8) * k / 4, y2: H - bot - (H - bot - 8) * k / 4, stroke: css("--grid") }));
  const ser = [[w.arrived, "--primary", t("arrivedW")], [w.finished, "--success", t("finished")]];
  w.labels.forEach((l, i) => {
    const cx = slot * (i + 0.5), diff = w.arrived[i] - w.finished[i];
    ser.forEach(([v, col, name], j) => {
      const hh = (H - bot - 8) * v[i] / max, r = svgEl("rect", { x: cx + (j - 1) * (bw + 2) + 1, y: H - bot - hh, width: bw, height: hh, rx: 2, fill: css(col) });
      const ti = svgEl("title", {}); ti.textContent = `${day(l)} · ${name}: ${fmt(v[i])} · ${t("diffW")}: ${diff > 0 ? "+" : ""}${diff}`;
      r.append(ti); s.append(r);
    });
    if (i % 3 === 0) { const tx = svgEl("text", { x: cx, y: H - 6, "font-size": 11, "text-anchor": "middle", fill: css("--muted") }); tx.textContent = String(l).slice(8, 10) + "." + String(l).slice(5, 7); s.append(tx); }
  });
  return h("div", {}, h("div", { class: "legend" }, ser.map(([v, col, name]) => h("span", {}, h("i", { class: "sw", style: `background:${css(col)}` }),
    ` ${name} (${fmt(v.reduce((a, b) => a + b, 0))})`))), s);
}
function stackBars(rows, parts) {                       // workload: one bar per name, split by state
  if (!rows.length) return h("div", { class: "muted", text: "—" });
  const max = Math.max(1, ...rows.map(([, v]) => v.reduce((a, b) => a + b, 0)));
  return h("div", { class: "list" }, h("div", { class: "legend" }, parts.map(([lb, col]) => h("span", {}, h("i", { class: "sw", style: `background:${css(col)}` }), " " + lb))),
    rows.map(([name, vals]) => h("div", { class: "hbar" }, h("span", { class: "nm", text: name, title: name }),
      h("span", { class: "stack" }, vals.map((v, i) => v ? h("i", { style: `width:${100 * v / max}%;background:${css(parts[i][1])}`, title: `${parts[i][0]}: ${v}`, text: String(v) }) : null)),
      h("b", { text: String(vals.reduce((a, b) => a + b, 0)) }))));
}
function miniGantt(rows, range) {                         // open high / critical: first plan grey, current plan, late red
  if (!rows.length) return h("div", { class: "muted", text: t("noGantt") });
  const [g0, g1] = range.map(s => new Date(s + "T00:00:00")), span = (g1 - g0) / 864e5 + 1;
  const pos = s => { if (!s) return null; const d = (new Date(s + "T00:00:00") - g0) / 864e5; return Math.max(0, Math.min(span, d)) / span * 100; };
  const today = pos(iso(new Date()));
  return h("div", { class: "mg" }, rows.map(r => {
    const a = r.plan_start || r.first_due || r.plan_end, first = r.first_due || r.plan_end;
    const box = h("div", { class: "mg-track" },
      a && first ? h("i", { class: "mg-base", style: `left:${pos(a)}%;width:${Math.max(1, pos(first) + 100 / span - pos(a))}%` }) : null,
      a && r.plan_end ? h("i", { class: "mg-cur " + (r.status === "ON_HOLD" || r.status === "SUSPENDED" ? "hold" : ""),
        style: `left:${pos(r.actual_start || a)}%;width:${Math.max(1, pos(r.plan_end) + 100 / span - pos(r.actual_start || a))}%` }) : null,
      r.overdue ? h("i", { class: "mg-late", style: `left:${pos(r.plan_end) + 100 / span}%;width:${Math.max(1, today + 100 / span - pos(r.plan_end) - 100 / span)}%` }) : null,
      today !== null ? h("i", { class: "mg-today", style: `left:${today + 50 / span}%` }) : null);
    return h("a", { class: "mg-row", href: "#/tasks/open", onclick: e => { e.preventDefault(); taskCard(r.id); } },
      h("span", { class: "nm", text: `#${r.id} ${r.title}`, title: r.title }), box);
  }), h("div", { class: "muted small", text: `${day(range[0])} – ${day(range[1])}` }));
}

// ================================================================ Management dashboard (= desktop DashboardPage)
ROUTES.dashboard = async root => {
  live(() => load());
  const first = (ME.full_name || "").split(/\s+/)[0];
  const today = new Date().toLocaleDateString(loc(), { day: "numeric", month: "long", year: "numeric", weekday: "long" });
  const scope = can("task_all") ? t("scopeAll") : can("task_create") ? t("scopeDept") : t("scopeMine");
  header(root, "dashboard", [can("task_create") ? btn(t("newTask"), "plus", "primary", () => taskForm(null)) : null,
    btn("", "refresh", "ghost", () => load(), t("refresh"))], `${t("hello")} ${first}`, `${today} · ${scope}`);
  let period = "month", groupBy = "owner", attView = "overdue", data = null, filled = false;
  const fPeriod = sel([]), fOwner = sel([]), fMachine = sel([]), fCat = sel([]);
  for (const x of [fPeriod, fOwner, fMachine, fCat]) x.addEventListener("change", () => load());
  const spec = [["open", "kOpenAll", "check-square", "primary", "open"], ["done", "kDone", "check", "success", "done"],
    ["overdue", "kOverdue", "alert", "danger", "overdue"], ["soon", "kSoon7", "calendar", "warning", "due_soon"],
    ["decide", "kDecideAll", "check-square", "warning", "waiting"], ["missing", "kMissing", "flag", "danger", "overdue"]];
  const K = {};
  for (const [key, title, icon, tone, view] of spec) {
    K[key] = kpi(t(title), icon, tone); K[key].classList.add("click"); K[key].tabIndex = 0;
    K[key].onclick = () => go("#/tasks/" + view); K[key].onkeydown = e => { if (e.key === "Enter") K[key].onclick(); };
  }
  const views = [["overdue", t("vOverdue")], ["due_soon", t("vDueSoon")], ...(can("task_approve") ? [["waiting", t("vWaiting")]] : [])];
  const attSeg = seg(views, attView, v => { attView = v; drawAttention(); });
  const grpSeg = seg([], groupBy, v => { groupBy = v; load(); });
  const att = h("div", { class: "list" }), trend = h("div"), loadBox = h("div"), gantt = h("div"), rec = h("div", { class: "list" }), qBox = h("div", { class: "list" });
  const P = { ontime: kpi(t("kOnTime"), "clock", "success"), finish: kpi(t("kAvgFinish"), "activity", "primary"),
    delay: kpi(t("kAvgDelay"), "alert", "danger"), complete: kpi(t("kComplete"), "shield", "success") };
  const perfCard = card(t("perfCard"), "", [], h("div", { class: "kpis" }, Object.values(P)));
  root.append(h("div", { class: "bar" }, fPeriod, fOwner, fMachine, fCat), h("div", { class: "kpis" }, Object.values(K)),
    h("div", { class: "row" }, h("div", { class: "w3" }, card(t("weekFlow"), t("weekFlowSub"), [], trend)),
      h("div", { class: "w2" }, card(t("loadCard"), t("loadSub"), [], grpSeg, loadBox))),
    h("div", { class: "row" }, h("div", { class: "w3" }, card(t("attention"), t("attentionSub"), [attSeg], att)),
      h("div", { class: "w2" }, card(t("ganttCard"), t("ganttSub"), [], gantt))),
    h("div", { class: "row" }, h("div", { class: "w3" }, perfCard),
      h("div", { class: "w2" }, card(t("qCard"), t("qSub"), can("reports") ? [linkBtn(t("details"), null, "#/reports/quality", "link")] : [], qBox))),
    card(t("recentCard"), t("recentSub"), [linkBtn(t("allTasks"), null, "#/tasks/all", "link")], rec));
  function drawAttention() {
    const rows = data.attention[attView] || [];
    attSeg.redraw(views.map(([k, l]) => [k, `${l} (${data.counts[k] || 0})`]));
    att.replaceChildren(...(rows.length ? rows.slice(0, 7).map(taskLine) :
      [h("div", { class: "muted", text: t({ overdue: "noLate", due_soon: "noSoon", waiting: "noWaiting" }[attView]) })]),
      ...(rows.length > 7 ? [linkBtn(`${t("showAll")} (${data.counts[attView]})`, null, "#/tasks/" + attView, "link")] : []));
  }
  const delta = (n, prev, worseUp) => {
    if (prev === null || prev === undefined) return ["", ""];
    const d = n - prev; if (!d) return [fill("prevSame", { n: prev }), ""];
    return [fill("prevDelta", { n: prev, a: d > 0 ? "▲" : "▼", d: Math.abs(d) }), (d > 0) === worseUp ? "danger" : "success"];
  };
  async function load() {
    data = await rd("dashboard", { period: fPeriod.value || period, owner_id: fOwner.value, machine: fMachine.value, category: fCat.value, group_by: groupBy });
    if (!filled) {
      filled = true;
      fPeriod.replaceChildren(...data.periods.map(([k, v]) => h("option", { value: k, text: tr(v) }))); fPeriod.value = data.periods[0][0];
      fOwner.replaceChildren(h("option", { value: "", text: t("allOwners") }), ...data.options.users.map(u => h("option", { value: u.id, text: u.name })));
      fMachine.replaceChildren(h("option", { value: "", text: t("allMachines") }), ...data.options.machines.map(m => h("option", { value: m, text: m })));
      fCat.replaceChildren(h("option", { value: "", text: t("allCats") }), ...data.options.categories.map(c => h("option", { value: c, text: tr(c) })));
      fMachine.hidden = !data.options.machines.length;
      grpSeg.redraw(data.groups_by.map(([k, v]) => [k, tr(v)]));
    }
    const tl = data.tiles;
    let [s1, c1] = delta(tl.open.n, tl.open.prev, true); K.open.set(fmt(tl.open.n), s1 || t("openToday"), c1);
    [s1, c1] = delta(tl.done.n, tl.done.prev, false); K.done.set(fmt(tl.done.n), s1 || t("doneInPeriod"), c1);
    [s1, c1] = delta(tl.overdue.n, tl.overdue.prev, true); K.overdue.set(fmt(tl.overdue.n), s1 || (tl.overdue.n ? t("pastPlan") : t("noOverdue")), c1);
    K.soon.set(fmt(tl.soon.n), t("next7"), tl.soon.n ? "warning" : "");
    K.decide.set(fmt(tl.decide.n), t("decideKinds"), tl.decide.n ? "warning" : "");
    K.missing.set(fmt(tl.missing.n), tl.missing.n ? t("missingSub") : t("allRecorded"), tl.missing.n ? "danger" : "success");
    const tr_ = data.trend;
    trend.replaceChildren(weekChart(tr_), h("div", { class: "muted small", text: fill("openNow", { n: tr_.open[tr_.open.length - 1] || 0 }) }));
    loadBox.replaceChildren(stackBars(data.workload.map(([n, v]) => [n, v]), [[t("kDone"), "--success"], [t("kOngoing"), "--primary"], [t("vHold"), "--warning"], [t("kOverdue"), "--danger"]]));
    gantt.replaceChildren(miniGantt(data.gantt, data.gantt_range));
    const pf = data.performance;
    perfCard.querySelector(".sub")?.remove();
    P.ontime.set(pct(pf.on_time_rate), fill("inNFinished", { n: pf.finished }), (pf.on_time_rate || 0) >= 80 ? "success" : "warning");
    P.finish.set(pf.avg_finish === null ? "—" : fmt(pf.avg_finish), t("wdFinished"));
    P.delay.set(pf.avg_delay === null ? "—" : fmt(pf.avg_delay), t("wdLate"), pf.avg_delay ? "danger" : "");
    P.complete.set(pct(pf.completeness), fill("validityN", { x: pct(pf.validity) }), (pf.completeness || 0) >= 90 ? "success" : "warning");
    const q = data.quality, shown = Object.entries(q.by_rule).filter(([, n]) => n).sort((a, b) => b[1] - a[1]).slice(0, 6);
    qBox.replaceChildren(h("b", { text: fill("qHead", { x: pct(q.completeness), n: q.with_issue, m: q.checked }) }),
      ...(shown.length ? shown.map(([k, n]) => h("div", { class: "bar" }, h("span", { class: "grow", text: tr(q.labels[k]) }), pill(String(n), k === "Q01" || k === "Q04" ? "danger" : "warning")))
        : [h("div", { class: "muted", text: t("noFindings") })]));
    drawAttention();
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
  const VIEWS = [["open", t("vOpen")], ["mine", t("vMine")], ["overdue", t("vOverdue")], ["due_soon", t("vDueSoon")], ["hold", t("vHold")],
    ...(can("task_approve") ? [["waiting", t("vWaiting")]] : []), ["done", t("vDone")], ["cancelled", t("vCancelled")], ["all", t("all")]];
  if (!VIEWS.some(([k]) => k === view)) view = "open";
  const xl = linkBtn(t("excel"), "download", "/api/x/tasks?view=" + view);
  header(root, "tasks", [newTaskBtn(), xl]);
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
  const tb = table([{ t: t("colNo") }, { t: t("colTitle"), b: 1, wrap: 1 }, { t: t("colDept") }, { t: t("colPlace") }, { t: t("colMachine") }, { t: t("colOwner") }, { t: t("colPrio") },
    { t: t("colStatus") }, { t: t("colProgress"), n: 1 }, { t: t("colPlanEnd") }, { t: t("colWhen") }], [],
    { select: "single", onOpen: id => taskCard(id) });
  root.append(h("div", { class: "bar" }, vSeg), card(null, null, null, h("div", { class: "bar" }, s, dept, place, owner, prio, cat), tb.el,
    h("div", { class: "bar" }, count, h("span", { class: "grow" }), btn(t("openTask"), "check-square", "", () => selRow(tb, id => taskCard(id))))));
  root.lastChild.classList.add("fill");
  async function load() {
    const d = await rd("tasks", { view, q: s.input.value, department_id: dept.value, owner_id: owner.value, priority: prio.value, category: cat.value, place: place.value });
    vSeg.redraw(VIEWS.map(([k, l]) => [k, d.counts[k] !== undefined ? `${l} (${d.counts[k]})` : l]));
    tb.setRows(d.rows.map(r => ({ key: r.id, cls: r.status === "CANCELLED" ? "dim" : "", cells: [{ t: "#" + r.id, v: r.id }, r.title, r.department, r.place, r.machine, r.owner || { node: h("span", { class: "tone-warning", text: t("unassigned") }), v: "" },
      { node: r.priority === "NORMAL" ? h("span", { text: tr(r.priority_label) }) : pill(r.priority_label, PRIO_TONE[r.priority]), v: PRIO_ORDER[r.priority] },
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

function newTaskBtn() {                                 // managers open tasks; staff propose their own
  if (can("task_create")) return btn(t("newTask"), "plus", "primary", () => taskForm(null));
  return can("task_propose") ? btn(t("proposeTask"), "plus", "primary", () => taskForm(null), t("proposeTip")) : null;
}

async function editAreas(x, refresh = async () => {}) {
    if (x.role !== "STAFF" || !x.active) return fail(tr("Aktif bir ekip lideri seçin"));
    const options = await rd("engineer_assignments", { id: x.id });
    const place = sel([["", tr("Hat seçin")], ...options.places.map(n => [n, n])]);
    const machine = sel([["", tr("Hat geneli / makine seçilmedi")], ...options.machines.map(n => [n, n])]);
    const list = h("div", { class: "list" });
    const win = dialog(tr("Ekip lideri sorumlulukları") + " · " + x.full_name, h("div", { class: "col" },
      form([[t("colPlace"), place], [t("fMachine"), machine]]), list), [{ text: tr("Sorumluluk ata"), onclick: async () => {
        await act("engineer_assignment", { id: x.id, place: place.value, machine: machine.value, active: true });
        await refresh();
      } }]);
    for (const row of options.rows) list.append(h("div", { class: "bar" },
      h("span", { text: row.place + " · " + (row.machine || tr("Hat geneli")) }),
      btn(tr("Atamayı kaldır"), "minus", "", async () => {
        try { await act("engineer_assignment", { id: x.id, ...row, active: false }); await refresh(); win.close(); await editAreas(x, refresh); }
        catch (e) { fail(e); }
      })));
  }

async function taskForm(task, preset = {}) {
  let opt;
  try { opt = await taskOptions(true); } catch (e) { return fail(e); }
  const x = task || {}, manager = opt.manager, proposal = !manager && !task;
  const title = inp("text", x.title || "", { maxlength: 160, placeholder: t("titlePh") });
  const desc = h("textarea", { rows: 3, placeholder: t("descPh") }); desc.value = x.description || "";
  const engineers = opt.users.filter(u => u.role === "STAFF" && (opt.admin || !opt.my_department || u.department_id === opt.my_department));
  const owners = [["", tr("Ekip lideri seçin")], ...engineers.map(u => [u.id, u.name])];
  if (x.owner_id && !engineers.some(u => u.id === x.owner_id)) owners.push([x.owner_id, x.owner]);
  const owner = sel(owners, x.owner_id ?? (manager ? preset.owner_id : opt.me) ?? "");
  const dept = h("span", { class: "muted" });
  const prio = sel(opt.priorities.map(p => [p.key, tr(p.label)]), x.priority || "NORMAL");
  const cats = [...opt.categories]; if (x.category && !cats.includes(x.category)) cats.push(x.category);
  const cat = sel([["", t("noCat")], ...cats.map(c => [c, tr(c)])], x.category || "");
  const machine = sel([]), place = sel([]);
  const choices = (box, names, empty, keep) => {
    box.replaceChildren(...[["", tr(empty)], ...names.map(n => [n, n])].map(([v, l]) => h("option", { value: v, text: l })));
    box.value = keep || "";
    box.disabled = !names.length;
  };
  const fillMachines = initial => {
    const lines = opt.areas[owner.value] || {};
    const names = [...(lines[place.value] || [])];
    if (initial && x.machine && !names.includes(x.machine)) names.push(x.machine);
    choices(machine, names, place.value && !names.length ? "Bu hatta kayıtlı makine yok" : "Hat geneli / makine seçilmedi", initial ? x.machine : "");
  };
  const fillLines = initial => {
    const person = opt.users.find(u => u.id === Number(owner.value));
    dept.textContent = opt.departments.find(d => d.id === person?.department_id)?.name || "—";
    const names = Object.keys(opt.areas[owner.value] || {});
    if (initial && x.place && !names.includes(x.place)) names.push(x.place);
    choices(place, names, names.length ? "Hat seçin" : "Atanmış hat yok",
      initial && task ? x.place : names.length === 1 ? names[0] : "");
    fillMachines(initial);
  };
  const hint = h("p", { class: "muted small" });
  const manage = btn(tr("Hat ve makine ata"), "plus", "", async () => {
    const lead = engineers.find(u => String(u.id) === owner.value);
    if (!lead) return;
    try {
      await editAreas({ ...lead, active: true, full_name: lead.name }, async () => {
        opt = await taskOptions(true);
        refreshAreas();
      });
    } catch (error) { fail(error); }
  });
  const refreshAreas = (initial = false) => {
    fillLines(initial);
    manage.disabled = !engineers.some(u => String(u.id) === owner.value);
    hint.textContent = tr(owner.value && !Object.keys(opt.areas[owner.value] || {}).length
      ? "Bu ekip lideri için hat bulunamadı. Birimler ekranındaki hat bağlantılarını kontrol edin."
      : "Hat genelindeki işler için makineyi boş bırakın.");
  };
  refreshAreas(true);
  owner.addEventListener("change", () => refreshAreas());
  place.addEventListener("change", () => fillMachines(false));
  const start = inp("date", x.plan_start || (task ? "" : iso(new Date())));
  const end = inp("date", x.plan_end || iso(new Date()), { required: true });
  const approval = h("input", { type: "checkbox" }); approval.checked = x.needs_approval !== false;
  const reason = inp("text", "", { maxlength: 200, placeholder: ["DONE", "CANCELLED"].includes(x.status) ? tr("Kayıt düzeltmesinin nedeni (zorunlu)") : t("reasonPh") });
  owner.disabled = !manager;
  const rows = [[t("fTitle"), title], [t("fDesc"), desc], [tr("Sorumlu ekip lideri"), owner], [tr("Ekip liderinin birimi"), dept],
    [t("colPrio"), prio], [t("colPlace"), place], [t("fMachine"), machine], [t("fCat"), cat], [t("fStart"), start], [t("fEnd"), end]];
  if (task && x.status !== "PROPOSED") rows.push([t("fReason"), reason]);
  if (manager) rows.push([t("fApproval"), h("label", { class: "chk" }, approval, " " + t("approvalMine"))]);
  dialog(task ? `${t("editTask")} · #${task.id}` : proposal ? t("proposeTask") : t("newTask"), h("div", { class: "col" }, form(rows),
    opt.admin ? manage : null, hint), [{ text: proposal ? t("sendForApproval") : t("save"), icon: "check", onclick: async () => {
      const body = { title: title.value, description: desc.value, owner_id: owner.value, priority: prio.value,
        category: cat.value, place: place.value, machine: machine.value, plan_start: start.value,
        plan_end: end.value, needs_approval: approval.checked ? 1 : 0 };
      const r = task ? await act("task_update", { id: task.id, version: x.version, reason: reason.value, ...body }) : await act("task_create", body);
      if (!task && r.id) setTimeout(() => taskCard(r.id), 0);
      if (typeof LIVE === "function") LIVE();
    } }], true);
}

// A small event form: fields [key, label, element]; the OK button checks `check(values)` (an error message or null).
function formDialog(title, text, fields, ok, o = {}) {
  return new Promise(res => {
    let done = false;
    const val = el => el.type === "checkbox" ? el.checked : el.value;
    const d = dialog(title, h("div", { class: "col" }, text ? h("p", { class: "muted", text }) : null,
      form(fields.filter(Boolean).map(([, label, el]) => [label, el]))), [{ text: ok, icon: o.icon || "check", cls: o.cls ?? "primary", onclick: () => {
        const v = Object.fromEntries(fields.filter(Boolean).map(([k, , el]) => [k, el.dataset.input ? val(el.querySelector("input")) : val(el)]));
        const err = o.check ? o.check(v) : null;
        if (err) throw new Error(err);
        done = true; res(v);
      } }]);
    d.box.addEventListener("close", () => { if (!done) res(null); }, { once: true });
  });
}
const area = (ph, rows = 3) => h("textarea", { rows, placeholder: ph });
const longEnough = s => (s || "").trim().length >= 3;

function actionDialog(title, text, o = {}) {             // date / progress / note of a task action → values or null
  return new Promise(res => {
    const date = o.date ? inp("date", o.date, o.ahead ? { min: iso(new Date()) } : { max: iso(new Date()), min: o.min || null }) : null;
    let range = null, val = null;
    if (o.progress !== undefined) {
      range = inp("range", o.progress, { min: 0, max: 100, step: 5 }); val = h("b", { text: "%" + o.progress });
      range.addEventListener("input", () => (val.textContent = "%" + range.value));
    }
    const note = o.note ? h("textarea", { rows: 3, placeholder: o.note }) : null;
    let done = false;
    const d = dialog(title, h("div", { class: "col" }, text ? h("p", { class: "muted", text }) : null, form([
      date ? [o.dateLabel, date] : null, range ? [t("aProgress"), h("div", { class: "bar" }, range, val)] : null,
      note ? [o.required ? t("reason") : t("note"), note] : null, ...(o.extra || [])])), [{ text: o.ok, icon: o.icon || "check", cls: o.cls ?? "primary", onclick: () => {
        if (o.required && (!note.value.trim() || note.value.trim().length < 3)) throw new Error(t("needReason"));
        done = true; res({ date: date ? date.value : null, progress: range ? Number(range.value) : null, note: note ? note.value.trim() : "" });
      } }]);
    d.box.addEventListener("close", () => { if (!done) res(null); }, { once: true });
  });
}

async function taskCard(id) {
  let x, opt;
  try { [x, opt] = await Promise.all([rd("task", { id }), taskOptions()]); } catch (e) { return fail(e); }
  let tab = "desc";
  const body = h("div", { class: "col" });
  const d = dialog(fill("taskN", { n: x.id }), body, [], true);
  const reload = async () => { try { x = await rd("task", { id }); draw(); if (typeof LIVE === "function") LIVE(); } catch (e) { fail(e); } };
  const run = async (name, data) => { try { await act(name, { id, version: x.version, ...data }); await reload(); } catch (e) { fail(e); await reload(); } };
  const wd = n => n === null || n === undefined ? "—" : fill("wd", { n });
  let info_ = [];
  const flowBar = () => {
    const st = x.status, app = x.needs_approval !== false;
    const stages = [];
    if (st === "PROPOSED") stages.push(["PROPOSED", t("planApprovalH")]);
    stages.push(["PLANNED", tr("Planlandı")], ["IN_PROGRESS", tr("Devam ediyor")]);
    if (app) stages.push(["WAITING_APPROVAL", tr("Onay bekliyor")]);
    stages.push(["DONE", tr("Tamamlandı")]);
    const keys = stages.map(s => s[0]);
    const cur = (st === "ON_HOLD" || st === "SUSPENDED") ? keys.indexOf("IN_PROGRESS")
      : st === "CANCELLED" ? -1 : keys.indexOf(st);
    const items = [];
    stages.forEach(([k, lbl], i) => {
      if (i > 0) items.push(h("span", { class: "tf-arr", text: "›" }));
      if (st === "CANCELLED") items.push(h("span", { class: "tf-step", text: lbl }));
      else if (i < cur || (st === "DONE" && i === cur)) items.push(h("span", { class: "tf-step tf-done", text: "✓ " + lbl }));
      else if (i === cur) {
        const active = (st === "ON_HOLD" || st === "SUSPENDED") ? tr(x.status_name) : lbl;
        const tone = x.overdue ? "danger" : (st === "PROPOSED" || st === "ON_HOLD" || st === "SUSPENDED" || st === "WAITING_APPROVAL") ? "warning" : "primary";
        items.push(h("span", { class: "tf-step tf-cur " + tone, text: "● " + active }));
      } else items.push(h("span", { class: "tf-step", text: lbl }));
    });
    return h("div", { class: "tflow" }, ...items);
  };
  function draw() {
    const c = x.can;
    const due = day(x.plan_end) + (x.revisions ? ` (${fill("nRev", { n: x.revisions })})` : "");
    const startKnown = x.actual_start ? day(x.actual_start) : (x.status === "PROPOSED" || x.status === "PLANNED") ? "—" : t("unknownW");
    info_ = [["iOwner", x.owner || t("unassigned")], ["iRequester", x.requester || "—"], ["iFirstDue", day(x.first_due)], ["iDue", due],
      ["iPlanStart", day(x.plan_start)], ["iActStart", startKnown], ["iActEnd", day(x.actual_end)],
      ["iLateFirst", x.late_first ? wd(x.late_first) : t("none")], ["iPlanDays", wd(x.plan_days)], ["iActDays", wd(x.actual_days)],
      ["iNext", x.next_action || "—"], ["iFollow", day(x.follow_up)], ["iApproval", x.needs_approval ? t("needed") : t("notNeeded")],
      ["iSupport", (x.supporters || []).map(s2 => s2.name).join(", ") || "—"],
      ["iApproved", x.approved_by ? `${x.approved_by} · ${dt(x.approved_at)}` : "—"], ["iProgress", "%" + x.progress],
      ["iVariance", x.variance_days === null ? "—" : (x.variance_days > 0 ? "+" : "") + wd(x.variance_days)]];
    const hold = x.holds.find(hh => !hh.ended_at);
    const alert_ = x.overdue ? msg("err", (x.late_days ? fill("msgOverdue", { n: x.late_days }) : t("msgOverdueNoDays")) + (x.delay_missing ? t("msgNoReason") : ""))
      : x.status === "PROPOSED" ? msg("warn", t("msgProposed"))
      : (x.status === "ON_HOLD" || x.status === "SUSPENDED") ? msg("warn", fill("msgHold", { s: tr(x.status_name), r: hold ? hold.reason : "" }) + (hold && hold.party ? fill("msgParty", { p: hold.party }) : ""))
      : x.status === "WAITING_APPROVAL" ? msg("warn", t("msgWaiting"))
      : x.status === "CANCELLED" ? msg("info", fill("msgCancelled", { x: x.cancel_reason }))
      : x.follow_up_late ? msg("warn", fill("msgFollow", { d: day(x.follow_up) }))
      : x.due_soon ? msg("warn", remainingText(x)) : null;
    const openReq = x.requests.filter(r => r.status === "OPEN").length;
    const tabs = seg([["desc", t("tDesc")], ["notes", `${t("tNotes")} (${x.comments.length})`], ["delays", `${t("tDelays")} (${x.delays.length + x.holds.length})`],
      ["requests", `${t("tRequests")} (${openReq || x.requests.length})`], ["files", `${t("tFiles")} (${x.files.filter(f => !f.removed).length})`],
      ["risk", t("tRisk")], ["history", t("tHistory")]], tab, v => { tab = v; draw(); });
    let pane;
    if (tab === "desc") pane = h("div", { class: "col" }, h("p", { class: "wrap", style: "white-space:pre-wrap", text: x.description || t("noDesc") }),
      x.result ? h("div", {}, h("b", { text: t("tResult") + (x.solution_label ? ` (${tr(x.solution_label)})` : "") }), h("p", { style: "white-space:pre-wrap", text: x.result })) : null,
      x.quality_note ? h("p", { class: "tone-warning small", text: `${t("tQuality")}: ${x.quality_note}` }) : null);
    else if (tab === "notes") {
      const ni = inp("text", "", { placeholder: t("notePh") });
      const add = async () => { if (ni.value.trim()) await run("task_comment", { text: ni.value.trim() }); };
      ni.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); add(); } });
      pane = h("div", { class: "col" }, c.comment ? h("div", { class: "bar" }, ni, btn(t("addNote"), "message", "primary", add)) : null,
        x.comments.length ? h("div", { class: "list scrollbox" }, x.comments.map(n => h("div", { class: "li" }, h("div", { class: "main" },
          h("div", { class: "muted small", text: `${dt(n.ts)} · ${n.username}` }), h("div", { style: "white-space:pre-wrap", text: n.text })))))
          : h("div", { class: "muted", text: t("noNotes2") }));
    } else if (tab === "delays") {
      pane = h("div", { class: "col" }, h("b", { text: t("delayRecs") }),
        x.delays.length ? table([{ t: t("time") }, { t: t("dReason") }, { t: t("dNote"), wrap: 1 }, { t: t("dSource") }, { t: t("dAction"), wrap: 1 }, { t: t("dFollow") }, { t: t("dState") }],
          x.delays.map(r => ({ key: r.id, cells: [{ t: dt(r.ts), v: r.ts }, `${tr(r.stage_label)} · ${r.reason} ${tr(r.reason_label)}`, r.note,
            [tr(r.source_kind_label), r.source].filter(Boolean).join(" · "), [r.action, r.action_owner].filter(Boolean).join(" · "), day(r.follow_up),
            { node: pill(r.resolved_at ? t("resolved") : t("openW"), r.resolved_at ? "" : "warning"), v: r.resolved_at ? 1 : 0 }] })), { sort: 0, desc: 1 }).el
          : h("div", { class: "muted", text: t("noDelays") }),
        h("b", { text: t("holdRecs") }),
        x.holds.length ? table([{ t: t("hStart") }, { t: t("hKind") }, { t: t("dReason"), wrap: 1 }, { t: t("hParty") }, { t: t("hEnd") }, { t: t("hDays"), n: 1 }],
          x.holds.map(r => ({ key: r.id, cells: [{ t: dt(r.started_at), v: r.started_at }, tr(r.label), r.reason, r.party,
            r.ended_at ? { t: dt(r.ended_at), v: r.ended_at } : { node: pill(t("ongoingW"), "warning"), v: "" }, r.days] })), { sort: 0, desc: 1 }).el
          : h("div", { class: "muted", text: t("noHolds") }));
    } else if (tab === "requests") {
      const st = { OPEN: ["reqOpen", "warning"], APPROVED: ["reqOk", "success"], REJECTED: ["reqNo", ""] };
      const decide = async (r, ok) => {
        const v = await actionDialog(ok ? t("qDecideOk") : t("qDecideNo"), `${tr(r.label)}: ${r.shown}`,
          { note: ok ? t("qApproveNote") : t("qRejectNote"), required: !ok, ok: ok ? t("aApprove") : t("aReject"), cls: ok ? "primary" : "danger" });
        if (v) { try { await act("task_decide", { request_id: r.id, approve: ok ? 1 : 0, note: v.note }); await reload(); } catch (e) { fail(e); } }
      };
      pane = x.requests.length ? table([{ t: t("time") }, { t: t("rKind") }, { t: t("rValue") }, { t: t("rReason"), wrap: 1 }, { t: t("rBy") }, { t: t("dState") }, { t: t("rDecision"), wrap: 1 }, { t: "" }],
        x.requests.map(r => ({ key: r.id, cells: [{ t: dt(r.ts), v: r.ts }, tr(r.label), r.shown, r.reason, r.requester || r.username,
          { node: pill(t(st[r.status][0]), st[r.status][1]), v: r.status }, [r.decider || r.decided_by, r.decision_note].filter(Boolean).join(" · "),
          { node: r.status === "OPEN" && c.edit ? h("span", { class: "bar" }, btn("", "check", "primary", () => decide(r, true), t("aApprove")),
            btn("", "x", "", () => decide(r, false), t("aReject"))) : h("span"), v: "" }] })), { sort: 0, desc: 1 }).el
        : h("div", { class: "muted", text: t("noRequests") });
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
            }, t("removeFile")) : h("span") }] }))).el : h("div", { class: "muted", text: t("noFiles") }),
        thumbs(x.files));
    } else if (tab === "risk") {
      pane = h("div", { class: "col" }, h("div", { class: "muted", text: t("loading") }));
      riskPane(x, opt, reload).then(el => pane.replaceWith(el)).catch(fail);
    } else pane = table([{ t: t("time") }, { t: t("userH") }, { t: t("change") }, { t: t("oldV"), wrap: 1 }, { t: t("newV"), wrap: 1 }],
      x.history.map((r, i) => ({ key: i, cells: [{ t: dt(r.ts), v: r.ts }, r.username, tr(r.label), r.old, r.new] })), { sort: 0, desc: 1 }).el;
    const acts = [];
    const add = (key, text, icon, cls, fn) => { if (c[key]) acts.push(btn(t(text), icon, cls, fn)); };
    const today = iso(new Date()), later = n => iso(new Date(Date.now() + n * 864e5));
    const users = opt.users.map(u => [u.id, u.name]);
    add("approve_plan", "aPlanOk", "check-square", "primary", async () => { const v = await actionDialog(t("aPlanOk"), t("qPlanOk"), { note: t("qApproveNote"), ok: t("aApprove") });
      if (v) await run("task_plan_ok", { note: v.note }); });
    add("edit", "aEdit", "edit", "", async () => { d.close(); await taskForm(x); });
    // a slip (late start, missed follow-up target, missed deadline) needs its reason: the rows show only then
    const lateRows = () => {
      const reason = sel(Object.entries(x.delay_reasons).map(([code, label]) => [code, `${code} · ${tr(label)}`])), why = area(t("qSlipWhy"), 2);
      const hint = h("p", { class: "tone-danger small" });
      const show = text => {
        for (const el of [reason, why, hint]) {
          el.hidden = !text;
          const lb = el.previousElementSibling;
          if (lb && lb.tagName === "LABEL") lb.hidden = !text;
        }
        hint.textContent = text || "";
      };
      return { rows: [["hint", "", hint], ["late_reason", t("dReason"), reason], ["late_note", t("dNote"), why]], show, on: () => !hint.hidden };
    };
    add("start", "aStart", "play", "", async () => {
      const date = inp("date", today, { max: today }), lr = lateRows();
      const check = () => lr.show(x.plan_start && date.value > x.plan_start ? fill("qLateStart", { d: day(x.plan_start) }) : "");
      date.addEventListener("change", check); setTimeout(check, 0);
      const v = await formDialog(t("aStart"), t("qStart"), [["date", t("qStartDate"), date], ...lr.rows], t("aStart"),
        { check: v => lr.on() && !longEnough(v.late_note) ? t("needReason") : null });
      if (v) await run("task_start", { date: v.date, ...(lr.on() ? { late_reason: v.late_reason, late_note: v.late_note } : {}) });
    });
    add("progress", "aUpdate", "activity", "", async () => {
      const range = inp("range", x.progress, { min: 0, max: 100, step: 5 }), pv = h("b", { text: "%" + x.progress });
      range.addEventListener("input", () => (pv.textContent = "%" + range.value));
      const missed = x.target_missing || x.delay_missing;
      const fuDefault = x.follow_up && x.follow_up >= today ? x.follow_up : missed ? later(2) : (x.follow_up || "");
      const next = inp("text", x.next_action || "", { maxlength: 200, placeholder: t("qNext") }), fu = inp("date", fuDefault, { min: today });
      const lr = lateRows();
      const parts = [x.target_missing ? fill("qTargetMissed", { d: day(x.follow_up) }) : "", x.delay_missing ? fill("qDueMissed", { d: day(x.plan_end) }) : ""].filter(Boolean);
      const startLate = x.status === "PLANNED" && x.plan_start && x.plan_start < today;
      setTimeout(() => lr.show(parts.length ? parts.join(" · ") : startLate ? t("qLateStartUpd") : ""), 0);
      const v = await formDialog(t("aUpdate"), t("qUpdate"), [["progress", t("aProgress"), range], ["", "", pv], ["note", t("note"), area(t("qProgressNote"))],
        ["next_action", t("iNext"), next], ["follow_up", t("iFollow"), fu], ...lr.rows], t("save"),
        { check: v => lr.on() && !longEnough(v.late_note) ? t("needReason")
          : x.delay_missing && (!longEnough(v.next_action) || !v.follow_up) ? t("needNextFollow") : null });
      if (v) await run("task_progress", { progress: Number(v.progress), note: v.note, next_action: v.next_action, follow_up: v.follow_up,
        ...(lr.on() ? { late_reason: v.late_reason, late_note: v.late_note } : {}) });
    });
    add("hold", "aHold", "clock", "", async () => {
      const v = await formDialog(t("aHold"), t("qHold"), [["note", t("reason"), inp("text", "", { maxlength: 200, placeholder: t("qHoldReason") })],
        ["party", t("hParty"), inp("text", "", { maxlength: 120, placeholder: t("qParty") })], ["follow_up", t("iFollow"), inp("date", later(2), { min: today })]],
        t("aHold"), { check: v => longEnough(v.note) ? null : t("needReason") });
      if (v) await run("task_hold", v); });
    add("resume", "aResume", "play", "primary", async () => { const v = await actionDialog(t("aResume"), t("qResume"), { note: t("qResumeNote"), required: 1, ok: t("aResume") });
      if (v) await run("task_resume", { note: v.note }); });
    add("delay", "aDelay", "alert", "", async () => {
      const v = await formDialog(t("aDelay"), t("qDelay") + " " + (c.edit ? t("qDelayMgr") : t("qDelayStaff")), [
        ["reason", t("dReason"), sel(Object.entries(x.delay_reasons).map(([code, label]) => [code, `${code} · ${tr(label)}`]))],
        ["note", t("dNote"), area(t("qDelayNote"))],
        ["source_kind", t("dSource"), sel([["", t("noSource")], ...opt.sources.map(r => [r.key, tr(r.label)])])],
        ["source", "", inp("text", "", { maxlength: 120, placeholder: t("qSourceName") })],
        ["impact", t("qImpactL"), inp("text", "", { maxlength: 200, placeholder: t("qImpact") })],
        ["action", t("dAction"), inp("text", "", { maxlength: 200, placeholder: t("qAction") })],
        ["action_owner_id", t("qActionOwner"), sel(users, x.owner_id || "")],
        ["follow_up", t("iFollow"), inp("date", later(2), { min: today, required: true })],
        ["revised_due", t("qRevised"), inp("date", "", { min: today })]], t("save"),
        { check: v => !longEnough(v.note) ? t("needNote") : !longEnough(v.action) ? t("needAction") : null });
      if (v) await run("task_delay", v); });
    add("request", "aRequest", "message", "", async () => {
      const kind = sel(opt.requests.map(r => [r.key, tr(r.label)])), due = inp("date", later(7), { min: today });
      const who = sel(users.filter(([uid]) => uid !== x.owner_id));
      const prio = sel(opt.priorities_all.filter(p2 => p2.key !== x.priority).map(p2 => [p2.key, tr(p2.label)]));
      const what = inp("text", "", { maxlength: 40, placeholder: t("qWhat") });
      const showKind = () => { const k = kind.value;
        for (const [el, on] of [[due, k === "DUE" || k === "STOP"], [who, k === "TRANSFER" || k === "SUPPORT"], [prio, k === "PRIORITY"], [what, k === "PART" || k === "SERVICE"]]) {
          el.hidden = !on; const lb = el.previousElementSibling; if (lb && lb.tagName === "LABEL") lb.hidden = !on; } };
      kind.addEventListener("change", showKind); setTimeout(showKind, 0);
      const v = await formDialog(t("aRequest"), t("qRequest2"), [["kind", t("rKind"), kind], ["due", t("qDate"), due], ["owner", t("qPerson"), who],
        ["prio", t("qNewPrio"), prio], ["what", t("qWhatL"), what], ["note", t("rReason"), area(t("qWhy"))]], t("send"),
        { check: v => longEnough(v.note) ? null : t("needReason") });
      if (v) await run("task_request", { kind: v.kind, note: v.note,
        value: v.kind === "DUE" || v.kind === "STOP" ? v.due : v.kind === "TRANSFER" || v.kind === "SUPPORT" ? v.owner : v.kind === "PRIORITY" ? v.prio : v.what }); });
    add("support", "aSupport", "users", "", async () => {
      const taken = new Set([...(x.supporters || []).map(s2 => s2.id), x.owner_id]);
      const pick = sel(users.filter(([uid]) => !taken.has(uid)));
      const list = h("div", { class: "list" }, ...(x.supporters || []).map(s2 => h("div", { class: "bar" }, h("span", { class: "grow", text: s2.name }),
        btn("", "x", "ghost", async () => { await run("task_support", { user_id: s2.id, remove: 1 }); document.querySelectorAll(".dlg").forEach(dd => dd.dispatchEvent(new Event("dismiss"))); }, t("remove")))));
      const v = await formDialog(t("aSupport"), t("qSupport"), [["", t("current"), list], ["user_id", t("qPerson"), pick]], t("addUnit"));
      if (v && v.user_id) await run("task_support", { user_id: v.user_id }); });
    add("complete", "aComplete", "check", "primary", async () => {
      const direct = !x.needs_approval || c.approve || (can("task_approve") && c.edit);
      const date = inp("date", today, { max: today, min: x.actual_start || null });
      const reason = sel(Object.entries(x.delay_reasons).map(([code, label]) => [code, `${code} · ${tr(label)}`])), why = area(t("qLateWhy"), 2);
      const lateHint = h("p", { class: "tone-danger small" });
      const late = () => !!(x.first_due && date.value > x.first_due && !x.delays.some(r => r.stage === "DUE" || r.stage === "FINISH"));
      const showLate = () => {                         // the delay rows (and their labels) only when it ends late
        const on = late();
        for (const el of [reason, why, lateHint]) {
          el.hidden = !on;
          const lb = el.previousElementSibling;
          if (lb && lb.tagName === "LABEL") lb.hidden = !on;
        }
        lateHint.textContent = on ? fill("qLate", { d: day(x.first_due) }) : "";
      };
      date.addEventListener("change", showLate);
      setTimeout(showLate, 0);
      const v = await formDialog(t("aComplete"), (direct ? t("qCompleteDirect") : t("qCompleteMgr")) + " " + t("qCompleteDate"), [
        ["date", t("qEndDate"), date], ["note", t("tResult"), area(t("qResultReq"))],
        ["solution", t("qSolution"), sel([["", t("noSolution")], ...opt.solutions.map(r => [r.key, tr(r.label)])])],
        ["hint", "", lateHint], ["reason", t("dReason"), reason], ["why", t("dNote"), why]], t("aComplete"),
        { check: v => !longEnough(v.note) ? t("needResult") : late() && !longEnough(v.why) ? t("needReason") : null });
      if (v) await run("task_complete", { date: v.date, note: v.note, solution: v.solution, ...(late() ? { reason: v.reason, why: v.why } : {}) }); });
    add("approve", "aApprove", "check-square", "primary", async () => { const v = await actionDialog(t("aApprove"), t("qApprove"), { note: t("qApproveNote"), ok: t("aApprove") });
      if (v) await run("task_approve", { note: v.note }); });
    add("return", "aReturn", "rotate-ccw", "", async () => { const v = await actionDialog(t("aReturn"), t("qReturn"), { note: t("qReturnNote"), required: 1, ok: t("aReturn") });
      if (v) await run("task_return", { note: v.note }); });
    add("suspend", "aSuspend", "lock", "", async () => { const v = await actionDialog(t("aSuspend"), t("qSuspend"), { note: t("qSuspendNote"), required: 1, ok: t("aSuspend") });
      if (v) await run("task_suspend", { note: v.note }); });
    add("reopen", "aReopen", "refresh", "", async () => {
      const today = iso(new Date()), passed = x.plan_end && x.plan_end < today, week = new Date(Date.now() + 7 * 864e5);
      const v = await actionDialog(t("aReopen"), t("qReopen") + " " + (passed ? t("qReopenDue") + " " : "") + t("qReopenTell"),
        { note: t("qReopenNote"), required: 1, ok: t("aReopen"), ahead: 1, dateLabel: t("iDue"), date: passed || !x.plan_end ? iso(week) : x.plan_end });
      if (v) await run("task_reopen", { note: v.note, plan_end: v.date !== x.plan_end ? v.date : "" }); });
    const proposal = x.status === "PROPOSED";
    add("cancel", proposal ? "aReject" : "aCancel", "x", "danger", async () => {
      const v = await actionDialog(proposal ? t("qRejectPlan") : t("aCancel"), t("qCancel"), { note: proposal ? t("qRejectNote") : t("qCancelNote"), required: 1,
        ok: proposal ? t("aReject") : t("aCancel"), icon: "x", cls: "danger" });
      if (v) await run("task_cancel", { note: v.note }); });
    put(body,
      h("div", { class: "bar tc-head" }, h("div", { class: "col grow" }, h("h3", { text: `#${x.id}  ${x.title}` }),
        h("div", { class: "muted small", text: [x.department, x.place, x.machine, x.category ? tr(x.category) : "", `${t("opener")} ${x.created_by} · ${dt(x.created_at)}`].filter(Boolean).join(" · ") })),
        x.priority !== "NORMAL" ? pill(x.priority_label, PRIO_TONE[x.priority]) : null,
        x.overdue && x.status_name !== x.status_label ? pill(x.status_name, "warning") : null, pill(x.status_label, toneOf(x))),
      flowBar(),
      prog(x.progress, x.overdue ? "danger" : x.status === "DONE" ? "success" : "primary"),
      h("div", { class: "tc" }, sidePanel(), h("div", { class: "tc-main" }, alert_, tabs, h("div", { class: "tabbody" }, pane))),
      acts.length ? h("div", { class: "bar wrap" }, ...acts) : null);
  }
  function sidePanel() {                                 // the facts beside the tabs (= desktop): grouped, long texts wrapped
    const val = Object.fromEntries(info_), long = new Set(["iNext", "iSupport", "iApproved"]);
    const red = k => (k === "iLateFirst" && x.late_first) || (k === "iFollow" && x.follow_up_late) ? "tone-danger" : "";
    const groups = [["gPeople", ["iOwner", "iRequester", "iSupport", "iApproved"]], ["gDates", ["iFirstDue", "iDue", "iPlanStart", "iActStart", "iActEnd"]],
      ["gDurations", ["iPlanDays", "iActDays", "iLateFirst", "iVariance", "iProgress"]], ["gFollow", ["iNext", "iFollow", "iApproval"]]];
    return h("aside", { class: "tc-side" }, groups.flatMap(([g, keys]) => [h("div", { class: "gh", text: t(g) }),
      ...keys.map(k => h("div", { class: long.has(k) && val[k] !== "—" ? "kv3" : "kv2" }, h("span", { class: "muted", text: t(k) }),
        h("b", { class: red(k), text: val[k] })))]));
  }
  draw();
}

function thumbs(files) {                                  // the task's pictures, seen without opening them (= desktop)
  const pics = files.filter(f => !f.removed && /\.(png|jpe?g|gif|bmp|webp)$/i.test(f.name));
  return pics.length ? h("div", { class: "thumbs" }, pics.map(f => h("a", { href: "/api/file?id=" + f.id, target: "_blank", rel: "noopener", title: f.name },
    h("img", { src: "/api/file?id=" + f.id, alt: f.name, loading: "lazy" }), h("span", { class: "small muted", text: f.name })))) : null;
}
async function riskPane(x, opt, reload) {               // the card's 'Risk ve aksiyon' tab (= desktop RiskPane)
  const d = await rd("task_risks", { id: x.id }), id = x.id;
  const users = opt.users.map(u => [u.id, u.name]), today = iso(new Date()), later = n => iso(new Date(Date.now() + n * 864e5));
  const run = async (name, data) => { try { await act(name, data); await reload(); } catch (e) { fail(e); } };
  const work = d.can.work, manage = d.can.manage;
  const LT = { "Kritik": "danger", "Yüksek": "warning", "Orta": "primary", "Düşük": "success" };
  const sect = (title, buttons, body) => h("div", { class: "col" }, h("div", { class: "bar" }, h("b", { class: "grow", text: title }), ...buttons), body);
  const risksT = d.risks.length ? table([{ t: t("riskT"), wrap: 1, b: 1 }, { t: t("catT") }, { t: t("levelT") }, { t: t("prevT"), wrap: 1 }, { t: t("iFollow") }, { t: t("status") }, { t: "" }],
    d.risks.map(r => ({ key: r.id, cells: [r.title, tr(r.category_label), { node: pill(r.level, LT[r.level]), v: r.level },
      r.prevention || { node: h("span", { class: "tone-warning", text: t("noPrev") }), v: "" }, day(r.follow_up),
      tr(r.status_label) + (r.residual ? ` · ${r.residual}` : ""),
      { node: work ? btn("", "edit", "ghost", () => riskState(r), t("updRisk")) : h("span"), v: "" }] }))).el : h("div", { class: "muted", text: t("noRisks") });
  async function riskState(r) {
    const v = await formDialog(t("updRisk"), `${r.title} · ${r.level}`, [["status", t("status"), sel(d.statuses.map(([k, l]) => [k, tr(l)]), r.status)],
      ["residual_probability", t("residP"), sel([["", t("noResid")], ...[...d.probability].reverse().map(([k, l]) => [k, tr(l)])])],
      ["residual_impact", t("residI"), sel([["", "—"], ...d.impact.map(([k, l]) => [k, tr(l)])])], ["note", t("note"), area(t("qRiskNote"), 2)]], t("save"),
      { check: v => (v.status === "OCCURRED" || v.status === "CLOSED") && !longEnough(v.note) ? t("needWhat") : null });
    if (v) await run("risk_update", { risk_id: r.id, ...v });
  }
  const addRisk = async () => {
    const lv = h("b"), prob = sel([...d.probability].reverse().map(([k, l]) => [k, tr(l)]), 3), imp = sel(d.impact.map(([k, l]) => [k, tr(l)]), 3);
    const MATRIX = { 5: ["Orta", "Yüksek", "Kritik", "Kritik", "Kritik"], 4: ["Düşük", "Orta", "Yüksek", "Kritik", "Kritik"], 3: ["Düşük", "Orta", "Orta", "Yüksek", "Kritik"],
      2: ["Düşük", "Düşük", "Orta", "Orta", "Yüksek"], 1: ["Düşük", "Düşük", "Düşük", "Orta", "Yüksek"] };
    const show = () => { lv.textContent = tr(MATRIX[prob.value][imp.value - 1]); };
    prob.addEventListener("change", show); imp.addEventListener("change", show); show();
    const v = await formDialog(t("addRisk"), t("qRisk"), [["title", t("riskT"), inp("text", "", { maxlength: 200, placeholder: t("riskPh") })],
      ["category", t("catT"), sel(d.categories.map(([k, l]) => [k, tr(l)]))], ["probability", t("probT"), prob], ["impact", t("impT"), imp], ["", t("levelT"), lv],
      ["rationale", t("whyT"), area(t("whyPh"), 2)], ["owner_id", t("colOwner"), sel(users, x.owner_id || "")],
      ["prevention", t("prevT"), inp("text", "", { maxlength: 200, placeholder: t("prevPh") })],
      ["fallback", t("fallbackT"), inp("text", "", { maxlength: 200, placeholder: t("fallbackPh") })], ["follow_up", t("iFollow"), inp("date", later(7), { min: today })]],
      t("save"), { check: v => longEnough(v.title) ? null : t("needRisk") });
    if (v) await run("risk_add", { id, ...v });
  };
  const actionsT = d.actions.length ? table([{ t: t("actionT"), wrap: 1, b: 1 }, { t: t("colOwner") }, { t: t("dueT") }, { t: t("status") }, { t: t("note"), wrap: 1 }, { t: "" }],
    d.actions.map(a => ({ key: a.id, cells: [a.text, a.owner || "—", { node: h("span", { class: a.late ? "tone-danger" : "", text: day(a.due) }), v: a.due || "" },
      { node: pill(tr(a.status_label), a.late ? "danger" : a.status === "VERIFIED" ? "success" : ""), v: a.status }, a.done_note || "",
      { node: h("span", { class: "bar" }, a.status === "OPEN" && work ? btn("", "check", "", () => setAct(a, "DONE"), t("actDone")) : null,
        a.status === "DONE" && manage ? btn("", "check-square", "primary", () => setAct(a, "VERIFIED"), t("actVerify")) : null,
        a.status === "OPEN" && manage ? btn("", "x", "", () => setAct(a, "CANCELLED"), t("aCancel")) : null), v: "" }] }))).el : h("div", { class: "muted", text: t("noActions") });
  async function setAct(a, status) {
    const v = await actionDialog(status === "DONE" ? t("actDone") : status === "VERIFIED" ? t("actVerify") : t("aCancel"), a.text,
      { note: status === "CANCELLED" ? t("qActCancel") : t("qActNote"), required: status === "CANCELLED", ok: t("save") });
    if (v) await run("action_set", { action_id: a.id, status, note: v.note });
  }
  const addAction = async () => {
    const v = await formDialog(t("addAction"), t("qAction2"), [["text", t("actionT"), inp("text", "", { maxlength: 200, placeholder: t("actionPh") })],
      ["owner_id", t("colOwner"), sel(users, x.owner_id || "")], ["due", t("dueT"), inp("date", later(3), { min: today })],
      ["risk_id", t("riskT"), sel([["", t("noRiskLink")], ...d.risks.filter(r => r.status === "OPEN" || r.status === "CONTROLLED").map(r => [r.id, r.title])])]],
      t("save"), { check: v => longEnough(v.text) ? null : t("needActionT") });
    if (v) await run("action_add", { id, ...v });
  };
  const decisionsT = d.decisions.length ? table([{ t: t("decisionT"), wrap: 1, b: 1 }, { t: t("authorityT") }, { t: t("targetT") }, { t: t("decidedT"), wrap: 1 }, { t: "" }],
    d.decisions.map(q => ({ key: q.id, cells: [q.question, q.authority || "—", { node: h("span", { class: q.late ? "tone-danger" : "", text: day(q.target) }), v: q.target || "" },
      q.decision || { node: h("span", { class: "tone-warning", text: t("waitingW") }), v: "" },
      { node: q.status === "OPEN" && manage ? btn("", "check", "primary", async () => {
        const v = await actionDialog(t("saveDecision"), q.question, { note: t("decisionGiven"), required: 1, ok: t("save") });
        if (v) await run("decision_set", { decision_id: q.id, decision: v.note }); }, t("saveDecision")) : h("span"), v: "" }] }))).el
    : h("div", { class: "muted", text: t("noDecisions") });
  const ask = async () => {
    const v = await formDialog(t("askDecision"), t("qDecision"), [["question", t("decisionT"), inp("text", "", { maxlength: 200, placeholder: t("decisionPh") })],
      ["authority", t("authorityT"), inp("text", "", { maxlength: 120, placeholder: t("authorityPh") })], ["target", t("targetT"), inp("date", later(3), { min: today })]],
      t("send"), { check: v => longEnough(v.question) ? null : t("needDecision") });
    if (v) await run("decision_ask", { id, ...v });
  };
  const links = [...d.before.map(p => ({ ...p, dir: t("waitsFor") })), ...d.after.map(p => ({ ...p, dir: t("waitedBy") }))];
  const linksT = links.length ? table([{ t: t("colTitle"), wrap: 1 }, { t: t("dirT") }, { t: t("kindT") }, { t: t("lagT"), n: 1 }, { t: t("status") }, { t: "" }],
    links.map(p => ({ key: p.id, cells: [`#${p.task_id} ${p.title}`, p.dir, tr(p.kind_label), p.lag ? (p.lag > 0 ? "+" : "") + p.lag : "—",
      p.blocking === undefined ? "" : { node: pill(p.blocking ? t("notDone") : t("doneW"), p.blocking ? "warning" : "success"), v: p.blocking ? 0 : 1 },
      { node: manage ? btn("", "trash", "ghost", () => run("link_remove", { link_id: p.id }), t("remove")) : h("span"), v: "" }] }))).el
    : h("div", { class: "muted", text: t("noLinks") });
  const addLink = async () => {
    const rows = (await rd("tasks", { view: "open" })).rows.filter(r => r.id !== id);
    const v = await formDialog(t("addLink"), t("qLink"), [["before_id", t("beforeT"), sel(rows.map(r => [r.id, `#${r.id} ${r.title}`]))],
      ["kind", t("kindT"), sel(d.kinds.map(([k, l]) => [k, tr(l)]), "FS")], ["lag", t("lagT"), inp("number", "0", { min: -60, max: 120 })]], t("addLink"));
    if (v) await run("link_add", { id, ...v });
  };
  return h("div", { class: "col" },
    sect(t("risksH"), work ? [btn(t("addRisk"), "plus", "primary", addRisk)] : [], risksT),
    sect(t("actionsH"), work ? [btn(t("addAction"), "plus", "", addAction)] : [], actionsT),
    sect(t("decisionsH"), [btn(t("askDecision"), "message", "", ask)], decisionsT),
    sect(t("linksH"), manage ? [btn(t("addLink"), "plus", "", addLink)] : [], linksT));
}

// ================================================================ Risk ve aksiyon (= desktop RisksPage)
ROUTES.risks = async (root, view = "risks") => {
  const VIEWS = [["risks", t("vRisks")], ["actions", t("vActions")], ["decisions", t("vDecisions")], ["warnings", t("vWarnings")], ["critical", t("vCritical")]];
  if (!VIEWS.some(([k]) => k === view)) view = "risks";
  header(root, "risks");
  const K = { risks: kpi(t("rkOpen"), "alert", "warning"), critical: kpi(t("rkCritical"), "flag", "danger"), actions_late: kpi(t("rkActLate"), "clock", "danger"),
    decisions: kpi(t("rkDecisions"), "check-square", "warning"), warnings: kpi(t("rkWarnings"), "activity", "primary"), critical_path: kpi(t("rkCritPath"), "trend", "danger") };
  const goView = { risks: "risks", critical: "risks", actions_late: "actions", decisions: "decisions", warnings: "warnings", critical_path: "critical" };
  for (const [k, el] of Object.entries(K)) { el.classList.add("click"); el.tabIndex = 0; el.onclick = () => go("#/risks/" + goView[k]); }
  const LT = { "Kritik": "danger", "Yüksek": "warning", "Orta": "primary", "Düşük": "success" };
  let cell = null, d = null;
  const mx = h("div", { class: "rmx" }), box = h("div"), note = h("div", { class: "muted small" });
  const mCard = card(t("matrixT"), t("matrixSub"), [], mx);
  root.append(h("div", { class: "kpis" }, Object.values(K)), h("div", { class: "bar" }, seg(VIEWS, view, v => go("#/risks/" + v))),
    h("div", { class: "row" }, h("div", { class: "w2" + (view === "risks" ? "" : " hidden") }, mCard), h("div", { class: "w3" }, card(null, null, null, box, note))));
  if (view !== "risks") mCard.parentElement.hidden = true;
  live(() => load());
  function matrix() {
    mx.replaceChildren(h("span", { class: "muted small", text: t("probImp") }), ...Object.values(d.impact).map(n => h("span", { class: "muted small c", text: tr(n) })),
      ...[5, 4, 3, 2, 1].flatMap((p, i) => [h("span", { class: "muted small", text: tr(d.probability[p]) }),
        ...[1, 2, 3, 4, 5].map(j => { const n = d.matrix[i][j - 1], lv = d.levels[i][j - 1];
          return h("button", { type: "button", class: `rmx-c ${LT[lv]}${cell && cell[0] === p && cell[1] === j ? " sel" : ""}`, title: `${n}`,
            onclick: () => { cell = cell && cell[0] === p && cell[1] === j ? null : [p, j]; matrix(); fillTable(); } }, h("span", { text: tr(lv) }), n ? h("b", { text: String(n) }) : null); })]));
  }
  function fillTable() {
    let cols, rows, text;
    const no = id => ({ t: "#" + id, v: id });
    if (view === "risks") {
      cols = [{ t: t("colNo") }, { t: t("riskT"), b: 1, wrap: 1 }, { t: t("colTitle"), wrap: 1 }, { t: t("catT") }, { t: t("levelT") }, { t: t("colOwner") }, { t: t("prevT"), wrap: 1 }, { t: t("iFollow") }, { t: t("status") }];
      rows = d.risks.filter(r => !cell || (r.probability === cell[0] && r.impact === cell[1])).map(r => ({ key: r.task_id, cells: [no(r.task_id), r.title, r.task_title, tr(r.category_label),
        { node: pill(tr(r.level), LT[r.level]), v: r.level }, r.owner || "—", r.prevention || { node: h("span", { class: "tone-warning", text: t("noPrev") }), v: "" }, day(r.follow_up), tr(r.status_label)] }));
      text = t("riskNote");
    } else if (view === "actions") {
      cols = [{ t: t("colNo") }, { t: t("actionT"), b: 1, wrap: 1 }, { t: t("colTitle"), wrap: 1 }, { t: t("colOwner") }, { t: t("dueT") }, { t: t("status") }];
      rows = d.actions.map(a => ({ key: a.task_id, cells: [no(a.task_id), a.text, a.task_title, a.owner || "—", { node: h("span", { class: a.late ? "tone-danger" : "", text: day(a.due) }), v: a.due || "" },
        { node: pill(tr(a.status_label) + (a.status === "DONE" ? t("verifyWait") : ""), a.late ? "danger" : a.status === "DONE" ? "warning" : ""), v: a.status }] }));
      text = t("actNote");
    } else if (view === "decisions") {
      cols = [{ t: t("colNo") }, { t: t("decisionT"), b: 1, wrap: 1 }, { t: t("colTitle"), wrap: 1 }, { t: t("authorityT") }, { t: t("targetT") }, { t: t("askerT") }];
      rows = d.decisions.map(q => ({ key: q.task_id, cells: [no(q.task_id), q.question, q.task_title, q.authority || "—", { node: h("span", { class: q.late ? "tone-danger" : "", text: day(q.target) }), v: q.target || "" }, q.username] }));
      text = t("decNote");
    } else if (view === "warnings") {
      cols = [{ t: t("colNo") }, { t: t("colTitle"), wrap: 1 }, { t: t("colOwner") }, { t: t("signalT"), wrap: 1 }];
      rows = d.warnings.map((w, i) => ({ key: w.task_id, cells: [no(w.task_id), w.title, w.owner || "—", { node: h("span", { class: "tone-warning", text: tr(w.text) }), v: w.code }] }));
      text = t("warnNote");
    } else {
      cols = [{ t: t("colNo") }, { t: t("colTitle"), wrap: 1 }, { t: t("colOwner") }, { t: t("esT"), n: 1 }, { t: t("efT"), n: 1 }, { t: t("floatT"), n: 1 }, { t: t("estT") }, { t: t("fDue") }];
      rows = d.critical.rows.map(r => ({ key: r.id, cells: [no(r.id), r.critical ? { node: h("b", { text: r.title }), v: r.title } : r.title, r.owner || "—",
        { t: fill("plusWd", { n: r.es }), v: r.es }, { t: fill("plusWd", { n: r.ef }), v: r.ef },
        { node: h("b", { class: r.critical ? "tone-danger" : "", text: fill("wd", { n: r.float }) }), v: r.float },
        { node: h("span", { class: r.late ? "tone-danger" : "", text: day(r.end_date) }), v: r.end_date }, day(r.deadline)] }));
      text = t("cpNote");
    }
    box.replaceChildren(table(cols, rows, { onOpen: id => taskCard(id) }).el);
    note.textContent = text;
  }
  async function load() {
    d = await rd("risks");
    const c = d.counts;
    K.risks.set(fmt(c.risks), c.no_action ? fill("noPrevN", { n: c.no_action }) : t("allPrev"), c.no_action ? "warning" : "");
    K.critical.set(fmt(c.critical), t("critLevel"), c.critical ? "danger" : "success");
    K.actions_late.set(fmt(c.actions_late), fill("nOpenActs", { n: d.actions.length }), c.actions_late ? "danger" : "");
    K.decisions.set(fmt(c.decisions), t("decisionWait"), c.decisions ? "warning" : "");
    K.warnings.set(fmt(c.warnings), t("signalNote"));
    K.critical_path.set(fmt(c.critical_path), d.critical.end ? fill("estEnd", { d: day(d.critical.end) }) : t("noDeps"), c.critical_path ? "danger" : "");
    matrix(); fillTable();
  }
  await load();
};

// ================================================================ Calendar (time line)
ROUTES.calendar = async root => {
  header(root, "calendar");
  const opt = await taskOptions(true);
  // the range shown (= desktop): width presets, any range by its dates, drag to move, Ctrl + wheel to zoom
  const PRE = [["w1", t("w1"), 7], ["w2", t("w2"), 14], ["m1", t("month"), 35], ["q", t("q3"), 91], ["h", t("m6"), 182], ["y", t("y1"), 365]];
  const MIN = 7, MAX = 731, DAY = 864e5;
  const OPEN = ["PROPOSED", "PLANNED", "IN_PROGRESS", "ON_HOLD", "SUSPENDED", "WAITING_APPROVAL"];
  const monday = x => new Date(x.getFullYear(), x.getMonth(), x.getDate() - (x.getDay() + 6) % 7);
  const now0 = new Date();
  let start = monday(new Date(now0.getFullYear(), now0.getMonth(), 1)), days = 35;
  const box = h("div", { class: "gantt" }), legend = h("div", { class: "muted small legend gl" });
  const view = sel([["open", t("openOnly")], ["all", t("allTasks2")], ["mine", t("vMine")]]);
  const dept = sel([["", t("allDepts")], ...opt.departments.map(d => [d.id, d.name])]);
  const owner = sel([["", t("allOwners")], ...opt.users.map(u => [u.id, u.name])]);
  const group = sel([["", t("gNone")], ["department", t("gDept")], ["owner", t("gOwner")], ["place", t("gPlace")]]);
  const from = inp("date", "", { "aria-label": t("rangeFrom") }), to = inp("date", "", { "aria-label": t("rangeTo") });
  const set = (s0, n) => { days = Math.max(MIN, Math.min(MAX, Math.round(n))); start = new Date(s0.getFullYear(), s0.getMonth(), s0.getDate()); load(); };
  const shift = n => set(new Date(start.getTime() + n * DAY), days);
  const zoom = (f, at) => {
    const n = Math.max(MIN, Math.min(MAX, Math.round(days * f)));
    if (n === days) return;
    const a = at || new Date(start.getTime() + Math.floor(days / 2) * DAY), share = (a - start) / DAY / days;
    set(new Date(a.getTime() - Math.round(share * n) * DAY), n);
  };
  const preset = seg(PRE.map(([k, l]) => [k, l]), "m1", k => {
    const n = PRE.find(x => x[0] === k)[2], mid = new Date(start.getTime() + Math.floor(days / 2) * DAY);
    set(n <= 14 ? monday(mid) : n === 35 ? monday(new Date(mid.getFullYear(), mid.getMonth(), 1)) : new Date(mid.getTime() - Math.floor(n / 2) * DAY), n);
  });
  const today = () => { const n = new Date(); set(days <= 14 ? monday(n) : new Date(n.getTime() - Math.floor(days / 4) * DAY), days); };
  const fromDates = () => {
    if (!from.value || !to.value) return;
    const a = new Date(from.value + "T00:00:00"), b = new Date(to.value + "T00:00:00");
    set(a, b < a ? days : (b - a) / DAY + 1);
  };
  from.addEventListener("change", fromDates);
  to.addEventListener("change", fromDates);
  root.append(h("div", { class: "bar wrap" }, preset,
    btn("", "chevron-left", "", () => shift(-Math.max(1, Math.floor(days / 2))), t("backHalf")), btn(t("today2"), "calendar", "", today),
    btn("", "chevron-right", "", () => shift(Math.max(1, Math.floor(days / 2))), t("fwdHalf")), from, h("span", { class: "muted", text: "–" }), to,
    h("span", { class: "grow" }), view, dept, owner, group),
    card(null, null, null, box, legend));
  root.lastChild.classList.add("fill");
  for (const x of [view, dept, owner, group]) x.addEventListener("change", () => load());
  // drag the time line to move it; Ctrl + wheel zooms around the date under the mouse; Shift + wheel moves
  const dateAt = x => {
    const tr_ = box.querySelector(".g-top .g-head");
    if (!tr_) return null;
    const r = tr_.getBoundingClientRect(), f = (x - r.left) / r.width;
    return f < 0 || f > 1 ? null : new Date(start.getTime() + Math.floor(f * days) * DAY);
  };
  let drag = null;
  box.addEventListener("pointerdown", e => {
    if (e.button !== 0 || !e.target.closest(".g-track, .g-head")) return;
    const r = box.querySelector(".g-top .g-head").getBoundingClientRect();
    drag = { x: e.clientX, per: r.width / days, moved: false };
  });
  window.addEventListener("pointermove", e => {
    if (!drag) return;
    const n = Math.round((drag.x - e.clientX) / drag.per);
    if (n) { drag.x -= n * drag.per; drag.moved = true; box.classList.add("dragging"); shift(n); }
  });
  window.addEventListener("pointerup", () => { if (drag) { box.classList.remove("dragging"); setTimeout(() => (drag = null), 0); } });
  box.addEventListener("click", e => { if (drag && drag.moved) { e.stopPropagation(); e.preventDefault(); } }, true);  // a drag is no click
  box.addEventListener("wheel", e => {
    if (e.ctrlKey) { e.preventDefault(); zoom(e.deltaY < 0 ? 0.8 : 1.25, dateAt(e.clientX)); }
    else if (e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) {
      e.preventDefault();
      const step = Math.max(1, Math.floor(days / 12));
      shift((e.deltaX || e.deltaY) > 0 ? step : -step);
    }
  }, { passive: false });
  live(() => load());
  const sw = (cls, title) => h("span", {}, h("i", { class: "sw " + cls }), " " + title);
  const lateText = r => r.late_days ? fill("lateWd", { n: r.late_days }) : t("lateG");
  function tip(r) {                                             // the row's tooltip: the facts of the task in lines
    const lines = [`#${r.id} ${r.title}`, `${t("colStatus")}: ${tr(r.status_label)}`, `${t("colOwner")}: ${r.owner || t("noOwner")}`,
      `${t("colPrio")}: ${tr(r.priority_label)}`, `${t("planG")}: ${day(r.plan_start) || "—"} → ${day(r.plan_end) || "—"}`];
    if (r.first_due && r.first_due !== r.plan_end) lines.push(`${t("iFirstDue")}: ${day(r.first_due)}`);
    if (r.actual_start) lines.push(`${t("actualG")}: ${day(r.actual_start)} → ${r.actual_end ? day(r.actual_end) : "…"}`);
    if (OPEN.includes(r.status)) lines.push(`${t("colProgress")}: %${r.progress || 0}`);
    if (r.next_action) lines.push(`${t("iNext")}: ${r.next_action}`);
    if (r.follow_up && OPEN.includes(r.status)) lines.push(`${t("iFollow")}: ${day(r.follow_up)}${r.follow_up_late ? ` (${t("passedG")})` : ""}`);
    if (r.overdue) lines.push(lateText(r) + (r.delay_missing ? " · " + t("delayMissingG") : ""));
    else if (r.days_left != null && ["PLANNED", "IN_PROGRESS"].includes(r.status)) lines.push(remainingText(r));
    return lines.join("\n");
  }
  let busy = false, again = false;
  async function load() {                                // one request at a time; a drag asks again when it is back
    if (busy) { again = true; return; }
    busy = true;
    try { await draw(); } finally { busy = false; }
    if (again) { again = false; load(); }
  }
  async function draw() {
    const d = await rd("calendar", { start: iso(start), days, view: view.value, department_id: dept.value, owner_id: owner.value, group: group.value });
    const s0 = new Date(d.start + "T00:00:00").getTime(), pos = v => (new Date(v + "T00:00:00").getTime() - s0) / 864e5 / days * 100;
    const end = new Date(s0 + (days - 1) * 864e5), unit = 100 / days;
    from.value = d.start; to.value = iso(end);
    [...preset.children].forEach((b, i) => { const on = PRE[i][2] === days; b.classList.toggle("on", on); b.setAttribute("aria-pressed", String(on)); });
    const head = h("div", { class: "g-head" }), now = pos(d.today);
    for (let i = 0; i < days; i++) {
      const dd = new Date(s0 + i * 864e5), wk = dd.getDay() === 0 || dd.getDay() === 6;
      const first = dd.getDate() === 1;                     // the month's name only on the 1st: never two labels on top
      const near = d2 => d2.getDate() === 1 || d2.getDay() === 1;
      const next1 = new Date(s0 + (i + 1) * 864e5), isToday = iso(dd) === d.today;
      const mondays = days <= 120;                          // six months / a year: the months only
      const show = first || (days <= 14 ? !near(next1) || i === days - 1 : mondays && dd.getDay() === 1 && !first && next1.getDate() !== 1 && new Date(s0 + (i - 1) * 864e5).getDate() !== 1);
      const mname = dd.toLocaleDateString(loc(), days > 200 ? { month: "short", year: "2-digit" } : { month: "short" });
      head.append(h("span", { class: "g-day" + (wk && days <= 120 ? " wk" : "") + (first ? " g-month" : ""), style: `left:${i * unit}%;width:${unit}%`,
        text: show && !isToday ? (first ? mname : String(dd.getDate())) : "" }));
      if (isToday) head.append(h("b", { class: "g-now", style: `left:${(i + 0.5) * unit}%`, text: String(dd.getDate()) }));
    }
    const clip = (a, b) => [Math.max(0, a), Math.min(100, b)];
    const taskRow = r => {
      const track = h("div", { class: "g-track" }), bar = r.bar || { tone: "primary" }, tone = bar.tone;
      const ps = r.plan_start || r.plan_end, pe = r.plan_end;
      if (ps && pe) {
        const p0 = pos(ps), p1 = pos(pe) + unit, [a, b] = clip(p0, p1);
        if (b > a) {
          const cls = ["g-plan", tone, bar.hatch ? "hatch" : "", bar.dashed ? "dashed" : "", p0 < 0 ? "cut-l" : "", p1 > 100 ? "cut-r" : ""];
          const plan = h("i", { class: cls.filter(Boolean).join(" "), style: `left:${a}%;width:${b - a}%` });
          const share = r.status === "DONE" ? 100 : (r.progress || 0);
          if (share && !bar.hatch) {                          // progress inside the plan (of the whole plan, clipped to the view)
            const f1 = Math.min(b, p0 + (p1 - p0) * share / 100);
            if (f1 > a) plan.append(h("b", { class: "g-fill", style: `width:${(f1 - a) / (b - a) * 100}%` }));
            if (f1 >= b - unit * 1.5) plan.classList.add("full");
          }
          if (OPEN.includes(r.status) && b - a >= 4) plan.append(h("em", { text: `%${r.progress || 0}` }));   // only on a bar wide enough
          track.append(plan);
        }
      }
      const ae = r.actual_end || (r.actual_start && OPEN.includes(r.status) ? d.today : null);
      if (r.actual_start && ae) { const [a, b] = clip(pos(r.actual_start), pos(ae) + unit); if (b > a) track.append(h("i", { class: "g-act " + tone, style: `left:${a}%;width:${b - a}%` })); }
      if (r.overdue && pe) { const [a, b] = clip(pos(pe) + unit, now + unit); if (b > a) track.append(h("i", { class: "g-late", style: `left:${a}%;width:${b - a}%` })); }
      if (r.first_due && r.first_due !== pe) { const fx = pos(r.first_due) + unit; if (fx > 0 && fx < 100) track.append(h("i", { class: "g-first", style: `left:${fx}%` })); }
      if (r.follow_up && OPEN.includes(r.status)) { const fx = pos(r.follow_up) + unit / 2; if (fx > 0 && fx < 100) track.append(h("i", { class: "g-fu" + (r.follow_up_late ? " late" : ""), style: `left:${fx}%` })); }
      const prio = { CRITICAL: "danger", HIGH: "warning" }[r.priority];
      const sub = h("span", { class: "muted small" }, `${r.owner || t("noOwner")} · ${tr(r.status_label)}`);
      if (r.overdue) sub.append(h("span", { class: "danger", text: " · " + lateText(r) }));
      return h("div", { class: "g-row" + (r.status === "CANCELLED" ? " dim" : ""), tabindex: 0, title: tip(r),
        onclick: () => taskCard(r.id), onkeydown: e => { if (e.key === "Enter") taskCard(r.id); } },
        h("div", { class: "g-label" }, h("b", {}, prio ? h("i", { class: "g-dot " + prio }) : "", `#${r.id} ${r.title}`), sub), track);
    };
    const rows = [];
    let last = null;
    for (const r of d.rows) {
      if (group.value && r.group !== last) {                  // a group header: name, how many, how many late
        last = r.group;
        const members = d.rows.filter(x => x.group === last), late = members.filter(x => x.overdue).length;
        rows.push(h("div", { class: "g-group" }, h("b", { text: last }), h("span", { class: "muted", text: fill("nTasks", { n: members.length }) }),
          late ? h("span", { class: "danger", text: fill("nLate", { n: late }) }) : ""));
      }
      rows.push(taskRow(r));
    }
    const today_ = now >= 0 && now <= 100 ? h("i", { class: "g-today", style: `left:calc(var(--g-label) + (100% - var(--g-label)) * ${(now + unit / 2) / 100})` }) : null;
    box.replaceChildren(h("div", { class: "g-row g-top" }, h("div", { class: "g-label muted small", text: fill("nTasks", { n: d.rows.length }) }), head),
      ...(rows.length ? rows : [h("div", { class: "muted", style: "padding:16px", text: t("noneInRange") })]), today_ || "");
    legend.replaceChildren(h("span", {}, fill("nTasks", { n: d.rows.length }), " · ", h("span", { class: "danger", text: fill("nLate", { n: d.rows.filter(r => r.overdue).length }) })),
      sw("primary", t("lgRun")), sw("warning", t("lgWait")), sw("muted hatch", t("lgHold")), sw("success", t("lgDone")), sw("danger", t("lgLate")),
      sw("fill", t("lgProg")), sw("act", t("lgAct")), sw("fu", t("lgFu")), sw("first", t("lgFirst")), sw("late", t("lgDelay")), h("span", { text: t("lgClick") }), h("span", { text: t("lgDrag") }));
  }
  await load();
};

// ================================================================ Reports
const REP_F = { period: "all", department_id: "" };      // the report filters stay while another report is chosen
ROUTES.reports = async (root, key = "department") => {
  const opt = await taskOptions(true);
  const q = () => `key=${key}&period=${REP_F.period}&department_id=${REP_F.department_id}`;
  const out = h("details", { class: "dd" }, h("summary", { class: "btn" }, ic("download"), t("exportTo")),
    h("div", { class: "dd-menu" }, [["xlsx", "Excel (.xlsx)"], ["csv", "CSV (.csv)"], ["pdf", "PDF (.pdf)"]].map(([f, label]) =>
      h("a", { href: `/api/x/report?fmt=${f}&${q()}`, text: label, onclick: () => { out.open = false; } }))));
  header(root, "reports", [h("a", { class: "btn primary", href: `/api/x/report?fmt=html&${q()}`, target: "_blank", rel: "noopener", title: t("previewTip") }, ic("eye"), t("preview")),
    out,
    btn(t("saveVersion"), "archive", "", async () => { try { await act("report_save", { key, ...REP_F }); } catch (e) { fail(e); } }, t("saveVersionTip")),
    btn(t("versions"), "clock", "", () => versionsDialog())]);
  const K = [["check", "success"], ["clock", "primary"], ["alert", "danger"], ["activity", "warning"]].map(([i, tone]) => kpi("", i, tone));
  const box = h("div"), note = h("div", { class: "muted small" }), chart = h("div"), nav = h("nav", { class: "rep-nav" });
  const navSel = h("select", { class: "rep-pick", onchange: e => go("#/reports/" + e.target.value) });
  const title = h("h2", { class: "rep-title" }), about = h("div", { class: "muted" });
  const period = sel([], REP_F.period), dept = sel([["", t("allDepts")], ...opt.departments.map(d => [d.id, d.name])], REP_F.department_id);
  if (opt.departments.length < 2) dept.hidden = true;     // one unit: nothing to choose
  for (const [x, k] of [[period, "period"], [dept, "department_id"]]) x.addEventListener("change", () => { REP_F[k] = x.value; go("#/reports/" + key); });
  const chartCard = card(t("rPareto"), t("paretoSub"), [], chart), cfdBox = h("div"), stBox = h("div"), wkBox = h("div");
  const flowBox = h("div", { class: "col" }, card(t("stagesT"), t("stagesSub"), [], stBox),
    h("div", { class: "flow-charts" }, card(t("cfdT"), t("cfdSub"), [], cfdBox), card(t("weeksT"), t("weeksSub"), [], wkBox)));
  root.append(h("div", { class: "rep-layout" }, card(t("reportsH"), null, [], navSel, nav),
    h("div", { class: "col" }, h("div", { class: "bar rep-head" }, h("div", { class: "grow" }, title, about), period, dept),
      h("div", { class: "kpis" }, K), chartCard, flowBox, card(null, null, null, box, note))));
  live(() => load());
  async function load() {
    const d = await rd("report", { key, period: REP_F.period, department_id: REP_F.department_id });
    if (!period.options.length) { period.replaceChildren(...d.periods.map(([v, l]) => h("option", { value: v, text: tr(l) }))); period.value = REP_F.period; }
    nav.replaceChildren(...d.sections.flatMap(([sec, items]) => [h("div", { class: "rep-sec", text: tr(sec) }),
      ...items.map(([k, name, ab]) => h("a", { class: "rep-item" + (k === key ? " on" : ""), href: "#/reports/" + k, title: tr(ab), text: tr(name) }))]));
    navSel.replaceChildren(...d.sections.map(([sec, items]) => h("optgroup", { label: tr(sec) }, items.map(([k, name]) => h("option", { value: k, text: tr(name) })))));
    navSel.value = key;
    title.textContent = tr(d.title);
    const m = d.meta, scope = [m.period !== "all" ? `${tr(m.period_label)} (${m.range})` : "", m.department ? `${t("unitW")}: ${m.department}` : ""].filter(Boolean).join(" · ");
    about.textContent = tr(d.about) + (scope ? " · " + scope : "");
    d.tiles.forEach((x, i) => { K[i].querySelector(".l").textContent = tr(x.label); K[i].set(tr(x.value), tr(x.sub), x.sub_tone === "muted" ? "" : x.sub_tone); });
    chartCard.hidden = key !== "pareto";
    flowBox.hidden = key !== "flow";
    if (key === "flow") { stBox.replaceChildren(stagePipe(d.flow.stages)); cfdBox.replaceChildren(cfdChart(d.cfd)); wkBox.replaceChildren(flowWeeks(d.flow.weeks)); }
    if (key === "pareto") chart.replaceChildren(hbars(d.pareto.map(([n, v]) => [tr(n), v])));
    const tone = c => c.tone ? "tone-" + c.tone : "";
    box.replaceChildren(table(d.heads.map((hh, i) => ({ t: tr(hh.t), n: hh.n ? 1 : 0, b: i === 0 ? 1 : 0, wrap: hh.t === "İş tanımı" || hh.t === "Ne yapılmalı" ? 1 : 0 })),
      d.rows.map(r => ({ key: r.key, cells: r.cells.map(c => ({ node: c.tone || c.bold ? h(c.bold ? "b" : "span", { class: tone(c), text: tr(c.t) }) : null,
        t: tr(c.t), v: c.v })) })), { onOpen: k2 => { const r = d.rows.find(x => x.key === k2); if (r && r.task) taskCard(r.task); } }).el);
    const bn = d.flow && d.flow.stages.find(x => x.bottleneck);
    const verdict = !d.flow ? "" : (bn ? fill("verdictB", { s: tr(bn.key), n: bn.now, a: wdT(bn.now_avg) }) : t("verdictNone")) + " ";
    note.textContent = verdict + tr(d.note) + ` · ${d.meta.generated_at} · ${t("formulaV")} ${d.meta.formula_version} · ${fill("nRowsWd", { n: d.rows.length })}`;
  }
  await load();
};
async function versionsDialog() {                         // saved report versions: as they were, never changed
  let list;
  try { list = await rd("report_versions"); } catch (e) { return fail(e); }
  const view = h("div"), info = h("div", { class: "muted small" });
  const show = async id => {
    const v = await rd("report_version", { id });
    view.replaceChildren(table(v.heads.map(hh => ({ t: tr(hh.t), n: hh.n ? 1 : 0 })), v.rows.map((r, i) => ({ key: i, cells: r.cells.map(c => ({ t: tr(c.t), v: c.v })) }))).el);
    info.replaceChildren(`#${v.saved.id} · ${tr(v.title)} · ${v.saved.username} · ${dt(v.saved.ts)} · ${t("formulaV")} ${v.meta.formula_version} · `,
      ...["xlsx", "csv", "pdf"].map(f => linkBtn(f.toUpperCase(), "download", `/api/x/report?key=${v.key}&snap=${v.saved.id}&fmt=${f}`, "link")));
  };
  dialog(t("versions"), h("div", { class: "col" }, h("p", { class: "muted", text: t("versionsNote") }),
    list.length ? table([{ t: t("colNo") }, { t: t("rKindR"), wrap: 1 }, { t: t("userH") }, { t: t("time") }, { t: t("rows2"), n: 1 }, { t: t("formulaV") }],
      list.map(v => ({ key: v.id, cells: [{ t: "#" + v.id, v: v.id }, tr(v.title), v.username, { t: dt(v.ts), v: v.ts }, v.rows, v.formula_version] })), { onOpen: id => show(id) }).el
      : h("div", { class: "muted", text: t("noVersions") }), info, view), [], true);
}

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
  if (kind === "delay" && can("settings")) return delayReasonPage(root);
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
    can("settings") ? btn(tr("Gecikme nedenleri"), "clock", "", () => go("#/picklists/values/delay")) : null,
    h("span", { class: "grow" }), seg([["values", t("values")], ["similar", t("similar")]], tab, v => go(`#/picklists/${v}/${kind}`))),
    card(null, similar ? (rows.length ? t("mergeHint") : t("noSimilar")) : null, null, tb.el, can("lists") ? h("div", { class: "bar" }, ...bar) : null));
  root.lastChild.classList.add("fill");
};

async function delayReasonPage(root) {
  header(root, "picklists");
  const { rows } = await rd("delay_reason_catalog");
  const tb = table([{ t: tr("Kod") }, { t: tr("Gecikme nedeni"), wrap: 1 }, { t: t("status") }],
    rows.map(r => ({ key: r.code, cells: [r.code, tr(r.label), r.active ? t("active") : t("passive")] })), { select: "single" });
  const save = async data => { await act("delay_reason_edit", data); render(); };
  const edit = row => {
    const input = inp("text", row?.label || "", { maxlength: 100 });
    dialog(row ? tr("Gecikme nedenini düzelt") : tr("Yeni neden"), form([[tr("Gecikme nedeni"), input]]),
      [{ text: t("save"), onclick: () => save({ code: row?.code, label: input.value }) }]);
  };
  const selected = fn => () => selRow(tb, code => fn(rows.find(r => r.code === code)));
  root.append(card(tr("Gecikme nedenleri"),
    tr("Pasif nedenler önceki kayıtlarda görünür. Yeni kayıtlarda etkin nedenler seçilir."), null,
    h("div", { class: "bar" }, btn(t("back"), null, "", () => go("#/picklists/values/category")),
      btn(tr("Yeni neden"), "plus", "primary", () => edit()),
      btn(t("fix"), "edit", "", selected(edit)),
      btn(t("makePassive") + " / " + t("makeActive"), "archive", "", selected(async row => {
        try { await save({ code: row.code, active: !row.active }); } catch (error) { fail(error); }
      }))), tb.el));
}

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
      btn(tr("Ekip lideri sorumlulukları"), "edit", "", withSel(x => editAreas(x)))))),
    h("div", { class: "w2" }, detail)));
  fillU();
};
