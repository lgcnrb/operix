# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""Invented sample data (`run.py --demo` into an EMPTY database): the maintenance of a made-up solar cell factory —
seven process units (WET, DIFFUSION, POLY, ALD, PECVD, SCREEN, AGV), each staffed by engineers, and
a maintenance manager who follows every unit — and about 100 tasks over the last twelve weeks and the next two:
every state and every event of the work (late starts and finishes with their reasons, missed targets, holds, a suspension, returns, a reopening,
proposals, requests of every kind, support staff, risks, actions, decisions, dependencies, notes, attached files,
saved report versions and the year's fixed public holidays). Everything is written through the real services, so the
history, the seals, the rules and the notifications are what real use would produce — and every event is written on
the day it happened (clock.at), so waits, approvals and the history carry believable dates.
Nothing here is real: names, tasks, machines and places are made up."""
from datetime import date, datetime, time, timedelta

from sqlalchemy.orm import Session

from .. import clock
from ..models import Task
from . import auth, departments, picklists, tasks

PASSWORD = "Demo1234"
# The maintenance of a (made-up) solar cell factory: seven process units, each with its team leader (unit manager)
# and technicians; the maintenance manager follows every unit.
USERS = [  # username, name, role, unit
    ("admin", "Sistem Yöneticisi", "ADMIN", None),
    ("bakim.mudur", "Deniz Aksoy", "DEPT_MANAGER", None),                 # maintenance manager: every unit
    ("wet.lider", "Ayşe Yılmaz", "STAFF", "WET"),
    ("dif.lider", "Murat Demir", "STAFF", "DIFFUSION"),
    ("poly.lider", "Elif Kaya", "STAFF", "POLY"),
    ("ald.lider", "Can Öztürk", "STAFF", "ALD"),
    ("pecvd.lider", "Okan Polat", "STAFF", "PECVD"),
    ("screen.lider", "Gizem Şen", "STAFF", "SCREEN"),
    ("agv.lider", "Tolga Uçar", "STAFF", "AGV"),
    ("ali.k", "Ali Koç", "STAFF", "WET"),
    ("zeynep.a", "Zeynep Arslan", "STAFF", "WET"),
    ("hakan.d", "Hakan Doğan", "STAFF", "WET"),
    ("emre.s", "Emre Şahin", "STAFF", "DIFFUSION"),
    ("selin.c", "Selin Çelik", "STAFF", "DIFFUSION"),
    ("burak.y", "Burak Yıldız", "STAFF", "POLY"),
    ("ece.k", "Ece Kara", "STAFF", "POLY"),
    ("merve.t", "Merve Tekin", "STAFF", "ALD"),
    ("kerem.a", "Kerem Aydın", "STAFF", "ALD"),
    ("duygu.o", "Duygu Özkan", "STAFF", "PECVD"),
    ("serkan.b", "Serkan Bulut", "STAFF", "PECVD"),
    ("oguz.e", "Oğuz Erdem", "STAFF", "SCREEN"),
    ("nazli.g", "Nazlı Güneş", "STAFF", "SCREEN"),
    ("baris.k", "Barış Kurt", "STAFF", "SCREEN"),
    ("yusuf.a", "Yusuf Aksu", "STAFF", "AGV"),
    ("derya.t", "Derya Tunç", "STAFF", "AGV"),
]
UNITS = [u for u in dict.fromkeys(d for *_x, d in USERS if d)]
# unit → its lines / areas (invented); Hat A / Hat B run through every process unit and are shared by them
PLACES = {"WET": ["Hat A", "Hat B", "Islak kimya alanı", "Kimyasal besleme odası"],
          "DIFFUSION": ["Hat A", "Hat B", "Difüzyon fırın alanı", "Lazer alanı"],
          "POLY": ["Hat A", "Hat B", "LPCVD alanı"],
          "ALD": ["Hat A", "Hat B", "ALD alanı"],
          "PECVD": ["Hat A", "Hat B", "PECVD alanı"],
          "SCREEN": ["Hat A", "Hat B", "Baskı alanı", "Test ve sınıflandırma", "Paketleme"],
          "AGV": ["AGV koridoru", "Şarj istasyonu", "Kaset tamponu"]}

# What happens to a task (its story):
#   done / early / late:Gxx / temp / reopen — closed (on time, early, late with the reason, temporary solution,
#   reopened once); waiting / returned — closing approval; going / support / target / target_open — in progress
#   (support staff, a missed follow-up target with / without its reason); due / due_open — the deadline passed (with /
#   without its reason); hold / suspend; planned / not_started (its planned start passed); proposal; cancel.
#   "+slow" = started after its planned start (with the reason).
# unit, title, category, machine, place, plan start (days from today), length (days), priority, story
TASKS = [
    ("WET", "Texturing banyosu TX-1 periyodik bakımı", "Periyodik bakım", "Texturing banyosu TX-1", "Islak kimya alanı", -62, 4, "NORMAL", "done"),
    ("WET", "RCA hattı sirkülasyon pompası değişimi", "Arıza / onarım", "RCA temizleme hattı RC-1", "Hat A", -49, 2, "HIGH", "late:G01"),
    ("WET", "Kimyasal dozaj ünitesi KD-1 kalibrasyonu", "Denetim / kontrol", "Kimyasal dozaj ünitesi KD-1", "Kimyasal besleme odası", -41, 3, "NORMAL", "done"),
    ("WET", "BSG giderme hattı ısıtıcı değişimi", "Arıza / onarım", "BSG/PSG giderme hattı EG-1", "Hat B", -31, 3, "HIGH", "temp"),
    ("WET", "Polishing ünitesi PL-1 rulo değişimi", "Periyodik bakım", "Polishing ünitesi PL-1", "Hat A", -22, 5, "NORMAL", "late:G03+slow"),
    ("WET", "Texturing banyosu TX-2 sıcaklık kontrol arızası", "Arıza / onarım", "Texturing banyosu TX-2", "Hat B", -12, 6, "CRITICAL", "due"),
    ("WET", "DI su ünitesi filtre değişimi", "Periyodik bakım", "DI su ünitesi", "Kimyasal besleme odası", -6, 9, "NORMAL", "support"),
    ("WET", "RC-1 kaset taşıyıcı ayarı", "İyileştirme", "RCA temizleme hattı RC-1", "Hat A", -4, 7, "NORMAL", "hold"),
    ("WET", "Islak kimya banyo değişim planının güncellenmesi", "Proje", "Texturing banyosu TX-1", "Islak kimya alanı", -10, 16, "NORMAL", "going"),
    ("WET", "TX-2 banyo pompası salmastra değişimi", "Arıza / onarım", "Texturing banyosu TX-2", "Hat B", 5, 3, "HIGH", "planned"),
    ("WET", "Kimyasal besleme odası acil duş ve göz yıkama testi", "İş güvenliği", "", "Kimyasal besleme odası", -9, 8, "HIGH", "waiting"),
    ("DIFFUSION", "Bor difüzyon fırını BD-1 kuvars tüp değişimi", "Periyodik bakım", "Bor difüzyon fırını BD-1", "Difüzyon fırın alanı", -70, 2, "NORMAL", "done"),
    ("DIFFUSION", "Fosfor difüzyon fırını PD-2 termokupl kalibrasyonu", "Denetim / kontrol", "Fosfor difüzyon fırını PD-2", "Difüzyon fırın alanı", -56, 5, "HIGH", "late:G04"),
    ("DIFFUSION", "SE lazer LS-1 optik temizliği ve güç ölçümü", "Periyodik bakım", "SE lazer LS-1", "Lazer alanı", -36, 10, "NORMAL", "reopen"),
    ("DIFFUSION", "Drive-in fırını DI-1 sıcaklık profili kontrolü", "Denetim / kontrol", "Drive-in fırını DI-1", "Hat A", -26, 5, "NORMAL", "early"),
    ("DIFFUSION", "Difüzyon alanı kablo kanalı düzenleme", "Temizlik / düzen", "", "Difüzyon fırın alanı", -14, 5, "LOW", "cancel"),
    ("DIFFUSION", "Fosfor difüzyon fırını PD-2 ısıtıcı bölge arızası", "Arıza / onarım", "Fosfor difüzyon fırını PD-2", "Hat B", -9, 3, "CRITICAL", "due_open"),
    ("DIFFUSION", "SE lazer LS-1 hizalama ölçümü", "Denetim / kontrol", "SE lazer LS-1", "Lazer alanı", -6, 9, "NORMAL", "target"),
    ("DIFFUSION", "Difüzyon ekibi çapraz eğitim planı", "Eğitim", "", "Difüzyon fırın alanı", -18, 24, "LOW", "going"),
    ("DIFFUSION", "Difüzyon gaz kabini sızdırmazlık testi", "İş güvenliği", "Gaz kabini GC-1", "Difüzyon fırın alanı", -8, 8, "HIGH", "waiting"),
    ("DIFFUSION", "POCl3 besleme hattı acil kapama valfi testi", "İş güvenliği", "Fosfor difüzyon fırını PD-2", "Hat B", 3, 2, "CRITICAL", "planned"),
    ("DIFFUSION", "Yedek kuvars tüp stok sayımı", "Denetim / kontrol", "Fırın kuvars tüpü seti", "Difüzyon fırın alanı", -3, 5, "NORMAL", "not_started"),
    ("POLY", "LPCVD fırını LP-1 kuvars bot temizliği", "Periyodik bakım", "LPCVD fırını LP-1", "LPCVD alanı", -66, 2, "NORMAL", "done"),
    ("POLY", "Tünel oksit fırını TO-1 kütle akış ölçer değişimi", "Arıza / onarım", "Tünel oksit fırını TO-1", "Hat A", -46, 2, "HIGH", "late:G12"),
    ("POLY", "PE-Poly sistemi PP-1 yazılım güncellemesi", "İyileştirme", "PE-Poly sistemi PP-1", "Hat B", -29, 6, "NORMAL", "done+slow"),
    ("POLY", "Tavlama fırını AN-1 kapı contası değişimi", "Kurulum / montaj", "Tavlama fırını AN-1", "LPCVD alanı", -23, 8, "NORMAL", "late:G09"),
    ("POLY", "Poly alanı proses izleme sistemi kurulumu", "Proje", "LPCVD fırını LP-1", "Hat A", -16, 26, "HIGH", "going"),
    ("POLY", "LPCVD LP-1 basınç sensörü kalibrasyonu", "Periyodik bakım", "LPCVD fırını LP-1", "LPCVD alanı", -9, 5, "NORMAL", "due"),
    ("POLY", "PE-Poly PP-1 wafer taşıyıcı sıkışma arızası", "Arıza / onarım", "PE-Poly sistemi PP-1", "Hat B", -4, 6, "CRITICAL", "support+slow"),
    ("POLY", "Tavlama fırını AN-1 sıcaklık reçetesi ayarı", "İyileştirme", "Tavlama fırını AN-1", "Hat A", -3, 10, "NORMAL", "suspend"),
    ("POLY", "Tünel oksit fırını TO-1 kontrol kartı değişimi", "Arıza / onarım", "Tünel oksit fırını TO-1", "Hat A", -5, 8, "HIGH", "returned"),
    ("POLY", "LPCVD LP-1 vakum hattı bağlantı değişimi", "Kurulum / montaj", "LPCVD fırını LP-1", "LPCVD alanı", 6, 4, "NORMAL", "planned"),
    ("ALD", "ALD reaktörü AL-1 kamara temizliği", "Temizlik / düzen", "ALD reaktörü AL-1", "ALD alanı", -68, 3, "NORMAL", "done"),
    ("ALD", "TMA besleme kabini kaçak testi", "İş güvenliği", "TMA besleme kabini", "ALD alanı", -51, 1, "HIGH", "done"),
    ("ALD", "Vakum pompası VP-3 periyodik bakımı", "Periyodik bakım", "Vakum pompası VP-3", "ALD alanı", -39, 3, "HIGH", "late:G01"),
    ("ALD", "ALD reaktörü AL-2 sızdırmazlık taraması", "Denetim / kontrol", "ALD reaktörü AL-2", "Hat B", -27, 5, "NORMAL", "temp"),
    ("ALD", "ALD reaktörü AL-1 kaplama kalınlığı doğrulaması", "Denetim / kontrol", "ALD reaktörü AL-1", "Hat A", -19, 2, "HIGH", "done"),
    ("ALD", "Vakum pompası VP-3 yağ ve filtre değişimi", "Periyodik bakım", "Vakum pompası VP-3", "ALD alanı", -7, 9, "NORMAL", "hold"),
    ("ALD", "ALD reaktörü AL-2 ısıtıcı arızası", "Arıza / onarım", "ALD reaktörü AL-2", "Hat B", -11, 4, "HIGH", "due"),
    ("ALD", "TMA hattı vana revizyonu", "Arıza / onarım", "TMA besleme kabini", "ALD alanı", -4, 8, "NORMAL", "going"),
    ("ALD", "ALD alanı gaz dedektörü kontrolü", "İş güvenliği", "", "ALD alanı", -6, 6, "NORMAL", "waiting"),
    ("ALD", "AL-1 ön hazne pompası değişimi", "Periyodik bakım", "ALD reaktörü AL-1", "ALD alanı", 8, 3, "LOW", "planned"),
    ("ALD", "AL-2 basınç sensörü kontrolü", "Periyodik bakım", "ALD reaktörü AL-2", "Hat B", -2, 4, "NORMAL", "not_started"),
    ("PECVD", "RF jeneratörü RF-2 güç kalibrasyonu", "Periyodik bakım", "RF jeneratörü RF-2", "PECVD alanı", -58, 3, "NORMAL", "done"),
    ("PECVD", "PECVD ön yüz PF-1 elektrot temizliği", "Periyodik bakım", "PECVD ön yüz PF-1", "Hat A", -43, 5, "HIGH", "late:G04"),
    ("PECVD", "PECVD arka yüz PB-1 film kalınlığı doğrulaması", "Denetim / kontrol", "PECVD arka yüz PB-1", "Hat B", -30, 5, "NORMAL", "early"),
    ("PECVD", "Gaz kabini GC-2 etiketlerinin yenilenmesi", "İdari iş", "Gaz kabini GC-2", "PECVD alanı", -21, 3, "LOW", "done+slow"),
    ("PECVD", "PECVD PB-1 kırılma indisi karşılaştırmalı ölçümü", "Denetim / kontrol", "PECVD arka yüz PB-1", "PECVD alanı", -8, 7, "NORMAL", "waiting"),
    ("PECVD", "PECVD PF-1 basınç göstergelerinin kalibrasyonu", "Periyodik bakım", "PECVD ön yüz PF-1", "Hat A", -6, 8, "HIGH", "target_open"),
    ("PECVD", "PECVD bakım planının yıllık güncellenmesi", "Proje", "", "PECVD alanı", -12, 20, "NORMAL", "going"),
    ("PECVD", "Yedek RF parçaları envanter sayımı", "Denetim / kontrol", "", "PECVD alanı", -26, 4, "LOW", "cancel"),
    ("PECVD", "Vakum pompası VP-5 rulman değişimi", "Arıza / onarım", "Vakum pompası VP-5", "PECVD alanı", 4, 2, "HIGH", "planned"),
    ("PECVD", "Silan gaz güvenliği eğitimi", "Eğitim", "Gaz kabini GC-2", "Hat A", 10, 2, "LOW", "planned"),
    ("SCREEN", "Baskı makinesi SP-1 rakle ve elek değişimi", "Arıza / onarım", "Baskı makinesi SP-1", "Baskı alanı", -63, 3, "HIGH", "done"),
    ("SCREEN", "Sinter fırını SF-1 bant temizliği", "Periyodik bakım", "Sinter fırını SF-1", "Hat A", -48, 2, "NORMAL", "done"),
    ("SCREEN", "AOI kamera AO-1 aydınlatma modülü değişimi", "Kurulum / montaj", "AOI kamera AO-1", "Test ve sınıflandırma", -34, 6, "NORMAL", "late:G06"),
    ("SCREEN", "IV test cihazı IV-1 referans hücre kalibrasyonu", "Denetim / kontrol", "IV test cihazı IV-1", "Test ve sınıflandırma", -24, 4, "HIGH", "done"),
    ("SCREEN", "EL test ünitesi EL-1 kamera odağı ayarı", "Arıza / onarım", "EL test ünitesi EL-1", "Test ve sınıflandırma", -17, 3, "NORMAL", "early"),
    ("SCREEN", "Baskı alanı egzoz fanı montajı", "Kurulum / montaj", "", "Baskı alanı", -12, 7, "NORMAL", "due"),
    ("SCREEN", "Hat B sınıflandırıcı SR-1 platform imalatı", "Proje", "Sınıflandırıcı SR-1", "Hat B", -9, 15, "NORMAL", "going"),
    ("SCREEN", "LECO ünitesi LC-1 lazer modülü değişimi", "Arıza / onarım", "LECO ünitesi LC-1", "Hat A", -1, 3, "NORMAL", "going"),
    ("SCREEN", "Paketleme ünitesi PK-1 etiket yazıcısı kontrolü", "Denetim / kontrol", "Paketleme ünitesi PK-1", "Paketleme", -20, 3, "NORMAL", "cancel"),
    ("SCREEN", "Baskı alanı yangın söndürücü kontrolü", "İş güvenliği", "", "Baskı alanı", 2, 1, "NORMAL", "planned"),
    ("AGV", "AGV-03 batarya kapasite testi", "Periyodik bakım", "AGV-03", "Şarj istasyonu", -60, 2, "NORMAL", "done"),
    ("AGV", "AGV-07 navigasyon lazeri değişimi", "Arıza / onarım", "AGV-07", "AGV koridoru", -44, 3, "HIGH", "late:G03"),
    ("AGV", "Kaset transfer robotu KT-1 tutucu ayarı", "Periyodik bakım", "Kaset transfer robotu KT-1", "Kaset tamponu", -33, 4, "NORMAL", "done"),
    ("AGV", "AGV koridoru zemin işaretlerinin yenilenmesi", "Temizlik / düzen", "", "AGV koridoru", -25, 5, "LOW", "done"),
    ("AGV", "AGV-11 tekerlek ve süspansiyon kontrolü", "Denetim / kontrol", "AGV-11", "AGV koridoru", -14, 3, "NORMAL", "waiting"),
    ("AGV", "Filo yönetim sunucusu yazılım güncellemesi", "İyileştirme", "Filo yönetim sunucusu", "Kaset tamponu", -7, 8, "HIGH", "going"),
    ("AGV", "AGV-07 acil durdurma ve tampon sensörü testi", "İş güvenliği", "AGV-07", "AGV koridoru", -5, 4, "CRITICAL", "due"),
    ("AGV", "AGV şarj istasyonu kontaktör değişimi", "Arıza / onarım", "AGV şarj istasyonu", "Şarj istasyonu", 3, 2, "HIGH", "planned"),
    ("AGV", "Kaset tamponu kapasite artırımı", "Proje", "Kaset transfer robotu KT-1", "Kaset tamponu", -11, 18, "NORMAL", "going"),
]
# routine work of earlier weeks, closed (keeps the weekly flow steady): unit, title, category, machine, place,
# plan start, length, priority, story
ROUTINE = [
    ("WET", "Texturing banyosu TX-1 seviye sensörü temizliği", "Periyodik bakım", "Texturing banyosu TX-1", "Islak kimya alanı", -82, 1, "NORMAL", "done"),
    ("WET", "RCA hattı nozul temizliği", "Periyodik bakım", "RCA temizleme hattı RC-1", "Hat A", -75, 1, "LOW", "done"),
    ("WET", "KD-1 dozaj pompası membran değişimi", "Arıza / onarım", "Kimyasal dozaj ünitesi KD-1", "Kimyasal besleme odası", -54, 2, "HIGH", "early"),
    ("WET", "Polishing ünitesi PL-1 kurutucu fan temizliği", "Periyodik bakım", "Polishing ünitesi PL-1", "Hat A", -17, 2, "NORMAL", "done"),
    ("DIFFUSION", "Bor difüzyon fırını BD-1 egzoz hattı kontrolü", "Periyodik bakım", "Bor difüzyon fırını BD-1", "Difüzyon fırın alanı", -80, 1, "LOW", "done"),
    ("DIFFUSION", "Drive-in fırını DI-1 yükleme robotu arızası", "Arıza / onarım", "Drive-in fırını DI-1", "Hat A", -61, 2, "HIGH", "late:G02"),
    ("DIFFUSION", "Lazer alanı koruyucu ekipman kontrolü", "İş güvenliği", "SE lazer LS-1", "Lazer alanı", -44, 1, "NORMAL", "done"),
    ("DIFFUSION", "PD-2 kapı contası değişimi", "Arıza / onarım", "Fosfor difüzyon fırını PD-2", "Hat B", -11, 2, "NORMAL", "done"),
    ("POLY", "LPCVD LP-1 sızıntı testi", "Denetim / kontrol", "LPCVD fırını LP-1", "LPCVD alanı", -77, 2, "NORMAL", "done"),
    ("POLY", "PE-Poly PP-1 dokunmatik panel kalibrasyonu", "Arıza / onarım", "PE-Poly sistemi PP-1", "Hat B", -57, 1, "NORMAL", "early"),
    ("POLY", "Tavlama fırını AN-1 termokupl değişimi", "Periyodik bakım", "Tavlama fırını AN-1", "Hat A", -38, 1, "HIGH", "done"),
    ("POLY", "TO-1 gaz hattı filtre değişimi", "Arıza / onarım", "Tünel oksit fırını TO-1", "Hat A", -13, 1, "HIGH", "done"),
    ("ALD", "AL-1 kütle akış ölçer kontrolü", "Denetim / kontrol", "ALD reaktörü AL-1", "ALD alanı", -84, 1, "NORMAL", "done"),
    ("ALD", "TMA kabini aylık kaçak testi (önceki ay)", "İş güvenliği", "TMA besleme kabini", "ALD alanı", -79, 1, "HIGH", "done"),
    ("ALD", "VP-3 egzoz filtresi değişimi", "Periyodik bakım", "Vakum pompası VP-3", "ALD alanı", -59, 2, "NORMAL", "late:G06"),
    ("ALD", "TMA kabini aylık kaçak testi (bu ay)", "İş güvenliği", "TMA besleme kabini", "ALD alanı", -16, 1, "HIGH", "done"),
    ("PECVD", "PF-1 ısıtıcı plaka kontrolü", "Periyodik bakım", "PECVD ön yüz PF-1", "Hat A", -76, 2, "NORMAL", "done"),
    ("PECVD", "PB-1 basınç transmitteri değişimi", "Arıza / onarım", "PECVD arka yüz PB-1", "Hat B", -64, 2, "HIGH", "late:G03"),
    ("PECVD", "Gaz kabini GC-2 kayıtlarının incelenmesi", "Denetim / kontrol", "Gaz kabini GC-2", "PECVD alanı", -35, 1, "LOW", "done"),
    ("PECVD", "RF-2 eşleştirme ünitesi onarımı", "Arıza / onarım", "RF jeneratörü RF-2", "PECVD alanı", -10, 2, "NORMAL", "early"),
    ("SCREEN", "Baskı makinesi SP-2 kamera hizalaması", "Periyodik bakım", "Baskı makinesi SP-2", "Baskı alanı", -81, 1, "LOW", "done"),
    ("SCREEN", "Sınıflandırıcı SR-1 hız ayarı", "Arıza / onarım", "Sınıflandırıcı SR-1", "Test ve sınıflandırma", -69, 1, "NORMAL", "done"),
    ("SCREEN", "Sinter fırını SF-1 lamba değişimi", "Arıza / onarım", "Sinter fırını SF-1", "Hat A", -41, 1, "HIGH", "late:G01"),
    ("SCREEN", "Paketleme ünitesi PK-1 koruma kapağı onarımı", "Arıza / onarım", "Paketleme ünitesi PK-1", "Paketleme", -8, 2, "NORMAL", "done"),
    ("AGV", "AGV-11 batarya bağlantı kontrolü", "Periyodik bakım", "AGV-11", "Şarj istasyonu", -78, 1, "NORMAL", "done"),
    ("AGV", "AGV-03 tampon sensörü değişimi", "Arıza / onarım", "AGV-03", "AGV koridoru", -50, 1, "HIGH", "done"),
    ("AGV", "KT-1 kavrama sensörü onarımı", "Arıza / onarım", "Kaset transfer robotu KT-1", "Kaset tamponu", -20, 2, "NORMAL", "early"),
]
# the staff's own proposals: unit, username, title, category, place, plan start, length, approved by the manager
PROPOSALS = [("WET", "ali.k", "Kimyasal besleme odası raf düzeninin yenilenmesi", "Temizlik / düzen",
              "Kimyasal besleme odası", 2, 4, False),
             ("POLY", "burak.y", "Proses alarm listesinin sadeleştirilmesi", "İyileştirme", "Hat A", 1, 8, False),
             ("PECVD", "duygu.o", "Elipsometre yedek lambası alımı", "Satın alma", "PECVD alanı", 3, 5, True)]
REASONS = {"G01": "Yedek parça stokta yoktu, sipariş verildi.", "G02": "Satın alma onayı uzun sürdü.",
           "G03": "Tedarikçi teslimatı bir hafta kaydı.", "G04": "Servis firması randevuyu öteledi.",
           "G06": "Ekipten iki kişi izinliydi, iş tek kişiyle yürüdü.", "G07": "Arıza işleri öne alındı, bu iş bekledi.",
           "G09": "İlk denemede doğru ayar bulunamadı, ikinci deneme gerekti.",
           "G11": "Üretim planı değişti, iş sıradan çıktı.", "G12": "Hat duruşu beklendi, üretim izin vermedi."}
SLOW = [("G07", "Önceki arıza işi uzadı, ertesi gün başlanabildi."),
        ("G11", "Üretim hattı izin vermedi, bir gün sonra başlandı."),
        ("G06", "Ekipte izin vardı, iş bir gün kaydı.")]
STEPS = {"Periyodik bakım": ("Sarf parça değişimi ve test wafer çalıştırması", "Bakım formu dolduruldu, sarf malzemesi hazır."),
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
    "Periyodik bakım": (
        "{m} için planlı periyodik bakım çalışması:\n"
        "• Sarf parçaların değişimi, mekanik bağlantı ve sızdırmazlık kontrolü\n"
        "• Sensör ve emniyet kilitlerinin fonksiyon doğrulaması\n"
        "• Test wafer ile deneme çalıştırması ve bakım formunun dosyaya eklenmesi"
    ),
    "Arıza / onarım": (
        "{p} bölgesinde {m} arıza müdahalesi:\n"
        "• Kök neden tespiti ve arızalı alt bileşenin güvenli sökümü\n"
        "• Yedek parça montajı, kalibrasyon ve fonksiyon testi\n"
        "• Duruş penceresi üretim planlama ile koordine edilerek devreye alma"
    ),
    "Denetim / kontrol": (
        "{m} için periyodik ölçüm ve doğrulama:\n"
        "• Referans değerlerle karşılaştırmalı ölçüm ve kayıt altına alma\n"
        "• Sınır dışı sapma varsa düzeltici aksiyon veya yeni iş kaydı açma\n"
        "• Onaylı ölçüm tablosunun iş kartına eklenmesi"
    ),
    "İyileştirme": (
        "{p} bölgesinde süreç iyileştirme çalışması:\n"
        "• Mevcut performansın ölçülmesi ve hedef parametrelerin belirlenmesi\n"
        "• Yeni ayar / düzenin operatörlerle birlikte deneme üretiminde test edilmesi\n"
        "• Bir haftalık izleme sonrası sonuçların standart prosedüre işlenmesi"
    ),
    "Proje": (
        "{p} kapsamında çok adımlı teknik proje:\n"
        "• İlgili birimlerle haftalık ilerleme ve risk gözden geçirmesi\n"
        "• Saha hazırlığı, montaj ve kademeli devreye alma planı\n"
        "• Ara adımlar ve kritik hedefler 'Sonraki aksiyon' alanında takip edilir"
    ),
    "Eğitim": (
        "Ekip içi uygulamalı teknik eğitim:\n"
        "• Standart prosedür ve güvenlik kurallarının teorik aktarımı\n"
        "• Ekipman başında uygulamalı pekiştirme (iki vardiya grubu)\n"
        "• Katılım listesi ve değerlendirme notlarının kaydedilmesi"
    ),
    "İş güvenliği": (
        "{p} bölgesinde İSG kontrol ve doğrulama:\n"
        "• İş izni ve LOTO (kilitleme–etiketleme) kurallarına tam uyum\n"
        "• Kontrol listesinin sahada doldurulması ve tespit edilen eksiklerin giderilmesi\n"
        "• İmzalı tutanağın iş kartına eklenerek kapanış onayı alınması"
    ),
    "Kurulum / montaj": (
        "{p} bölgesinde yeni ekipman / parça montajı:\n"
        "• Malzeme ve saha hazırlığı, mekanik ve elektriksel bağlantılar\n"
        "• Sızdırmazlık, güvenlik ve yük altında devreye alma testi\n"
        "• Teslim sonrası vardiya operatörlerine kısa kullanım bilgilendirmesi"
    ),
    "Temizlik / düzen": (
        "{p} bölgesinde 5S temizlik ve saha düzenleme:\n"
        "• Gereksiz malzeme ayıklama, etiketleme ve zemin işaretleme\n"
        "• Önce / sonra saha fotoğraflarının iş kartına eklenmesi"
    ),
    "İdari iş": "İlgili kayıtların, ekipman listelerinin ve dokümantasyonun güncellenerek sisteme işlenmesi.",
    "Satın alma": "Teknik şartname, tedarikçi teklifleri ve teslim süresi doğrulamasıyla satın alma takibi.",
}
CUSTOM_DESC = {
    "Texturing banyosu TX-2 sıcaklık kontrol arızası": (
        "Hat B Texturing banyosu TX-2'de banyo sıcaklığı hedef değerin (±1,5 °C) dışına çıkıyor.\n"
        "• PT100 sıcaklık sensörleri ve PID kontrol kartı değiştirilecek\n"
        "• Montaj sonrası 4 saatlik kararlılık sıcaklık kaydı alınarak Excel dosyası eklenecek\n"
        "• Proses mühendisliği onayıyla hat üretime verilecek"
    ),
    "Fosfor difüzyon fırını PD-2 ısıtıcı bölge arızası": (
        "PD-2 fırını 3. ısıtıcı bölgesinde akım dengesizliği ve bölgesel soğuma tespit edildi.\n"
        "• POCl3 besleme hattı LOTO ile kapatılıp kilitlenecek\n"
        "• Arızalı direnç kaseti değiştirilip termal kamera ile sıcaklık profili doğrulanacak\n"
        "• İş izni ve termal görüntü dosyaları iş kartına eklenecek"
    ),
    "Poly alanı proses izleme sistemi kurulumu": (
        "LPCVD ve PE-Poly fırınlarının sıcaklık, basınç ve gaz akış verilerinin tek merkezde toplanması projesi.\n"
        "• Fırın kontrol panellerinden salt-okunur veri hattı bağlantısı (planlı duruşlarda)\n"
        "• Alarm eşiklerinin tanımlanması ve vardiya ekranına aktarılması\n"
        "• Birinci faz kabulü sonrası ALD ve PECVD fazı için yönetim kararı alınacak"
    ),
    "Filo yönetim sunucusu yazılım güncellemesi": (
        "AGV filo yönetim sunucusunun yeni kararlı sürüme geçirilmesi ve rota optimizasyonu.\n"
        "• Test ortamında 48 saatlik kesintisiz simülasyon doğrulaması\n"
        "• Canlıya geçiş öncesi tam sistem yedeği ve geri dönüş planı\n"
        "• Vardiya değişiminde 20 dakikalık planlı kesintiyle devreye alma"
    ),
}
PROPOSAL_REASONS = {
    "Kimyasal besleme odası raf düzeninin yenilenmesi":
        "Kimyasal bidonların raf erişimi daraldı; yeni etiketli yerleşimle ikmal süresi kısalacak ve dökülme riski azalacak.",
    "Proses alarm listesinin sadeleştirilmesi":
        "Operatör ekranında tekrarlanan düşük öncelikli uyarılar kritik alarmları gölgeliyor; sadeleştirme müdahale hızını artıracak.",
    "Elipsometre yedek lambası alımı":
        "Mevcut lambanın çalışma ömrü %85'e ulaştı; ölçüm duruşu yaşamamak için stokta bir adet yedek bulundurulmalı.",
}
RESULTS = {"done": "İş planlandığı gibi tamamlandı; fonksiyon ve güvenlik kontrolleri sorunsuz geçti.",
           "early": "İş planlanandan önce tamamlandı; kontrol listesi ve doğrulama kayıtları eksiksiz.",
           "late": "İş tamamlandı ve sistem normal çalışmaya döndü; gecikme nedeni ve aksiyonu kayıtlı.",
           "temp": "Geçici çözümle hat devreye alındı; kalıcı çözüm için yedek parça siparişi açıldı."}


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
    from ..db import set_setting
    with _at(start_day, 8):
        set_setting(s, "company_name", "Örnek Teknoloji A.Ş.")
        _holidays(s, today)
        users["admin"] = auth.create_user(s, "admin", "Sistem Yöneticisi", "ADMIN", PASSWORD, actor="sistem",
                                          web_access=True, email="admin@ornek.com")
        s.flush()
        for name in UNITS:
            depts[name] = departments.create(s, name, None, "sistem")
        for username, full, role, dept in USERS[1:]:
            users[username] = auth.create_user(s, username, full, role, PASSWORD, actor="sistem", web_access=True,
                                               department_id=depts.get(dept), email=f"{username}@ornek.com")
        s.flush()
        for dept in UNITS:
            departments.update(s, depts[dept], dept, users["bakim.mudur"].id, "sistem")
        me = {u: auth.user_dict(x) for u, x in users.items()}
        for dept, places in PLACES.items():
            for place in places:
                picklists.canonical(s, picklists.PLACE, place, depts[dept])
                picklists.link_place(s, place, depts[dept], True, "sistem")
    manager = dict.fromkeys(UNITS, me["bakim.mudur"])
    staff = {d: sorted((me[u] for u, _f, r, dd in USERS if dd == d and r == "STAFF"),
                      key=lambda person: person["username"].endswith(".lider")) for d in UNITS}
    ids: dict[str, int] = {}
    turn = {d: 0 for d in UNITS}
    admin_assigned = {
        "Poly alanı proses izleme sistemi kurulumu",
        "Filo yönetim sunucusu yazılım güncellemesi",
        "Texturing banyosu TX-2 sıcaklık kontrol arızası",
        "Kaset tamponu kapasite artırımı",
    }
    for n, (dept, title, cat, machine, place, start_in, length, prio, story) in enumerate(ROUTINE + TASKS):
        if n == len(ROUTINE):                       # the main list starts each unit's turn again
            turn = {d: 0 for d in UNITS}
        owner = staff[dept][turn[dept] % len(staff[dept])]
        turn[dept] += 1
        assigner = me["admin"] if title in admin_assigned else manager[dept]
        ids[title] = _story(s, me, n, assigner, owner, staff[dept], depts[dept], today, title, cat, machine,
                            place, today + timedelta(days=start_in), length, prio, story)
    for k, (dept, who, title, cat, place, start_in, length, ok) in enumerate(PROPOSALS):
        with _at(today - timedelta(days=3 + 2 * k), 10, 15):          # proposed some days ago: it waits
            reason = PROPOSAL_REASONS.get(title) or DESCRIPTIONS.get(cat, "").replace("{p}", place).replace("{m}", place)
            tid = tasks.create_task(s, me[who], title=title, category=cat, place=place,
                                    plan_start=today + timedelta(days=start_in),
                                    plan_end=today + timedelta(days=start_in + length),
                                    description=f"{title}\n\nGerekçe:\n• {reason}")
        if ok:
            with _at(today - timedelta(days=1), 11):
                tasks.approve_plan(s, manager[dept], tid, "Uygun, bütçeye alındı.")
        ids[title] = tid
    _risks_and_links(s, me, manager, ids, today)
    _notes(s, me, ids, today)
    from . import report_files                      # saved versions: what management keeps for review meetings
    report_files.save_version(s, me["bakim.mudur"], "department", "quarter")
    report_files.save_version(s, me["bakim.mudur"], "delays", "month")
    report_files.save_version(s, me["bakim.mudur"], "flow", "quarter")
    report_files.save_version(s, me["bakim.mudur"], "pareto", "quarter")
    from . import engineer_areas
    from sqlalchemy import select
    for uid, place, machine in s.execute(select(Task.owner_id, Task.place, Task.machine)
                                         .where(Task.owner_id.is_not(None), Task.place != "").distinct()).all():
        engineer_areas.change(s, me["admin"], uid, place, machine)
    auth.audit(s, "sistem", "DEMO_SEED", f"{len(users)} kullanıcı · {len(depts)} birim · {len(ids)} iş")
    return {"users": len(users), "departments": len(depts), "tasks": len(ids)}


def _holidays(s: Session, today: date):
    """The fixed-date public holidays of this and next year (the moving religious holidays are entered by the
    administrator: their dates change every year)."""
    from ..db import set_setting
    days = [date(y, m, d) for y in (today.year, today.year + 1)
            for m, d in ((1, 1), (4, 23), (5, 1), (5, 19), (7, 15), (8, 30), (10, 29))]
    set_setting(s, "holidays", ",".join(d.isoformat() for d in days))


SUSPENDED_ONCE = {"PE-Poly sistemi PP-1 yazılım güncellemesi": "Yazılım sürümü üretici onayı bekliyor.",
                  "PECVD arka yüz PB-1 film kalınlığı doğrulaması": "Referans ölçüm cihazı başka bir ölçümde kullanılıyor."}


def _story(s, me, n, mgr, owner, team, dept_id, today, title, cat, machine, place, start, length, prio, story) -> int:
    """Creates one task and lives its story through the services, each step on the day it happened."""
    end = start + timedelta(days=length)
    kind, _p, extra = story.partition("+")
    kind, _c, code = kind.partition(":")
    step, note = STEPS.get(cat, STEPS["Proje"])
    day = lambda d: min(today, d)
    fu = lambda d: today + timedelta(days=d)
    created = day(start - timedelta(days=2 + n % 5)) if start <= today else today - timedelta(days=1 + n % 4)
    desc = CUSTOM_DESC.get(title) or DESCRIPTIONS.get(cat, "{p}").replace("{m}", machine or place or "Ekipman").replace("{p}", place or "Saha")
    with _at(created, 9, n):
        tid = tasks.create_task(s, mgr, title=title, category=cat, department_id=dept_id, place=place,
                                machine=machine, owner_id=owner["id"], priority=prio, plan_start=start, plan_end=end,
                                needs_approval=prio != "LOW" or kind in ("waiting", "returned"), description=desc)
    if kind in ("planned", "not_started"):
        if title in ATTACH:
            with _at(today - timedelta(days=1), 13, n):
                _attach(s, owner, tid, title, place, machine)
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
    if title in ATTACH:
        with _at(day(began + timedelta(days=1)), 13, n):
            _attach(s, owner, tid, title, place, machine)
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
                tasks.return_task(s, mgr, tid, "Test kaydı eksik; fonksiyon testinin sonucunu ekleyip tekrar "
                                               "gönderin.")
                tasks.add_comment(s, owner, tid, "Test tekrarlanacak, sonuç fotoğrafla eklenecek.")
        elif kind != "waiting" and st == tasks.WAITING:
            with _at(day(finish + timedelta(days=n % 4)), 11 + n % 5, n):   # approved the same day or a bit later
                tasks.approve_task(s, mgr, tid, "Kontrol edildi, uygun.")
        if kind == "reopen":
            with _at(day(finish + timedelta(days=3)), 9, n):
                tasks.reopen_task(s, mgr, tid, "Lazer gücü yeniden düştü; optik yol tekrar kontrol edilecek.",
                                  plan_end=today + timedelta(days=2))
            with _at(today, 15, n):
                st = tasks.complete_task(s, owner, tid, today, solution="PERMANENT",
                                         result="Odak lensi değiştirildi, güç ölçümü sınırlar içinde.",
                                         delay={"reason": "G09", "note": "İlk temizlik yetmedi, lens değişti."})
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
    T = "Texturing banyosu TX-2 sıcaklık kontrol arızası"
    with ago(9):
        r = tasks.request_change(s, owner_of(T), ids[T], "PART", "PT100 sensör ve kontrol kartı, 2 adet",
                                 "Stoktaki sensörler farklı tip; acil sipariş gerekli.")
    with ago(8, 14):
        tasks.decide_request(s, m["WET"], r, True, "Satın almaya iletildi.")
    T = "LPCVD LP-1 basınç sensörü kalibrasyonu"
    with ago(1, 15):
        tasks.request_change(s, owner_of(T), ids[T], "DUE", fu(5).isoformat(),
                             "Referans manometre kalibrasyondan dönmedi; dönünce iki günde biter.")
    T = "ALD reaktörü AL-2 ısıtıcı arızası"
    with ago(3, 11):
        tasks.request_change(s, owner_of(T), ids[T], "SERVICE", "Reaktör üreticisinin yetkili servisi",
                             "Isıtıcı modülünün değişimi için üretici servisi gerekiyor.")
    T = "Baskı alanı egzoz fanı montajı"
    with ago(7):
        r = tasks.request_change(s, owner_of(T), ids[T], "PRIORITY", "HIGH", "Sinter dumanı baskı alanına "
                                                                            "yayılıyor; öncelik artmalı.")
    with ago(5, 16):
        tasks.decide_request(s, m["SCREEN"], r, False, "Şu an kritik işler öncelikli; mevcut öncelik kalsın.")
    T = "TMA hattı vana revizyonu"
    owner = owner_of(T)
    helper = next(x for x in me.values() if x["department_id"] == owner["department_id"]
                  and x["role"] == "STAFF" and x["id"] != owner["id"])
    with ago(2, 9):
        tasks.request_change(s, owner, ids[T], "SUPPORT", str(helper["id"]), "Vana sökümü için ikinci kişi "
                                                                             "gerekli.")
    T = "Difüzyon ekibi çapraz eğitim planı"
    owner = owner_of(T)
    other = next(x for x in me.values() if x["username"] in ("emre.s", "selin.c") and x["id"] != owner["id"])
    with ago(12):
        r = tasks.request_change(s, owner, ids[T], "TRANSFER", str(other["id"]), "Bu ay saha işlerim yoğun; eğitimi "
                                                                                  "o yürütsün.")
    with ago(11, 9):
        from . import engineer_areas
        transferred = s.get(Task, ids[T])
        engineer_areas.change(s, me["admin"], other["id"], transferred.place, transferred.machine)
        tasks.decide_request(s, m["DIFFUSION"], r, True, "Uygun.")
    T = "PE-Poly PP-1 wafer taşıyıcı sıkışma arızası"                  # a deadline revision: first and current differ
    with ago(2, 16):
        r = tasks.request_change(s, owner_of(T), ids[T], "DUE", fu(5).isoformat(),
                                 "Taşıyıcı rulman seti üreticiden geliyor; montaj ve test üç gün sürer.")
    with ago(1, 9):
        tasks.decide_request(s, m["POLY"], r, True, "Uygun; geçici çözüm olarak manuel yükleme devam etsin.")
    # risks, actions, decisions
    T = "Texturing banyosu TX-2 sıcaklık kontrol arızası"
    t = ids[T]
    with ago(10):
        k = risks.add_risk(s, m["WET"], t, "Texturing kapasitesinin yarıya inmesi", "PRODUCTION", 4, 5,
                           "TX-2 çalışmazsa texturing tek banyoyla yürür, hat hızı düşer.",
                           prevention="Acil sipariş ve ikinci tedarikçi",
                           fallback="TX-1 ile uzatılmış banyo süresiyle çalışma", follow_up=fu(2))
        risks.add_action(s, m["WET"], t, "İkinci tedarikçiden fiyat ve termin al", owner_of(T)["id"], fu(1),
                         risk_id=k)
    with ago(4, 15):
        risks.ask_decision(s, m["WET"], t, "TX-2 duruşu hafta sonuna mı alınsın?", "Bakım müdürü", fu(2))
    T = "Islak kimya banyo değişim planının güncellenmesi"
    t = ids[T]
    with ago(9):
        k = risks.add_risk(s, m["WET"], t, "Texturing katkı maddesinin tedarikinde gecikme", "SUPPLY", 3, 3,
                           "Yeni katkı maddesi tek tedarikçide.", prevention="Üç aylık stok", follow_up=fu(5))
        a = risks.add_action(s, m["WET"], t, "Üç aylık kimyasal stoku için sipariş aç", owner_of(T)["id"], fu(-3),
                             risk_id=k)
    with ago(5, 16):
        risks.set_action(s, owner_of(T), a, "DONE", "Sipariş açıldı.")
    with ago(4, 9):
        risks.set_action(s, m["WET"], a, "VERIFIED")
    T = "Fosfor difüzyon fırını PD-2 ısıtıcı bölge arızası"
    t = ids[T]
    with ago(8, 11):
        k = risks.add_risk(s, m["DIFFUSION"], t, "POCl3 besleme hattında sızıntı", "ISG", 3, 5,
                           "Isıtıcı bölge değişiminde besleme hattına yakın çalışılacak.",
                           prevention="Besleme kapatıldı, alan kordon altında",
                           fallback="Fosfor difüzyonu tek fırınla planlanır", follow_up=fu(1))
        risks.add_action(s, m["DIFFUSION"], t, "POCl3 besleme hattını kapat, kilitle ve etiketle", owner_of(T)["id"],
                         fu(-1), risk_id=k)
    t = ids["Poly alanı proses izleme sistemi kurulumu"]
    with ago(14):
        risks.add_risk(s, m["POLY"], t, "Fırın kontrol sistemlerine bağımlılık", "DEPENDENCY", 3, 3,
                       "Veri toplama için fırın kontrol panellerine erişim gerekiyor.",
                       prevention="Bağlantılar planlı duruşlarda yapılacak")
        d = risks.ask_decision(s, m["POLY"], t, "Yazılım lisansı yıllık mı, kalıcı mı alınsın?", "Üst yönetim",
                               fu(-1))
    with ago(6, 15):
        risks.decide(s, m["POLY"], d, "Üst yönetim kalıcı lisansı onayladı; bütçe ayrıldı.")
    with ago(3, 10):
        risks.ask_decision(s, m["POLY"], t, "İkinci faz (ALD ve PECVD) bu yıl mı yapılsın?", "Üst yönetim", fu(6))
    t = ids["Vakum pompası VP-3 yağ ve filtre değişimi"]
    with ago(6):
        k = risks.add_risk(s, m["ALD"], t, "Pompa yağının geç gelmesi", "SUPPLY", 4, 3,
                           "Tedarikçi stokta yok dedi.", prevention="Alternatif tedarikçi araştırması",
                           follow_up=fu(2))
    with ago(2, 14):
        risks.update_risk(s, m["ALD"], k, status="OCCURRED",
                          note="Teslim bir hafta kaydı; pompa sınırlı devirde çalıştırılıyor.")
    T = "ALD reaktörü AL-2 ısıtıcı arızası"
    t = ids[T]
    with ago(9, 11):
        k = risks.add_risk(s, m["ALD"], t, "Isıtıcı değişiminde TMA hattının açık kalması", "ISG", 2, 5,
                           "Reaktör TMA hattına bağlı; söküm sırasında hat açık kalırsa tehlikeli.",
                           prevention="TMA hattı kilitleme ve iş izni")
        a = risks.add_action(s, m["ALD"], t, "Kimyasal hat iş izni ve gözcü ataması", owner_of(T)["id"], fu(0),
                             risk_id=k)
    with ago(1, 16):
        risks.set_action(s, owner_of(T), a, "DONE", "İzin alındı, gözcü belli.")
    t = ids["PECVD PF-1 basınç göstergelerinin kalibrasyonu"]
    with ago(5):
        k = risks.add_risk(s, m["PECVD"], t, "Hatalı basınç okumasıyla film kalitesinin bozulması", "QUALITY", 3, 4,
                           "İki gösterge son kalibrasyonda sınırdaydı.",
                           prevention="Kritik göstergeler önce kalibre edilecek", follow_up=fu(3))
    with ago(2, 15):
        risks.update_risk(s, m["PECVD"], k, status="CONTROLLED", residual_probability=2, residual_impact=3,
                          note="Kritik iki gösterge kalibre edildi.")
    t = ids["Baskı alanı egzoz fanı montajı"]
    with ago(11):
        k = risks.add_risk(s, m["SCREEN"], t, "Fan fiyatının bütçeyi aşması", "COST", 2, 2, "Teklifler bütçeye yakın.")
    with ago(8, 14):
        risks.update_risk(s, m["SCREEN"], k, status="CLOSED", note="Teklif bütçe içinde onaylandı.")
    # dependencies: chains inside a unit and a link between units
    admin = me["admin"]
    with ago(6, 17):
        risks.link(s, admin, ids["Islak kimya banyo değişim planının güncellenmesi"],
                   ids["TX-2 banyo pompası salmastra değişimi"])
        risks.link(s, admin, ids["Poly alanı proses izleme sistemi kurulumu"],
                   ids["LPCVD LP-1 vakum hattı bağlantı değişimi"], "FS", 1)
        risks.link(s, admin, ids["Filo yönetim sunucusu yazılım güncellemesi"],
                   ids["AGV şarj istasyonu kontaktör değişimi"], "SS")
        risks.link(s, admin, ids["Kaset tamponu kapasite artırımı"], ids["Hat B sınıflandırıcı SR-1 platform imalatı"],
                   "SS")


# notes as people write them: title, days ago, hour, who ('owner' / 'manager'), text
NOTES = [
    ("DI su ünitesi filtre değişimi", 3, 10, "owner", "Filtreler geldi, yarın sabah duruşta değiştirilecek."),
    ("DI su ünitesi filtre değişimi", 2, 16, "manager", "Duruş 07:00–09:00 arası, vardiya amiriyle konuşuldu."),
    ("Poly alanı proses izleme sistemi kurulumu", 6, 11, "owner", "Fırınların yarısı bağlandı; veri akışı test edildi."),
    ("Poly alanı proses izleme sistemi kurulumu", 2, 15, "manager", "LP-1 için cumartesi bağlantı izni alındı."),
    ("Hat B sınıflandırıcı SR-1 platform imalatı", 4, 14, "owner", "Profil kesimleri bitti, kaynak işlemine geçildi."),
    ("PECVD bakım planının yıllık güncellenmesi", 5, 9, "owner", "Ekipman listesi güncellendi, 6 yeni ekipman eklendi."),
    ("Texturing banyosu TX-2 sıcaklık kontrol arızası", 3, 9, "owner",
     "Tedarikçi sensörleri yarın sevk ediyor; gelince ilk vardiyada montaj."),
    ("Texturing banyosu TX-2 sıcaklık kontrol arızası", 3, 11, "manager",
     "Montajdan sonra sıcaklık kayıtlarını ekleyin; proses mühendisliği de görmek istiyor."),
    ("RC-1 kaset taşıyıcı ayarı", 1, 15, "owner", "Yeni taşıyıcı rulman seti siparişte, tahmini 3 gün."),
    ("Tavlama fırını AN-1 sıcaklık reçetesi ayarı", 1, 10, "manager",
     "Deneme üretimi pazartesi; ayar o gün akşam vardiyasında yapılacak."),
    ("SE lazer LS-1 hizalama ölçümü", 2, 13, "owner", "Ölçümlerin yarısı alındı, değerler sınırlar içinde."),
    ("Filo yönetim sunucusu yazılım güncellemesi", 2, 11, "owner",
     "Yeni sürüm test ortamında iki gündür sorunsuz; canlıya geçiş cumartesi."),
    ("Filo yönetim sunucusu yazılım güncellemesi", 1, 14, "manager",
     "Canlıya geçiş öncesi yedek alındı; vardiya değişiminde 20 dakikalık kesinti planlandı."),
    ("Fosfor difüzyon fırını PD-2 ısıtıcı bölge arızası", 2, 10, "owner",
     "Isıtıcı kaset söküldü, yeni direnç elemanı montajı yarın sabah başlıyor."),
    ("Fosfor difüzyon fırını PD-2 ısıtıcı bölge arızası", 1, 16, "manager",
     "Sıcaklık testi tamamlanmadan fırın üretime verilmeyecek; termal görüntüyü ekleyin."),
    ("ALD reaktörü AL-2 ısıtıcı arızası", 2, 11, "owner",
     "TMA hattı kilitlendi, iş izni onaylandı; ısıtıcı değişimi sürüyor."),
    ("Kimyasal besleme odası acil duş ve göz yıkama testi", 1, 15, "owner",
     "Tüm istasyonların debi ve sıcaklık ölçümleri tamamlandı, kontrol formu eklendi."),
    ("Difüzyon gaz kabini sızdırmazlık testi", 1, 11, "owner",
     "Helyum kaçak testi sıfır kaçakla geçti, onayınıza sunuldu."),
    ("AGV-07 acil durdurma ve tampon sensörü testi", 1, 9, "owner",
     "Tampon sensörü değiştirildi, acil durdurma mesafesi standart içinde doğrulandı."),
]
# files attached while the work went on (the day after it started): title → [(file name, what)]; 'what' is a
# picture (el / el_blur / thermal / aoi / route), an Excel sheet (temp / iv / cal / meas), a checklist or a permit
ATTACH = {
    "Texturing banyosu TX-2 sıcaklık kontrol arızası": [("tx2_sicaklik_kaydi.xlsx", "temp")],
    "Fosfor difüzyon fırını PD-2 ısıtıcı bölge arızası": [("pd2_termal_goruntu.png", "thermal"),
                                                          ("is_izni.txt", "permit")],
    "Fosfor difüzyon fırını PD-2 termokupl kalibrasyonu": [("pd2_termokupl_kalibrasyonu.xlsx", "cal")],
    "EL test ünitesi EL-1 kamera odağı ayarı": [("el_goruntu_ayar_oncesi.png", "el_blur"),
                                                ("el_goruntu_ayar_sonrasi.png", "el")],
    "IV test cihazı IV-1 referans hücre kalibrasyonu": [("iv_egrisi_referans_hucre.xlsx", "iv")],
    "AOI kamera AO-1 aydınlatma modülü değişimi": [("aoi_hata_kaydi.png", "aoi")],
    "AGV-07 navigasyon lazeri değişimi": [("agv_rota_haritasi.png", "route")],
    "AGV-07 acil durdurma ve tampon sensörü testi": [("agv_rota_haritasi.png", "route"),
                                                     ("kontrol_listesi.csv", "check")],
    "PECVD PB-1 kırılma indisi karşılaştırmalı ölçümü": [("karsilastirmali_olcum.xlsx", "meas")],
    "Difüzyon gaz kabini sızdırmazlık testi": [("sizdirmazlik_testi.xlsx", "meas")],
    "SE lazer LS-1 hizalama ölçümü": [("hizalama_ara_sonuc.xlsx", "meas")],
    "ALD alanı gaz dedektörü kontrolü": [("kontrol_listesi.csv", "check")],
    "Baskı alanı yangın söndürücü kontrolü": [("kontrol_listesi.csv", "check")],
    "ALD reaktörü AL-2 ısıtıcı arızası": [("is_izni.txt", "permit")],
    "PECVD PF-1 basınç göstergelerinin kalibrasyonu": [("kalibrasyon_sonuclari.xlsx", "cal")],
}


def _attach(s: Session, owner: dict, tid: int, title: str, place: str, machine: str):
    """The task's files (ATTACH), by its owner, at the clock's time."""
    from . import demo_files as f
    where = machine or place
    make = {"el": lambda: f.el_image(), "el_blur": lambda: f.el_image(True), "thermal": f.thermal_image,
            "aoi": f.aoi_image, "route": f.route_map, "temp": lambda: f.temperature_log(title, where),
            "iv": lambda: f.iv_curve(title, where), "cal": lambda: f.calibration(title, where),
            "meas": lambda: f.measurements(title, where), "check": f.checklist,
            "permit": lambda: f.permit(title, place)}
    for name, what in ATTACH.get(title, []):
        tasks.add_file(s, owner, tid, name, make[what]())


def _notes(s: Session, me: dict, ids: dict, today: date):
    """A few conversations on the tasks, as owners and team leaders write them."""
    task_of = lambda title: s.get(Task, ids[title])
    by_id = {x["id"]: x for x in me.values()}
    for title, days, hour, who, text in NOTES:
        t = task_of(title)
        person = by_id[t.owner_id] if who == "owner" else me["bakim.mudur"]
        with _at(today - timedelta(days=days), hour, days * 9):
            tasks.add_comment(s, person, t.id, text)


