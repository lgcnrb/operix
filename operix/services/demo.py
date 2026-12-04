# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Invented sample data (`run.py --demo` into an EMPTY database): a maintenance department with six units, its
managers and staff, and about 90 tasks over the last twelve weeks and the next two — every state and every event of the
work (late starts and finishes with their reasons, missed targets, holds, a suspension, returns, a reopening,
proposals, requests of every kind, support staff, risks, actions, decisions, dependencies, notes, attached files,
saved report versions and the year's fixed public holidays). Everything is written through the real services, so the
history, the seals, the rules and the notifications are what real use would produce — and every event is written on
the day it happened (clock.at), so waits, approvals and the history carry believable dates.
Nothing here is real: names, tasks, machines and places are made up."""
import io
from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session

from .. import clock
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
# what the task is about, per category ({m}: machine, {p}: line / area)
DESCRIPTIONS = {
    "Periyodik bakım": "{m} için bakım planındaki periyodik bakım: yağ ve filtrelerin değişimi, bağlantı ve "
                       "sızdırmazlık kontrolü, ardından deneme çalıştırması. Bakım formu doldurulup işe eklenecek.",
    "Arıza / onarım": "{p} bölgesinde {m} arızası: arızanın kaynağı bulunacak, gereken parça değiştirilecek ve "
                      "fonksiyon testi yapılacak. Üretimle duruş saati önceden konuşulmalı.",
    "Denetim / kontrol": "{m} için yıllık kontrol: ölçümler alınıp sınır değerlerle karşılaştırılacak, sapma varsa "
                         "düzeltici iş açılacak. Ölçüm sonuçları işe dosya olarak eklenecek.",
    "İyileştirme": "{p} için iyileştirme: mevcut durum ölçülecek, yeni ayar / düzen operatörlerle birlikte denenecek "
                   "ve sonuç bir hafta izlenecek.",
    "Proje": "{p} kapsamında çok adımlı proje: haftalık ilerleme toplantısı, ilgili birimlerle koordinasyon ve "
             "devreye alma planı. Adımlar sıradaki aksiyonda izlenir.",
    "Eğitim": "Ekip için uygulamalı eğitim: konu anlatımı, sahada uygulama ve katılım listesi. Eğitim iki grup "
              "hâlinde yapılacak.",
    "İş güvenliği": "{p} bölgesinde iş güvenliği kontrolü: kontrol listesi doldurulacak, eksikler giderilip "
                    "tutanakla kapatılacak. İş izni ve kilitleme kuralları geçerli.",
    "Kurulum / montaj": "{p} bölgesine montaj: malzeme hazırlığı, montaj, bağlantılar ve devreye alma testi. Montaj "
                        "sonrası operatörlere kısa bilgilendirme yapılacak.",
    "Temizlik / düzen": "{p} bölgesinde temizlik ve düzen çalışması: gereksiz malzeme ayıklanacak, alan işaretlenecek, "
                        "önce / sonra fotoğrafı eklenecek.",
    "İdari iş": "Kayıtların güncellenmesi ve ilgili listelerin sisteme işlenmesi.",
    "Satın alma": "İhtiyacın gerekçesi, teklifler ve teslim süresiyle birlikte satın alma süreci.",
}
RESULTS = {"done": "İş planlandığı gibi tamamlandı, deneme çalıştırması sorunsuz.",
           "early": "İş planlanandan önce bitti, kontrol listesi eksiksiz.",
           "late": "İş tamamlandı; gecikmenin nedeni kayıtlı, sistem normal çalışıyor.",
           "temp": "Geçici çözüm uygulandı; kalıcı çözüm için parça siparişi verildi."}


def _at(d: date, hour: int = 9, minute: int = 0):
    """Write as on day `d` at hh:mm (never later than now)."""
    return clock.at(datetime.combine(d, time(hour, minute % 60)))


def seed_demo(s: Session, seed: int = 7) -> dict:
    """Fills an empty database. Returns {users, departments, tasks}."""
    if auth.user_count(s):
        raise ValueError("Örnek veri yalnız boş veritabanına yüklenir")
    del seed                                        # the stories are fixed: the same data every time
    today = date.today()
    start_day = today - timedelta(days=100)         # the organisation was set up before the first task
    users, depts = {}, {}
    with _at(start_day, 8):
        _holidays(s, today)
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
        for dept, places in PLACES.items():
            for place in places:
                picklists.canonical(s, picklists.PLACE, place, depts[dept])
                picklists.link_place(s, place, depts[dept], True, "sistem")
    manager = {d: me[next(u for u, _f, r, dd in USERS if dd == d and r == "DEPT_MANAGER")] for d in UNITS}
    staff = {d: [me[u] for u, _f, r, dd in USERS if dd == d and r == "STAFF"] for d in UNITS}
    ids: dict[str, int] = {}
    turn = {d: 0 for d in UNITS}
    for n, (dept, title, cat, machine, place, start_in, length, prio, story) in enumerate(ROUTINE + TASKS):
        if n == len(ROUTINE):                       # the main list starts each unit's turn again
            turn = {d: 0 for d in UNITS}
        owner = staff[dept][turn[dept] % len(staff[dept])]
        turn[dept] += 1
        ids[title] = _story(s, me, n, manager[dept], owner, staff[dept], depts[dept], today, title, cat, machine,
                            place, today + timedelta(days=start_in), length, prio, story)
    for k, (dept, who, title, cat, place, start_in, length, ok) in enumerate(PROPOSALS):
        with _at(today - timedelta(days=3 + 2 * k), 10, 15):          # proposed some days ago: it waits
            tid = tasks.create_task(s, me[who], title=title, category=cat, place=place,
                                    plan_start=today + timedelta(days=start_in),
                                    plan_end=today + timedelta(days=start_in + length),
                                    description=f"{title}. Önerinin gerekçesi: {DESCRIPTIONS.get(cat, '')}"
                                                .replace("{p}", place).replace("{m}", place))
        if ok:
            with _at(today - timedelta(days=1), 11):
                tasks.approve_plan(s, manager[dept], tid, "Uygun, bütçeye alındı.")
        ids[title] = tid
    _risks_and_links(s, me, manager, ids, today)
    _notes_and_files(s, me, manager, ids, today)
    from . import report_files                      # two saved versions: what a manager keeps for a meeting
    report_files.save_version(s, me["yonetim"], "department", "quarter")
    report_files.save_version(s, me["yonetim"], "delays", "month")
    auth.audit(s, "sistem", "DEMO_SEED", f"{len(users)} kullanıcı · {len(depts)} birim · {len(ids)} iş")
    return {"users": len(users), "departments": len(depts), "tasks": len(ids)}


def _holidays(s: Session, today: date):
    """The fixed-date public holidays of this and next year (the moving religious holidays are entered by the
    administrator: their dates change every year)."""
    from ..db import set_setting
    days = [date(y, m, d) for y in (today.year, today.year + 1)
            for m, d in ((1, 1), (4, 23), (5, 1), (5, 19), (7, 15), (8, 30), (10, 29))]
    set_setting(s, "holidays", ",".join(d.isoformat() for d in days))


SUSPENDED_ONCE = {"Operatör paneli OP-1 yazılım güncellemesi": "Yazılım sürümü üretici onayı bekliyor.",
                  "Basınç transmitterlerinin doğrulaması": "Referans cihaz başka bir ölçümde kullanılıyor."}


def _story(s, me, n, mgr, owner, team, dept_id, today, title, cat, machine, place, start, length, prio, story) -> int:
    """Creates one task and lives its story through the services, each step on the day it happened."""
    end = start + timedelta(days=length)
    kind, _p, extra = story.partition("+")
    kind, _c, code = kind.partition(":")
    step, note = STEPS.get(cat, STEPS["Proje"])
    day = lambda d: min(today, d)
    fu = lambda d: today + timedelta(days=d)
    created = day(start - timedelta(days=2 + n % 5)) if start <= today else today - timedelta(days=1 + n % 4)
    desc = DESCRIPTIONS.get(cat, "{p}").replace("{m}", machine or place or "Ekipman").replace("{p}", place or "Saha")
    with _at(created, 9, n):
        tid = tasks.create_task(s, mgr, title=title, category=cat, department_id=dept_id, place=place,
                                machine=machine, owner_id=owner["id"], priority=prio, plan_start=start, plan_end=end,
                                needs_approval=prio != "LOW" or kind in ("waiting", "returned"), description=desc)
    if kind in ("planned", "not_started"):
        return tid
    if kind == "cancel":
        with _at(day(max(created + timedelta(days=1), start - timedelta(days=1))), 11, n):
            tasks.cancel_task(s, mgr, tid, "Üretim planı değişti; iş bir sonraki duruşa alınacak, yeniden açılacak.")
        return tid
    slow = extra == "slow"
    began = day(start + timedelta(days=1 if slow else 0))
    why = SLOW[n % len(SLOW)]
    with _at(began, 8, 30 + n):
        tasks.start_task(s, owner, tid, began, late={"reason": why[0], "note": why[1]})
    if kind in ("done", "early", "late", "temp", "reopen", "waiting", "returned"):
        finish = {"early": end - timedelta(days=2), "late": end + timedelta(days=3 + n % 4)}.get(kind, end)
        finish = max(began, min(finish, today - timedelta(days=1 + n % 4) if kind in ("waiting", "returned")
                                else today))        # waiting for the closing approval for one to four days
        mid = min(began + (finish - began) / 2, max(began, end))     # before the deadline: no reason needed yet
        if (finish - began).days >= 2:              # an update half way, as the owner writes it
            with _at(mid, 14, n):
                tasks.set_progress(s, owner, tid, 50, note, next_action=step, follow_up=max(mid, min(finish, end)))
        if kind == "late" and code in ("G01", "G03") and (finish - began).days >= 4:
            with _at(began + timedelta(days=1), 10, n):       # waited for the part, then went on
                tasks.hold_task(s, owner, tid, "Yedek parça bekleniyor", "Tedarikçi")
            with _at(began + timedelta(days=3), 9, n):
                tasks.resume_task(s, owner, tid, "Parça geldi, işe devam edildi.")
        if title in SUSPENDED_ONCE and (finish - began).days >= 3:
            with _at(began + timedelta(days=1), 11, n):
                tasks.suspend_task(s, mgr, tid, SUSPENDED_ONCE[title])
            with _at(began + timedelta(days=2), 9, n):
                tasks.resume_task(s, mgr, tid, "Engel kalktı, iş devam ediyor.")
        delay = ({"reason": code or "G07", "note": REASONS.get(code or "G07"),
                  "source_kind": "IN" if (code or "G07") in ("G06", "G07", "G09") else "OUT"}
                 if finish > end else None)
        with _at(finish, 16, n):
            st = tasks.complete_task(s, owner, tid, finish, result=RESULTS.get(kind, RESULTS["done"]),
                                     solution="TEMPORARY" if kind == "temp" else "PERMANENT", delay=delay)
        if kind == "returned":
            with _at(day(finish + timedelta(days=1)), 10, n):
                tasks.return_task(s, mgr, tid, "Test kaydı eksik; haberleşme testinin sonucunu ekleyip tekrar "
                                               "gönderin.")
                tasks.add_comment(s, owner, tid, "Test tekrarlanacak, sonuç fotoğrafla eklenecek.")
        elif kind != "waiting" and st == tasks.WAITING:
            with _at(day(finish + timedelta(days=n % 4)), 11 + n % 5, n):   # approved the same day or a bit later
                tasks.approve_task(s, mgr, tid, "Kontrol edildi, uygun.")
        if kind == "reopen":
            with _at(day(finish + timedelta(days=3)), 9, n):
                tasks.reopen_task(s, mgr, tid, "İki armatür tekrar arızalandı; sürücü kartları kontrol edilecek.",
                                  plan_end=today + timedelta(days=2))
            with _at(today, 15, n):
                st = tasks.complete_task(s, owner, tid, today, solution="PERMANENT",
                                         result="Arızalı sürücü kartları değiştirildi, test edildi.",
                                         delay={"reason": "G09", "note": "İlk onarım kalıcı olmadı, sürücü kartı "
                                                                         "değişti."})
                if st == tasks.WAITING:
                    tasks.approve_task(s, mgr, tid, "Bu sefer kalıcı.")
        return tid
    if kind in ("due", "due_open"):                    # the deadline passed while the work went on
        pd = day(began + timedelta(days=1))
        with _at(pd, 15, n):
            tasks.set_progress(s, owner, tid, 40, note, next_action=step, follow_up=end if end >= pd else None)
        if kind == "due":
            code = {"CRITICAL": "G01", "HIGH": "G04"}.get(prio, "G03" if n % 2 else "G02")
            with _at(day(end + timedelta(days=1)), 10, n):
                tasks.add_delay(s, owner, tid, code, REASONS[code], action="Parça / servis gelince montaj ve test",
                                follow_up=fu(2), source_kind="OUT",
                                source="Tedarikçi" if code != "G04" else "Servis firması",
                                impact="Hat planlı duruşa kaydı")
            with _at(today, 9, n):
                tasks.set_progress(s, owner, tid, 70, "Kalan iş parçaya bağlı; diğer hazırlıklar tamam.")
        return tid
    target = kind.startswith("target")
    with _at(today - timedelta(days=4) if target else day(began + timedelta(days=1 + length // 3)), 14, n):
        tasks.set_progress(s, owner, tid, {"going": 40, "support": 30, "hold": 50, "suspend": 20}.get(kind, 45),
                           note, next_action=step, follow_up=fu(-2) if target else fu(1 + n % 3))
    if kind == "target":
        with _at(today, 10, n):
            tasks.update_follow_up(s, owner, tid, step, fu(2), late={"reason": "G07",
                                                                     "note": "Acil arıza işi araya girdi."})
    elif kind == "support":
        helper = next((x for x in team if x["id"] != owner["id"]), None)
        if helper:
            with _at(day(began + timedelta(days=1)), 9, n):
                tasks.add_supporter(s, mgr, tid, helper["id"])
    elif kind == "hold":
        with _at(today - timedelta(days=1 + n % 3), 13, n):
            tasks.hold_task(s, owner, tid, "Yedek parça bekleniyor", "Tedarikçi", fu(3))
    elif kind == "suspend":
        with _at(today - timedelta(days=2), 11, n):
            tasks.suspend_task(s, mgr, tid, "Üretim yeni ürüne geçiyor; ayar, deneme üretiminden sonra yapılacak.")
    return tid


def _risks_and_links(s: Session, me: dict, manager: dict, ids: dict, today: date):
    """Requests of every kind (decided and open, a deadline revision among them), risks with actions, management
    decisions and a chain of dependent tasks — each on its day."""
    from . import risks
    fu = lambda d: today + timedelta(days=d)
    ago = lambda d, h=10: _at(today - timedelta(days=d), h, d * 7)
    owner_of = lambda title: me[next(u for u, x in me.items() if x["id"] == s.get(Task, ids[title]).owner_id)]
    m = manager
    # requests: decided and open
    T = "Pres 1 kalıp bağlama civatalarının yenilenmesi"
    with ago(9):
        r = tasks.request_change(s, owner_of(T), ids[T], "PART", "M16 civata, 24 adet",
                                 "Stoktaki civatalar standart dışı; acil sipariş gerekli.")
    with ago(8, 14):
        tasks.decide_request(s, m["Mekanik"], r, True, "Satın almaya iletildi.")
    T = "Paketleme hattı sensör kalibrasyonu"
    with ago(1, 15):
        tasks.request_change(s, owner_of(T), ids[T], "DUE", fu(5).isoformat(),
                             "Referans sensör kalibrasyondan dönmedi; dönünce iki günde biter.")
    T = "Kazan KZ-1 brülör ayarı"
    with ago(3, 11):
        tasks.request_change(s, owner_of(T), ids[T], "SERVICE", "Brülör yetkili servisi",
                             "Yanma analizi için yetkili servis cihazı gerekiyor.")
    T = "Atölye havalandırma fanı montajı"
    with ago(7):
        r = tasks.request_change(s, owner_of(T), ids[T], "PRIORITY", "HIGH", "Yaz gelmeden bitmeli, atölye çok "
                                                                            "ısınıyor.")
    with ago(5, 16):
        tasks.decide_request(s, m["Atölye ve imalat"], r, False, "Şu an kritik işler öncelikli; mevcut öncelik "
                                                                 "kalsın.")
    T = "Pompa istasyonu vana revizyonu"
    helper = next(x for x in me.values() if x["username"] == "kerem.a")
    if helper["id"] != owner_of(T)["id"]:
        with ago(2, 9):
            tasks.request_change(s, owner_of(T), ids[T], "SUPPORT", str(helper["id"]),
                                 "Vana sökümü için ikinci kişi gerekli.")
    T = "Elektrikçi çapraz eğitim planı"
    owner = owner_of(T)
    other = next(x for x in me.values() if x["username"] in ("emre.s", "selin.c") and x["id"] != owner["id"])
    with ago(12):
        r = tasks.request_change(s, owner, ids[T], "TRANSFER", str(other["id"]), "Bu ay saha işlerim yoğun; eğitimi "
                                                                                  "o yürütsün.")
    with ago(11, 9):
        tasks.decide_request(s, m["Elektrik"], r, True, "Uygun.")
    T = "Hat 2 robot hücresi güvenlik kapısı arızası"              # a deadline revision: first and current differ
    with ago(2, 16):
        r = tasks.request_change(s, owner_of(T), ids[T], "DUE", fu(5).isoformat(),
                                 "Kapı sensörü üreticiden geliyor; montaj ve güvenlik testi üç gün sürer.")
    with ago(1, 9):
        tasks.decide_request(s, m["Otomasyon"], r, True, "Uygun; geçici çözüm olarak hücre kilitli kalsın.")
    # risks, actions, decisions
    T = "Pres 1 kalıp bağlama civatalarının yenilenmesi"
    t = ids[T]
    with ago(10):
        k = risks.add_risk(s, m["Mekanik"], t, "Pres hattı duruşunun uzaması", "PRODUCTION", 4, 5,
                           "Civatalar gelmezse pres tek kalıpla çalışır, kapasite yarıya iner.",
                           prevention="Acil sipariş ve ikinci tedarikçi",
                           fallback="Eski civatalarla sınırlı tonajda çalışma", follow_up=fu(2))
        risks.add_action(s, m["Mekanik"], t, "İkinci tedarikçiden fiyat ve termin al", owner_of(T)["id"], fu(1),
                         risk_id=k)
    with ago(4, 15):
        risks.ask_decision(s, m["Mekanik"], t, "Hat duruşu hafta sonuna mı alınsın?", "Bakım müdürü", fu(2))
    T = "Pres hattı yağlama planının güncellenmesi"
    t = ids[T]
    with ago(9):
        k = risks.add_risk(s, m["Mekanik"], t, "Yağ tedarikinde gecikme", "SUPPLY", 3, 3,
                           "Yeni yağ tipi tek tedarikçide.", prevention="Üç aylık stok", follow_up=fu(5))
        a = risks.add_action(s, m["Mekanik"], t, "Üç aylık yağ stoku için sipariş aç", owner_of(T)["id"], fu(-3),
                             risk_id=k)
    with ago(5, 16):
        risks.set_action(s, owner_of(T), a, "DONE", "Sipariş açıldı.")
    with ago(4, 9):
        risks.set_action(s, m["Mekanik"], a, "VERIFIED")
    T = "Hat 1 ana pano kompanzasyon arızası"
    t = ids[T]
    with ago(8, 11):
        k = risks.add_risk(s, m["Elektrik"], t, "Kondansatör grubunda aşırı ısınma", "ISG", 3, 5,
                           "Termal ölçümde iki kondansatör sınırın üstünde.",
                           prevention="Grup devre dışı, alan kapatıldı",
                           fallback="Kompanzasyon olmadan çalışma (ceza bedeli)", follow_up=fu(1))
        risks.add_action(s, m["Elektrik"], t, "Kondansatör grubunu enerjisiz bırak ve etiketle", owner_of(T)["id"],
                         fu(-1), risk_id=k)
    t = ids["Enerji izleme sistemi kurulumu"]
    with ago(14):
        risks.add_risk(s, m["Otomasyon"], t, "Elektrik panolarındaki işe bağımlılık", "DEPENDENCY", 3, 3,
                       "Ölçüm noktaları için pano kesintisi gerekiyor.", prevention="Kesintiler hafta sonuna planlandı")
        d = risks.ask_decision(s, m["Otomasyon"], t, "Yazılım lisansı yıllık mı, kalıcı mı alınsın?", "Üst yönetim",
                               fu(-1))
    with ago(6, 15):
        risks.decide(s, m["Otomasyon"], d, "Üst yönetim kalıcı lisansı onayladı; bütçe ayrıldı.")
    with ago(3, 10):
        risks.ask_decision(s, m["Otomasyon"], t, "İkinci faz (Hat 3) bu yıl mı yapılsın?", "Üst yönetim", fu(6))
    t = ids["Su yumuşatma ünitesi reçine değişimi"]
    with ago(6):
        k = risks.add_risk(s, m["Yardımcı tesisler"], t, "Reçinenin geç gelmesi", "SUPPLY", 4, 3,
                           "Tedarikçi stokta yok dedi.", prevention="Alternatif tedarikçi araştırması",
                           follow_up=fu(2))
    with ago(2, 14):
        risks.update_risk(s, m["Yardımcı tesisler"], k, status="OCCURRED",
                          note="Teslim bir hafta kaydı; kazan suyu geçici kimyasalla şartlandırılıyor.")
    T = "Kazan KZ-1 brülör ayarı"
    t = ids[T]
    with ago(9, 11):
        k = risks.add_risk(s, m["Yardımcı tesisler"], t, "Brülör ayarı sırasında alev sönmesi", "ISG", 2, 5,
                           "Ayar sırasında kazan devrede kalacak.", prevention="Yetkili servis ve iş izni")
        a = risks.add_action(s, m["Yardımcı tesisler"], t, "Sıcak çalışma izni ve gözcü ataması", owner_of(T)["id"],
                             fu(0), risk_id=k)
    with ago(1, 16):
        risks.set_action(s, owner_of(T), a, "DONE", "İzin alındı, gözcü belli.")
    t = ids["Pres hattı basınç göstergelerinin kalibrasyonu"]
    with ago(5):
        k = risks.add_risk(s, m["Kalibrasyon ve ölçüm"], t, "Hatalı basınç okumasıyla ürün kalitesinin bozulması",
                           "QUALITY", 3, 4, "İki gösterge son kalibrasyonda sınırdaydı.",
                           prevention="Kritik göstergeler önce kalibre edilecek", follow_up=fu(3))
    with ago(2, 15):
        risks.update_risk(s, m["Kalibrasyon ve ölçüm"], k, status="CONTROLLED", residual_probability=2,
                          residual_impact=3, note="Kritik iki gösterge kalibre edildi.")
    t = ids["Atölye havalandırma fanı montajı"]
    with ago(11):
        k = risks.add_risk(s, m["Atölye ve imalat"], t, "Fan fiyatının bütçeyi aşması", "COST", 2, 2,
                           "Teklifler bütçeye yakın.")
    with ago(8, 14):
        risks.update_risk(s, m["Atölye ve imalat"], k, status="CLOSED", note="Teklif bütçe içinde onaylandı.")
    # dependencies: a planned chain and a link between units
    admin = me["admin"]
    with ago(6, 17):
        risks.link(s, admin, ids["Pres hattı yağlama planının güncellenmesi"], ids["Pres 2 hidrolik hortum değişimi"])
        risks.link(s, admin, ids["Enerji izleme sistemi kurulumu"], ids["Paketleme makinesi HMI ekran değişimi"],
                   "FS", 1)
        risks.link(s, admin, ids["Paketleme makinesi HMI ekran değişimi"], ids["Hat 3 acil stop devresi kontrolü"],
                   "SS")
        risks.link(s, admin, ids["Hat 3 bakım platformu imalatı"], ids["Hat 3 acil stop devresi kontrolü"])


# notes as people write them: title, days ago, hour, who ('owner' / 'manager'), text
NOTES = [
    ("Kompresör K-2 yağ ve filtre değişimi", 3, 10, "owner", "Filtreler geldi, yarın sabah duruşta değiştirilecek."),
    ("Kompresör K-2 yağ ve filtre değişimi", 2, 16, "manager", "Duruş 07:00–09:00 arası, vardiya amiriyle konuşuldu."),
    ("Enerji izleme sistemi kurulumu", 6, 11, "owner", "Ölçüm noktalarının yarısı bağlandı; veri akışı test edildi."),
    ("Enerji izleme sistemi kurulumu", 2, 15, "manager", "Hat 1 panosu için cumartesi kesinti izni alındı."),
    ("Hat 3 bakım platformu imalatı", 4, 14, "owner", "Profil kesimleri bitti, kaynak işlemine geçildi."),
    ("Kalibrasyon planının yıllık güncellenmesi", 5, 9, "owner", "Cihaz listesi güncellendi, 12 yeni cihaz eklendi."),
    ("Pres 1 kalıp bağlama civatalarının yenilenmesi", 3, 9, "owner",
     "Tedarikçi civataları yarın sevk ediyor; gelince ilk vardiyada montaj."),
    ("Pres 1 kalıp bağlama civatalarının yenilenmesi", 3, 11, "manager",
     "Montajdan sonra tork değerlerini kayda geçirin, kalite de görmek istiyor."),
    ("Hat 2 konveyör bant gerginlik ayarı", 1, 15, "owner", "Yeni bant gerdirme makarası siparişte, tahmini 3 gün."),
    ("Kamera K-2 görüntü işleme parametre ayarı", 1, 10, "manager",
     "Deneme üretimi pazartesi; ayar o gün akşam vardiyasında yapılacak."),
    ("Motor M-7 sargı izolasyon ölçümü", 2, 13, "owner", "Ölçümlerin yarısı alındı, değerler sınırlar içinde."),
]
# files attached while the work went on: title, file name, kind ('xlsx' measurements, 'csv' checklist, 'txt' permit)
FILES = [
    ("Termometre setinin karşılaştırmalı ölçümü", "karsilastirmali_olcum.xlsx", "xlsx"),
    ("Trafo merkezi topraklama ölçümü", "topraklama_olcumleri.xlsx", "xlsx"),
    ("Motor M-7 sargı izolasyon ölçümü", "izolasyon_olcumu_ara_sonuc.xlsx", "xlsx"),
    ("Yangın dolabı ve hortum kontrolü", "kontrol_listesi.csv", "csv"),
    ("Atölye yangın söndürücü kontrolü", "kontrol_listesi.csv", "csv"),
    ("Kazan KZ-1 brülör ayarı", "sicak_calisma_izni.txt", "txt"),
    ("Pres hattı basınç göstergelerinin kalibrasyonu", "kalibrasyon_sonuclari.xlsx", "xlsx"),
]


def _notes_and_files(s: Session, me: dict, manager: dict, ids: dict, today: date):
    """A few conversations on the tasks, and the measurement sheets / checklists / permits people attach."""
    task_of = lambda title: s.get(Task, ids[title])
    by_id = {x["id"]: x for x in me.values()}
    for title, days, hour, who, text in NOTES:
        t = task_of(title)
        person = by_id[t.owner_id] if who == "owner" else next(x for x in manager.values()
                                                                if x["department_id"] == t.department_id)
        with _at(today - timedelta(days=days), hour, days * 9):
            tasks.add_comment(s, person, t.id, text)
    for title, name, kind in FILES:
        t = task_of(title)
        if kind == "xlsx":
            data = _sheet(t.title, t.machine or t.place)
        elif kind == "csv":
            data = ("\ufeffMadde;Durum;Not\r\nErişim yolu açık;Uygun;\r\nEtiket / işaret;Uygun;\r\n"
                    "Basınç / dolum;Uygun;Göstergeler yeşil bölgede\r\nHasar / korozyon;Eksik;Bir hortum "
                    "değişecek\r\n").encode("utf-8")
        else:
            data = (f"SICAK ÇALIŞMA İZNİ\r\nİş: {t.title}\r\nYer: {t.place}\r\nÖnlemler: yangın söndürücü hazır, "
                    "gözcü atandı, alan kapatıldı.\r\nGeçerlilik: tek vardiya.\r\n").encode("utf-8")
        with _at(today - timedelta(days=1), 13, len(name)):
            tasks.add_file(s, by_id[t.owner_id], t.id, name, data)


def _sheet(title: str, where: str) -> bytes:
    """A small measurement sheet (invented values) as an Excel file."""
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Ölçümler"
    ws.append([title])
    ws.append([f"Yer / ekipman: {where}"])
    ws.append([])
    ws.append(["Nokta", "Ölçülen", "Sınır", "Sonuç"])
    for i, (v, lim) in enumerate(((42.5, 60), (47.1, 60), (58.9, 60), (39.8, 60), (61.2, 60)), start=1):
        ws.append([f"N{i}", v, lim, "Uygun" if v <= lim else "Sınır üstü"])
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
