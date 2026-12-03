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
        ("Size özel", "Program bu sayfayla açılır ve yalnız sizi ilgilendirenleri gösterir: açık, tamamlanan, geciken, "
         "bugün biten, bekleyen ve yeni işleriniz; önce yapılacaklar sırasıyla işleriniz (gecikme nedeni eksik, takibi "
         "gelen, geciken, bugün biten, yeni); bu haftaki yoğunluğunuz ve okunmamış bildirimleriniz."),
        ("Yeni iş geldiğinde", "Yönetici size iş açtığı anda iş 'Yeni' işaretiyle burada ve bildirimlerde görünür, "
         "ekranın köşesinde bir kart da çıkar. İşi açtığınızda ya da üzerinde işlem yaptığınızda okundu sayılır."),
        ("Yöneticiler için", "'Atadığım işler' başkasına verdiğiniz açık işleri ve kişinin işi görüp görmediğini "
         "gösterir; 'Kararımı bekleyenler' plan onayı, kapanış onayı ve termin / devir taleplerini gösterir."),
        ("Web'de Windows bildirimi", "Tarayıcıda 'Masaüstü bildirimlerini aç' derseniz, sekme arka plandayken de yeni "
         "işler Windows bildirimi olarak gelir."),
    ]),
    "DashboardPage": ("Yönetim paneli", [
        ("Kartlar", "Toplam, tamamlanan, devam eden, geciken, iptal edilen ve yüksek / kritik iş sayıları. Karta "
         "tıklayınca o işlerin listesi açılır. Toplam = tamamlanan + devam eden + geciken + iptal + öneri."),
        ("Oranlar", "Tamamlanma oranı tamamlanan ÷ (tamamlanan + açık) işlerdir; iptal ayrı. İlk termin başarısı biten "
         "işlerin yüzde kaçının İLK terminde ya da önce bittiğidir: termin revizyonu bu oranı iyileştirmez. Hiç iş "
         "yoksa '—' görünür."),
        ("Listeler", "Geciken işler, bitişi yaklaşanlar ve onay bekleyenler. Satıra çift tıklayınca iş açılır."),
    ]),
    "TasksPage": ("İşler", [
        ("Görünümler", "Üstteki sekmeler: Açık, Bana atanan, Geciken, Yaklaşan, Beklemede, Onay bekleyen (kapanış ve "
         "plan onayı), Tamamlanan, İptal, Tümü. Birim, hat, sorumlu, öncelik ve kategori ile daraltabilir, arama "
         "kutusuna iş no, makine veya kelime yazabilirsiniz."),
        ("Yeni iş", "Yönetici: 'Yeni iş' — tanım, birim, sorumlu, talep eden, öncelik (düşük / normal / yüksek / "
         "kritik), hat, makine, kategori, plan başlangıcı ve termin; 'Tamamlanınca onayıma gelsin' kutusuyla kapanış "
         "onayını seçer. Personel: 'İş öner' — plan ve kapanış birim yöneticisinin onayına gider."),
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


def manual_html() -> str:
    from . import i18n
    body = f"<h2>{tr('Başlarken')}</h2>" + "".join(f"<h4>{escape(tr(t))}</h4><p>{escape(tr(x))}</p>" for t, x in INTRO)
    body += "".join(page_html(k) for k in HELP)
    name, guide, ver = tr(APP_NAME), tr("Kullanım kılavuzu"), tr(f"Sürüm {VERSION}")
    return (f"<!doctype html><html lang='{i18n.LANG}'><head><meta charset='utf-8'><title>{escape(name)} — {guide}"
            f"</title><style>body{{font-family:Segoe UI,Arial,sans-serif;max-width:860px;margin:24px auto;"
            f"padding:0 16px;line-height:1.5}}h2{{border-bottom:1px solid rgba(128,128,128,.45);padding-bottom:4px;"
            f"margin-top:28px}}h4{{margin:14px 0 2px}}p{{margin:0 0 8px}}</style></head><body>"
            f"<h1>{escape(name)} — {guide}</h1><p>{ver}</p>{body}</body></html>")
