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
    ("Temel akış", "1) Yönetici işi açar: tanım, departman, sorumlu, öncelik ve tarihler. 2) Sorumlu işi başlatır, "
     "ilerlemesini ve notunu girer, fotoğraf / belge ekler. 3) Bitirince 'Tamamlandı' der ve gerçek bitiş tarihini "
     "girer. 4) Departman yöneticisi onaylar ya da nedenini yazarak geri gönderir. 5) Onaylanan iş raporlara ve "
     "arşive geçer."),
    ("Gecikme", "Plan bitiş tarihi geçtiği hâlde bitmemiş iş kendiliğinden 'Gecikti' olur; elle girilmez. Bitiş "
     "tarihi yaklaşan ve geciken işler için sorumluya ve yöneticiye bildirim gider."),
    ("Hiçbir şey silinmez", "İş silinmez, gerekirse nedeni yazılarak iptal edilir. Her değişiklik kim, ne zaman, "
     "neyi neden neye çevirdi bilgisiyle işin geçmişine yazılır; geçmiş değiştirilemez ve mühürlüdür."),
]

HELP: dict[str, tuple[str, list[tuple[str, str]]]] = {
    "HomePage": ("Panelim", [
        ("Size özel", "Program bu sayfayla açılır ve yalnız sizi ilgilendirenleri gösterir: size verilen yeni işler, "
         "geciken ve bu hafta bitecek işleriniz, okunmamış bildirimleriniz."),
        ("Yeni iş geldiğinde", "Yönetici size iş açtığı anda iş 'Yeni' işaretiyle burada ve bildirimlerde görünür, "
         "ekranın köşesinde bir kart da çıkar. İşi açtığınızda ya da üzerinde işlem yaptığınızda okundu sayılır."),
        ("Yöneticiler için", "'Atadığım işler' başkasına verdiğiniz açık işleri ve kişinin işi görüp görmediğini "
         "gösterir; 'Onayımı bekleyenler' tamamlandı bildirilen işlerdir."),
        ("Web'de Windows bildirimi", "Tarayıcıda 'Masaüstü bildirimlerini aç' derseniz, sekme arka plandayken de yeni "
         "işler Windows bildirimi olarak gelir."),
    ]),
    "DashboardPage": ("Yönetim paneli", [
        ("Kartlar", "Toplam, tamamlanan, devam eden, geciken, iptal edilen ve öncelikli iş sayıları. Karta tıklayınca o "
         "işlerin listesi açılır. Toplam = tamamlanan + devam eden + geciken + iptal."),
        ("Oranlar", "Tamamlanma oranı iptal edilenler dışındaki işlerin yüzde kaçının bittiğini, zamanında bitirme oranı "
         "bitenlerin yüzde kaçının plan tarihinde bittiğini gösterir. Hiç iş yoksa '—' görünür."),
        ("Listeler", "Geciken işler, bitişi yaklaşanlar ve onay bekleyenler. Satıra çift tıklayınca iş açılır."),
    ]),
    "TasksPage": ("İşler", [
        ("Görünümler", "Üstteki sekmeler: Açık, Bana atanan, Geciken, Yaklaşan, Onay bekleyen, Tamamlanan, İptal, "
         "Tümü. Departman, sorumlu, öncelik ve kategori ile daraltabilir, arama kutusuna iş no veya kelime "
         "yazabilirsiniz."),
        ("Yeni iş", "'Yeni iş' düğmesi (yalnız yönetici ve departman yöneticisi). İş tanımı, departman, sorumlu, "
         "öncelik, kategori ve plan tarihleri girilir; plan bitiş tarihi zorunludur, gecikme ona göre hesaplanır."),
        ("İş kartı", "Satıra çift tıklayın: durum, tarihler, süreler, notlar, dosyalar ve değişiklik geçmişi. Yalnız "
         "yapabileceğiniz işlemlerin düğmeleri görünür: Başlat, İlerleme, Tamamlandı, Onayla, Geri gönder, İptal, "
         "Yeniden aç."),
        ("Excel", "Görünen liste, özet sayfasıyla birlikte Excel'e aktarılır."),
        ("Excel'den aktar", "Mevcut iş planı Excel'ini seçin: her satırın ne olacağı önceden gösterilir, siz 'Aktar' "
         "diyene kadar hiçbir şey kaydedilmez. Sorumlu kodlarını kullanıcılara eşleyin, plan bitişi eksik satırlara "
         "tarih verin. Aynı dosya yeniden aktarılırsa iş çoğalmaz."),
        ("Birim / hat", "Departman içindeki fabrika, birim veya hat. Listeden seçilir; işler ve raporlar buna göre "
         "süzülür ve gruplanır."),
    ]),
    "CalendarPage": ("Takvim", [
        ("Zaman çizelgesi", "Her iş bir satır: açık renkli çubuk planlanan, koyu çubuk gerçekleşen süredir. Kırmızı "
         "çubuk gecikmeyi, dikey çizgi bugünü gösterir."),
        ("Aralık", "Haftalık, aylık veya üç aylık görünüm; oklarla ileri geri gidin, 'Bugün' ile dönün. Departman ve "
         "sorumlu seçerek daraltın."),
        ("İşi açmak", "Çubuğa veya iş adına çift tıklayınca iş kartı açılır."),
    ]),
    "ReportsPage": ("Raporlar", [
        ("Departman ve personel", "Her departman / kişi için toplam, tamamlanan, devam eden, geciken ve iptal edilen iş "
         "sayısı; tamamlanma ve zamanında bitirme oranı, toplam gecikme günü."),
        ("Plan ve gerçek", "Biten her işin planlanan süresi, gerçekleşen süresi ve aradaki fark (sapma) ayrı ayrı "
         "hesaplanır."),
        ("Excel", "Rapor tabloları Excel'e aktarılabilir."),
    ]),
    "AuditLogPage": ("Denetim kaydı", [
        ("Ne görürüm", "Giriş / çıkış, kullanıcı ve yetki değişiklikleri, departman ve liste değişiklikleri, ayarlar. "
         "İşlerdeki değişiklikler her işin kendi geçmişindedir."),
        ("Değiştirilemez", "Kayıtlar silinemez ve değiştirilemez; mühür ile korunur."),
    ]),
    "DepartmentsPage": ("Departmanlar", [
        ("Departman", "İşlerin bağlı olduğu birim. Her departmanın bir yöneticisi olabilir: o departmanda iş açar, "
         "atar ve tamamlanan işleri onaylar."),
        ("Birimler / hatlar", "Departmanı seçin; sağda birimleri görünür (örn. Bakım → Hat 1, Mekanik atölye). "
         "Listeden seçip Ekle deyin ya da + ile yeni birim açın. İş formunda yalnız o departmanın birimleri ve ortak "
         "birimler çıkar. Bir birim birden çok departmanda olabilir; hiçbir departmana bağlı olmayan birim ortaktır."),
        ("Kullanımdan kaldırma", "İşi olan departman silinmez; açık işleri başka departmana aktarıldıktan sonra "
         "kullanımdan kaldırılır, geçmişi korunur."),
    ]),
    "PickListsPage": ("Listeler", [
        ("Neden liste", "İş kategorileri ve birimler / hatlar elle yazılmaz, listeden seçilir. Böylece 'Bakım / bakim "
         "/ BAKIM' raporda üç ayrı grup olmaz."),
        ("Birimler / hatlar", "Fabrika, birim ve hat adlarını tek tip yazın (örn. Fabrika 1 · Hat 2); iş formunda ve "
         "Excel aktarımında bu liste kullanılır."),
        ("Benzer adlar", "Aynı şeyin farklı yazılışları birleştirilir; o kategoriyi kullanan işler tek yazılışa geçer."),
    ]),
    "UsersPage": ("Kullanıcılar", [
        ("Roller", "Sistem yöneticisi her şeyi yapar. Üst yönetim tüm işleri ve raporları görür. Departman yöneticisi "
         "kendi departmanında iş açar, atar ve onaylar. Personel yalnız kendine atanan işleri görür ve günceller."),
        ("Departman ve e-posta", "Kullanıcının departmanı hangi işleri göreceğini belirler; e-posta adresine iş "
         "bildirimleri gider."),
        ("Silme", "İş kayıtlarında geçen kullanıcı silinmez, pasife alınır."),
    ]),
    "SettingsPage": ("Ayarlar", [
        ("Bölümler", "Görünüm ve dil, iş kuralları (yaklaşan iş için kaç gün önce uyarılsın), yedekleme ve geri "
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
