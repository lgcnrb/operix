# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Invented sample data (`run.py --demo` into an EMPTY database): a maintenance department with six units, its
managers and staff, and about 90 tasks over the last twelve weeks and the next two — every state and every event of the
work (late starts and finishes with their reasons, missed targets, holds, a suspension, returns, a reopening,
proposals, requests of every kind, support staff, risks, actions, decisions and dependencies). Everything is written
through the real services, so the history, the seals, the rules and the notifications are what real use would produce.
Nothing here is real: names, tasks, machines and places are made up."""
from datetime import date, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Task
from . import auth, departments, picklists, tasks

PASSWORD = "Demo1234"
USERS = [  # username, name, role, unit
    ("admin", "Sistem Yöneticisi", "ADMIN", None),
    ("yonetim", "Deniz Aksoy", "DEPT_MANAGER", None),
    ("bakim.mudur", "Ayşe Yılmaz", "DEPT_MANAGER", "Mekanik"),
    ("uretim.mudur", "Murat Demir", "DEPT_MANAGER", "Elektrik"),
    ("idari.mudur", "Elif Kaya", "DEPT_MANAGER", "Otomasyon"),
    ("isg.uzman", "Can Öztürk", "DEPT_MANAGER", "Yardımcı tesisler"),
    ("kalibrasyon.lider", "Okan Polat", "DEPT_MANAGER", "Kalibrasyon ve ölçüm"),
    ("atolye.lider", "Gizem Şen", "DEPT_MANAGER", "Atölye ve imalat"),
    ("ali.k", "Ali Koç", "STAFF", "Mekanik"),
    ("zeynep.a", "Zeynep Arslan", "STAFF", "Mekanik"),
    ("hakan.d", "Hakan Doğan", "STAFF", "Mekanik"),
    ("emre.s", "Emre Şahin", "STAFF", "Elektrik"),
    ("selin.c", "Selin Çelik", "STAFF", "Elektrik"),
    ("burak.y", "Burak Yıldız", "STAFF", "Otomasyon"),
    ("ece.k", "Ece Kara", "STAFF", "Otomasyon"),
    ("merve.t", "Merve Tekin", "STAFF", "Yardımcı tesisler"),
    ("kerem.a", "Kerem Aydın", "STAFF", "Yardımcı tesisler"),
    ("duygu.o", "Duygu Özkan", "STAFF", "Kalibrasyon ve ölçüm"),
    ("serkan.b", "Serkan Bulut", "STAFF", "Kalibrasyon ve ölçüm"),
    ("oguz.e", "Oğuz Erdem", "STAFF", "Atölye ve imalat"),
    ("nazli.g", "Nazlı Güneş", "STAFF", "Atölye ve imalat"),
]
UNITS = [u for u in dict.fromkeys(d for *_x, d in USERS if d)]
# unit → its lines / areas (invented); a line in two units is shared by them
PLACES = {"Mekanik": ["Pres hattı", "Hat 1", "Hat 2", "Kompresör odası", "Mekanik atölye"],
          "Elektrik": ["Trafo merkezi", "Hat 1", "Hat 2", "Hat 3", "Depo"],
          "Otomasyon": ["Hat 1", "Hat 2", "Paketleme"],
          "Yardımcı tesisler": ["Kazan dairesi", "Pompa istasyonu", "Kompresör odası"],
          "Kalibrasyon ve ölçüm": ["Kalibrasyon laboratuvarı", "Hat 1", "Pres hattı"],
          "Atölye ve imalat": ["Mekanik atölye", "Hat 3"]}

# What happens to a task (its story):
#   done / early / late:Gxx / temp / reopen — closed (on time, early, late with the reason, temporary solution,
#   reopened once); waiting / returned — closing approval; going / support / target / target_open — in progress
#   (support staff, a missed follow-up target with / without its reason); due / due_open — the deadline passed (with /
#   without its reason); hold / suspend; planned / not_started (its planned start passed); proposal; cancel.
#   "+slow" = started after its planned start (with the reason).
# unit, title, category, machine, place, plan start (days from today), length (days), priority, story
TASKS = [
    ("Mekanik", "Pres 2 hidrolik ünite periyodik bakımı", "Periyodik bakım", "Pres 2", "Pres hattı", -62, 4, "NORMAL", "done"),
    ("Mekanik", "Konveyör 3 rulman değişimi", "Arıza / onarım", "Konveyör 3", "Hat 1", -49, 2, "HIGH", "late:G01"),
    ("Mekanik", "Kompresör K-1 hava kaçağı kontrolü", "Denetim / kontrol", "Kompresör K-1", "Kompresör odası", -41, 3, "NORMAL", "done"),
    ("Mekanik", "Fan motoru kaplin değişimi", "Arıza / onarım", "Konveyör 3", "Hat 2", -31, 3, "HIGH", "temp"),
    ("Mekanik", "Kaynak robotu R-2 tork ayarı", "Periyodik bakım", "Kaynak robotu R-2", "Hat 1", -22, 5, "NORMAL", "late:G03+slow"),
    ("Mekanik", "Pres 1 kalıp bağlama civatalarının yenilenmesi", "Arıza / onarım", "Pres 1", "Pres hattı", -12, 6, "CRITICAL", "due"),
    ("Mekanik", "Kompresör K-2 yağ ve filtre değişimi", "Periyodik bakım", "Kompresör K-2", "Kompresör odası", -6, 9, "NORMAL", "support"),
    ("Mekanik", "Hat 2 konveyör bant gerginlik ayarı", "İyileştirme", "Konveyör 3", "Hat 2", -4, 7, "NORMAL", "hold"),
    ("Mekanik", "Pres hattı yağlama planının güncellenmesi", "Proje", "Pres 2", "Pres hattı", -10, 16, "NORMAL", "going"),
    ("Mekanik", "Pres 2 hidrolik hortum değişimi", "Arıza / onarım", "Pres 2", "Pres hattı", 5, 3, "HIGH", "planned"),
    ("Mekanik", "Kompresör K-1 emniyet ventili testi", "İş güvenliği", "Kompresör K-1", "Kompresör odası", -9, 8, "HIGH", "waiting"),
    ("Elektrik", "Pano P-4 termal kamera ölçümü", "Denetim / kontrol", "Pano P-4", "Hat 1", -70, 2, "NORMAL", "done"),
    ("Elektrik", "Trafo T-1 yağ analizi ve bakım kontrolü", "Periyodik bakım", "Trafo T-1", "Trafo merkezi", -56, 5, "HIGH", "late:G04"),
    ("Elektrik", "Hat 2 aydınlatma armatürlerinin LED'e dönüşümü", "İyileştirme", "Aydınlatma hattı", "Hat 2", -36, 10, "NORMAL", "reopen"),
    ("Elektrik", "Motor koruma rölelerinin testi", "Denetim / kontrol", "Pano P-4", "Hat 3", -26, 5, "NORMAL", "early"),
    ("Elektrik", "Kablo kanalı düzenleme — Hat 3", "Temizlik / düzen", "", "Hat 3", -14, 5, "LOW", "cancel"),
    ("Elektrik", "Hat 1 ana pano kompanzasyon arızası", "Arıza / onarım", "Pano P-4", "Hat 1", -9, 3, "CRITICAL", "due_open"),
    ("Elektrik", "Motor M-7 sargı izolasyon ölçümü", "Denetim / kontrol", "Motor M-7", "Hat 2", -6, 9, "NORMAL", "target"),
    ("Elektrik", "Elektrikçi çapraz eğitim planı", "Eğitim", "", "Trafo merkezi", -18, 24, "LOW", "going"),
    ("Elektrik", "Trafo merkezi topraklama ölçümü", "İş güvenliği", "Trafo T-1", "Trafo merkezi", -8, 8, "HIGH", "waiting"),
    ("Elektrik", "Hat 3 acil stop devresi kontrolü", "İş güvenliği", "Pano P-4", "Hat 3", 3, 2, "CRITICAL", "planned"),
    ("Elektrik", "Yedek motor stok sayımı", "Denetim / kontrol", "Motor M-7", "Depo", -3, 5, "NORMAL", "not_started"),
    ("Otomasyon", "PLC-3 program yedeklerinin alınması", "Periyodik bakım", "PLC-3", "Hat 1", -66, 2, "NORMAL", "done"),
    ("Otomasyon", "Sensör değişimi — Hat 1 giriş", "Arıza / onarım", "Sensör grubu S-1", "Hat 1", -46, 2, "HIGH", "late:G12"),
    ("Otomasyon", "Operatör paneli OP-1 yazılım güncellemesi", "İyileştirme", "Operatör paneli OP-1", "Hat 2", -29, 6, "NORMAL", "done+slow"),
    ("Otomasyon", "Kamera montajı — Hat 2 çıkış", "Kurulum / montaj", "Kamera K-2", "Hat 2", -23, 8, "NORMAL", "late:G09"),
    ("Otomasyon", "Enerji izleme sistemi kurulumu", "Proje", "PLC-3", "Hat 1", -16, 26, "HIGH", "going"),
    ("Otomasyon", "Paketleme hattı sensör kalibrasyonu", "Periyodik bakım", "Sensör grubu S-1", "Paketleme", -9, 5, "NORMAL", "due"),
    ("Otomasyon", "Hat 2 robot hücresi güvenlik kapısı arızası", "Arıza / onarım", "Sensör grubu S-1", "Hat 2", -4, 6, "CRITICAL", "support+slow"),
    ("Otomasyon", "Kamera K-2 görüntü işleme parametre ayarı", "İyileştirme", "Kamera K-2", "Hat 2", -3, 10, "NORMAL", "suspend"),
    ("Otomasyon", "PLC-3 haberleşme kartı değişimi", "Arıza / onarım", "PLC-3", "Hat 1", -5, 8, "HIGH", "returned"),
    ("Otomasyon", "Paketleme makinesi HMI ekran değişimi", "Kurulum / montaj", "Operatör paneli OP-1", "Paketleme", 6, 4, "NORMAL", "planned"),
    ("Yardımcı tesisler", "Soğutma kulesi temizliği", "Temizlik / düzen", "Soğutma kulesi", "Pompa istasyonu", -68, 3, "NORMAL", "done"),
    ("Yardımcı tesisler", "Yangın pompası aylık testi", "İş güvenliği", "Yangın pompası", "Pompa istasyonu", -51, 1, "HIGH", "done"),
    ("Yardımcı tesisler", "Kazan dairesi periyodik kontrolü", "Periyodik bakım", "Kazan KZ-1", "Kazan dairesi", -39, 3, "HIGH", "late:G01"),
    ("Yardımcı tesisler", "Basınçlı hava hattı kaçak taraması", "Denetim / kontrol", "Hava hattı", "Kompresör odası", -27, 5, "NORMAL", "temp"),
    ("Yardımcı tesisler", "Jeneratör G-1 yük testi", "Denetim / kontrol", "Jeneratör G-1", "Kazan dairesi", -19, 2, "HIGH", "done"),
    ("Yardımcı tesisler", "Su yumuşatma ünitesi reçine değişimi", "Periyodik bakım", "Su yumuşatma ünitesi", "Kazan dairesi", -7, 9, "NORMAL", "hold"),
    ("Yardımcı tesisler", "Kazan KZ-1 brülör ayarı", "Arıza / onarım", "Kazan KZ-1", "Kazan dairesi", -11, 4, "HIGH", "due"),
    ("Yardımcı tesisler", "Pompa istasyonu vana revizyonu", "Arıza / onarım", "Yangın pompası", "Pompa istasyonu", -4, 8, "NORMAL", "going"),
    ("Yardımcı tesisler", "Yangın dolabı ve hortum kontrolü", "İş güvenliği", "Yangın pompası", "Pompa istasyonu", -6, 6, "NORMAL", "waiting"),
    ("Yardımcı tesisler", "Jeneratör yakıt tankı temizliği", "Temizlik / düzen", "Jeneratör G-1", "Kazan dairesi", 8, 3, "LOW", "planned"),
    ("Yardımcı tesisler", "Soğutma kulesi fan redüktör kontrolü", "Periyodik bakım", "Soğutma kulesi", "Pompa istasyonu", -2, 4, "NORMAL", "not_started"),
    ("Kalibrasyon ve ölçüm", "Tork anahtarı setinin kalibrasyonu", "Periyodik bakım", "Tork anahtarı seti", "Kalibrasyon laboratuvarı", -58, 3, "NORMAL", "done"),
    ("Kalibrasyon ve ölçüm", "CMM ölçüm cihazı yıllık kalibrasyonu", "Periyodik bakım", "CMM ölçüm cihazı", "Kalibrasyon laboratuvarı", -43, 5, "HIGH", "late:G04"),
    ("Kalibrasyon ve ölçüm", "Basınç transmitterlerinin doğrulaması", "Denetim / kontrol", "Basınç transmitteri seti", "Hat 1", -30, 5, "NORMAL", "early"),
    ("Kalibrasyon ve ölçüm", "Kalibrasyon etiketlerinin yenilenmesi", "İdari iş", "", "Kalibrasyon laboratuvarı", -21, 3, "LOW", "done+slow"),
    ("Kalibrasyon ve ölçüm", "Termometre setinin karşılaştırmalı ölçümü", "Denetim / kontrol", "Termometre seti", "Kalibrasyon laboratuvarı", -8, 7, "NORMAL", "waiting"),
    ("Kalibrasyon ve ölçüm", "Pres hattı basınç göstergelerinin kalibrasyonu", "Periyodik bakım", "Basınç transmitteri seti", "Pres hattı", -6, 8, "HIGH", "target_open"),
    ("Kalibrasyon ve ölçüm", "Kalibrasyon planının yıllık güncellenmesi", "Proje", "", "Kalibrasyon laboratuvarı", -12, 20, "NORMAL", "going"),
    ("Kalibrasyon ve ölçüm", "Ölçüm cihazı envanter sayımı", "Denetim / kontrol", "", "Kalibrasyon laboratuvarı", -26, 4, "LOW", "cancel"),
    ("Kalibrasyon ve ölçüm", "CMM prob değişimi", "Arıza / onarım", "CMM ölçüm cihazı", "Kalibrasyon laboratuvarı", 4, 2, "HIGH", "planned"),
    ("Kalibrasyon ve ölçüm", "Tork anahtarı kullanım eğitimi", "Eğitim", "Tork anahtarı seti", "Hat 1", 10, 2, "LOW", "planned"),
    ("Atölye ve imalat", "Torna T-2 ayna rulmanı değişimi", "Arıza / onarım", "Torna T-2", "Mekanik atölye", -63, 3, "HIGH", "done"),
    ("Atölye ve imalat", "Freze F-1 periyodik yağlama", "Periyodik bakım", "Freze F-1", "Mekanik atölye", -48, 2, "NORMAL", "done"),
    ("Atölye ve imalat", "Konveyör koruma sacı imalatı", "Kurulum / montaj", "", "Hat 3", -34, 6, "NORMAL", "late:G06"),
    ("Atölye ve imalat", "Pres 2 için yedek pim imalatı", "Arıza / onarım", "Torna T-2", "Mekanik atölye", -24, 4, "HIGH", "done"),
    ("Atölye ve imalat", "Kaynak makinesi KM-3 kablo yenileme", "Arıza / onarım", "Kaynak makinesi KM-3", "Mekanik atölye", -17, 3, "NORMAL", "early"),
    ("Atölye ve imalat", "Atölye havalandırma fanı montajı", "Kurulum / montaj", "", "Mekanik atölye", -12, 7, "NORMAL", "due"),
    ("Atölye ve imalat", "Hat 3 bakım platformu imalatı", "Proje", "Kaynak makinesi KM-3", "Hat 3", -9, 15, "NORMAL", "going"),
    ("Atölye ve imalat", "Şerit testere bıçak değişimi", "Arıza / onarım", "Şerit testere", "Mekanik atölye", -1, 3, "NORMAL", "going"),
    ("Atölye ve imalat", "Freze F-1 eksen boşluğu ölçümü", "Denetim / kontrol", "Freze F-1", "Mekanik atölye", -20, 3, "NORMAL", "cancel"),
    ("Atölye ve imalat", "Atölye yangın söndürücü kontrolü", "İş güvenliği", "", "Mekanik atölye", 2, 1, "NORMAL", "planned"),
]
# routine work of earlier weeks, closed (keeps the weekly flow steady): unit, title, category, machine, place,
# plan start, length, priority, story
ROUTINE = [
    ("Mekanik", "Pres 1 hidrolik yağ seviyesi kontrolü", "Periyodik bakım", "Pres 1", "Pres hattı", -82, 1, "NORMAL", "done"),
    ("Mekanik", "Konveyör 3 zincir yağlama", "Periyodik bakım", "Konveyör 3", "Hat 1", -75, 1, "LOW", "done"),
    ("Mekanik", "Kompresör K-2 kayış değişimi", "Arıza / onarım", "Kompresör K-2", "Kompresör odası", -54, 2, "HIGH", "early"),
    ("Mekanik", "Kaynak robotu R-2 tel sürücü temizliği", "Periyodik bakım", "Kaynak robotu R-2", "Hat 1", -17, 2, "NORMAL", "done"),
    ("Elektrik", "Hat 3 pano fan filtrelerinin değişimi", "Periyodik bakım", "Pano P-4", "Hat 3", -80, 1, "LOW", "done"),
    ("Elektrik", "Motor M-7 rulman sesi kontrolü", "Arıza / onarım", "Motor M-7", "Hat 2", -61, 2, "HIGH", "late:G02"),
    ("Elektrik", "Trafo merkezi koruyucu ekipman kontrolü", "İş güvenliği", "Trafo T-1", "Trafo merkezi", -44, 1, "NORMAL", "done"),
    ("Elektrik", "Depo aydınlatma arızası", "Arıza / onarım", "Aydınlatma hattı", "Depo", -11, 2, "NORMAL", "done"),
    ("Otomasyon", "Hat 1 sensör bağlantılarının kontrolü", "Denetim / kontrol", "Sensör grubu S-1", "Hat 1", -77, 2, "NORMAL", "done"),
    ("Otomasyon", "Operatör paneli OP-1 dokunmatik kalibrasyonu", "Arıza / onarım", "Operatör paneli OP-1", "Hat 2", -57, 1, "NORMAL", "early"),
    ("Otomasyon", "PLC-3 batarya değişimi", "Periyodik bakım", "PLC-3", "Hat 1", -38, 1, "HIGH", "done"),
    ("Otomasyon", "Paketleme hattı fotosel değişimi", "Arıza / onarım", "Sensör grubu S-1", "Paketleme", -13, 1, "HIGH", "done"),
    ("Yardımcı tesisler", "Kazan KZ-1 su analizi", "Denetim / kontrol", "Kazan KZ-1", "Kazan dairesi", -84, 1, "NORMAL", "done"),
    ("Yardımcı tesisler", "Yangın pompası aylık testi (önceki ay)", "İş güvenliği", "Yangın pompası", "Pompa istasyonu", -79, 1, "HIGH", "done"),
    ("Yardımcı tesisler", "Hava hattı kondens tahliyelerinin kontrolü", "Periyodik bakım", "Hava hattı", "Kompresör odası", -59, 2, "NORMAL", "late:G06"),
    ("Yardımcı tesisler", "Yangın pompası aylık testi (bu ay)", "İş güvenliği", "Yangın pompası", "Pompa istasyonu", -16, 1, "HIGH", "done"),
    ("Kalibrasyon ve ölçüm", "Kumpas ve mikrometre setinin kontrolü", "Periyodik bakım", "Tork anahtarı seti", "Kalibrasyon laboratuvarı", -76, 2, "NORMAL", "done"),
    ("Kalibrasyon ve ölçüm", "Hat 1 basınç transmitteri değişimi", "Arıza / onarım", "Basınç transmitteri seti", "Hat 1", -64, 2, "HIGH", "late:G03"),
    ("Kalibrasyon ve ölçüm", "Laboratuvar sıcaklık kaydının incelenmesi", "Denetim / kontrol", "Termometre seti", "Kalibrasyon laboratuvarı", -35, 1, "LOW", "done"),
    ("Kalibrasyon ve ölçüm", "Tork anahtarı onarımı", "Arıza / onarım", "Tork anahtarı seti", "Kalibrasyon laboratuvarı", -10, 2, "NORMAL", "early"),
    ("Atölye ve imalat", "Torna T-2 soğutma sıvısı değişimi", "Periyodik bakım", "Torna T-2", "Mekanik atölye", -81, 1, "LOW", "done"),
    ("Atölye ve imalat", "Şerit testere hız ayarı", "Arıza / onarım", "Şerit testere", "Mekanik atölye", -69, 1, "NORMAL", "done"),
    ("Atölye ve imalat", "Kaynak makinesi KM-3 torç değişimi", "Arıza / onarım", "Kaynak makinesi KM-3", "Mekanik atölye", -41, 1, "HIGH", "late:G01"),
    ("Atölye ve imalat", "Hat 3 koruma kapağı onarımı", "Arıza / onarım", "", "Hat 3", -8, 2, "NORMAL", "done"),
]
# the staff's own proposals: unit, username, title, category, place, plan start, length, approved by the manager
PROPOSALS = [("Mekanik", "ali.k", "Mekanik atölye takım dolabının düzenlenmesi", "Temizlik / düzen", "Mekanik atölye",
              2, 4, False),
             ("Otomasyon", "burak.y", "SCADA alarm listesinin sadeleştirilmesi", "İyileştirme", "Hat 1", 1, 8, False),
             ("Kalibrasyon ve ölçüm", "duygu.o", "Laboratuvar nem ölçerinin değişimi", "Satın alma",
              "Kalibrasyon laboratuvarı", 3, 5, True)]
REASONS = {"G01": "Yedek parça stokta yoktu, sipariş verildi.", "G02": "Satın alma onayı uzun sürdü.",
           "G03": "Tedarikçi teslimatı bir hafta kaydı.", "G04": "Servis firması randevuyu öteledi.",
           "G06": "Ekipten iki kişi izinliydi, iş tek kişiyle yürüdü.", "G07": "Arıza işleri öne alındı, bu iş bekledi.",
           "G09": "İlk denemede doğru ayar bulunamadı, ikinci deneme gerekti.",
           "G11": "Üretim planı değişti, iş sıradan çıktı.", "G12": "Hat duruşu beklendi, üretim izin vermedi."}
SLOW = [("G07", "Önceki arıza işi uzadı, ertesi gün başlanabildi."),
        ("G11", "Üretim hattı izin vermedi, bir gün sonra başlandı."),
        ("G06", "Ekipte izin vardı, iş bir gün kaydı.")]
STEPS = {"Periyodik bakım": ("Filtre ve yağ değişimi, ardından deneme çalıştırması", "Bakım formu dolduruldu, sarf malzemesi hazır."),
         "Arıza / onarım": ("Parça montajı ve fonksiyon testi", "Arıza kaynağı bulundu, parça sökümü tamam."),
         "Denetim / kontrol": ("Ölçüm sonuçlarının rapora işlenmesi", "Ölçümlerin yarısı alındı, değerler sınırlar içinde."),
         "İyileştirme": ("Yeni ayarların üretimle birlikte denenmesi", "İlk deneme yapıldı, operatör görüşü alındı."),
         "Proje": ("Haftalık ilerleme toplantısı ve plan güncellemesi", "Taslak hazır, ilgili birimlerle paylaşıldı."),
         "Eğitim": ("İkinci grup eğitimi", "İlk grup eğitimi tamamlandı, katılım tam."),
         "İş güvenliği": ("Eksiklerin giderilmesi ve tutanak", "Kontrol listesi dolduruldu, iki eksik tespit edildi."),
         "Kurulum / montaj": ("Montajın tamamlanması ve devreye alma", "Montaj yerleri hazırlandı, malzeme sahada."),
         "Temizlik / düzen": ("Son temizlik ve fotoğraflı kayıt", "Bölgenin yarısı temizlendi."),
         "İdari iş": ("Kayıtların sisteme işlenmesi", "Listeler hazırlandı.")}
RESULTS = {"done": "İş planlandığı gibi tamamlandı, deneme çalıştırması sorunsuz.",
           "early": "İş planlanandan önce bitti, kontrol listesi eksiksiz.",
           "late": "İş tamamlandı; gecikmenin nedeni kayıtlı, sistem normal çalışıyor.",
           "temp": "Geçici çözüm uygulandı; kalıcı çözüm için parça siparişi verildi."}


def seed_demo(s: Session, seed: int = 7) -> dict:
    """Fills an empty database. Returns {users, departments, tasks}."""
    if auth.user_count(s):
        raise ValueError("Örnek veri yalnız boş veritabanına yüklenir")
    del seed                                        # the stories are fixed: the same data every time
    today = date.today()
    users, depts = {}, {}
    users["admin"] = auth.create_user(s, "admin", "Sistem Yöneticisi", "ADMIN", PASSWORD, actor="sistem",
                                      web_access=True)
    s.flush()
    for name in UNITS:
        depts[name] = departments.create(s, name, None, "sistem")
    for username, full, role, dept in USERS[1:]:
        users[username] = auth.create_user(s, username, full, role, PASSWORD, actor="sistem", web_access=True,
                                           department_id=depts.get(dept))
    s.flush()
    for username, _f, role, dept in USERS:
        if role == "DEPT_MANAGER" and dept:
            departments.update(s, depts[dept], dept, users[username].id, "sistem")
    me = {u: auth.user_dict(x) for u, x in users.items()}
    manager = {d: me[next(u for u, _f, r, dd in USERS if dd == d and r == "DEPT_MANAGER")] for d in UNITS}
    staff = {d: [me[u] for u, _f, r, dd in USERS if dd == d and r == "STAFF"] for d in UNITS}
    for dept, places in PLACES.items():
        for place in places:
            picklists.canonical(s, picklists.PLACE, place, depts[dept])
            picklists.link_place(s, place, depts[dept], True, "sistem")
    ids: dict[str, int] = {}
    turn = {d: 0 for d in UNITS}
    for n, (dept, title, cat, machine, place, start_in, length, prio, story) in enumerate(ROUTINE + TASKS):
        if n == len(ROUTINE):                       # the main list starts each unit's turn again
            turn = {d: 0 for d in UNITS}
        owner = staff[dept][turn[dept] % len(staff[dept])]
        turn[dept] += 1
        ids[title] = _story(s, me, n, manager[dept], owner, staff[dept], depts[dept], today, title, cat, machine,
                            place, today + timedelta(days=start_in), length, prio, story)
    for dept, who, title, cat, place, start_in, length, ok in PROPOSALS:
        tid = tasks.create_task(s, me[who], title=title, category=cat, place=place,
                                plan_start=today + timedelta(days=start_in),
                                plan_end=today + timedelta(days=start_in + length),
                                description=f"{title}. Önerinin gerekçesi ve kapsamı birim yöneticisine iletildi.")
        if ok:
            tasks.approve_plan(s, manager[dept], tid, "Uygun, bütçeye alındı.")
        ids[title] = tid
    _risks_and_links(s, me, manager, ids, today)
    _spread_times(s, today)
    auth.audit(s, "sistem", "DEMO_SEED", f"{len(users)} kullanıcı · {len(depts)} birim · {len(ids)} iş")
    return {"users": len(users), "departments": len(depts), "tasks": len(ids)}


def _story(s, me, n, mgr, owner, team, dept_id, today, title, cat, machine, place, start, length, prio, story) -> int:
    """Creates one task and lives its story through the services (dates in the past where the work happened)."""
    end = start + timedelta(days=length)
    kind, _p, extra = story.partition("+")
    kind, _c, code = kind.partition(":")
    step, note = STEPS.get(cat, STEPS["Proje"])
    tid = tasks.create_task(s, mgr, title=title, category=cat, department_id=dept_id, place=place,
                            machine=machine, owner_id=owner["id"], priority=prio, plan_start=start, plan_end=end,
                            needs_approval=prio != "LOW" or kind in ("waiting", "returned"),
                            description=f"{title}. Kapsam, güvenlik önlemleri ve gerekli malzeme sorumluyla "
                                        f"birlikte planlandı.")
    if kind in ("planned", "not_started"):
        return tid
    if kind == "cancel":
        tasks.cancel_task(s, mgr, tid, "Üretim planı değişti; iş bir sonraki duruşa alınacak, yeniden açılacak.")
        return tid
    slow = extra == "slow" or kind == "support" and extra == "slow"
    began = min(today, start + timedelta(days=1 if slow else 0))
    why = SLOW[n % len(SLOW)]
    tasks.start_task(s, owner, tid, began, late={"reason": why[0], "note": why[1]})
    fu = lambda d: today + timedelta(days=d)
    if kind in ("done", "early", "late", "temp", "reopen", "waiting", "returned"):
        if end >= today:                               # updated while it ran
            tasks.set_progress(s, owner, tid, 60, note, next_action=step, follow_up=min(end, fu(2)))
        finish = {"early": end - timedelta(days=2), "late": end + timedelta(days=3 + n % 4)}.get(kind, end)
        finish = max(began, min(finish, today - timedelta(days=1) if kind in ("waiting", "returned") else today))
        delay = ({"reason": code or "G07", "note": REASONS.get(code or "G07"),
                  "source_kind": "IN" if (code or "G07") in ("G06", "G07", "G09") else "OUT"}
                 if finish > end else None)
        st = tasks.complete_task(s, owner, tid, finish, result=RESULTS.get(kind, RESULTS["done"]),
                                 solution="TEMPORARY" if kind == "temp" else "PERMANENT", delay=delay)
        if kind == "returned":
            tasks.return_task(s, mgr, tid, "Test kaydı eksik; haberleşme testinin sonucunu ekleyip tekrar gönderin.")
            tasks.add_comment(s, owner, tid, "Test tekrarlanacak, sonuç fotoğrafla eklenecek.")
        elif kind != "waiting" and st == tasks.WAITING:
            tasks.approve_task(s, mgr, tid, "Kontrol edildi, uygun.")
        if kind == "reopen":
            tasks.reopen_task(s, mgr, tid, "İki armatür tekrar arızalandı; sürücü kartları kontrol edilecek.",
                              plan_end=today + timedelta(days=2))
            st = tasks.complete_task(s, owner, tid, today, result="Arızalı sürücü kartları değiştirildi, test edildi.",
                                     solution="PERMANENT",
                                     delay={"reason": "G09", "note": "İlk onarım kalıcı olmadı, sürücü kartı "
                                                                     "değişti."})
            if st == tasks.WAITING:
                tasks.approve_task(s, mgr, tid, "Bu sefer kalıcı.")
        return tid
    if kind in ("due", "due_open"):                    # the deadline passed while the work went on
        if kind == "due":
            code = {"CRITICAL": "G01", "HIGH": "G04"}.get(prio, "G03" if n % 2 else "G02")
            tasks.add_delay(s, owner, tid, code, REASONS[code], action="Parça / servis gelince montaj ve test",
                            follow_up=fu(2), source_kind="OUT", source="Tedarikçi" if code != "G04" else "Servis firması",
                            impact="Hat planlı duruşa kaydı")
            tasks.set_progress(s, owner, tid, 70, "Kalan iş parçaya bağlı; diğer hazırlıklar tamam.")
        return tid
    tasks.set_progress(s, owner, tid, {"going": 40, "support": 30, "hold": 50, "suspend": 20}.get(kind, 45), note,
                       next_action=step, follow_up=fu(-2) if kind.startswith("target") else fu(1 + n % 3))
    if kind == "target":
        tasks.update_follow_up(s, owner, tid, step, fu(2), late={"reason": "G07",
                                                                 "note": "Acil arıza işi araya girdi."})
    elif kind == "support":
        helper = next((x for x in team if x["id"] != owner["id"]), None)
        if helper:
            tasks.add_supporter(s, mgr, tid, helper["id"])
    elif kind == "hold":
        tasks.hold_task(s, owner, tid, "Yedek parça bekleniyor", "Tedarikçi", fu(3))
    elif kind == "suspend":
        tasks.suspend_task(s, mgr, tid, "Üretim yeni ürüne geçiyor; ayar, deneme üretiminden sonra yapılacak.")
    return tid


def _risks_and_links(s: Session, me: dict, manager: dict, ids: dict, today: date):
    """Requests of every kind, risks with actions, management decisions and a chain of dependent tasks."""
    from . import risks
    fu = lambda d: today + timedelta(days=d)
    owner_of = lambda title: me[next(u for u, x in me.items() if x["id"] == s.get(Task, ids[title]).owner_id)]
    m = manager
    # requests: decided and open
    t = ids["Pres 1 kalıp bağlama civatalarının yenilenmesi"]
    r = tasks.request_change(s, owner_of("Pres 1 kalıp bağlama civatalarının yenilenmesi"), t, "PART",
                             "M16 civata, 24 adet", "Stoktaki civatalar standart dışı; acil sipariş gerekli.")
    tasks.decide_request(s, m["Mekanik"], r, True, "Satın almaya iletildi.")
    t = ids["Paketleme hattı sensör kalibrasyonu"]
    tasks.request_change(s, owner_of("Paketleme hattı sensör kalibrasyonu"), t, "DUE", fu(5).isoformat(),
                         "Referans sensör kalibrasyondan dönmedi; dönünce iki günde biter.")
    t = ids["Kazan KZ-1 brülör ayarı"]
    tasks.request_change(s, owner_of("Kazan KZ-1 brülör ayarı"), t, "SERVICE", "Brülör yetkili servisi",
                         "Yanma analizi için yetkili servis cihazı gerekiyor.")
    t = ids["Atölye havalandırma fanı montajı"]
    r = tasks.request_change(s, owner_of("Atölye havalandırma fanı montajı"), t, "PRIORITY", "HIGH",
                             "Yaz gelmeden bitmeli, atölye çok ısınıyor.")
    tasks.decide_request(s, m["Atölye ve imalat"], r, False, "Şu an kritik işler öncelikli; mevcut öncelik kalsın.")
    t = ids["Pompa istasyonu vana revizyonu"]
    helper = next(x for x in me.values() if x["username"] == "kerem.a")
    owner = owner_of("Pompa istasyonu vana revizyonu")
    if helper["id"] != owner["id"]:
        tasks.request_change(s, owner, t, "SUPPORT", str(helper["id"]), "Vana sökümü için ikinci kişi gerekli.")
    t = ids["Elektrikçi çapraz eğitim planı"]
    owner = owner_of("Elektrikçi çapraz eğitim planı")
    other = next(x for x in me.values() if x["username"] in ("emre.s", "selin.c") and x["id"] != owner["id"])
    r = tasks.request_change(s, owner, t, "TRANSFER", str(other["id"]), "Bu ay saha işlerim yoğun; eğitimi o yürütsün.")
    tasks.decide_request(s, m["Elektrik"], r, True, "Uygun.")
    # risks, actions, decisions
    T = "Pres 1 kalıp bağlama civatalarının yenilenmesi"
    t = ids[T]
    k = risks.add_risk(s, m["Mekanik"], t, "Pres hattı duruşunun uzaması", "PRODUCTION", 4, 5,
                       "Civatalar gelmezse pres tek kalıpla çalışır, kapasite yarıya iner.",
                       prevention="Acil sipariş ve ikinci tedarikçi", fallback="Eski civatalarla sınırlı tonajda çalışma",
                       follow_up=fu(2))
    risks.add_action(s, m["Mekanik"], t, "İkinci tedarikçiden fiyat ve termin al", owner_of(T)["id"], fu(1), risk_id=k)
    risks.ask_decision(s, m["Mekanik"], t, "Hat duruşu hafta sonuna mı alınsın?", "Bakım müdürü", fu(2))
    T = "Pres hattı yağlama planının güncellenmesi"
    t = ids[T]
    k = risks.add_risk(s, m["Mekanik"], t, "Yağ tedarikinde gecikme", "SUPPLY", 3, 3,
                       "Yeni yağ tipi tek tedarikçide.", prevention="Üç aylık stok", follow_up=fu(5))
    a = risks.add_action(s, m["Mekanik"], t, "Üç aylık yağ stoku için sipariş aç", owner_of(T)["id"], fu(-3),
                         risk_id=k)
    risks.set_action(s, owner_of(T), a, "DONE", "Sipariş açıldı.")
    risks.set_action(s, m["Mekanik"], a, "VERIFIED")
    T = "Hat 1 ana pano kompanzasyon arızası"
    t = ids[T]
    k = risks.add_risk(s, m["Elektrik"], t, "Kondansatör grubunda aşırı ısınma", "ISG", 3, 5,
                       "Termal ölçümde iki kondansatör sınırın üstünde.", prevention="Grup devre dışı, alan kapatıldı",
                       fallback="Kompanzasyon olmadan çalışma (ceza bedeli)", follow_up=fu(1))
    risks.add_action(s, m["Elektrik"], t, "Kondansatör grubunu enerjisiz bırak ve etiketle", owner_of(T)["id"],
                     fu(-1), risk_id=k)
    t = ids["Enerji izleme sistemi kurulumu"]
    risks.add_risk(s, m["Otomasyon"], t, "Elektrik panolarındaki işe bağımlılık", "DEPENDENCY", 3, 3,
                   "Ölçüm noktaları için pano kesintisi gerekiyor.", prevention="Kesintiler hafta sonuna planlandı")
    d = risks.ask_decision(s, m["Otomasyon"], t, "Yazılım lisansı yıllık mı, kalıcı mı alınsın?", "Üst yönetim",
                           fu(-1))
    risks.decide(s, m["Otomasyon"], d, "Üst yönetim kalıcı lisansı onayladı; bütçe ayrıldı.")
    risks.ask_decision(s, m["Otomasyon"], t, "İkinci faz (Hat 3) bu yıl mı yapılsın?", "Üst yönetim", fu(6))
    t = ids["Su yumuşatma ünitesi reçine değişimi"]
    k = risks.add_risk(s, m["Yardımcı tesisler"], t, "Reçinenin geç gelmesi", "SUPPLY", 4, 3,
                       "Tedarikçi stokta yok dedi.", prevention="Alternatif tedarikçi araştırması", follow_up=fu(2))
    risks.update_risk(s, m["Yardımcı tesisler"], k, status="OCCURRED",
                      note="Teslim bir hafta kaydı; kazan suyu geçici kimyasalla şartlandırılıyor.")
    T = "Kazan KZ-1 brülör ayarı"
    t = ids[T]
    k = risks.add_risk(s, m["Yardımcı tesisler"], t, "Brülör ayarı sırasında alev sönmesi", "ISG", 2, 5,
                       "Ayar sırasında kazan devrede kalacak.", prevention="Yetkili servis ve iş izni")
    a = risks.add_action(s, m["Yardımcı tesisler"], t, "Sıcak çalışma izni ve gözcü ataması", owner_of(T)["id"],
                         fu(0), risk_id=k)
    risks.set_action(s, owner_of(T), a, "DONE", "İzin alındı, gözcü belli.")
    t = ids["Pres hattı basınç göstergelerinin kalibrasyonu"]
    k = risks.add_risk(s, m["Kalibrasyon ve ölçüm"], t, "Hatalı basınç okumasıyla ürün kalitesinin bozulması",
                       "QUALITY", 3, 4, "İki gösterge son kalibrasyonda sınırdaydı.",
                       prevention="Kritik göstergeler önce kalibre edilecek", follow_up=fu(3))
    risks.update_risk(s, m["Kalibrasyon ve ölçüm"], k, status="CONTROLLED", residual_probability=2,
                      residual_impact=3, note="Kritik iki gösterge kalibre edildi.")
    t = ids["Atölye havalandırma fanı montajı"]
    k = risks.add_risk(s, m["Atölye ve imalat"], t, "Fan fiyatının bütçeyi aşması", "COST", 2, 2,
                       "Teklifler bütçeye yakın.")
    risks.update_risk(s, m["Atölye ve imalat"], k, status="CLOSED", note="Teklif bütçe içinde onaylandı.")
    # dependencies: a planned chain and a link between units
    admin = me["admin"]
    risks.link(s, admin, ids["Pres hattı yağlama planının güncellenmesi"], ids["Pres 2 hidrolik hortum değişimi"])
    risks.link(s, admin, ids["Enerji izleme sistemi kurulumu"], ids["Paketleme makinesi HMI ekran değişimi"], "FS", 1)
    risks.link(s, admin, ids["Paketleme makinesi HMI ekran değişimi"], ids["Hat 3 acil stop devresi kontrolü"], "SS")
    risks.link(s, admin, ids["Hat 3 bakım platformu imalatı"], ids["Hat 3 acil stop devresi kontrolü"])
    # notes on a few tasks, as people write them
    for title, _who, text in (
            ("Kompresör K-2 yağ ve filtre değişimi", None, "Filtreler geldi, yarın sabah duruşta değiştirilecek."),
            ("Enerji izleme sistemi kurulumu", None, "Ölçüm noktalarının yarısı bağlandı; veri akışı test edildi."),
            ("Hat 3 bakım platformu imalatı", None, "Profil kesimleri bitti, kaynak işlemine geçildi."),
            ("Kalibrasyon planının yıllık güncellenmesi", None, "Cihaz listesi güncellendi, 12 yeni cihaz eklendi.")):
        tasks.add_comment(s, owner_of(title), ids[title], text)


def _spread_times(s: Session, today: date):
    """The records were written just now; the 'last change' times are moved to the task's own dates so the dashboard's
    weekly flow and 'latest changes' look like real use. Task history is append-only and sealed: it keeps its
    real write time (only the task row is adjusted)."""
    for t in s.scalars(select(Task)):
        last = t.actual_end or t.actual_start or t.plan_start or today
        made = (t.plan_start or today) - timedelta(days=2 + t.id % 12 if t.status != tasks.PROPOSED else 0)
        t.created_at = datetime.combine(min(made, today), datetime.min.time()) + timedelta(hours=9, minutes=t.id % 50)
        t.updated_at = min(datetime.now(), datetime.combine(last, datetime.min.time()) + timedelta(hours=15))
        if t.approved_at and t.actual_end:           # approved a day or two after the work ended, as it happens
            t.approved_at = min(datetime.now(), datetime.combine(t.actual_end + timedelta(days=t.id % 3),
                                                                 datetime.min.time()) + timedelta(hours=16))
    s.flush()
