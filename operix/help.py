# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""User guide: in-page help (ⓘ button) and the short guide (account menu / HTML export) from a single source.

HELP: page class name → (title, [(subtitle, text)]). Texts are short, step by step and in everyday language.
The web UI shows the same texts (tools/web_meta.py copies them into meta.js)."""
from html import escape

from .config import APP_NAME, VERSION
from .i18n import t as tr

INTRO = [
    ("Programın amacı", "İşletmedeki tüm işlerin, görevlerin ve projelerin tek bir yerden planlanması, sorumlusuna "
     "atanması, zamanında bitirilmesi ve yönetim tarafından anlık izlenmesi. Hiçbir iş unutulmaz, geciken iş "
     "kendiliğinden görünür."),
    ("Temel akış", "1) Yönetici işi açar: tanım, birim, sorumlu, öncelik, termin; kapanışın onayına gelip "
     "gelmeyeceğini seçer. Personel kendi işini önerebilir; planı yöneticinin onayına gider. 2) Sorumlu işi başlatır, "
     "'Güncelle' ile ilerlemesini, sıradaki adımı ve takip tarihini girer; ilerleyemiyorsa 'Beklet' der. 3) Bitirince "
     "gerçek bitiş tarihi ve yapılan işle 'Tamamlandı' der. 4) Birim yöneticisi onaylar ya da nedenini yazarak geri "
     "gönderir. 5) Onaylanan iş raporlara ve arşive geçer."),
    ("Termin ve gecikme", "İlk termin iş atanınca sabitlenir, değişmez; güncel termin yalnız nedeni yazılarak "
     "değiştirilir (personel talep eder, yönetici karar verir). Termini geçen iş kendiliğinden 'Gecikti' olur; "
     "nedeni, kaynağı, aksiyonu ve takip tarihi 'Gecikme bildir' ile kaydedilir. İlk terminden sonra biten işte "
     "gecikme nedeni zorunludur. Bütün süreler iş günüyle sayılır (Ayarlar → İş kuralları)."),
    ("Hiçbir şey silinmez", "İş silinmez, gerekirse nedeni yazılarak iptal edilir. Her değişiklik kim, ne zaman, "
     "neyi neden neye çevirdi bilgisiyle işin geçmişine yazılır; geçmiş değiştirilemez ve mühürlüdür."),
]

HELP: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "HomePage": ("Panelim", [
        ("Yapmanız gerekenler", "En üstteki liste sizi bekleyenleri önce yapılacak sırayla, her biri için ne "
         "yapacağınızı tek cümleyle gösterir: gecikme nedeni, takip tarihi, onaylar, talepler, aksiyonlar; sistem "
         "yöneticisine kurulum eksikleri (birim yöneticisi, tatiller, yedek, e-posta). Satıra tıklayınca ilgili sayfa "
         "açılır. Liste boşsa sizi bekleyen bir şey yoktur."),
        ("Size özel", "Program bu sayfayla açılır ve yalnız sizi ilgilendirenleri gösterir: açık, tamamlanan, geciken, "
         "bugün biten, bekleyen ve yeni işleriniz; önce yapılacaklar sırasıyla işleriniz (gecikme nedeni eksik, takibi "
         "gelen, geciken, bugün biten, yeni); bu haftaki yoğunluğunuz ve okunmamış bildirimleriniz."),
        ("Yeni iş geldiğinde", "Yönetici size iş açtığı anda iş 'Yeni' işaretiyle burada ve bildirimlerde görünür, "
         "ekranın köşesinde bir kart da çıkar. İşi açtığınızda ya da üzerinde işlem yaptığınızda okundu sayılır."),
        ("Yöneticiler için", "'Kararımı bekleyenler' plan onayı, kapanış onayı ve talepleri; 'Atadığım işler' "
         "başkasına verdiğiniz açık işleri ve kişinin işi görüp görmediğini gösterir. Kendine ait işi olmayan "
         "yöneticide kişisel kartlar ve grafikler gösterilmez, kararlar öne çıkar."),
        ("Web'de Windows bildirimi", "Tarayıcıda 'Masaüstü bildirimlerini aç' derseniz, sekme arka plandayken de yeni "
         "işler Windows bildirimi olarak gelir."),
    ]),
    "DashboardPage": ("Yönetim paneli", [
        ("Süzgeçler", "Dönem (bu hafta, bu ay, son 3 ay…), sorumlu, makine ve kategori seçin; bütün kartlar ve "
         "grafikler buna göre hesaplanır."),
        ("Kartlar", "Açık işler, tamamlanan, geciken, yaklaşan terminler, karar bekleyenler ve gecikme nedeni eksik "
         "işler; altında önceki dönemle farkı. Karta tıklayınca o işlerin listesi açılır."),
        ("Grafikler", "Haftalık faaliyet (açılan, biten, hafta sonunda açık iş), personel / birim / hat / makineye göre "
         "iş yükü, açık yüksek ve kritik işlerin zaman çizelgesi, dönem performansı ve veri kalitesi."),
        ("Oranlar", "Tamamlanma oranı tamamlanan ÷ (tamamlanan + açık) işlerdir; iptal ayrı. İlk termin başarısı biten "
         "işlerin yüzde kaçının İLK terminde ya da önce bittiğidir: termin revizyonu bu oranı iyileştirmez. Hiç iş "
         "yoksa '—' görünür."),
    ]),
    "TasksPage": ("İşler", [
        ("Görünümler", "Üstteki sekmeler: Açık, Bana atanan, Geciken, Yaklaşan, Beklemede, Onay bekleyen (kapanış ve "
         "plan onayı), Tamamlanan, İptal, Tümü. Birim, hat, sorumlu, öncelik ve kategori ile daraltabilir, arama "
         "kutusuna iş no, makine veya kelime yazabilirsiniz."),
        ("Yeni iş", "Yönetici: 'Yeni iş' — tanım, birim, sorumlu, öncelik (düşük / normal / yüksek / kritik), hat, "
         "makine, kategori, plan başlangıcı ve termin; 'Tamamlanınca onayıma gelsin' kutusuyla kapanış onayını seçer. "
         "İş hemen planlanır, sorumluya bildirim gider. Personel: 'İş öner' — plan ve kapanış birim yöneticisinin "
         "onayına gider."),
        ("İşi kim yürütür", "İşi yalnız sorumlusu başlatır, günceller, bekletir, gecikme bildirir, talep açar ve "
         "tamamlar. Yönetici planlar, atar, askıya alır, karar verir, onaylar, geri gönderir, iptal eder ve yeniden "
         "açar."),
        ("İş kartı", "Satıra çift tıklayın: ilk ve güncel termin, süreler (iş günü), sıradaki adım, gecikme kayıtları, "
         "bekleme dönemleri, talepler, notlar, dosyalar ve değişiklik geçmişi. Yalnız yapabileceğiniz işlemlerin "
         "düğmeleri görünür: Planı onayla, Başlat, Güncelle, Beklet, Devam ettir, Gecikme bildir, Talep, Tamamlandı, "
         "Onayla, Geri gönder, Askıya al, İptal, Yeniden aç."),
        ("Aynı anda düzenleme", "Siz kartı açtıktan sonra başka biri işi değiştirdiyse kaydınız reddedilir ve kart en "
         "son hâliyle yenilenir; kimsenin değişikliği sessizce kaybolmaz."),
        ("Excel", "Görünen liste, özet sayfasıyla birlikte Excel'e aktarılır."),
        ("Excel'den aktar", "Mevcut iş planı Excel'ini seçin: her satırın ne olacağı önceden gösterilir, siz 'Aktar' "
         "diyene kadar hiçbir şey kaydedilmez. Sorumlu kodlarını kullanıcılara eşleyin, plan bitişi eksik satırlara "
         "tarih verin. Aynı dosya yeniden aktarılırsa iş çoğalmaz."),
        ("Hat / bölge", "Birimin içindeki hat, bölge veya ekipman alanı. Listeden seçilir; işler ve raporlar buna göre "
         "süzülür ve gruplanır."),
    ]),
    "CalendarPage": ("Takvim", [
        ("Zaman çizelgesi", "Her iş bir satır: açık renkli çubuk planlanan, koyu çubuk gerçekleşen süredir. Termin "
         "revize edildiyse gri çizgi ilk termini gösterir. Kırmızı kesikli çizgi gecikmeyi, dikey çizgi bugünü "
         "gösterir."),
        ("Aralık", "Haftalık, aylık veya üç aylık görünüm; oklarla ileri geri gidin, 'Bugün' ile dönün. Birim ve "
         "sorumlu seçerek daraltın."),
        ("İşi açmak", "Çubuğa veya iş adına çift tıklayınca iş kartı açılır."),
    ]),
    "RisksPage": ("Risk ve aksiyon", [
        ("Riskler", "Henüz gerçekleşmemiş olası olaylar. Olasılık ve etki seçilir; seviye nitel matristen gelir "
         "(Düşük, Orta, Yüksek, Kritik — puan değildir). Matristeki hücreye tıklayınca liste süzülür. Kritik riskte "
         "yöneticiye hemen bildirim gider; kritik güvenlik riskinde İSG prosedürü beklenmeden uygulanır."),
        ("Aksiyonlar", "Düzeltici / önleyici aksiyon: kim, neyi, ne zamana kadar yapacak. Sorumlusu 'Yapıldı' der, "
         "işin yöneticisi doğrular. Termini geçen aksiyon için sorumluya bildirim gider."),
        ("Kararlar", "İşin ilerlemesi için beklenen yönetim kararları; yönetici kararı kaydedene kadar açık kalır."),
        ("Erken uyarılar", "Plan başlangıcı geçen, termini yaklaşıp açık aksiyonu olan, takibi geçen, iki kez revize "
         "edilen, ön koşulu bitmeyen işler ve bir kişide yığılan terminler. Sinyaldir, kesin gecikme tahmini değildir."),
        ("Kritik yol", "İş kartından eklenen bağımlılıklarla (ön koşul) bağlı açık işler, iş günüyle: bolluğu 0 olan "
         "işler kritik yoldadır; eksi bolluk termine plana göre yetişilemeyeceğini gösterir. Döngü oluşturan bağımlılık "
         "eklenmez, tarihler kendiliğinden değişmez."),
    ]),
    "ReportsPage": ("Raporlar", [
        ("Birim ve personel", "Her birim / kişi için toplam, tamamlanan, açık (başlanmamış, devam eden, bekleyen, "
         "geciken), yüksek / kritik açık iş; tamamlanma ve ilk termin başarısı, ortalama verilen termin ve "
         "sonuçlandırma süresi (iş günü). İş sayısı performans puanı değildir."),
        ("Plan ve gerçek", "Biten her işin planlanan süresi, gerçekleşen süresi ve aradaki fark (sapma) ayrı ayrı, iş "
         "günüyle hesaplanır."),
        ("Gecikmeler ve nedenleri", "Gecikmeler raporu termini geçen ve ilk terminden sonra biten işleri, ilk ve "
         "güncel aşımı, neden, kaynak, aksiyon ve takip tarihiyle gösterir; nedeni girilmemiş gecikme kırmızıdır. "
         "Gecikme nedenleri raporu nedenleri en çok görülenden başlayarak sıralar (Pareto)."),
        ("Akış ve kapanış", "Akış ve darboğaz: hafta sonlarındaki durum dağılımı ve her aşamadaki bekleme süreleri. "
         "Kapanış kalitesi: yeniden açılan işler, kalıcı / geçici çözüm, onay süresi, son 4 haftanın iş birikimi."),
        ("Veri kalitesi", "Düzeltilmesi gereken kayıtlar ve ne yapılacağı; eksiksizlik ve geçerlilik oranları ayrı."),
        ("Excel", "Rapor tabloları ekrandakiyle aynı hesaplamayla Excel'e aktarılır."),
    ]),
    "AuditLogPage": ("Denetim kaydı", [
        ("Ne görürüm", "Giriş / çıkış, kullanıcı ve yetki değişiklikleri, birim ve liste değişiklikleri, ayarlar. "
         "İşlerdeki değişiklikler her işin kendi geçmişindedir."),
        ("Değiştirilemez", "Kayıtlar silinemez ve değiştirilemez; mühür ile korunur."),
    ]),
    "DepartmentsPage": ("Birimler", [
        ("Birim", "İşlerin bağlı olduğu birim. Her birimin bir yöneticisi olabilir: o birimde iş açar, "
         "atar ve tamamlanan işleri onaylar."),
        ("Hatlar / bölgeler", "Birimi seçin; sağda hatları / bölgeleri görünür (örn. Hat 1, Pres hattı). Listeden "
         "seçip Ekle deyin ya da + ile yenisini açın. İş formunda yalnız o birimin hatları ve ortak olanlar çıkar. "
         "Bir hat birden çok birimde olabilir; hiçbir birime bağlı olmayan hat ortaktır."),
        ("Kullanımdan kaldırma", "İşi olan birim silinmez; açık işleri başka birime aktarıldıktan sonra "
         "kullanımdan kaldırılır, geçmişi korunur."),
    ]),
    "PickListsPage": ("Listeler", [
        ("Neden liste", "İş kategorileri ve hatlar / bölgeler elle yazılmaz, listeden seçilir. Böylece 'Bakım / bakim "
         "/ BAKIM' raporda üç ayrı grup olmaz."),
        ("Hatlar / bölgeler", "Hat ve bölge adlarını tek tip yazın (örn. Hat 2 · Pres); iş formunda ve "
         "Excel aktarımında bu liste kullanılır."),
        ("Benzer adlar", "Aynı şeyin farklı yazılışları birleştirilir; o kategoriyi kullanan işler tek yazılışa geçer."),
    ]),
    "UsersPage": ("Kullanıcılar", [
        ("Roller", "Sistem yöneticisi her şeyi yapar. Üst yönetim tüm işleri ve raporları görür. Birim yöneticisi "
         "kendi biriminde iş açar, atar ve onaylar. Personel yalnız kendine atanan işleri görür ve günceller."),
        ("Birim ve e-posta", "Kullanıcının birimi hangi işleri göreceğini belirler; e-posta adresine iş "
         "bildirimleri gider."),
        ("Silme", "İş kayıtlarında geçen kullanıcı silinmez, pasife alınır."),
    ]),
    "SettingsPage": ("Ayarlar", [
        ("Bölümler", "Görünüm ve dil, iş kuralları (çalışma günleri, tatiller, yaklaşan iş ve gecikme uyarıları), "
         "yedekleme ve geri "
         "yükleme, e-posta bildirimleri, arka planda çalışma, web sunucusu, destek."),
    ]),
    "WebAdminPage": ("Web sunucusu", [
        ("Ne işe yarar", "Telefondan ve başka bilgisayarlardan tarayıcıyla bağlanmak için. Aynı veriler, aynı kurallar."),
        ("Erişim", "Yalnız 'web erişimi' verilen kullanıcılar girebilir. Açık oturumlar ve erişim kaydı burada "
         "görünür."),
    ]),
}


def page_html(cls_name: str) -> str | None:
    h = HELP.get(cls_name)
    if not h:
        return None
    title, items = h
    return f"<h2>{escape(tr(title))}</h2>" + "".join(f"<h4>{escape(tr(t))}</h4><p>{escape(tr(x))}</p>"
                                                     for t, x in items)


def app_base():
    """Folder of the shipped files: the app folder in the package, the project root in development."""
    import sys
    from pathlib import Path
    meipass = getattr(sys, "_MEIPASS", None)
    return Path(meipass) if meipass else Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------- the user guide (one HTML page)
# Quick start per role: (role, what the role is for, the first steps)
ROLES_GUIDE = [
    ("Personel", "İşi yapan kişi.", [
        "Panelim'i açın: 'Yapmanız gerekenler' size bugün ne yapacağınızı söyler.",
        "Yeni işinizi açıp okuyun; başladığınızda 'Başlat' deyin.",
        "İş ilerledikçe 'Güncelle' ile yüzdeyi, sıradaki adımı ve takip tarihini girin.",
        "Parça, servis ya da başka birim bekliyorsanız 'Beklet' deyin; termin değişmeli ise 'Talep' açın.",
        "Bitince 'Tamamlandı' deyin: gerçek bitiş tarihi ve ne yaptığınızı yazın."]),
    ("Birim yöneticisi", "İşi planlayan, atayan ve onaylayan kişi.", [
        "Panelim'de 'Yapmanız gerekenler' ve 'Kararımı bekleyenler'e bakın: onaylar ve talepler.",
        "'Yeni iş' ile işi açın: sorumlu, öncelik, plan başlangıcı ve termin; kapanış onayınıza gelsin mi seçin.",
        "'Atadığım işler'de sorumlunun işi görüp görmediğini izleyin.",
        "Tamamlanan işi kontrol edin: onaylayın ya da nedenini yazarak geri gönderin.",
        "Haftada bir Yönetim paneli ve Raporlar'a bakın: gecikmeler, nedenleri, iş yükü."]),
    ("Üst yönetim", "Bütün birimleri izleyen kişi.", [
        "Yönetim paneli ile açılır: açık, geciken, yaklaşan işler ve önceki dönemle farkı.",
        "Gecikme nedenleri (Pareto) raporuyla en sık nedeni görün.",
        "Risk ve aksiyon sayfasında kritik riskleri ve bekleyen kararları izleyin.",
        "Raporları Excel, CSV veya PDF olarak alın; bir sürümü kaydedip sonra karşılaştırın."]),
    ("Sistem yöneticisi", "Programı kuran ve ayakta tutan kişi.", [
        "Birimler: birimleri açın ve her birime bir birim yöneticisi seçin.",
        "Kullanıcılar: yöneticileri ve personeli ekleyin, birimini ve rolünü seçin.",
        "Listeler: kategoriler, hatlar / bölgeler ve makineler.",
        "Ayarlar → İş kuralları: çalışma günleri ve resmî tatiller; Veri ve yedek: yedeği kontrol edin.",
        "Panelim'deki kurulum maddeleri bitince program kullanıma hazırdır."]),
]
# The life of a task: (state, what it means, who moves it on)
FLOW_GUIDE = [
    ("Plan onayı bekliyor", "Personelin önerdiği iş; birim yöneticisi planı onaylayınca planlanır.", "Birim yöneticisi"),
    ("Planlandı", "İş açıldı, sorumlusu belli, ilk termin sabitlendi.", "Sorumlu: Başlat"),
    ("Devam ediyor", "İş yapılıyor; sorumlu ilerlemeyi, sıradaki adımı ve takip tarihini girer.",
     "Sorumlu: Güncelle, Tamamlandı"),
    ("Beklemede", "Bir engel var (parça, servis, başka birim); termin işlemeye devam eder.", "Sorumlu: Devam ettir"),
    ("Askıda", "Yönetici kararıyla durduruldu; nedeni yazılıdır.", "Birim yöneticisi: Devam ettir"),
    ("Onay bekliyor", "Sorumlu bitirdi; kapanış onayı istenmişse yöneticiye gider.",
     "Birim yöneticisi: Onayla / Geri gönder"),
    ("Tamamlandı", "İş kapandı, raporlara ve arşive geçti. Gerekirse nedeniyle yeniden açılır.", "—"),
    ("İptal", "İş silinmez, nedeni yazılarak iptal edilir. Gerekirse yeniden açılır.", "—"),
]
FLOW_MAIN = ["Planlandı", "Devam ediyor", "Onay bekliyor", "Tamamlandı"]
FLOW_SIDE = ["Plan onayı bekliyor", "Beklemede", "Askıda", "İptal"]
# Who does what: (what, staff, unit manager, management, administrator)
MATRIX_GUIDE = [
    ("İş açmak", "öneri", "✓", "—", "✓"),
    ("Sorumlu atamak, planı ve termini değiştirmek", "—", "✓", "—", "✓"),
    ("Başlatmak, güncellemek, bekletmek, tamamlamak", "kendi işi", "kendi işi", "—", "kendi işi"),
    ("Gecikme nedeni girmek, talep açmak", "kendi işi", "kendi işi", "—", "kendi işi"),
    ("Onaylamak, geri göndermek, askıya almak, iptal etmek, yeniden açmak", "—", "✓", "—", "✓"),
    ("Bütün birimlerin işlerini görmek", "—", "kendi birimi", "✓", "✓"),
    ("Yönetim paneli ve raporlar", "—", "✓", "✓", "✓"),
    ("Listeler (kategori, hat, makine)", "—", "✓", "—", "✓"),
    ("Birimler, kullanıcılar, ayarlar, yedekleme", "—", "—", "—", "✓"),
]
# Every slip has its reason: (what slipped, when it is asked, what is asked)
SLIPS_GUIDE = [
    ("Geç başlama", "Plan başlangıcından sonra 'Başlat' denince", "Neden kodu ve açıklama"),
    ("Takip tarihi geçti", "Takip tarihi geçmiş işte bir sonraki güncellemede", "Neden kodu ve açıklama"),
    ("Termin geçti", "Termini geçmiş işte bir sonraki güncellemede",
     "Neden, sıradaki adım ve yeni takip tarihi"),
    ("Geç bitiş", "İlk terminden sonra 'Tamamlandı' denince", "Gecikme nedeni (önceden girilmediyse)"),
    ("Askıya alma, iptal, geri gönderme, yeniden açma", "Her seferinde", "Yazılı neden"),
]
GLOSSARY = [
    ("İlk termin", "İş atanınca sabitlenen bitiş tarihi. Hiç değişmez; zamanında bitirme oranı buna göre hesaplanır."),
    ("Güncel termin", "Nedeni yazılarak değiştirilmiş termin. Gecikme buna göre de gösterilir."),
    ("Takip tarihi", "Sıradaki adımın hedef tarihi; işin ara hedefidir. Geçerse nedeni sorulur."),
    ("İş günü", "Bütün süreler ve gecikmeler çalışma günüyle sayılır (Ayarlar → İş kuralları); aynı gün 0'dır."),
    ("Beklemede / Askıda", "Beklemede: işi yapan engel bildirdi. Askıda: yönetici durdurdu. İkisinde de ilk termin "
                           "değişmez."),
    ("Destek personeli", "İşe yardım eden kişi: işi görür, not ve dosya ekler; iş sorumlusunda kalır."),
    ("Kalıcı / geçici çözüm", "Kapanışta seçilir; geçici çözümle kapanan işler kapanış kalitesi raporunda görünür."),
    ("Mühür", "Geçmiş, notlar ve denetim kaydı değiştirilemez; değiştirilmeye çalışılırsa bütünlük kontrolü bunu "
              "gösterir."),
]
FAQ = [
    ("İşi yanlışlıkla tamamlandı yaptım.", "Onay bekliyorsa yöneticinize geri göndermesini, onaylandıysa yeniden "
                                           "açmasını söyleyin; ikisi de geçmişe nedeniyle yazılır."),
    ("Termin yetişmeyecek, ne yapayım?", "İşte 'Talep' → Termin değişikliği açın, yeni tarihi ve nedenini yazın; "
                                         "yöneticiniz karar verir. İlk termin değişmez."),
    ("Neden bir işi silemiyorum?", "İşler silinmez ki geçmiş kaybolmasın. Gereksiz işi yöneticiniz nedeniyle iptal "
                                   "eder."),
    ("Telefondan girebilir miyim?", "Evet: web adresini tarayıcıda açın. Sistem yöneticisi web erişiminizi açmış "
                                    "olmalıdır."),
    ("Bildirim gelmiyor.", "Panelim'deki bildirimler her zaman gelir. E-posta için adresiniz kayıtlı ve e-posta "
                           "ayarlanmış olmalı; web'de 'Masaüstü bildirimlerini aç' deyin."),
]

_CSS = """
:root{--brand:#1F6B52;--brand2:#2E8B6C;--ink:#1d2530;--muted:#5d6876;--line:#e3e7ec;--soft:#f4f7f6;--paper:#fff;
--warn:#b7791f;--warnbg:#fdf3e1;--bad:#c0392b;--badbg:#fbeaea;--info:#1f5fa8;--infobg:#e9f1fb;--ok:#1e7a46;--okbg:#e6f4ec}
*{box-sizing:border-box}body{margin:0;font:15px/1.55 "Segoe UI",Arial,sans-serif;color:var(--ink);background:#eef2f1}
.wrap{max-width:1040px;margin:0 auto;padding:0 20px 60px}
.cover{background:linear-gradient(135deg,var(--brand),var(--brand2));color:#fff;padding:44px 0 70px}
.cover .wrap{padding-bottom:0}.cover h1{margin:0;font-size:34px;letter-spacing:.3px}
.cover p{margin:8px 0 0;opacity:.92;max-width:700px;font-size:16px}.cover .ver{font-size:13px;opacity:.8;margin-top:14px}
.tools{display:flex;gap:10px;margin-top:22px;flex-wrap:wrap}
.tools input{flex:1;min-width:220px;padding:10px 14px;border-radius:10px;border:0;font:inherit}
.tools button{padding:10px 16px;border-radius:10px;border:1px solid rgba(255,255,255,.6);background:transparent;
color:#fff;font:inherit;cursor:pointer}.tools button:hover{background:rgba(255,255,255,.15)}
.toc{background:var(--paper);border-radius:14px;box-shadow:0 6px 24px rgba(20,40,30,.08);margin:-44px 0 26px;
padding:18px 22px;display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:6px 18px}
.toc a{color:var(--brand);text-decoration:none;font-weight:600}.toc a:hover{text-decoration:underline}
.toc b{grid-column:1/-1;font-size:12px;text-transform:uppercase;letter-spacing:.8px;color:var(--muted)}
section{background:var(--paper);border-radius:14px;padding:22px 26px;margin:0 0 18px;
box-shadow:0 2px 10px rgba(20,40,30,.05)}
h2{margin:0 0 4px;font-size:22px;color:var(--brand)}h2+.lead{margin:0 0 16px;color:var(--muted)}
h3{margin:18px 0 4px;font-size:16px}p{margin:0 0 8px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:14px}
.card{border:1px solid var(--line);border-radius:12px;padding:14px 16px;background:var(--soft)}
.card h3{margin:0 0 2px;color:var(--brand)}.card .who{color:var(--muted);font-size:13px;margin-bottom:8px}
ol.steps{margin:0;padding:0;list-style:none;counter-reset:s}ol.steps li{counter-increment:s;position:relative;
padding:0 0 8px 34px}ol.steps li:before{content:counter(s);position:absolute;left:0;top:1px;width:24px;height:24px;
border-radius:50%;background:var(--brand);color:#fff;font-size:12px;font-weight:700;display:flex;align-items:center;
justify-content:center}
.flow{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 0 6px}
.chip{padding:7px 14px;border-radius:999px;font-weight:600;font-size:14px;background:var(--infobg);color:var(--info)}
.chip.ok{background:var(--okbg);color:var(--ok)}.chip.warn{background:var(--warnbg);color:var(--warn)}
.chip.bad{background:var(--badbg);color:var(--bad)}.chip.muted{background:#eceff2;color:var(--muted)}
.arrow{color:var(--muted);font-size:18px}.side{margin-top:6px;color:var(--muted);font-size:14px}
table{border-collapse:collapse;width:100%;margin:6px 0 4px;font-size:14px}
th{background:var(--brand);color:#fff;text-align:left;padding:8px 10px;font-weight:600}
td{padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}tr:nth-child(even) td{background:#fafbfb}
td.c{text-align:center;white-space:nowrap}.yes{color:var(--ok);font-weight:700}.no{color:#b5bcc4}
.part{color:var(--warn);font-weight:600}
.note{border-left:4px solid var(--brand);background:var(--okbg);padding:10px 14px;border-radius:0 10px 10px 0;margin:10px 0}
.note.warn{border-color:var(--warn);background:var(--warnbg)}
dl{margin:0;display:grid;grid-template-columns:200px 1fr;gap:8px 18px}dt{font-weight:700}dd{margin:0}
.page{border-top:1px solid var(--line);padding-top:12px;margin-top:14px}.page:first-of-type{border:0;margin:0;padding:0}
.page h3{color:var(--brand);margin-top:0}.item{margin:0 0 8px}.item b{color:var(--ink)}
details{border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:0 0 8px;background:var(--soft)}
summary{cursor:pointer;font-weight:600}details p{margin:8px 0 0}
.hidden{display:none}footer{color:var(--muted);text-align:center;font-size:13px;margin-top:24px}
@media(max-width:640px){dl{grid-template-columns:1fr}.cover h1{font-size:26px}}
@media print{body{background:#fff}.tools{display:none}.toc{box-shadow:none;margin-top:12px}
section{box-shadow:none;border:1px solid var(--line);break-inside:avoid}.cover{padding:24px 0}}
"""
_JS = """
(function(){var q=document.getElementById('q');if(!q)return;q.addEventListener('input',function(){
var v=q.value.toLocaleLowerCase().trim();document.querySelectorAll('[data-s]').forEach(function(el){
el.classList.toggle('hidden',!!v&&el.textContent.toLocaleLowerCase().indexOf(v)<0);});});
var p=document.getElementById('print');if(p)p.addEventListener('click',function(){window.print();});})();
"""


def _tone(state: str) -> str:
    return {"Tamamlandı": "ok", "Onay bekliyor": "warn", "Beklemede": "warn", "Askıda": "warn", "İptal": "muted",
            "Plan onayı bekliyor": "muted"}.get(state, "")


def _cell(v: str) -> str:
    if v == "✓":
        return "<td class='c yes'>✓</td>"
    if v == "—":
        return "<td class='c no'>—</td>"
    return f"<td class='c part'>{escape(tr(v))}</td>"


def guide_file(lang: str | None = None):
    """The illustrated user guide of a language: docs/USER_GUIDE.<lang>.html, built by tools/guide_build.py from
    docs/USER_GUIDE.<lang>.md and the screenshots of tools/guide_screens.py."""
    from . import i18n
    return app_base() / "docs" / f"USER_GUIDE.{'en' if (lang or i18n.LANG) == 'en' else 'tr'}.html"


def manual_html() -> str:
    """The user guide in the program's language (desktop: opened in the browser; web: /api/guide): the illustrated
    guide when it is there, otherwise the short guide built here."""
    try:
        return guide_file().read_text(encoding="utf-8")
    except OSError:
        return builtin_html()


def builtin_html() -> str:
    """The short guide: cover, contents, quick start per role, the life of a task, who does what, slips and reasons,
    the words, every page's help, questions — one HTML page, the fallback when the illustrated guide is missing.
    Every text goes through the translation (the guide is in English when the program is)."""
    from . import i18n
    e = lambda x: escape(tr(x))
    name, guide, ver = tr(APP_NAME), tr("Kullanım kılavuzu"), tr(f"Sürüm {VERSION}")
    toc = [("start", "Başlarken"), ("roles", "Rolünüze göre ilk adımlar"), ("flow", "Bir işin yolculuğu"),
           ("who", "Kim ne yapar"), ("slips", "Gecikme ve nedenleri"), ("words", "Sözlük"),
           ("pages", "Sayfa sayfa"), ("faq", "Sık sorulanlar")]
    out = [f"<header class='cover'><div class='wrap'><h1>{escape(name)} — {escape(guide)}</h1>",
           f"<p>{e('İşlerin planlanması, sorumlusuna atanması, zamanında bitirilmesi ve yönetim tarafından anlık izlenmesi için kısa rehber.')}</p>",
           f"<div class='ver'>{escape(ver)}</div><div class='tools'>",
           f"<input id='q' type='search' placeholder='{e('Kılavuzda ara… (örn. termin, onay, yedek)')}'>",
           f"<button id='print' type='button'>{e('Yazdır / PDF')}</button></div></div></header>",
           "<div class='wrap'><nav class='toc'>", f"<b>{e('İçindekiler')}</b>"]
    out += [f"<a href='#{k}'>{i}. {e(t)}</a>" for i, (k, t) in enumerate(toc, 1)]
    out.append("</nav>")
    # 1 start
    out.append(f"<section id='start' data-s><h2>{e('Başlarken')}</h2>")
    out.append(f"<p class='lead'>{e('Programı açtığınızda Panelim gelir. En üstteki Yapmanız gerekenler listesi, sizi bekleyenleri önce yapılacak sırayla gösterir; satıra tıklamanız yeter.')}</p>")
    out += [f"<h3>{e(t)}</h3><p>{e(x)}</p>" for t, x in INTRO]
    out.append(f"<div class='note'>{e('İpucu: Ctrl+K ile her yerden iş, kişi, birim ve sayfa arayabilirsiniz. Her sayfadaki ⓘ düğmesi o sayfanın kısa yardımını açar.')}</div></section>")
    # 2 roles
    out.append(f"<section id='roles' data-s><h2>{e('Rolünüze göre ilk adımlar')}</h2>"
               f"<p class='lead'>{e('Rolünüzü bulun ve sırayla yapın.')}</p><div class='grid'>")
    for role, who, steps in ROLES_GUIDE:
        out.append(f"<div class='card'><h3>{e(role)}</h3><div class='who'>{e(who)}</div><ol class='steps'>"
                   + "".join(f"<li>{e(x)}</li>" for x in steps) + "</ol></div>")
    out.append("</div></section>")
    # 3 flow
    out.append(f"<section id='flow' data-s><h2>{e('Bir işin yolculuğu')}</h2>"
               f"<p class='lead'>{e('Her işin bir durumu vardır; durumu yalnız yetkili kişi, düğmesine basarak değiştirir.')}</p><div class='flow'>")
    out.append("<span class='arrow'>→</span>".join(f"<span class='chip {_tone(x)}'>{e(x)}</span>" for x in FLOW_MAIN))
    out.append(f"</div><div class='side'>{e('Yan durumlar:')} " + " ".join(
        f"<span class='chip {_tone(x)}'>{e(x)}</span>" for x in FLOW_SIDE) + "</div>")
    out.append(f"<table><tr><th>{e('Durum')}</th><th>{e('Ne demek')}</th><th>{e('Kim ilerletir')}</th></tr>"
               + "".join(f"<tr><td><span class='chip {_tone(a)}'>{e(a)}</span></td><td>{e(b)}</td><td>{e(c)}</td></tr>"
                         for a, b, c in FLOW_GUIDE) + "</table></section>")
    # 4 who
    heads = ["Ne", "Personel", "Birim yöneticisi", "Üst yönetim", "Sistem yöneticisi"]
    out.append(f"<section id='who' data-s><h2>{e('Kim ne yapar')}</h2>"
               f"<p class='lead'>{e('İşi yapan kişi işin alanlarını doldurur; yönetici planlar, karar verir ve onaylar.')}</p>"
               "<table><tr>" + "".join(f"<th>{e(x)}</th>" for x in heads) + "</tr>"
               + "".join(f"<tr><td>{e(r[0])}</td>" + "".join(_cell(v) for v in r[1:]) + "</tr>" for r in MATRIX_GUIDE)
               + "</table></section>")
    # 5 slips
    out.append(f"<section id='slips' data-s><h2>{e('Gecikme ve nedenleri')}</h2>"
               f"<p class='lead'>{e('Her kaymanın bir nedeni olur ve o anda sorulur; nedenler raporlarda Pareto olarak görünür.')}</p>"
               f"<table><tr><th>{e('Ne oldu')}</th><th>{e('Ne zaman sorulur')}</th><th>{e('Ne girilir')}</th></tr>"
               + "".join(f"<tr><td><b>{e(a)}</b></td><td>{e(b)}</td><td>{e(c)}</td></tr>" for a, b, c in SLIPS_GUIDE)
               + f"</table><div class='note warn'>{e('İlk termin hiçbir zaman değişmez: termin revize edilse de zamanında bitirme oranı ilk termine göre hesaplanır.')}</div></section>")
    # 6 words
    out.append(f"<section id='words' data-s><h2>{e('Sözlük')}</h2><dl>"
               + "".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in GLOSSARY) + "</dl></section>")
    # 7 pages
    out.append(f"<section id='pages'><h2>{e('Sayfa sayfa')}</h2>"
               f"<p class='lead'>{e('Her sayfanın ne işe yaradığı ve nasıl kullanıldığı. Size açık olmayan sayfalar menünüzde görünmez.')}</p>")
    for _k, (title, items) in HELP.items():
        out.append(f"<div class='page' data-s><h3>{e(title)}</h3>"
                   + "".join(f"<p class='item'><b>{e(t)}:</b> {e(x)}</p>" for t, x in items) + "</div>")
    out.append("</section>")
    # 8 faq
    out.append(f"<section id='faq' data-s><h2>{e('Sık sorulanlar')}</h2>"
               + "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ) + "</section>")
    out.append(f"<footer>{escape(name)} · {escape(ver)}</footer></div>")
    return (f"<!doctype html><html lang='{i18n.LANG}'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'><title>{escape(name)} — {escape(guide)}"
            f"</title><style>{_CSS}</style></head><body>{''.join(out)}<script>{_JS}</script></body></html>")
