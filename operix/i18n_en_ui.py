# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""English dictionary — user-interface texts (see i18n_en.py for the format)."""

DATA = r"""sürükleyerek kaydırın · Ctrl + tekerlek: yakınlaştır || drag to move · Ctrl + wheel: zoom
Geri (görünen aralığın yarısı) || Back (half of what is shown)
İleri (görünen aralığın yarısı) || Forward (half of what is shown)
1 hafta || 1 week
6 ay || 6 months
Örnek veriler hazırlanıyor… || Preparing the sample data…
Listeye dön || Back to the list
Yapılacak bir şey yok. ✓ || Nothing to do. ✓
çift tıklayınca tam boyut açılır || double-click to open it full size
Bu işte kayıtlı risk yok. || No risk recorded for this task.
Bekleyen ya da verilmiş karar yok. || No pending or given decision.
Bağlı iş yok. || No linked task.
Bu değeri kullanan iş yok || No task uses this value
Soldan bir değer seçin || Choose a value on the left
Kayıtlı sürüm yok. Raporlar sayfasında 'Sürüm kaydet' ile bir raporun bu hâlini saklayın. || No saved version. Keep a report as it is now with 'Save version' on the Reports page.
çift tıklayınca iş açılır || double-click to open the task
B planı || Plan B
isteyen || requested by
bolluk || float
hedef || target
termin || deadline
bekleniyor || awaited
web'den kayıt ve dosya || records and files from the web
Kişiler || People
Tarihler || Dates
Sürüm kaydet || Save version
ort. || avg.
en uzun || longest
biten || finished
Bekleme süreleri iş günüdür; %85 sınırı, biten beklemelerin %85'inin aşmadığı süredir. Başlama beklemesi planlanan başlangıçtan sayılır; aktarılan işlerin geçmişi bilinmediği için katılmaz. Kümülatif akışta orta bantların genişlemesi işlerin biriktiğini gösterir. || Waits are in work days; the 85 % limit is the time 85 of every 100 finished waits did not exceed. The start wait counts from the planned start; imported tasks are left out (their history is not known). Widening middle bands in the cumulative flow show that work is piling up.
Darboğaz: {} — şu an {} iş bekliyor, ortalama {}. || Bottleneck: {} — {} tasks waiting now, on average {}.
Darboğaz: {s} — şu an {n} iş bekliyor, ortalama {a}. || Bottleneck: {s} — {n} tasks waiting now, on average {a}.
Şu an hiçbir aşamada bekleyen iş yok. || No task is waiting at any stage now.
Haftalık bitiş || Finished per week
son 4 hafta · gelen {} / hafta || last 4 weeks · {} arriving per week
Teslim süresi || Lead time
medyan · çalışma {} || median · working {}
biten iş yok || no finished task
Darboğaz || Bottleneck
DARBOĞAZ || BOTTLENECK
Yok || None
{} iş bekliyor · ort. {} || {} waiting · avg. {}
bekleyen iş yok || nothing waiting
Süreçteki iş || Work in progress
{} başlamadı · {} sürüyor · {} onayda || {} not started · {} going on · {} in approval
Ort. (şu an) || Avg. (now)
Ort. (biten) || Avg. (finished)
Medyan (biten) || Median (finished)
%85 sınırı || 85 % limit
En uzun (biten) || Longest (finished)
Aşamalar || Stages
Şu an bekleyen işler ve bekleme süreleri (iş günü) · ayrıntı için kartın üzerine gelin || Tasks waiting now and waiting times (work days) · hover a card for details
Şu an bekleyen işler ve bekleme süreleri (iş günü) || Tasks waiting now and waiting times (work days)
Ana akış || Main line
Engeller ve kararlar || Blocks and decisions
iş bekliyor || waiting
ort. {} · en uzun {} || avg. {} · longest {}
biten: {} · ort. {} || finished: {} · avg. {}
kayıt yok || no records
Biten bekleme: {} · ort. {} · medyan {} · %85 sınırı {} || Finished waits: {} · avg. {} · median {} · 85 % limit {}
Biten bekleme: {n} · ort. {a} · medyan {m} · %85 sınırı {p} || Finished waits: {n} · avg. {a} · median {m} · 85 % limit {p}
ort. {a} · en uzun {m} || avg. {a} · longest {m}
biten: {n} · ort. {a} || finished: {n} · avg. {a}
Önerilen işin planının onaylanması || Approving the plan of a proposed task
Planlanan başlangıçtan (ya da açılıştan) işe başlanmasına || From the planned start (or opening) until work starts
İşin bitmesinden kapanışın onaylanmasına || From the end of the work until the closing is approved
Parça, dış taraf gibi bir engel yüzünden bekleme || Waiting because of a block such as a part or an outside party
Bir karar beklenirken askıya alınan işler || Tasks suspended while a decision is awaited
Süre / öncelik / devir taleplerine karar verilmesi || Deciding on time / priority / handover requests
Yönetime sorulan konularda karar verilmesi || Deciding on matters raised to management
Gelen ve biten iş || Arrived and finished tasks
Haftalık: açılan işler ve gerçek bitişi olan işler || Weekly: opened tasks and tasks with an actual end
Gelen || Arrived
Fark || Difference
Fark: {} || Difference: {}
Süreçte || In progress
Süreçte: {} || In progress: {}
Gelen / biten || Arrived / finished
Hafta || Week
Aşama ayrıntısı || Stage detail
Açılan ve biten işler, hafta sonunda süreçteki iş (son 12 hafta) || Opened and finished tasks, work in progress at the end of the week (last 12 weeks)
Dönem || Period
Kapsamdaki iş || Tasks in scope
Süreler || Durations
iş günü || work days
RAPOR || REPORT
NOT || NOTE
Sayfa {} / {} || Page {} / {}
Geciken işler: neden, kaynak, aksiyon ve takip || Overdue tasks: reason, source, action and follow-up
Süreler: iş günü || Durations: work days
Gruplara göre || By group
Süre ve gecikme || Time and delay
Süreç ve kalite || Process and quality
Birimlere göre iş sayıları, tamamlanma, ilk termin başarısı ve gecikme || Tasks per unit: counts, completion, first-deadline success and delay
Hat / bölgelere göre iş sayıları ve süreler || Tasks and durations per line / area
Makine ve ekipmanlara göre iş yükü ve gecikme || Workload and delay per machine and equipment
Personele göre iş yükü (performans puanı değildir) || Workload per person (not a performance score)
İş kategorilerine göre dağılım ve süreler || Distribution and durations per task category
Biten işlerde planlanan ve gerçekleşen süre farkı || Planned versus actual duration of finished tasks
En sık gecikme nedenleri, kümülatif yüzdeyle || The most frequent delay reasons, with the cumulative share
Geç başlayan işler ve kaçan takip hedefleri || Late starts and missed follow-up targets
Durumlara göre haftalık akış ve aşamalarda bekleme || Weekly flow by state and waiting time per stage
Kapanış onayı, geri gönderme ve yeniden açma || Closing approval, returns and reopening
Eksik ya da çelişkili kayıtlar ve ne yapılmalı || Missing or conflicting records and what to do
Tüm zamanlar || All time
Ön izleme || Preview
Dışa aktar || Export
Raporun yazdırılacak hâli: yazdırın ya da PDF kaydedin || The report as it will be printed: print it or save it as PDF
Dönem: o tarihlerde açılan, üzerinde çalışılan ya da biten işler || Period: the tasks opened, worked on or finished between those dates
Yazdır || Print
PDF olarak kaydet || Save as PDF
Sayfaya sığdır || Fit to page
Uzaklaştır || Zoom out
Yakınlaştır || Zoom in
{} sayfa · A4 dikey || {} pages · A4 portrait
Rapor yazıcıya gönderildi || The report was sent to the printer
Geçerlilik || Validity
Bulgulu iş || Tasks with a finding
dolu zorunlu alanlar || required fields filled
bulgusuz işler || tasks without a finding
{} iş denetlendi || {} tasks checked
bir işte birden çok olabilir || a task can have several
Kapsam || Scope
Formül sürümü || Formula version
Kayıtlı sürüm || Saved version
Yazdır / PDF olarak kaydet || Print / save as PDF
Bilinmeyen dönem || Unknown period
{} olarak kaydet || Save as {}
İstenen || Requested
takip || follow-up
Gerçek || Actual
sorumlu yok || no owner
geciken || overdue
{} geciken || {} overdue
geçti || passed
devam ediyor || in progress
beklemede / onay bekliyor || on hold / awaiting approval
askıda || suspended
tamamlandı || completed
gecikme || delay
takip tarihi || follow-up date
ilk termin || first deadline
gecikme nedeni eksik || delay reason missing
çubuğun içi: ilerleme || inside the bar: progress
alttaki ince çizgi: gerçekleşen || thin line below: actual
çift tıklayınca ya da Enter ile iş açılır || double-click or Enter opens the task
tıklayınca ya da Enter ile iş açılır || click or Enter opens the task
Gruplama yok || No grouping
Birime göre || By unit
Sorumluya göre || By owner
Hat / bölgeye göre || By line / area
{n} iş günü gecikti || {n} work days late
Termine {n} iş günü kaldı. || {n} work days left to the deadline.
dk || min
Yedek sunucudaki backups/manual klasörüne kaydedilir. || The backup is saved in the server's backups/manual folder.
Haftalık Excel raporu || Weekly Excel report
Gönderim günü || Delivery day
Sürüm || Version
Sertifika parmak izi || Certificate fingerprint
Sertifika bitişi || Certificate expiry
Tüm oturumları kapat || End all sessions
Sorun bulunamadı || No issues found
Uygulama bilgileri || Application information
Sistem bilgisi || System information
Geçersiz ayar || Invalid setting
Excel'e aktar || Export to Excel
Kapat || Close
Önem || Severity
Ayrıntı || Detail
{} — arka planda çalışıyor || {} — running in the background
Aç || Open
Çıkış (arka plan görevleri de durur) || Exit (background tasks stop too)
Sayfa || Page
Kayıt yok || No records
HTML olarak kaydet… || Save as HTML…
Sütunları sığdır || Fit columns
Tablo || Table
Kılavuzu kaydet || Save guide
Satırı kopyala || Copy row
Dosya kaydedilemedi: {} || File could not be saved: {}
Bu sayfa nasıl kullanılır? || How to use this page?
Tabloyu kopyala ({} satır) || Copy table ({} rows)
Excel'e aktar… || Export to Excel…
Oluştur || Generate
Göster || Show
Kaldır || Remove
Yeni kategori || New category
Sil || Delete
Kaydet || Save
Kurala uyan rastgele geçici parola üret || Generate a random temporary password that meets the rules
Panoya kopyala || Copy to clipboard
örn. ayse.k  (harf, rakam, . veya _ · en az 3) || e.g. jane.d  (letters, digits, . or _ · at least 3)
Ad soyad || Full name
Hesap aktif (giriş yapabilir) || Account active (can sign in)
Bir sonraki girişte parolasını değiştirsin || Must change password at next sign-in
Kullanıcı adı || Username
Rol || Role
Vazgeç || Cancel
Parola sıfırla || Reset password
En az 8 karakter, harf ve rakam · Oluştur ile üretebilirsiniz || At least 8 characters, letters and digits · use Generate
Sıfırla || Reset
Fotoğraf || Photo
Kategoriler || Categories
Ad || Name
Kullanıcıyı düzenle || Edit user
Yeni kullanıcı || New user
Geçici parola || Temporary password
{} ({}) için geçici parola || Temporary password for {} ({})
Hesap kilitliyse kilit de açılır. Kullanıcı bir sonraki girişte yeni parolasını belirler. || If the account is locked it is unlocked too. The user sets a new password at next sign-in.
Yeni ürün || New product
sayı || number
Kendi hesabınızı pasife alamazsınız || You cannot deactivate your own account
Kullanıcı ilk girişte parolasını değiştirmek zorunda kalır. Geçici parolayı kullanıcıya güvenli bir yoldan iletin. || The user must change the password at first sign-in. Pass the temporary password to the user securely.
Menü || Menu
Ayar || Setting
Kim neyi değiştirdi || Who changed what
Veritabanı yedeği || Database backup
Yedek al || Back up
Parolamı değiştir || Change my password
Hesabım || My account
Sayfayı aç || Open page
{} {} rapor || {} {} report
Son kullanılanlar || Recent
Hızlı işlemler || Quick actions
Ortala || Center
Görünüm || Appearance
Firma adı || Company name
satır || rows
üst || top
aşağı || down
{} — Giriş || {} — Sign in
Parolayı göster || Show password
Parola değiştir || Change password
Mevcut parola || Current password
Sunucuya bağlanılıyor… || Connecting to the server…
Kullanıcı adı ve parola girin. || Enter a username and password.
Sayfa yüklenemedi || Could not load the page
Giriş yapılıyor… || Signing in…
Parolayı gizle || Hide password
İçeriğe geç || Skip to content
Menüyü kapat || Close menu
Dosya kaydedilemedi. Dosya Excel'de açıksa kapatın veya yazma izniniz olan başka bir klasör seçin. || Could not save the file. Close it if it is open in Excel, or choose a folder you can write to.
Windows paketi || Windows package
Geliştirici || Developer
Geliştirme sürümü || Development build
Etkin || Active
Destek araçları || Support tools
Veritabanı şeması || Database schema
Açık sayfada ara || Search the current page
Yeni parola || New password
Yeni parola (tekrar) || New password (again)
Parola || Password
Parola (tekrar) || Password (again)
Yönetici hesabı oluştur || Create administrator account
Giriş yap || Sign in
Parolanızı değiştirin || Change your password
İlk kurulum || First setup
Tekrar hoş geldiniz || Welcome back
Yönetici hesabınızı oluşturun || Create your administrator account
Devam etmek için hesabınızla giriş yapın || Sign in with your account to continue
Parola tekrar || Password again
Devam etmek için yeni bir parola belirlemelisiniz. || You must set a new password to continue.
Yeni parolalar eşleşmiyor || The new passwords do not match
Parolalar eşleşmiyor || Passwords do not match
Ocak || January
Şubat || February
Mart || March
Nisan || April
Mayıs || May
Haziran || June
Temmuz || July
Ağustos || August
Eylül || September
Ekim || October
Kasım || November
Aralık || December
Tanımlar || Definitions
Sistem || System
Menüyü daralt / genişlet  (Ctrl+B) || Collapse / expand menu  (Ctrl+B)
Klavye kısayolları || Keyboard shortcuts
Kullanım kılavuzu || User guide
Çıkış yap || Sign out
Menüdeki sayfalara geç || Go to menu pages
Kenar menüsünü daralt / genişlet || Collapse / expand the side menu
Sayfayı ve uyarıları yenile || Refresh page and alerts
Bu pencere || This window
Okutulan / seçilen kaydı aç, formu kaydet || Open the scanned / selected entry, save the form
Arama sonuçlarında gezin || Navigate search results
Aramayı / açılır pencereyi kapat || Close search / popup
Tabloda seçili satırları kopyala || Copy selected table rows
Açık / koyu tema || Light / dark theme
Menüyü daralt || Collapse menu
Açık temaya geç || Switch to light theme
Koyu temaya geç || Switch to dark theme
Parolanız güncellendi || Your password was updated
Sayfa ve uyarılar güncellendi || Page and alerts refreshed
Yenilendi || Refreshed
Yedekler yalnız bu bilgisayarda; disk bozulursa veri kaybolur. Ağ klasörü veya USB seçin. || Backups are only on this computer; if the disk fails, data is lost. Choose a network folder or USB.
Yedek kopyası ayarlı değil || Backup copy not set up
İşlem yapılamadı || Operation failed
Dikkat || Attention
şimdi || now
{} dk önce || {} min ago
{} sa önce || {} h ago
Bildirimler || Notifications
Tümü okundu || Mark all read
Temizle || Clear
Bildirim ayarları || Notification settings
Bu bildirimi kaldır || Remove this notification
{} bildirim · bu oturumda || {} notifications · this session
Henüz bildirim yok || No notifications yet
görevlerinin sonuçları burada listelenir. || task results are listed here.
BUGÜN || TODAY
DAHA ÖNCE || EARLIER
·  {} yeni || ·  {} new
· {} tam || · {} full
Giriş || Sign-in
Hatalı giriş || Failed sign-in
Geri yükleme || Restore
Yedek || Backup
Kullanıcı, işlem veya ayrıntı ara… || Search user, operation or detail…
7 gün || 7 days
30 gün || 30 days
1 yıl || 1 year
Tümü || All
Say || Count
Geçmiş || History
Onay bekleyenler || Pending approval
No || No.
Tür || Kind
{} onay bekliyor || {} awaiting approval
{} düzeltildi || {} corrected
{} gün gecikti || {} days overdue
Bugün || Today
çıkış || out
az önce || just now
{} gün önce || {} days ago
Merhaba, {} || Hello, {}
Yenile || Refresh
Bugün işlem || Operations today
90 gün || 90 days
Ana || Main
Kopya || Copies
Ekle || Add
Bölüm || Department
Düzenle || Edit
Kaynak || Source
kullanımdan || from usage
Kullanımda || In use
Tüm işlemler || All operations
{} kayıt || {} records
Tüm kullanıcılar || All users
{n} gün || {n} days
Değişiklik || Change
Fotoğraf {} || Photo {}
Kişi || Person
İş güvenliği || Work safety
Açık sayfalar || Open pages
Kullanıcının menüsünde görünen sayfalar. İşaretlenmeyen sayfa menüde çıkmaz ve açılamaz. Yönetici her sayfayı görür. || Pages in the user's menu. An unticked page is not shown and cannot be opened. Administrators see every page.
Rol varsayılanına dön || Back to the role default
rol varsayılanı || role default
birim || unit
Liste || List
aynı cihazdan yeniden giriş || signed in again on the same device
Başka yerde açık || Open elsewhere
Bu kullanıcı şu anda başka bir yerde açık: {} (son etkinlik {}). Kullanıcı aynı anda yalnız bir yerden girebilir. || This user is open elsewhere right now: {} (last activity {}). A user can be signed in from one place at a time.
Diğer oturum kapatılıp buradan girilsin mi? (Oradaki kaydedilmemiş işlem kaybolur.) || Close the other session and sign in here? (Unsaved work there is lost.)
Kapat ve gir || Close and sign in
Oturumunuz kapatıldı: {}. Kullanıcı aynı anda yalnız bir yerden girebilir. || Your session was closed: {}. A user can be signed in from one place at a time.
başka bir yerden giriş yapıldı || signed in from another place
{} girişiyle kapatıldı || closed by a {} sign-in
süresi doldu || expired
Masaüstü || Desktop
Güvenli bağlantı — sertifika || Secure connection — certificate
Profili indir || Download the profile
Sertifikayı indir || Download the certificate
Profili indir'e dokunun ve İzin ver deyin (Safari ile açın; Chrome indirmez). || Tap Download the profile and choose Allow (use Safari; Chrome does not download profiles).
Ayarlar → Profil indirildi → Yükle (cihaz parolası istenir). || Settings → Profile Downloaded → Install (the device passcode is asked).
Ayarlar → Genel → Hakkında → Sertifika Güven Ayarları → bu sertifikanın anahtarını açın. || Settings → General → About → Certificate Trust Settings → turn this certificate on.
Safari'yi kapatıp web arayüzü adresini yeniden açın. || Close Safari and open the web UI address again.
Sertifikayı indir'e dokunun. || Tap Download the certificate.
Ayarlar → Güvenlik → Şifreleme ve kimlik bilgileri → Sertifika yükle → CA sertifikası → indirilen dosya. || Settings → Security → Encryption & credentials → Install a certificate → CA certificate → the downloaded file.
Chrome'u kapatıp adresi yeniden açın. || Close Chrome and open the address again.
Sunucunun çalıştığı bilgisayarda: Web sunucusu sayfasında Bu bilgisayara güven düğmesi yeterli. || On the computer running the server: the Trust this computer button on the Web server page is enough.
Başka bir bilgisayarda: dosyayı açın → Sertifikayı yükle → Geçerli kullanıcı → Tüm sertifikaları aşağıdaki depolamada sakla → Güvenilen Kök Sertifika Yetkilileri. || On another computer: open the file → Install Certificate → Current User → Place all certificates in the following store → Trusted Root Certification Authorities.
Tarayıcıyı kapatıp adresi yeniden açın. || Close the browser and open the address again.
Dosyayı açın: Anahtar Zinciri Erişimi açılır, sertifika Giriş anahtar zincirine eklenir. || Open the file: Keychain Access opens and adds the certificate to the login keychain.
Sertifikaya çift tıklayın → Güven → Bu sertifikayı kullanırken: Her Zaman Güven. || Double-click the certificate → Trust → When using this certificate: Always Trust.
Giriş sayfasına dön || Back to sign-in
Tarayıcı 'bağlantı gizli değil' mi diyor? Bu cihaza sertifikayı kurun || Browser says 'connection isn't private'? Install the certificate on this device
Bu bilgisayara güven || Trust this computer
Yerel sertifikayı bu Windows kullanıcısının güvenilen kök sertifikalarına ekler: bu bilgisayarın tarayıcıları artık 'bağlantı gizli değil' demez. || Adds the local certificate to this Windows user's trusted root certificates: browsers on this computer no longer say 'connection isn't private'.
Telefonda uyarı çıkmaması için cihaz başına bir kez: || So phones show no warning, once per device:
iPhone profili, Android / Windows / Mac dosyası. || iPhone profile, Android / Windows / Mac file.
Önce web sunucusunu bir kez başlatın (sertifika ilk açılışta üretilir) || Start the web server once first (the certificate is made on the first start)
Yalnız Windows'ta: diğer sistemlerde /ca sayfasındaki adımları izleyin || Windows only: on other systems follow the steps on the /ca page
Sertifika bu bilgisayara eklendi — tarayıcıyı kapatıp yeniden açın || Certificate added to this computer — close and reopen the browser
Sertifika eklenmedi (onay verilmedi ya da Windows izin vermedi) || Certificate not added (not confirmed, or Windows did not allow it)
{} dk hareketsizlik: oturum kendiliğinden kapandı || {} min idle: session closed automatically
firma adı: {} || company name: {}
oturum zaman aşımı: {} dk || session timeout: {} min
yedek kopyası klasörü: {} || backup copy folder: {}
yedek: {} || backup: {}
yedekten geri yükleme: {} || restore from backup: {}
{} eklendi: {} || {} added: {}
{} düzeltildi: {} → {} || {} corrected: {} → {}
açıldı || started
durduruldu || stopped
yeniden başlatıldı || restarted
Filtre || Filter
{n} gün gecikti || {n} days overdue
{n} gün kaldı || {n} days left
her {} gün || every {} days
{} gün kaldı || {} days left
bugün || today
“{}” için sonuç yok — iş no, iş tanımı, kişi veya birim deneyin || No results for “{}” — try a task number, a task title, a person or a unitme
tamam || OK
{} ay || {} months
Fotoğraflar || Photos
Tutar || Amount
Listeler || Lists
Düzelt || Correct
Birleştir || Merge
Benzer adlar || Similar names
Pasif yap || Deactivate
Listeye yeni ekle (benzer ad kontrol edilir) || Add new to the list (similar names are checked)
Grup || Group
Grup {} || Group {}
aktif || active
Listeye ekle || Add to list
Onayla || Approve
Lisans ve sözleşmeler || Licence and agreements
Kurulumda gösterilen metinler || The texts shown during setup
Lisans ve Kullanım Bilgileri || Licence and Usage Information
Kişisel Veriler (KVKK) || Personal Data (KVKK)
Metin bulunamadı. Uygulamayı yeniden kurun. || The text was not found. Reinstall the application.
Hatalı || With errors
Sorun || Problem
Aktar || Import
İstatistik dönemi || Statistics period
Sistem istatistikleri || System statistics
API trafiği, yanıt süreleri ve yapmanız gerekenler || API traffic, response times and what you need to do
API isteği || API requests
Sorunlu istek || Problem requests
Ortalama süre || Average latency
Gözlenen uç nokta || Observed endpoints
istek || requests
sorunlu || with issues
İstek dağılımı || Request volume
Tamamlanan || Completed
Hatalı / kesilen || Errors / interrupted
Yol veya yöntem ara || Find path or method
Uç noktalarda ara || Search endpoints
Kesilen || Interrupted
Kaydı olmayan || No recorded traffic
Sonuç filtresi || Result filter
En çok sorun || Most issues
En yoğun || Most requests
En yavaş ortalama || Highest average latency
En uzun yanıt || Longest response
Sıralama || Sort
Bu seçim için istek kaydı yok. || No requests match this selection.
Uç nokta || Endpoint
Ort. || Avg.
Maks. || Max.
Şu an bekleyen işler || Pending now
Uç nokta analizi || Endpoint analysis
Seçili dönemde erişim günlüğüne yazılan API istekleri. Başarılı sürüm yoklamaları kapsam dışıdır. || Logged API requests for this period. Successful version polls are excluded.
İstatistikler || Statistics
Diğer ağ kartları (sanal ağ veya VPN olabilir): || Other network cards (may be a virtual network or VPN):
Yeni {}: || New {}:
Benzer kayıt var || A similar record exists
Listede benzer kayıt var: {} || A similar record is in the list: {}
Aynı şeyse Hayır deyip listeden onu seçin. '{}' gerçekten farklı mı, yine de eklensin mi? || If it is the same, answer No and pick it from the list. Is '{}' really different, add it anyway?
Düzeltildi || Corrected
Önce listeden bir satır seçin || Select a row in the list first
— seçin — || — choose —
Ad boş olamaz || The name cannot be empty
'{}' zaten listede — onu seçin || '{}' is already in the list — pick it
Benzer kayıt var: {}. Aynı şeyse onu seçin. || A similar record exists: {}. If it is the same, pick it.
Hazır seçenekler değiştirilemez || Built-in choices cannot be changed
Birleştirilecek başka ad seçin || Choose another name to merge
Liste değiştirdi || Changed a list
Açık tema || Light theme
Koyu tema || Dark theme
Diğer || Other
Kategori adı || Category name
Menüyü genişlet || Expand menu
Merhaba, || Hello,
Sayfalar || Pages
hesap || accounts
kayıt || records
kritik || critical
oluşturma || created
pasif || inactive
çek || pull
seçili || selected
Kat || Levels
Şimdiki || Current
Hesaplar, roller ve yetkiler || Accounts, roles and permissions
Web arayüzüne girebilir || May sign in to the web UI
İlk girişte parolasını değiştirsin || Must change the password at the first sign-in
Hesap aktif || Account active
Emin misiniz? || Are you sure?
Tamam || OK
Sayfa verisi || Page data
Kayıt || Save
Excel indirildi || Excel downloaded
Kullanıcı oluşturuldu · {} || User created · {}
Geçici parola verildi; kullanıcı ilk girişte değiştirir || Temporary password set; the user changes it at the first sign-in
Hesabın kilidi açıldı || Account unlocked
Başlangıç || Start
Bitiş || End
Excel indir || Download Excel
ürün || products
min || min
Web sunucusu || Web server
Telefon / tablet / tarayıcı erişimi: durum, açık oturumlar ve erişim kaydı || Phone / tablet / browser access: status, open sessions and access log
Kapalı || Off
Bu oturumda kullanılamıyor || Not available in this session
Başlat ile açın || Turn it on with Start
Açık oturum || Open sessions
Bugün istek || Requests today
{} farklı IP · {} kullanıcı || {} different IPs · {} users
hatalı parola veya izinsiz hesap || wrong password or account without access
Bağlantı || Connection
Telefonda bu adresi açın veya QR'ı okutun. Port değişirse sunucu yeniden başlar. || Open this address on the phone or scan the QR. Changing the port restarts the server.
Portu uygula || Apply port
Kayıtlar {} gün saklanır. Sayfa dosyaları (görsel, stil) kaydedilmez. || Records are kept for {} days. Page files (images, styles) are not logged.
Web'e giriş yapmış cihazlar. Kapatılan oturumdaki cihaz yeniden giriş yapmak zorunda kalır. || Devices signed in to the web. A device whose session is ended must sign in again.
Oturumu kapat || End session
Tümünü kapat || End all
Yeniden başlat || Restart
Başlat || Start
Durdur || Stop
Girişler || Sign-ins
Hatalar || Errors
IP, cihaz, ayrıntı ara… || Search IP, device, detail…
Açık oturumlar || Open sessions
Erişim kaydı || Access log
Erişim kaydı · {} || Access log · {}
IP adresi || IP address
Cihaz || Device
İstek || Requests
Sonuç || Result
Süre (ms) || Time (ms)
Sunucu kapalı || Server is off
port {} · {} sa {} dk || port {} · {} h {} min
Sunucu kapalı. Başlat'a basın; ilk açılışta Windows güvenlik duvarı izin isterse 'Özel ağlar' için izin verin. || The server is off. Press Start; if the Windows firewall asks on first start, allow it for 'Private networks'.
Web sunucusunu durdur || Stop the web server
Açık oturumlar kapanır; cihazlar işlem yapamaz. Durdurulsun mu? || Open sessions end; devices cannot work. Stop it?
Oturumları kapat || End sessions
Bütün web oturumları kapatılsın mı? || End all web sessions?
Önce bir oturum seçin || Select a session first
{} oturum kapatıldı || {} sessions ended
Web sunucusu yeniden başlatıldı || Web server restarted
Sertifika: || Certificate:
geçerlilik || valid until
Sayfa açıldı || Page opened
Giriş reddedildi (izin yok) || Sign-in refused (no access)
Oturum yönetici tarafından kapatıldı || Session ended by an administrator
Oturum kontrolü || Session check
Dil dosyası || Language file
Web girişi || Web sign-in
Web girişi reddedildi || Web sign-in refused
Web oturumu kapatıldı || Web session ended
Web arayüzü || Web UI
Uygula || Apply
Web arayüzü açık || Web UI is on
Web arayüzü bu oturumda kullanılamıyor || The web UI is not available in this session
Web arayüzü başlatılamadı (port {}): {} || The web UI could not start (port {}): {}
Masaüstü uygulamadaki kullanıcı adı ve parolanız. Web izni Kullanıcılar ekranından verilir. || Your user name and password from the desktop app. Web access is granted on the Users screen.
Kamera || Camera
parti || lot
mevcut || available
fark || difference
Sonuç yok || No results
Bağlantı hatası — sunucuya ulaşılamıyor || Connection error — the server cannot be reached
Yükleniyor… || Loading…
açan || opened by
Bu hesabın web erişimi yok — yöneticiden Kullanıcılar ekranında izin isteyin || This account has no web access — ask an administrator to allow it on the Users screen
Oturum yok veya süresi doldu — yeniden giriş yapın || No session or it has expired — sign in again
İstek reddedildi || Request refused
İstek çok büyük || Request too large
Geçersiz istek || Invalid request
Bulunamadı || Not found
Sunucu hatası — ayrıntı uygulama günlüğünde || Server error — details are in the app log
Web arayüzüne girebilir (telefon / tablet / tarayıcı) || May sign in to the web UI (phone / tablet / browser)
Ayarlar → Web arayüzü açıkken bu kullanıcı tarayıcıdan aynı yetkilerle giriş yapabilir || While Settings → Web UI is on, this user can sign in from a browser with the same permissions
Yer || Place
Not (isteğe bağlı) || Note (optional)
{} kaydedildi || {} saved
girişte || in receiving
ana || main
İptal et || Cancel task
kapatılsın || be closed
{} {} mı? || Should {} {}?
kapatıldı || closed
iptal edildi || cancelled
Pasife al || Deactivate
Tüm kategoriler || All categories
Aktifleştir || Activate
Hesapla || Calculate
gün || days
Günlük || Daily
Veri ve yedek || Data and backup
Bildirim ve arka plan || Notifications and background
Destek || Support
Hakkında || About
Çalışma ortamı || Runtime
Arayüz, yazdırma, SVG || UI, printing, SVG
Veritabanı erişimi || Database access
Kamu malı || Public domain
Excel içe / dışa aktarma || Excel import / export
Simgeler || Icons
Tema ve vurgu rengi bu bilgisayarda hatırlanır || Theme, accent colour and language are remembered on this computer
Tema || Theme
Bu tema kendi vurgu rengini kullanır || This theme uses its own accent colour
Vurgu rengi || Accent colour
Windows ile aynı: açık / koyu ve vurgu rengi Windows'un Kişiselleştirme → Renkler ayarından gelir ve değişince program da değişir · Office: Word'ün mavi düzeni · VS Açık / Koyu: Visual Studio'nun renk düzeni. Üst çubuktaki ay / güneş düğmesi açık ↔ koyu karşılığına geçer. || Same as Windows: light / dark and the accent colour come from Windows' Personalisation → Colours and the program changes with them · Office: Word's blue look · VS Light / Dark: Visual Studio's colours. The moon / sun button in the top bar switches to the light ↔ dark counterpart.
Windows ile aynı || Same as Windows
Vurgu rengi Windows'un renk ayarından gelir || The accent colour comes from Windows' colour settings
Animasyonlar (sayfa geçişi, grafik ve sayaçlar) || Animations (page transitions, charts and counters)
Veri tutarlılığı || Data consistency
Yedekleme || Backup
Her gün ilk açılışta (ve arka planda) otomatik yedek alınır, son 14 gün saklanır || An automatic backup is taken at the first launch each day (and in the background); the last 14 days are kept
Şimdi yedek al… || Back up now…
Yedekten geri yükle… || Restore from backup…
Veri klasörünü aç || Open data folder
Veri klasörü: {} || Data folder: {}
Yedek kopyası (ikinci konum) || Backup copy (second location)
Etkin (ayarlanan saatten sonra gönderilir; pencere kapalıyken arka planda da) || Enabled (after the set time; also while the window is closed)
örn. smtp.office365.com, smtp.gmail.com || e.g. smtp.office365.com, smtp.gmail.com
Kullanıcı (genelde e-posta adresi) || User (usually the email address)
Parola / uygulama parolası || Password / app password
Gönderen (boşsa kullanıcı) || Sender (user if empty)
Deneme gönder || Send test
Arka planda çalışma || Running in the background
Pencere kapatılınca bildirim alanında çalışmaya devam et (oturum kapanır) || Keep running in the notification area after closing (signs out)
Windows açılınca arka planda başlat (giriş penceresi açılmaz) || Start in the background when Windows starts (no sign-in window)
Sorun bildirirken sistem bilgisini veya destek paketini gönderin || When reporting a problem, send the system info or a support pack
Sistem bilgisini kopyala || Copy system info
Destek paketi oluştur… || Create support pack…
İşlem günlüğünü aç || Open operation log
Sık karşılaşılanlar || Common issues
Sürüm {} || Version {}
Şema {} || Schema {}
GitHub sayfası || GitHub page
Klasör seç… || Choose folder…
Şimdi kontrol et || Check now
Teknik bilgi || Technical info
Açık kaynak bileşenler || Open source components
Bu uygulama aşağıdaki açık kaynak yazılımlarla geliştirilmiştir || This application is built with the following open source software
Otomatik yedek: her gün ilk açılışta alınır, son 14 gün saklanır. Son: {} || Automatic backup: taken at the first launch each day, last 14 days kept. Last: {}
Son gönderim: {}. Parola Windows kullanıcınıza özel şifreli saklanır. || Last sent: {}. The password is stored encrypted for your Windows user.
Son kontrol: {} · 15 dakikada bir. Hemen çalıştırmak: simge → Şimdi kontrol et · kapatmak: simge → Çıkış. || Last check: {} · every 15 minutes. To run now: icon → Check now · to quit: icon → Exit.
Yedek kopyası klasörü (ağ klasörü / USB) || Backup copy folder (network folder / USB)
E-posta ayarları kaydedildi || Email settings saved
Deneme e-postası gönderildi: {} || Test email sent: {}
E-posta || Email
Yedek klasörü || Backup folder
Yedek alındı: {} || Backup taken: {}
Sistem bilgisi panoya kopyalandı || System info copied to clipboard
Destek paketi || Support pack
Veritabanıyla || With database
Veritabanı olmadan || Without database
Destek paketi oluşturuldu || Support pack created
Geri yüklenecek yedek || Backup to restore
Veritabanı (*.db) || Database (*.db)
Geri yüklendi || Restored
Veritabanı geri yüklendi. || Database restored.
Önceki durumun yedeği: {} || Backup of the previous state: {}
Uygulama şimdi kapanacak. || The application will now close.
Seçilen yedeği doğrular; mevcut durumun güvenlik yedeğini alıp yerine koyar || Verifies the selected backup; takes a safety backup of the current state and replaces it
Şimdi kopyala || Copy now
Sunucu || Server
Güvenlik || Security
Port || Port
Saat || Time
Gönderen || Sender
Alıcılar || Recipients
Şimdiki özet ayarlanan alıcılara hemen gönderilir || The current summary is sent to the recipients right away
Yanlış işlem girdim || I entered a wrong operation
Uygulama açılmıyor || The application does not open
Paket || Package
Arka plan || Background
Klasör: <b>{}</b><br>{} || Folder: <b>{}</b><br>{}
Kayıtlı (değiştirmek için yazın) || Saved (type to change)
Önce yedek kopyası klasörü seçin || Choose a backup copy folder first
Bu yedekten sonraki tüm kayıtlar geri alınır. Mevcut durumun güvenlik yedeği önce otomatik alınır. || All entries after this backup will be rolled back. A safety backup of the current state is taken automatically first.
Geri yüklemeden sonra uygulama kapanır; yeniden açıp giriş yapın. || After restoring, the app closes; open it again and sign in.
Devam edilsin mi? || Continue?
gün önce || days before
Windows başlangıç ayarı değiştirilemedi: {} || Windows startup setting could not be changed: {}
Windows açılınca arka planda başlayacak || Will start in the background when Windows starts
Windows açılışında başlatma kapatıldı || Start with Windows turned off
Yedek kopyalandı: {} || Backup copied: {}
Yedek kopyası || Backup copy
Yedek kopyalanamadı || Backup could not be copied
Deneme e-postası || Test email
Yedek kullanılamaz: {} || Backup cannot be used: {}
Geri yükleme başarısız: {} || Restore failed: {}
henüz yok || none yet
E-posta ayarı || Email setting
açık || open
kapalı || off
Kaydedildi || Saved
{}: {} satır || {}: {} rows
{} {} yok || no {} {}
Hesaplar, roller ve yetkiler, parola ve kilit işlemleri, denetim kaydı || Accounts, roles and permissions, password and lock actions, audit log
Parola bekleyen || Awaiting password
Kullanıcı adı veya ad soyad ara… || Search username or full name…
Tüm roller || All roles
Kilidi aç || Unlock
Rol yetkileri || Role permissions
Her rolün yapabildikleri. Kullanıcıya rol, Düzenle'den verilir. || What each role can do. A user's role is set via Edit.
{} pasif || {} inactive
{} silindi || {} deleted
Son giriş || Last sign-in
Son etkinlik || Recent activity
Kilidi aç ile açılır || Unlocked with Unlock
kilitli hesap yok || no locked accounts
ilk girişte parola belirleyecek || will set a password at first sign-in
Kullanıcı seçin || Select a user
Ayrıntı ve son etkinlik burada görünür. || Details and recent activity appear here.
Henüz etkinlik yok || No activity yet
Önce bir kullanıcı seç || Select a user first
Kullanıcı kaydedildi || User saved
{} için parola sıfırlandı; ilk girişte değiştirecek || Password reset for {}; they will change it at first sign-in
{} hesabının kilidi açıldı || Account {} unlocked
{} ({}) kalıcı olarak silinsin mi? || Permanently delete {} ({})?
İş kayıtlarında geçen hesaplar silinemez; onları pasife alın. || Accounts that appear in task records cannot be deleted; deactivate them.
Yetki || Permission
{} · oluşturma {} · son giriş {} || {} · created {} · last sign-in {}
· {} hatalı deneme || · {} failed attempts
{} ({}) artık giriş yapamaz. Geçmiş kayıtları korunur. || {} ({}) can no longer sign in. Their history is kept.
· kilit {}'e kadar || · locked until {}
Koyu || Dark
VS Açık || VS Light
VS Koyu || VS Dark
Mavi || Blue
Turkuaz || Turquoise
Mor || Purple
Yeşil || Green
Turuncu || Orange
Ara… || Search…
Veri yok || No data
Bu aralıkta hareket yok || No movements in this range
BİLGİ || INFO
Klavye kısayolları	F1 || Keyboard shortcuts	F1
<span style='color:{}'>⚠ Ayarlı değil</span> — yedekler yalnız bu bilgisayarda. Ağ klasörü veya USB seçin. || <span style='color:{}'>⚠ Not set up</span> — backups are only on this computer. Choose a network folder or USB.
<span style='color:{}'>✕ Son deneme başarısız: {}</span> || <span style='color:{}'>✕ Last attempt failed: {}</span>
{} satır || {} rows
Teknik || Specs
girişte {} || in receiving {}
ay || months
{}   ({} {}) || {}   ({} {})
Onay || Approval
Okut || Scan
Oturum güvenliği || Session security
Oturum zaman aşımı || Session timeout
Oturum zaman aşımı kaydedildi || Session timeout saved
Oturum kapandı || Signed out
Dil || Language
Dil değişti — uygulamayı yeniden başlatın || Language changed — restart the application
Uygulamayı aç || Open the application
Kontrol || Control
Neden || Reason
Arıza || Breakdown
Periyodik bakım || Periodic maintenance
Kurulum / montaj || Installation / assembly
Yetkiniz yok: {} ({} · {}) || Not permitted: {} ({} · {})
Kaçırılan bildirimler || Missed notifications
Şimdi yedek al || Back up now
Yedek alınıyor… || Backing up…
1 saat sessize al (hata bildirimleri yine gelir) || Mute for 1 hour (errors still shown)
Sessiz ({}'e kadar) — açmak için tıklayın || Muted (until {}) — click to unmute
Son kontrol: {} || Last check: {}
Son kontrol: henüz yok || Last check: not yet
Son yedek: {} || Last backup: {}
Son yedek: yok || Last backup: none
Kontrol tamamlandı || Check complete
Yedek alındı || Backup taken
Yedek alınamadı || Backup failed
Firma || Company
Kenar çubuğunda ve pencere başlığında görünür (kurulumda girilen ad) || Shown in the sidebar and the window title (the name entered during setup)
Firma adı kaydedildi || Company name saved
Veri klasörü: || Data folder:
dosya || files
Excel || Excel
Silme || Deleting
Yardım || Help
Kullanım kılavuzunu aç || Open the user guide
Hat || Line
© 2026 {}. MIT lisansı ile sunulur. || © 2026 {}. Released under the MIT License.
Yönetici parolanız || Your administrator password
Parola hatalı || Wrong password
Bu işlemi yalnız yönetici yapabilir || Only an administrator can do this
Yükle || Load
Geri yükle || Restore
Veritabanı başka bir program tarafından kullanılıyor; hiçbir şey değişmedi || Another program is using the database; nothing was changed
onay bekliyor || waiting for approval
Aktif yap || Activate
Metin || Text
Yedeği sına… || Test backup…
Sınanacak yedek || Backup to test
Son başarılı geri yükleme provası: {} || Last successful restore test: {}
Yedek doğrulandı || Backup verified
Plan: {} → {} || Plan: {} → {}
Gerçek: {} → {} || Actual: {} → {}
#{} {} · bitiş {} || #{} {} · due {}
#{} {} · {} atadı · bitiş {} || #{} {} · assigned by {} · due {}
#{} {} · {} tamamladı || #{} {} · completed by {}
#{}: gerçek bitiş başlangıçtan önce || #{}: actual end before the start
#{}: kapalı ama onaylayan yok || #{}: closed but nobody approved it
#{}: oluşturma kaydı geçmişte yok || #{}: no creation record in the history
#{}: plan bitişi başlangıçtan önce || #{}: planned end before the start
#{}: tamamlandı ama gerçek bitiş tarihi yok || #{}: completed but no actual end date
'Yeni iş' düğmesi (yalnız yönetici ve birim yöneticisi). İş tanımı, birim, sorumlu, öncelik, kategori ve plan tarihleri girilir; plan bitiş tarihi zorunludur, gecikme ona göre hesaplanır. || The 'New task' button (administrators and unit managers only). Enter the task description, unit, owner, priority, category and planned dates; the planned end date is required, the delay is computed from it.
'{}' adında bir birim zaten var || A unit named '{}' already exists
'{}' zaten listede — ikisini birleştirmek için Benzer adlar bölümünü kullanın || '{}' is already in the list — use Similar spellings to merge the two
(filtre: {} içinden) || (filter: out of {})
(kaldırıldı) || (removed)
(kullanım dışı) || (out of use)
1) Yönetici işi açar: tanım, birim, sorumlu, öncelik ve tarihler. 2) Sorumlu işi başlatır, ilerlemesini ve notunu girer, fotoğraf / belge ekler. 3) Bitirince 'Tamamlandı' der ve gerçek bitiş tarihini girer. 4) Birim yöneticisi onaylar ya da nedenini yazarak geri gönderir. 5) Onaylanan iş raporlara ve arşive geçer. || 1) A manager opens the task: description, unit, owner, priority and dates. 2) The owner starts it, enters progress and notes, attaches photos / documents. 3) When finished, the owner marks it 'Completed' with the actual end date. 4) The unit manager approves it or returns it with a reason. 5) The approved task goes to the reports and the archive.
OPERIX web arayüzü (yalnız yerel ağ adresleri) || OPERIX web interface (local network addresses only)
Toplam <b>{}</b> iş · tamamlanan <b>{}</b> · geciken <b>{}</b> · iptal <b>{}</b> || Total <b>{}</b> tasks · completed <b>{}</b> · overdue <b>{}</b> · cancelled <b>{}</b>
Toplam <b>{}</b> iş · tamamlanan <b>{}</b> · geciken <b>{}</b> · tamamlanma oranı <b>{}</b> || Total <b>{}</b> tasks · completed <b>{}</b> · overdue <b>{}</b> · completion rate <b>{}</b>
⛔ Gecikme: || ⛔ Overdue:
✔ Onay: || ✔ Approval:
{} iş plan tarihini geçti{} || {} tasks are past their planned date{}
iş plan tarihini geçti || tasks are past their planned date
{} tamamlanan iş onayınızı bekliyor || {} completed tasks are waiting for your approval
tamamlanan iş onayınızı bekliyor || completed tasks are waiting for your approval
· <b>{}</b> tanesi size atanmış || · <b>{}</b> of them are assigned to you
tanesi size atanmış || of them are assigned to you
Aktarılacak iş yok || There are no tasks to export
Ara: menü, iş, kişi, birim… || Search: menu, task, person, unit…
Ara: menü, iş, kişi… || Search: menu, task, person…
Arayüz || Interface
arayüz || interface
Arka planda çalışmaya devam ediyor (yedek, iş hatırlatmaları, e-posta). Açmak için simgeye tıklayın; tamamen kapatmak için sağ tık → Çıkış. || Keeps running in the background (backup, task reminders, email). Click the icon to open it; right-click → Exit to close it completely.
Arıza / onarım || Breakdown / repair
Proje || Project
İyileştirme || Improvement
Eğitim || Training
Satın alma || Purchasing
İdari iş || Administrative work
Denetim / kontrol || Inspection / check
Temizlik / düzen || Cleaning / tidying
Arşiv || Archive
Ayarlar → Bildirim ve arka plan: e-posta etkin mi, 'herkese kendi bildirimleri' işaretli mi, kullanıcının e-posta adresi girili mi? || Settings → Notifications and background: is email switched on, is 'everyone's own notifications' ticked, does the user have an email address?
Aynı şeyin farklı yazılışları birleştirilir; o kategoriyi kullanan işler tek yazılışa geçer. || Different spellings of the same thing are merged; the tasks using that category take the one spelling.
Aynı şeyin farklı yazımları. Kalacak yazımı seçip Birleştir deyin: o kategoriyi kullanan işler de güncellenir. || Different spellings of the same thing. Select the spelling to keep and press Merge: the tasks using that category are updated too.
Açık iş || Open tasks
Açık işler || Open tasks
Açık ve geciken iş sayısı || Number of open and overdue tasks
Açıklama yok. || No description.
Açılan || Opened
Açılan ve biten işler (son 12 hafta) || Tasks opened and finished (last 12 weeks)
BAŞARILI || PASSED
BAŞARISIZ || FAILED
SONUÇ: || RESULT:
Bitiş tarihi başlangıç tarihinden önce olamaz || The end date cannot be before the start date
Eklenen dosya kaydı değiştirilemez || An attachment record cannot be changed
Eklenen dosya kaydı silinemez; kaldırıldı olarak işaretlenir || An attachment record cannot be deleted; it is marked removed
Gerçekleşen bitiş tarihi girilmeden iş tamamlandı sayılamaz || A task cannot count as completed without its actual end date
Geçersiz iş durumu veya önceliği || Invalid task status or priority
Kapanmış iş değiştirilemez; önce yeniden açılmalı || A closed task cannot be changed; reopen it first
Onaylayan kişi kaydedilmeden iş kapatılamaz || A task cannot be closed without recording who approved it
İş geçmişi değiştirilemez || The task history cannot be changed
İş geçmişi silinemez || The task history cannot be deleted
İş notu değiştirilemez || A task note cannot be changed
İş notu silinemez || A task note cannot be deleted
Denetim kaydı değiştirilemez || The audit log cannot be changed
Denetim kaydı silinemez || The audit log cannot be deleted
İlerleme yüzdesi 0 ile 100 arasında olmalı || Progress must be between 0 and 100 percent
İptal nedeni yazılmadan iş iptal edilemez || A task cannot be cancelled without a reason
İş silinemez; gerekirse iptal edilir || A task cannot be deleted; cancel it if needed
İşi olan birim silinemez; kullanımdan kaldırılır || A unit with tasks cannot be deleted; take it out of use
Bana atanan işler || Tasks assigned to me
Başka açık oturum var: {}. Önce o oturumlar kapanmalı (Web sunucusu sayfasından kapatılabilir). || Other sessions are open: {}. They must be closed first (they can be ended on the Web server page).
Başlangıç tarihi || Start date
Başlık || Title
Benzer yazım bulunmadı. ✓ || No similar spellings found. ✓
Benzer yazımlar || Similar spellings
Bildirim e-postası gelmiyor || Notification emails do not arrive
Bilgisayar bu süre kullanılmazsa (klavye, fare) oturum kendiliğinden kapanır; açık bırakılan ekranda başkası işlem yapamaz || If the computer is not used for this long (keyboard, mouse), the session ends by itself; nobody else can work on a screen left open
Bir iş geciktiği hâlde listede görünmüyor || An overdue task does not appear in the list
Birleştirildi || Merged
Birleştirildi ({} iş) || Merged ({} tasks)
Biten (veya onay bekleyen) ve plan başlangıcı olan işler. Sapma = gerçekleşen süre − planlanan süre; artı değer işin planından uzun sürdüğünü gösterir. Çift tıklayınca iş açılır. || Finished (or waiting for approval) tasks with a planned start. Variance = actual duration − planned duration; a positive value means the task took longer than planned. Double-click to open the task.
Biten her işin planlanan süresi, gerçekleşen süresi ve aradaki fark (sapma) ayrı ayrı hesaplanır. || For every finished task the planned duration, the actual duration and the difference (variance) are computed separately.
Biten işlerin planlanan ve gerçekleşen süreleri || Planned and actual durations of the finished tasks
Biten işlerin yüzde kaçı plan tarihinde ya da önce bitti || What percentage of the finished tasks finished on or before the planned date
Biten ve plan başlangıcı olan işler. Sapma = gerçekleşen süre − planlanan süre. || Finished tasks with a planned start. Variance = actual duration − planned duration.
Bitiş tarihi || End date
Bitiş tarihi işin başladığı tarihten önce olamaz || The end date cannot be before the day the task started
Bitiş tarihi yaklaşan işler || Tasks whose end date is near
Bitiş tarihi yaklaşıyor || End date is near
Bitişe {n} gün kaldı. || {n} days left until the end.
Bitişe {} gün kaldı. || {} days left until the end.
Bitişi yaklaşan iş yok. || No task is due soon.
Bitişi yaklaşan işler || Tasks due soon
Bu aralıkta iş yok || No tasks in this period
Bu bilgisayar için · yedek, yedek kopyası, iş hatırlatmaları, e-posta ve tutarlılık nöbeti pencere kapalıyken de sürer || For this computer · backup, backup copy, task reminders, email and the consistency watch go on while the window is closed
Bu birimin açık işleri || This unit's open tasks
Bu dosya OPERIX veritabanı değil || This file is not an OPERIX database
Bu dosya türü eklenemez ({}). İzin verilenler: fotoğraf, PDF, Office, metin, zip, çizim || This file type cannot be attached ({}). Allowed: photos, PDF, Office, text, zip, drawings
Bu durumdaki işin ilerlemesi değiştirilemez || The progress of a task in this status cannot be changed
Bu iş tamamlanmaya uygun durumda değil || This task cannot be completed in its current status
Bu işe dosya ekleme yetkiniz yok || You may not attach files to this task
Bu işe not ekleme yetkiniz yok || You may not add notes to this task
Bu işi geri gönderme yetkiniz yok || You may not return this task
Bu işi iptal etme yetkiniz yok || You may not cancel this task
Bu işi onaylama yetkiniz yok || You may not approve this task
Bu işi yalnız sorumlusu veya yöneticisi başlatabilir || Only the task's owner or manager can start it
Bu işi yalnız sorumlusu veya yöneticisi tamamlayabilir || Only the task's owner or manager can complete it
Bu işi yeniden açma yetkiniz yok || You may not reopen this task
Bu işin planını değiştirme yetkiniz yok || You may not change this task's plan
Bu kategorideki işler || Tasks in this category
Bu kategorileri kullanan işler de güncellenir. Devam edilsin mi? || The tasks using these categories are updated too. Continue?
Bu kişinin açık işleri || This person's open tasks
Bu süzgeçte kayıt yok || No records for this filter
Bugün bitmeli. || Due today.
bugün bitmeli || due today
Bölümler || Sections
Birim adı en az 2 karakter olmalı || The unit name must be at least 2 characters
Birim bazlı iş performansı || Task performance by unit
Birim bulunamadı || Unit not found
Birim bulunamadı veya kullanımda değil || Unit not found or out of use
Birim değiştirdi || Changed a unit
Birim yöneticisi || Unit manager
Birim yöneticisi, rolü 'Birim yöneticisi' veya 'Sistem yöneticisi' olan biri olmalı || The unit manager must have the role 'Unit manager' or 'System administrator'
Birim yönetimi || Unit management
Birimi düzenle || Edit unit
Destek paketi: sistem bilgisi, işlem günlükleri ve hata kayıtları. Veritabanı kopyası isteğe bağlıdır; kopyada parola özetleri silinir. || Support pack: system information, operation logs and error records. A copy of the database is optional; password hashes are removed from the copy.
Değiştirilemeyen alan: || Field that cannot be changed:
Değiştirilemez || Cannot be changed
Dijital Operasyon Yönetim Platformu || Digital Operations Management Platform
Dijital iş, görev ve proje takip platformu || Digital job, task and project tracking platform
Dikkat gerektiren işler || Tasks needing attention
Dosya / fotoğraf ekle || Attach file / photo
Dosya boş || The file is empty
Dosya diskte bulunamadı (yedekten geri yüklenebilir) || The file was not found on disk (it can be restored from a backup)
Dosya kaldırıldı || File removed
Dosya listeden kaldırılsın mı? Kayıt ve dosya geçmiş için saklanır. || Remove the file from the list? The record and the file are kept for the history.
Dosya okunamadı || The file could not be read
Dosya yüklendi || File uploaded
Dosya {} MB'tan büyük olamaz || The file cannot be larger than {} MB
Dosyayı kaldır || Remove file
Dosyayı yalnız ekleyen veya işin yöneticisi kaldırabilir || Only whoever attached the file or the task's manager can remove it
E-posta adresi geçersiz || Invalid email address
Erişim || Access
Geciken iş: {} || Overdue tasks: {}
Geciken iş: {} · Onay bekleyen: {} || Overdue tasks: {} · Waiting for approval: {}
Geciken işler || Overdue tasks
Geciken işler kendiliğinden görünür || Overdue tasks show up by themselves
Geciken işler, bitişi yaklaşanlar ve onay bekleyenler. Satıra çift tıklayınca iş açılır. || Overdue tasks, tasks due soon and tasks waiting for approval. Double-click a row to open the task.
Gecikme (gün) || Delay (days)
Gecikme plan bitiş tarihinden hesaplanır; işin plan bitiş tarihini ve durumunu kontrol edin. || The delay is computed from the planned end date; check the task's planned end date and status.
Genel arama (menü, iş, kişi, birim) || Global search (menu, task, person, unit)
Geri gönder || Return
Geri gönderildi || Returned
Geri gönderildi: || Returned:
Geri gönderme nedenini yazın || Write the reason for returning it
Gerçek (gün) || Actual (days)
Gerçek başlangıç || Actual start
Gerçek bitiş || Actual end
Gerçek bitiş tarihi zorunludur. || The actual end date is required.
Gerçek süre || Actual duration
Gerçek süre (gün) || Actual duration (days)
Geç biten || Finished late
Geçersiz görünüm || Invalid view
Geçersiz tarih aralığı || Invalid date range
Geçersiz öncelik || Invalid priority
Giriş / çıkış, kullanıcı ve yetki değişiklikleri, birim ve liste değişiklikleri, ayarlar. İşlerdeki değişiklikler her işin kendi geçmişindedir. || Sign-in / sign-out, user and permission changes, unit and list changes, settings. Changes to tasks are in each task's own history.
Giriş, kullanıcı, birim, liste ve ayar değişiklikleri · silinemez, değiştirilemez || Sign-ins, user, unit, list and setting changes · cannot be deleted or changed
Görünen liste, özet sayfasıyla birlikte Excel'e aktarılır. || The visible list is exported to Excel together with a summary sheet.
Görünüm ve dil, iş kuralları (yaklaşan iş için kaç gün önce uyarılsın), yedekleme ve geri yükleme, e-posta bildirimleri, arka planda çalışma, web sunucusu, destek. || Appearance and language, task rules (how many days before a due task is flagged), backup and restore, email notifications, running in the background, web server, support.
Görünüm, iş kuralları, yedekleme, bildirimler ve destek || Appearance, task rules, backup, notifications and support
Görünümler || Views
Gösterge || Indicator
Günlük yedek ve işlere eklenen dosyalar ağ klasörüne / USB'ye de kopyalanır. Son 30 yedek ve son 12 ayın birer yedeği tutulur; kopyalanan dosyalar silinmez. || The daily backup and the task attachments are also copied to a network folder / USB. The last 30 backups and one backup of each of the last 12 months are kept; copied files are never deleted.
Günlük özet gönderildi || Daily summary sent
Günlük özet gönderilemedi || The daily summary could not be sent
Günlük özetin alıcıları, virgülle: mudur@ornek.com, sef@ornek.com || Recipients of the daily summary, comma-separated: manager@example.com, chief@example.com
Haftalık Excel raporu da gönder (tüm işler ve özet) || Also send a weekly Excel report (every task and a summary)
Haftalık akış || Weekly flow
Haftalık rapor ekte. Toplam {} iş, tamamlanan {}, geciken {}, iptal {}. || The weekly report is attached. Total {} tasks, completed {}, overdue {}, cancelled {}.
Haftalık rapor gönderildi || Weekly report sent
Haftalık rapor gönderilemedi || The weekly report could not be sent
Haftalık, aylık veya üç aylık görünüm; oklarla ileri geri gidin, 'Bugün' ile dönün. Birim ve sorumlu seçerek daraltın. || Two-week, monthly or three-month view; move back and forth with the arrows, return with 'Today'. Narrow it by unit and owner.
Hazır || Built-in
Hazır kategoriler değiştirilemez, pasif yapılabilir. Pasif kategori yeni işlerde çıkmaz; kullanan işlerde kalır. || Built-in categories cannot be changed but can be made inactive. An inactive category is not offered for new tasks; the tasks using it keep it.
Henüz iş yok. 'Yeni iş' ile ilk işi açın. || No tasks yet. Open the first one with 'New task'.
Henüz not yok. || No notes yet.
Her birim / kişi için toplam, tamamlanan, devam eden, geciken ve iptal edilen iş sayısı; tamamlanma ve zamanında bitirme oranı, toplam gecikme günü. || For every unit / person: total, completed, ongoing, overdue and cancelled tasks; completion and on-time rates, total days of delay.
Her iş bir satır: açık renkli çubuk planlanan, koyu çubuk gerçekleşen süredir. Kırmızı çubuk gecikmeyi, dikey çizgi bugünü gösterir. || Each task is a row: the light bar is the planned period, the dark bar the actual one. Red shows the delay, the vertical line today.
Her şey: kullanıcılar, birimler, ayarlar, yedekleme ve tüm işler. || Everything: users, units, settings, backup and every task.
Herkese kendi iş bildirimlerini de gönder (iş atandı, yaklaşıyor, gecikti, onaylandı…) — kullanıcının e-posta adresine || Also send everyone their own task notifications (assigned, due soon, overdue, approved…) — to the user's email address
Hiçbir şey silinmez || Nothing is deleted
Kalacak yazımı seçip Birleştir deyin: o kategoriyi kullanan işler de güncellenir. || Select the spelling to keep and press Merge: the tasks using that category are updated too.
Kapsam, yapılacaklar, dikkat edilecekler (isteğe bağlı) || Scope, steps, points to watch (optional)
Kategoriyi düzelt || Correct the category
Kayıt bulunamadı || Record not found
Kayıtlar silinemez ve değiştirilemez; mühür ile korunur. || Records cannot be deleted or changed; they are protected by a seal.
Kendi işlerini görme ve güncelleme || Seeing and updating one's own tasks
Kendisine atanan işleri görür; başlatır, ilerlemesini, notunu ve dosyasını ekler, tamamlandı bildirir. || Sees the tasks assigned to them; starts them, adds progress, notes and files, reports them completed.
Kim, hangi işte, ne zaman || Who, on which task, when
Kişi bazlı iş performansı || Task performance by person
Kopya alınamadı: {} || The copy could not be made: {}
Kullanıcı aynı anda yalnız bir yerden girebilir. || A user can be signed in in only one place at a time.
Kullanıcının birimi hangi işleri göreceğini belirler; e-posta adresine iş bildirimleri gider. || The user's unit decides which tasks they see; task notifications go to their email address.
Kullanıcıyı sil || Delete user
Kullanım dışı || Out of use
Kullanıma al || Put into use
Kullanımdan kaldır || Take out of use
Kullanımdan kaldırma || Taking out of use
Kısa ve açık bir iş tanımı (örn. Pres 2 kamera montajı) || A short, clear task description (e.g. Press 2 camera installation)
Listeler (iş kategorileri, yerler) || Lists (task categories, places)
Ne yapıldı, ne kaldı (isteğe bağlı) || What was done, what is left (optional)
Nedenini kısaca yazın || Briefly write the reason
Neyin eksik olduğunu yazın || Write what is missing
Not boş olamaz || The note cannot be empty
Not yazın: ilerleme, sorun, gecikme nedeni… || Write a note: progress, a problem, the reason for a delay…
Not yazın: ilerleme, sorun, gecikme nedeni… (Enter ile ekle) || Write a note: progress, a problem, the reason for a delay… (Enter adds it)
OPERIX {} öz denetim · {} || OPERIX {} self-test · {}
OPERIX.exe --selftest ile kurulumu doğrulayın; error.log ve logs/operix.log dosyalarını destek paketiyle gönderin. || Check the installation with OPERIX.exe --selftest; send error.log and logs/operix.log with the support pack.
Oluşturan || Created by
Onay bekleyen iş || Task waiting for approval
Onay bekleyen işler || Tasks waiting for approval
Onay notu (isteğe bağlı) || Approval note (optional)
Onayınızı bekleyen iş yok. || No task is waiting for your approval.
Oturum geçersiz: kullanıcı bulunamadı veya pasif || Invalid session: user not found or inactive
Oturumunuz kapatıldı: {}. || Your session was ended: {}.
Pakete sistem bilgisi, işlem günlükleri ve hata kayıtları eklenecek. || The pack will contain the system information, operation logs and error records.
Veritabanının bir kopyası da eklensin mi? (Sorunun aynısını görmek için gerekebilir; iş kayıtlarını içerir. Parola özetleri kopyadan silinir.) || Add a copy of the database too? (It may be needed to see the same problem; it contains the task records. Password hashes are removed from the copy.)
Parola değiştirildi || Password changed
Pasife al / aktifleştir || Deactivate / activate
Plan (gün) || Plan (days)
Plan - gerçek || Plan - actual
Plan / gerçek süre || Planned / actual duration
Plan başlangıç || Planned start
Plan bitiş || Planned end
Plan bitiş tarihi başlangıç tarihinden önce olamaz || The planned end date cannot be before the start date
Plan bitiş tarihi geçmiş açık işler || Open tasks past their planned end date
Plan bitiş tarihi geçtiği hâlde bitmemiş iş kendiliğinden 'Gecikti' olur; elle girilmez. Bitiş tarihi yaklaşan ve geciken işler için sorumluya ve yöneticiye bildirim gider. || A task not finished by its planned end date becomes 'Overdue' by itself; it is never entered by hand. The owner and the manager are notified about tasks that are due soon or overdue.
Plan bitiş tarihi zorunludur: geçtiği hâlde biten iş kendiliğinden 'Gecikti' olur. Sorumluya atandığı bildirilir. || The planned end date is required: a task not finished by then becomes 'Overdue' by itself. The owner is notified of the assignment.
Plan bitiş tarihine bu kadar gün kalan açık işler 'Yaklaşan' sayılır; sorumlusuna bir kez hatırlatma gider. Gecikme ise her zaman otomatik hesaplanır. || Open tasks this many days before their planned end count as 'Due soon'; their owner gets one reminder. The delay is always computed automatically.
Plan süresi || Planned duration
Plan süresi (gün) || Planned duration (days)
Plan ve gerçek || Plan and actual
Planlanan bitiş tarihi boş bırakılamaz || The planned end date cannot be left empty
Planlanan bitiş tarihi girilmeli (gecikme buna göre hesaplanır) || Enter the planned end date (the delay is computed from it)
Planlandı || Planned
Rapor Excel'e aktarıldı || Report exported to Excel
Rapor tabloları Excel'e aktarılabilir. || The report tables can be exported to Excel.
Rol bazlı yetki ve değişmez iş geçmişi || Role-based permissions and an unchangeable task history
Sapma (gün) || Variance (days)
Satıra tıklayınca iş açılır || Click a row to open the task
Satıra çift tıklayın: durum, tarihler, süreler, notlar, dosyalar ve değişiklik geçmişi. Yalnız yapabileceğiniz işlemlerin düğmeleri görünür: Başlat, İlerleme, Tamamlandı, Onayla, Geri gönder, İptal, Yeniden aç. || Double-click a row: status, dates, durations, notes, files and the change history. Only the buttons of what you may do appear: Start, Progress, Completed, Approve, Return, Cancel, Reopen.
Seçili kategoriyi kullanan son işler || The latest tasks using the selected category
Sistem bilgisi + işlem günlükleri + hata kayıtları (.zip) || System information + operation logs + error records (.zip)
Sistem yöneticisi || System administrator
Size atanmış iş yok. || No tasks are assigned to you.
Size iş atandı || A task was assigned to you
Son değişen işler || Recently changed tasks
Son değişiklik || Last change
Son değişiklik: {} || Last change: {}
Sorumlu kişi bulunamadı veya pasif || The owner was not found or is inactive
Sorumlusu olduğu açık iş sayısı || Number of open tasks they own
Sorumlusu olduğum açık işler || Open tasks I own
Sunucu hatası || Server error
Süre durumu || Time status
Sürümler, veritabanı durumu — panoya || Versions, database status — to the clipboard
Tarayıcı 'bağlantınız gizli değil' diyorsa bu cihaza OPERIX'in yerel sertifikasını bir kez kurun. Sertifika yalnız bu ağdaki adreslerde geçerlidir; internet sitelerinde kullanılamaz. || If the browser says 'your connection is not private', install OPERIX's local certificate on this device once. The certificate is valid only for addresses on this network; it cannot be used for internet sites.
Tarih geçersiz || Invalid date
Telefondan ve başka bilgisayarlardan tarayıcıyla bağlanmak için. Aynı veriler, aynı kurallar. || To connect from phones and other computers with a browser. The same data, the same rules.
Tamamlanan iş bitiş tarihsiz kalamaz, iş silinemez, geçmiş değiştirilemez: bunları uygulama dışından bile veritabanı korumaları engeller. || A completed task cannot be without an end date, a task cannot be deleted, the history cannot be changed: the database guards prevent this even from outside the app.
Tamamlanan işler || Completed tasks
Tamamlanma = tamamlanan ÷ (toplam − iptal). Zamanında = plan bitiş tarihinde ya da önce biten işlerin oranı. || Completion = completed ÷ (total − cancelled). On time = the share of tasks finished on or before the planned end date.
Tamamlanma = tamamlanan ÷ (toplam − iptal). Zamanında = plan bitiş tarihinde ya da önce biten işlerin oranı. İş yoksa oran '—' görünür. || Completion = completed ÷ (total − cancelled). On time = the share of tasks finished on or before the planned end date. Without tasks the rate shows '—'.
Tamamlanma oranı || Completion rate
Tamamlanma oranı iptal edilenler dışındaki işlerin yüzde kaçının bittiğini, zamanında bitirme oranı bitenlerin yüzde kaçının plan tarihinde bittiğini gösterir. Hiç iş yoksa '—' görünür. || The completion rate shows what percentage of the tasks (cancelled ones excluded) are finished, the on-time rate what percentage of the finished ones finished by the planned date. Without tasks it shows '—'.
Tamamlanmış, onayınızı bekleyen işler || Completed tasks waiting for your approval
Toplam iş || Total tasks
Toplam, tamamlanan, devam eden, geciken, iptal edilen ve öncelikli iş sayıları. Karta tıklayınca o işlerin listesi açılır. Toplam = tamamlanan + devam eden + geciken + iptal. || Total, completed, ongoing, overdue, cancelled and priority task counts. Click a card to open the list of those tasks. Total = completed + ongoing + overdue + cancelled.
Tutarlılık: {} || Consistency: {}
Tutarlılığı kontrol et || Check consistency
Tüm birimler || All units
tüm birimler || all units
Tüm birimlerin işlerini görme || Seeing every unit's tasks
Tüm işlemler, uyarılar ve hatalar: logs/operix.log || All operations, warnings and errors: logs/operix.log
Tüm işler || All tasks
Tüm işlerin dağılımı || Breakdown of all tasks
Tüm operasyonlar, tek merkez: || All operations, one centre:
iş, görev ve proje takibi. || job, task and project tracking.
Tüm sorumlular || All owners
Tüm öncelikler || All priorities
Tümünü göster || Show all
Tümünü göster ({}) || Show all ({})
Tümünü okundu say || Mark all as read
Tıklayınca bu işlerin listesi açılır || Click to open the list of these tasks
Uygulama kapalıyken {} bildirim geldi: || {} notifications arrived while the app was closed:
Veri tutarlılık sorunu || Data consistency problem
Veri tutarlılığı denetimi || Data consistency check
Veri tutarlılığında sorun var || There is a data consistency problem
Veriler tutarlı || The data is consistent
Yaklaşan iş uyarısı || Due-soon warning
Yaklaşan işler || Tasks due soon
Yaklaşan ve geciken işler için bildirim || Notifications for tasks due soon and overdue
Yalnız 'web erişimi' verilen kullanıcılar girebilir. Açık oturumlar ve erişim kaydı burada görünür. || Only users given 'web access' can sign in. Open sessions and the access log are shown here.
Yalnız açık bir iş iptal edilebilir || Only an open task can be cancelled
Yalnız bitiş günü || Only on the end day
Yalnız kapanmış bir iş yeniden açılabilir || Only a closed task can be reopened
Yalnız kendi biriminize iş açabilirsiniz || You can open tasks only in your own unit
Yalnız onay bekleyen bir iş geri gönderilebilir || Only a task waiting for approval can be returned
Yalnız onay bekleyen bir iş onaylanabilir || Only a task waiting for approval can be approved
Yalnız planlanmış bir iş başlatılabilir || Only a planned task can be started
Yapılan iş, sonuç (isteğe bağlı) || Work done, result (optional)
Yedek aldı || Took a backup
Yedek bütünlük kontrolünden geçemedi || The backup failed the integrity check
Yedek geri yüklenemiyor: || The backup cannot be restored:
Yedekten döndü || Restored a backup
Yedekten geri yükle || Restore from a backup
Yeni iş || New task
Yeni yazım: || New spelling:
Yeniden aç || Reopen
Yeniden açma nedeni || Reason for reopening
Yeniden açma nedenini yazın || Write the reason for reopening
Yeniden açıldı || Reopened
Yeniden açıldı: || Reopened:
Yönetici olarak seçilen kullanıcı bulunamadı veya pasif || The user chosen as manager was not found or is inactive
Yönetici onayına gönderildi || Sent for the manager's approval
Yönetici, birimin tamamlanan işlerini onaylar. Yönetici yoksa onaylar sistem yöneticilerine gider. || The manager approves the unit's completed tasks. Without a manager the approvals go to the system administrators.
Yönetici, rolü 'Birim yöneticisi' veya 'Sistem yöneticisi' olan bir kullanıcıdır; birimin tamamlanan işlerini onaylar. Yönetici yoksa onaylar sistem yöneticilerine gider. || The manager is a user with the role 'Unit manager' or 'System administrator'; they approve the unit's completed tasks. Without a manager the approvals go to the system administrators.
Yöneticilere günlük özet (geciken, yaklaşan, onay bekleyen işler) ve herkese kendi iş bildirimleri || A daily summary for managers (overdue, due soon, waiting for approval) and everyone's own task notifications
Yönetim paneli || Management dashboard
Zaman çizelgesi || Time line
Zamanında || On time
zamanında || on time
Zamanında bitirme || On-time completion
Zamanında bitirme oranı || On-time completion rate
ad.soyad@ornek.com · iş bildirimleri buraya gider || name.surname@example.com · task notifications go here
ad.soyad@ornek.com · iş bildirimleri buraya gider (isteğe bağlı) || name.surname@example.com · task notifications go here (optional)
atanmadı || unassigned
açan {} · {} || opened by {} · {}
açık · öncelikli / kritik || open · high / critical
biten işler içinde || among the finished tasks
biten ve planı olan iş yok || no finished task with a plan
denetim başarısız || check failed
birim değişti || unit changed
biriminiz || your unit
e-posta değişti || email changed
geciken iş || overdue tasks
geciken iş yok || no overdue tasks
gerçek − plan (biten işler) || actual − plan (finished tasks)
güncellendi || updated
günlük özet || daily summary
haftalık rapor || weekly report
hariç || excluded
hatırlatma || reminders
iş || tasks
iş bildirimleri || task notifications
iş listesi · günlük özet · haftalık rapor || task list · daily summary · weekly report
iş tutarlılığı || task consistency
kaldırıldı || removed
kayıtlı iş || tasks recorded
kişisel e-posta || personal email
korumaları eksik || guards missing
kullanıma alındı || put into use
kullanımdan kaldırıldı || taken out of use
mühür anahtarları pakette değil ({}) || the seal keys are not in the package ({})
mühür {} || seal {}
nedeniyle kayıtlı || recorded with a reason
oluştur · başlat · tamamla · onay · mühür || create · start · complete · approve · seal
plan içinde || within plan
plan tarihi geçti || past the planned date
size atanan işler || tasks assigned to you
tutarlılık || consistency
uzantısız || no extension
web erişimi kaldırıldı || web access removed
web erişimi verildi || web access given
web sayfası pakette yok || the web page is not in the package
yaklaşan iş uyarısı: {} gün || due-soon warning: {} days
yapıldı || done
yönetici değişti || manager changed
{n} gün geç || {n} days late
{n} gün geç bitti || finished {n} days late
{n} iş || {n} tasks
{n} iş şu an gecikmede || {n} tasks are overdue now
{} iş · {} geçmiş kaydı · {} kullanıcı || {} tasks · {} history records · {} users
{} / {} iş || {} / {} tasks
{} birleştirildi: {} → {} ({} iş) || {} merged: {} → {} ({} tasks)
{} biriminde {} açık iş var; önce başka birime aktarın veya kapatın || The {} unit has {} open tasks; move them to another unit or close them first
{} gün gecikti (plan {}) || {} days overdue (planned {})
{} gün geç bitti || finished {} days late
{} haftalık rapor · {} || {} weekly report · {}
{} iş || {} tasks
{} iş Excel'e aktarıldı || {} tasks exported to Excel
{} iş kayıtlarında geçiyor; geçmiş korunsun diye silinemez. Pasife alabilirsiniz || {} appears in the task records and cannot be deleted to keep the history. You can deactivate the account
{} iş · {} geçmiş kaydı · {} dosya · {} birim · {} kullanıcı · {} bildirim || {} tasks · {} history records · {} files · {} units · {} users · {} notifications
{} iş şu an gecikmede || {} tasks overdue now
{} kullanıcı · {} birim · {} iş || {} users · {} units · {} tasks
{} · ekteki Excel dosyasında || {} · in the attached Excel file
{} · {} yeni iş bildirimi || {} · {} new task notifications
{}. Kapsam ve yapılacaklar sorumluyla birlikte planlanmıştır. || {}. Scope and steps were planned together with the owner.
{}: açık sayfalar || {}: open pages
{}: kayıt mührü #{} numaralı kayıtta bozuk (uygulama dışından değiştirilmiş) || {}: the seal is broken at record #{} (changed outside the app)
{}: kayıt mührü geçersiz (#{}) || {}: invalid seal (#{})
· kişisel bildirimler || · personal notifications
· {} geciken iş || · {} overdue tasks
· {} gün geç || · {} days late
Çubuğa veya iş adına çift tıklayınca iş kartı açılır. || Double-click a bar or a task name to open the task card.
Önce bir dosya seçin || Select a file first
Önce kalacak yazımı seçin || Select the spelling to keep first
Önce listeden bir iş seçin || Select a task in the list first
Öncelik || Priority
Öncelik değişti, ihtiyaç kalmadı || Priorities changed, no longer needed
Öncelikli || High
Öncelikli (açık) || High priority (open)
Öncelikli + kritik || High + critical
Öncelikli iş || Priority tasks
Örnek veri yalnız boş veritabanına yüklenir || Sample data is loaded only into an empty database
Örnek veri yüklendi || Sample data loaded
Üst yönetim || Top management
Üstteki sekmeler: Açık, Bana atanan, Geciken, Yaklaşan, Onay bekleyen, Tamamlanan, İptal, Tümü. Birim, sorumlu, öncelik ve kategori ile daraltabilir, arama kutusuna iş no veya kelime yazabilirsiniz. || The tabs at the top: Open, Assigned to me, Overdue, Due soon, Waiting for approval, Completed, Cancelled, All. You can narrow by unit, owner, priority and category, and type a task number or a word in the search box.
çalışmayan: || not running:
örn. Bakım, Üretim, İdari İşler || e.g. Maintenance, Production, Administration
örn. Örnek Makina A.Ş. || e.g. Sample Machinery Inc.
İleri || Forward
İlerleme || Progress
İlerleme % || Progress %
İlerleme %{} || Progress %{}
İlerlemeyi yalnız sorumlusu veya yöneticisi girebilir || Only the owner or the manager can enter the progress
İptal edildi || Cancelled
İptal edilen || Cancelled
İptal edilenler dışındaki işlerin yüzde kaçı bitti || What percentage of the tasks (cancelled ones excluded) is finished
İptal nedeni || Reason for cancelling
İptal nedeni: {x} || Reason for cancelling: {x}
İptal nedeni: {} || Reason for cancelling: {}
İptal nedenini yazın || Write the reason for cancelling
İş || Task
İş #{n} || Task #{n}
İş #{} || Task #{}
İş 'Devam ediyor' olur; bitiş tarihi ve onay temizlenir (geçmişte kalır). || The task becomes 'In progress'; the end date and the approval are cleared (they stay in the history).
İş akışı || Task flow
İş atama, takip ve yönetici onayı || Task assignment, follow-up and manager approval
İş aç, sorumlu ata, tarih ve öncelik belirle || Open a task, assign an owner, set dates and a priority
İş açıldı: #{} || Task opened: #{}
İş başlatıldı || Task started
İş bildirimleri, işlem sonuçları ve arka plan || Task notifications, operation results and background
İş bulunamadı veya görme yetkiniz yok || Task not found, or you may not see it
İş doğrudan kapanır (onay yetkiniz var). || The task closes at once (you may approve it).
İş durumu || Task status
İş gecikti || Task overdue
İş geri gönderildi || Task returned
İş geçmişi || Task history
İş güncellendi || Task updated
İş güncellendi: || Task updated:
İş iptal edildi || Task cancelled
İş kapanır, raporlara ve arşive geçer. || The task closes and goes to the reports and the archive.
İş kartı || Task card
İş kategorileri elle yazılmaz, listeden seçilir. Böylece 'Bakım / bakim / BAKIM' raporda üç ayrı grup olmaz. || Task categories are never typed, they are picked from the list. So 'Bakım / bakim / BAKIM' never become three groups in a report.
İş kategorileri: iş formunda bu listeden seçilir, raporlar buna göre gruplanır || Task categories: picked from this list in the task form; the reports are grouped by them
İş kategorisi || Task category
İş kayıtlarında geçen kullanıcı silinmez, pasife alınır. || A user who appears in task records is not deleted but deactivated.
İş kuralları || Task rules
İş kuralları (tamamlanan işin bitiş tarihi, onayı), değişmez iş geçmişinin ve denetim kaydının mührü, veritabanı korumaları. Arka planda saatte bir kendiliğinden de denetlenir. || Task rules (a completed task's end date and approval), the seals of the unchangeable task history and of the audit log, the database guards. Also checked in the background every hour.
İş kuralları ve güvenlik || Task rules and security
İş kuralı kaydedildi || Task rule saved
İş no || Task no.
İş no, tanım, kişi, birim ara… || Search task no., description, person, unit…
İş notu || Task note
İş oluşturma ve atama || Creating and assigning tasks
İş oluşturma yetkiniz yok || You may not create tasks
İş oluşturuldu || Task created
İş onaylama ve iptal || Approving and cancelling tasks
İş onaylandı || Task approved
İş sayısı || Number of tasks
İş silinmez, gerekirse nedeni yazılarak iptal edilir. Her değişiklik kim, ne zaman, neyi neden neye çevirdi bilgisiyle işin geçmişine yazılır; geçmiş değiştirilemez ve mühürlüdür. || A task is never deleted; if needed it is cancelled with a reason. Every change is written to the task's history with who changed what from what to what and when; the history cannot be changed and is sealed.
İş silinmez. Yanlış kapatılan iş 'Yeniden aç' ile, yanlış açılan iş nedeni yazılarak 'İptal et' ile düzeltilir; geçmişte ikisi de görünür. || Tasks are never deleted. A task closed by mistake is corrected with 'Reopen', a task opened by mistake with 'Cancel' and a reason; both stay visible in the history.
İş silinmez; iptal nedeniyle birlikte kayıtta kalır. || The task is not deleted; it stays on record with the reason for cancelling.
İş sorumlusuna geri döner ve yeniden 'Devam ediyor' olur. || The task goes back to its owner and is 'In progress' again.
İş tamamlandı || Task completed
İş tamamlandı, kontrol edildi. || Task completed and checked.
İş tamamlandı, yönetici onayına gönderildi || Task completed and sent for the manager's approval
İş tanımı || Task description
İş tanımı en az 3 karakter olmalı || The task description must be at least 3 characters
İş ve süreç performansı: birim, personel, kategori; planlanan ve gerçekleşen süreler || Task and process performance: unit, staff, category; planned and actual durations
İş yeniden açıldı || Task reopened
İş, birim yöneticisinin onayına gider. || The task goes to the unit manager for approval.
İşe başladığınız tarih (bugün veya önce). || The day you started the task (today or earlier).
İşi aç || Open task
İşi açmak || Opening a task
İşi başlat || Start task
İşi düzenle || Edit task
İşi düzenle · #{} || Edit task · #{}
İşi iptal et || Cancel task
İşi olan birim silinmez; açık işleri başka birime aktarıldıktan sonra kullanımdan kaldırılır, geçmişi korunur. || A unit with tasks is never deleted; once its open tasks are moved to another unit it is taken out of use, its history is kept.
İşi onayla || Approve task
İşin yüzde kaçı bitti? Not eklerseniz işin notlarına yazılır. || What percentage of the task is done? A note you add goes into the task's notes.
İşiniz geri gönderildi || Your task was returned
İşiniz onaylandı || Your task was approved
İşler || Tasks
İşlerin bağlı olduğu birim. Her birimin bir yöneticisi olabilir: o birimde iş açar, atar ve tamamlanan işleri onaylar. || The unit tasks belong to. Each unit may have a manager: they open and assign tasks in that unit and approve the completed ones.
İşlerin plan ve gerçek süreleri || Planned and actual durations of the tasks
İşlerin planlanması, atanması ve takibi: kim, neyi, ne zamana kadar yapıyor || Planning, assigning and following up tasks: who does what by when
İşlerin zaman çizelgesi: planlanan ve gerçekleşen süreler, gecikmeler || Time line of the tasks: planned and actual durations, delays
İşlerini göster || Show its tasks
İşletmedeki tüm işlerin, görevlerin ve projelerin tek bir yerden planlanması, sorumlusuna atanması, zamanında bitirilmesi ve yönetim tarafından anlık izlenmesi. Hiçbir iş unutulmaz, geciken iş kendiliğinden görünür. || Planning every job, task and project of the business in one place, assigning it to an owner, finishing it on time and letting management follow it live. Nothing is forgotten; an overdue task shows up by itself.
Şimdi kontrol et (yedek · hatırlatma · e-posta) || Check now (backup · reminders · email)
şema + korumalar · mühür anahtarı: {} || schema + guards · seal key: {}
— ayrıntı için zile tıklayın || — click the bell for details
— yönetici yok — || — no manager —
⛔ Termin {n} iş günü önce geçti; iş hâlâ bitmedi. || ⛔ The deadline passed {n} work days ago; the task is still not done.
⛔ Plan bitiş tarihi {} gün önce geçti; iş hâlâ bitmedi. || ⛔ The planned end date passed {} days ago; the task is still not finished.
✓ Geciken iş yok. || ✓ No overdue tasks.
✓ Tutarlı: dosya sağlam, korumalar etkin, iş kuralları sağlanıyor, {} iş geçmişi ve {} denetim kaydının mührü doğru. || ✓ Consistent: the file is intact, the guards are active, the task rules hold, the seals of {} task history and {} audit log records are valid.
✔ Sorumlu işi tamamladı; birim yöneticisinin onayını bekliyor. || ✔ The owner completed the task; it is waiting for the unit manager's approval.
{} / {} iş bitti || {} / {} tasks finished
İş kartı · #{} || Task card · #{}
açan {} || opened by {}
Açık ({}) || Open ({})
Bana atanan ({}) || Assigned to me ({})
Geciken ({}) || Overdue ({})
Yaklaşan ({}) || Due soon ({})
Onay bekleyen ({}) || Waiting for approval ({})
Bana atanan || Assigned to me
Onay bekleyen || Waiting for approval
tema|Açık || Light
Herkese kendi iş bildirimlerini de gönder || Also send everyone their own task notifications
İş atandı, yaklaşıyor, gecikti, onaylandı, geri gönderildi… — kullanıcının Kullanıcılar ekranındaki e-posta adresine || Assigned, due soon, overdue, approved, returned… — to the email address on the user's Users screen
aktarılacak || to import
atlanacak || to skip
düzeltilerek || with fixes
{} işin sorumlusu eşlenmedi || {} tasks have no owner mapped
{} sayfası || {} sheet
tanınan sütunlar: {} || recognised columns: {}
Aktar ({} iş) || Import ({} tasks)
Aktarılamayan satır || Row not imported
Aktarılmayacak || Will not be imported
Aktarımın tanıdığı sütunlar ve açılır listelerle boş bir iş planı || An empty task plan with the columns the import recognises and drop-down lists
Aynı adla bir iş zaten var (#{}) — atlandı || A task with the same name already exists (#{}) — skipped
Aynı tanım {}. satırda da var — tekrar sayıldı, atlandı (farklı bir işse işaretleyin) || The same description is also in row {} — counted as a repeat and skipped (tick it if it is a different task)
Aynı şeyin farklı yazımları. Kalacak yazımı seçip Birleştir deyin: o değeri kullanan işler de güncellenir. || Different spellings of the same thing. Select the spelling to keep and press Merge: the tasks using that value are updated too.
Başlangıç ({}) plan bitişinden ({}) sonra; başlangıç boş bırakıldı || The start ({}) is after the planned end ({}); the start was left empty
Boş iş planı || Empty task plan
Boş iş planı kaydedildi || Empty task plan saved
Boş şablon indir || Download an empty template
Bu satır daha önce aktarıldı || This row was imported before
Bunları kullanan işler de güncellenir. Devam edilsin mi? || The tasks using them are updated too. Continue?
Birimin içindeki hat, bölge veya ekipman alanı. Listeden seçilir; işler ve raporlar buna göre süzülür ve gruplanır. || The line, area or equipment zone within the unit. Picked from a list; tasks and reports are filtered and grouped by it.
Değerler || Values
Dosya seçilmedi || No file selected
Dosyada aktarılacak iş satırı yok || The file has no task rows to import
Dosyada iş listesi bulunamadı: 'İş tanımı' (veya 'Projenin Tanımı') başlıklı bir sütun olmalı || No task list found in the file: it needs a column headed 'İş tanımı' (or 'Projenin Tanımı')
Dosyada sorumlu sütunu yok; işler sorumlusuz aktarılır. || The file has no owner column; the tasks are imported without an owner.
Dosyayı seçin: her satırın ne olacağı aşağıda gösterilir, siz 'Aktar' diyene kadar hiçbir şey kaydedilmez. Aynı dosyayı yeniden aktarmak iş çoğaltmaz. || Choose the file: what happens to every row is shown below, nothing is saved until you press 'Import'. Importing the same file again creates no duplicates.
Düzeltilerek aktarılacak || Will be imported with fixes
Excel dosyası açılamadı: {} || The Excel file could not be opened: {}
Excel dosyası seç… || Choose Excel file…
Excel iş planındaki işleri önizleyip aktarın || Preview and import the tasks of an Excel task plan
Excel'de iptal edilmiş || Cancelled in Excel
Excel'deki her sorumlu kodunu bir kullanıcıya eşleyin; seçiminiz sonraki aktarımda hatırlanır || Map each owner code in the Excel file to a user; your choice is remembered for the next import
Excel'den aktarıldı || Imported from Excel
Excel'den aktarım || Excel import
Excel'den iş aktar || Import tasks from Excel
Excel'den aktar || Import from Excel
Hat ve bölge adlarını tek tip yazın (örn. Hat 2 · Pres); iş formunda ve Excel aktarımında bu liste kullanılır. || Write line and area names in one way (e.g. Hat 2 · Pres); the task form and the Excel import use this list.
Gerçek bitiş başlangıçtan önce; başlangıç bitiş günü sayıldı || The actual end is before the start; the start is taken as the end day
Gerçek bitiş ileri bir tarih; Devam ediyor olarak aktarılır || The actual end is a future date; imported as In progress
Gerçekleşen bitiş || Actual end
Mevcut iş planı Excel'ini seçin: her satırın ne olacağı önceden gösterilir, siz 'Aktar' diyene kadar hiçbir şey kaydedilmez. Sorumlu kodlarını kullanıcılara eşleyin, plan bitişi eksik satırlara tarih verin. Aynı dosya yeniden aktarılırsa iş çoğalmaz. || Choose your current task plan in Excel: what happens to every row is shown first, nothing is saved until you press 'Import'. Map the owner codes to users and give a date to rows without a planned end. Importing the same file again creates no duplicates.
Plandan {} gün geç bitmiş || Finished {} days later than planned
Planlanan bitiş || Planned end
Seçilen değeri kullanan son işler || The latest tasks using the selected value
Tüm hatlar / bölgeler || All lines / areas
Tüm satırlar bu birime girer; hat / bölge Excel'de yoksa buradaki kullanılır || Every row goes into this unit; this line / area is used where the Excel file has none
Yalnız uyarılı ve atlanan satırları göster || Show only rows with warnings or skipped
Yazımı düzelt || Correct the spelling
{} iş aktarıldı ({}) || {} tasks imported ({})
{}. satır ({}): {} || Row {} ({}): {}
{}. satır: plan bitişi başlangıçtan önce olamaz || Row {}: the planned end cannot be before the start
{}: {} iş aktarıldı || {}: {} tasks imported
{} · {}. satır || {} · row {}
İş kategorileri || Task categories
İş kategorileri ve hatlar / bölgeler elle yazılmaz, listeden seçilir. Böylece 'Bakım / bakim / BAKIM' raporda üç ayrı grup olmaz. || Task categories and lines / areas are never typed, they are picked from a list. So 'Bakım / bakim / BAKIM' never become three groups in a report.
İş kategorileri ve hatlar / bölgeler: iş formunda listeden seçilir, raporlar buna göre gruplanır || Task categories and lines / areas: picked from a list in the task form; the reports are grouped by them
İş planı (Excel) || Task plan (Excel)
— atanmasın — || — no owner —
— hat / bölge seçilmedi — || — no line / area chosen —
— hat / bölge yok — || — no line / area —
— sorumlu yok — || — no owner —
— kategori yok — || — no category —
Hat / bölge || Line / area
Hatlar / bölgeler || Lines / areas
Yeni hat / bölge || New line / area
Tüm satırlar bu birime girer || Every row goes into this unit
Nereye || Where to
Sorumlular || Owners
Olacak durum || Resulting status
Ad: || Name:
Eklendi || Added
Eklendi: {} || Added: {}
Aktif yapıldı || Activated
Pasif yapıldı || Deactivated
Sorumlu yok || No owner
Birim || Unit
Aktarılmaya hazır || Ready to import
'Tamamlandı' ama bitiş tarihi yok → Devam ediyor; sorumlusu gerçek tarihle kapatır || 'Completed' but without an end date → In progress; the owner closes it with the real date
{} gün gecikmiş || {} days overdue
Plan bitişi yoktu: {} önerildi, değiştirebilirsiniz || There was no planned end: {} suggested, you can change it
Panelim || My panel
{} · size özel: yeni işleriniz, bildirimleriniz ve takip ettikleriniz || {} · just for you: your new tasks, your notifications and what you follow
size özel: yeni işleriniz, bildirimleriniz ve takip ettikleriniz || just for you: your new tasks, your notifications and what you follow
Yeni atanan || Newly assigned
Geciken işlerim || My overdue tasks
Bu hafta bitecek || Due this week
Onayımı bekleyen || Waiting for my approval
Atadığım işler || Tasks I assigned
henüz açmadınız || not opened yet
yeni iş yok || no new tasks
geciken işiniz yok || none of your tasks is overdue
pazar {} dahil || up to Sunday {}
{} açık işiniz var || you have {} open tasks
onayınızı bekliyor || waiting for your approval
bekleyen yok || none waiting
{} kişi henüz görmedi || {} people have not seen it yet
{} gecikmede || {} overdue
hepsi görüldü || all seen
İşlerim || My tasks
Size atanan açık işler · geciken önce · satıra tıklayınca iş açılır || Open tasks assigned to you · overdue first · click a row to open the task
Bildirimlerim || My notifications
Okunmamış · tıklayınca iş açılır ve okundu sayılır || Unread · a click opens the task and marks it read
Başkasına verdiğiniz açık işler · görmeyenler önce || Open tasks you gave to others · not seen first
Onayımı bekleyenler || Waiting for my approval
Tamamlandı bildirilen işler || Tasks reported as completed
Size atanmış açık iş yok. ✓ || No open task is assigned to you. ✓
Yeni bildirim yok. ✓ || No new notifications. ✓
Başkasına verdiğiniz açık iş yok. || You have given no open task to anyone else.
Onayınızı bekleyen iş yok. ✓ || No task is waiting for your approval. ✓
Yeni || New
onayda || in approval
Henüz görmedi || Not seen yet
Gördü · {} || Seen · {}
bitti {} || finished {}
{} · bitti {} || {} · finished {}
Masaüstü bildirimlerini aç || Turn on desktop notifications
Tarayıcı açıkken yeni iş atandığında Windows bildirimi de çıkar || While the browser is open, a newly assigned task also shows a Windows notification
Size özel || Just for you
Program bu sayfayla açılır ve yalnız sizi ilgilendirenleri gösterir: size verilen yeni işler, geciken ve bu hafta bitecek işleriniz, okunmamış bildirimleriniz. || The app opens on this page and shows only what concerns you: new tasks given to you, your overdue tasks and those due this week, your unread notifications.
Yeni iş geldiğinde || When a new task arrives
Yönetici size iş açtığı anda iş 'Yeni' işaretiyle burada ve bildirimlerde görünür, ekranın köşesinde bir kart da çıkar. İşi açtığınızda ya da üzerinde işlem yaptığınızda okundu sayılır. || As soon as a manager opens a task for you, it appears here marked 'New' and in the notifications, and a card pops up in the corner of the screen. It counts as read when you open the task or work on it.
Yöneticiler için || For managers
'Atadığım işler' başkasına verdiğiniz açık işleri ve kişinin işi görüp görmediğini gösterir; 'Onayımı bekleyenler' tamamlandı bildirilen işlerdir. || 'Tasks I assigned' shows the open tasks you gave to others and whether the person has seen them; 'Waiting for my approval' are the tasks reported as completed.
Web'de Windows bildirimi || Windows notifications on the web
Tarayıcıda 'Masaüstü bildirimlerini aç' derseniz, sekme arka plandayken de yeni işler Windows bildirimi olarak gelir. || If you press 'Turn on desktop notifications' in the browser, new tasks arrive as Windows notifications even while the tab is in the background.
Birimden çıkar || Remove from unit
Ortak olduğu || Shared with
Hatlar / bölgeler · {} || Lines / areas · {}
{} birim || {} units
Birim seçin || Choose a unit
Önce listeden bir hat / bölge seçin ya da + ile yenisini açın || First choose a line / area from the list or open a new one with +
{}: {} eklendi || {}: {} added
{} zaten bu birimde || {} is already in this unit
{}: {} çıkarıldı || {}: {} removed
{} · kullanım dışı || {} · out of use
Ortak (tüm birimler) || Shared (all units)
— hat / bölge seçin — || — choose a line / area —
Hat / bölge bulunamadı || Line / area not found
Hat / bölge {} birimine eklendi: {} || Line / area added to the {} unit: {}
Hat / bölge {} biriminden çıkarıldı: {} || Line / area removed from the {} unit: {}
Çıkarıldı: {} || Removed: {}
Değişiklik yok: {} || No change: {}
Bakımın birimleri, yöneticileri ve hatları / bölgeleri || The maintenance units, their managers and their lines / areas
{} hat / bölge || {} lines / areas
Listede + ile yeni hat / bölge açabilirsiniz; bu birime eklenir. Hiçbir birime bağlı olmayan hat tüm birimlerde ortak kullanılır. Çıkarmak işlere dokunmaz. || With + in the list you can open a new line / area; it is added to this unit. A line linked to no unit is shared by all units. Removing it does not touch the tasks.
Seçilen hattı / bölgeyi bu birime ekle || Add the selected line / area to this unit
Hazır değerler değiştirilemez, pasif yapılabilir. Pasif değer yeni işlerde çıkmaz; kullanan işlerde kalır. Hatları / bölgeleri tek tip adlandırın (örn. Hat 2 · Pres). Bir hattı birime Birimler sayfasından bağlayın; bağlı olmayan hat tüm birimlerde çıkar. || Built-in values cannot be changed but can be made inactive. An inactive value is not offered for new tasks; the tasks using it keep it. Name lines / areas in one way (e.g. Hat 2 · Pres). Link a line to a unit on the Units page; a line linked to none is offered in every unit.
Bu hattaki işler || Tasks on this line
Hat / bölge ara… || Search lines / areas…
Birimi seçin; sağda hatları / bölgeleri görünür (örn. Hat 1, Pres hattı). Listeden seçip Ekle deyin ya da + ile yenisini açın. İş formunda yalnız o birimin hatları ve ortak olanlar çıkar. Bir hat birden çok birimde olabilir; hiçbir birime bağlı olmayan hat ortaktır. || Choose a unit; its lines / areas appear on the right (e.g. Hat 1, Pres hattı). Pick one from the list and press Add, or open a new one with +. The task form offers only that unit's lines and the shared ones. A line can belong to several units; a line linked to none is shared.
Yeni hat / bölge bu birime eklenir. Hiçbir birime bağlı olmayan hat tüm birimlerde ortak kullanılır. Çıkarmak işlere dokunmaz. || A new line / area is added to this unit. A line linked to no unit is shared by all units. Removing it does not touch the tasks.
Yalnız kendi biriminizin hatlarını / bölgelerini değiştirebilirsiniz || You can only change the lines / areas of your own unit
Hat - bölge || Line - area
Plan onayı bekliyor || Waiting for plan approval
Askıda || Suspended
Beklemede || On hold
Yüksek || High
Düşük || Low
Kalıcı çözüm || Permanent solution
Geçici çözüm || Temporary solution
Yedek parça eksikliği || Spare part shortage
Satın alma süreci || Purchasing process
Tedarikçi teslimatı || Supplier delivery
Teknik servis || Technical service
Yönetim / bütçe onayı || Management / budget approval
Personel yetersizliği || Staff shortage
İş yoğunluğu || Workload
Üretim duruşu beklenmesi || Waiting for a production stop
Teknik çözüm bulunamaması || No technical solution found
Yetersiz termin planlaması || Insufficient deadline planning
Öncelik değişikliği || Priority change
Başka işe / birime bağımlılık || Dependency on another task / unit
Teknik bilgi / doküman eksikliği || Missing technical information / documents
Takip eksikliği || Lack of follow-up
Kapsam değişikliği || Scope change
İç (ekip içi) || Internal (within the team)
Dış (tedarikçi, başka birim…) || External (supplier, another unit…)
Termin değişikliği || Deadline change
İş devri || Task transfer
Makine / ekipman || Machine / equipment
Talep eden || Requested by
Sonraki aksiyon || Next action
Takip tarihi || Follow-up date
Kapanış onayı || Closing approval
Plan onaylandı || Plan approved
Bekletildi || Put on hold
Askıya alındı || Suspended
Devam ettirildi || Resumed
Gecikme kaydı || Delay record
Talep || Request
Talep kararı || Request decision
Termin || Deadline
Termin yaklaşıyor || Deadline approaching
Plan onayı bekleyen iş || Task waiting for plan approval
Planınız onaylandı || Your plan was approved
İş beklemeye alındı || Task put on hold
İş askıya alındı || Task suspended
Karar bekleyen talep || Request waiting for a decision
Talebiniz karara bağlandı || Your request was decided
Gecikme uyarısı (yönetici) || Delay alert (manager)
Gecikme nedeni eksik || Delay reason missing
Takip tarihi geçti || Follow-up date passed
#{} {} · {} önerdi · termin {} || #{} {} · proposed by {} · deadline {}
Bu iş siz açtıktan sonra başka biri tarafından değiştirildi. Kartı yenileyip son hâline göre tekrar deneyin. || Someone else changed this task after you opened it. Reload the card and try again on its latest state.
{} bulunamadı || {} not found
Termin girilmeli (gecikme buna göre hesaplanır) || A deadline is required (the delay is computed from it)
Yalnız plan onayı bekleyen bir iş onaylanabilir || Only a task waiting for plan approval can be approved
Bu işin planını onaylama yetkiniz yok || You may not approve the plan of this task
Termin girilmeden plan onaylanamaz || A plan without a deadline cannot be approved
Termin boş bırakılamaz || The deadline cannot be empty
Termin değişikliğinin nedenini yazın (ilk termin geçmişte kalır) || Write the reason for the deadline change (the first deadline stays in the history)
{} ileri bir tarih olamaz || {} cannot be a future date
Takip bilgisini yalnız sorumlusu veya yöneticisi girebilir || Only the owner or a manager can enter the follow-up
Bu durumdaki işin takibi güncellenemez || The follow-up of a task in this state cannot be updated
Takip tarihi geçmiş bir gün olamaz || The follow-up date cannot be in the past
Beklemedeki / askıdaki iş tamamlanamaz; önce devam ettirin || A task on hold / suspended cannot be completed; resume it first
Yapılan işi / sonucu yazın || Write what was done / the result
Geçersiz çözüm türü || Invalid solution type
Bu işi yalnız sorumlusu veya yöneticisi bekletebilir || Only the owner or a manager can put this task on hold
Yalnız planlanmış veya devam eden iş bekletilebilir || Only a planned or ongoing task can be put on hold
Bekleme nedenini yazın || Write why it is on hold
İşi yalnız yöneticisi askıya alabilir || Only its manager can suspend the task
Bu iş askıya alınamaz || This task cannot be suspended
Askıya alma nedenini yazın || Write why it is suspended
Bu işi devam ettirme yetkiniz yok || You may not resume this task
Yalnız bekleyen veya askıdaki iş devam ettirilir || Only a task on hold or suspended can be resumed
Engelin nasıl çözüldüğünü yazın || Write how the obstacle was removed
Gecikme kaydını yalnız sorumlusu veya yöneticisi girebilir || Only the owner or a manager can enter a delay record
Bu durumdaki iş için gecikme kaydı girilemez || No delay record can be entered for a task in this state
Gecikme nedenini listeden seçin || Pick the delay reason from the list
Gecikmenin açıklamasını yazın || Write the explanation of the delay
Geçersiz gecikme kaynağı || Invalid delay source
Gecikmeyi gidermek için yapılacak aksiyonu yazın || Write the action that will remove the delay
Takip tarihini girin || Enter the follow-up date
Aksiyon sorumlusu || Action owner
Bu iş için talepte bulunamazsınız || You cannot make a request for this task
Bu durumdaki iş için talep açılamaz || No request can be opened for a task in this state
Geçersiz talep türü || Invalid request type
Talebin gerekçesini yazın || Write the reason for the request
Yeni termin tarihi geçersiz || The new deadline is invalid
Yeni termin geçmiş bir gün olamaz || The new deadline cannot be in the past
İşin devredileceği kişiyi seçin || Choose who the task goes to
Bu iş için karar bekleyen aynı türde bir talep zaten var || This task already has a request of the same kind waiting for a decision
Talep bulunamadı || Request not found
Bu talebi karara bağlama yetkiniz yok || You may not decide this request
Bu talep zaten karara bağlanmış || This request has already been decided
Reddetme gerekçesini yazın || Write the reason for the rejection
İş artık açık değil; talep onaylanamaz || The task is no longer open; the request cannot be approved
onaylandı || approved
reddedildi: {} || rejected: {}
Termin değişti: {} → {}. Neden: {} || Deadline changed: {} → {}. Reason: {}
İş ilk terminden ({}) sonra bitiyor: gecikme nedenini girin || The task ends after its first deadline ({}): enter the delay reason
İş ilk terminden ({}) sonra bitiyor: gecikme nedenini girin. || The task ends after its first deadline ({}): enter the delay reason.
Talep ({}): {} || Request ({}): {}
#{} {} · {} iş günü gecikti || #{} {} · {} work days overdue
#{} {} · gecikti || #{} {} · overdue
#{} {} · gecikme nedenini ve aksiyonu girin || #{} {} · enter the delay reason and action
#{} {} · {} iş günü gecikmede || #{} {} · {} work days overdue
#{} {} · {} iş günü gecikmede — yönetim aksiyonu || #{} {} · {} work days overdue — management action
#{} {} · {} iş günü kaldı || #{} {} · {} work days left
#{} {} · takip tarihi {} geçti || #{} {} · follow-up date {} passed
#{} {} · {} talebi || #{} {} · {} request
#{} {}: {} || #{} {}: {}
#{} {}: reddedildi — {} || #{} {}: rejected — {}
#{} {} · termin {} || #{} {} · deadline {}
Bekleniyor: {} || Waiting for: {}
{} iş günü gecikti || {} work days overdue
{} iş günü kaldı || {} work days left
{} iş günü geç bitti || finished {} work days late
{} iş günü geç || {} work days late
{} iş günü || {} work days
İş günü || Work days
gecikti || overdue
geç bitti || finished late
bilinmiyor || unknown
ilk termin yok || no first deadline
#{}: ilk termin yok || #{}: no first deadline
gerekli || required
gerekmez || not required
Tamamlanınca onayıma gelsin || Send it to me for approval when completed
İşaretli değilse sorumlu 'Tamamlandı' dediğinde iş doğrudan kapanır || If unticked, the task closes as soon as the owner reports it completed
Termin değiştiyse nedeni (ilk termin geçmişte kalır) || If the deadline changed, the reason (the first deadline stays in the history)
Planınız birim yöneticisinin onayına gider; onaylanınca termin ilk termin olarak sabitlenir. İş bitince kapanışı da onaylanır. || Your plan goes to the unit manager for approval; once approved, the deadline is fixed as the first deadline. When the task is done, its closing is approved too.
Termin zorunludur: geçtiği hâlde biten iş kendiliğinden 'Gecikti' olur. Sorumluya atandığı bildirilir. || The deadline is required: a task not finished by it becomes 'Overdue' by itself. The owner is told about the assignment.
— makine / ekipman yok — || — no machine / equipment —
Güncelle || Update
Güncellendi · %{} || Updated · %{}
İlerleme, yapılanlar ve sıradaki adım. Not eklerseniz işin notlarına yazılır. || Progress, what was done and the next step. A note you add goes to the task's notes.
Sıradaki adım (örn. Parça montajı ve test) || Next step (e.g. Part assembly and test)
İşi beklet || Put the task on hold
Beklet || Put on hold
İş ilerleyemiyorsa (parça, servis, başka birim…) bekletin. Termin durmaz; bekleme süresi ayrıca kayıtlı kalır. || If the work cannot go on (part, service, another unit…), put it on hold. The deadline does not stop; the waiting time is recorded separately.
Neden bekliyor (örn. Yedek parça bekleniyor) || Why it waits (e.g. Waiting for a spare part)
Kimi / neyi bekliyor (örn. Tedarikçi, Satın alma) || Who / what it waits for (e.g. Supplier, Purchasing)
Beklenen taraf || Waiting for
Takip || Follow-up
Gecikme bildir || Report a delay
Gecikme kendiliğinden görünür; burada nedenini, kaynağını ve ne yapılacağını kaydedersiniz. || The delay shows by itself; here you record its reason, its source and what will be done.
Gecikme kendiliğinden görünür; burada nedenini, kaynağını ve ne yapılacağını kaydedersiniz. Revize termin hemen uygulanır. || The delay shows by itself; here you record its reason, its source and what will be done. The revised deadline is applied at once.
Gecikme kendiliğinden görünür; burada nedenini, kaynağını ve ne yapılacağını kaydedersiniz. Revize termin yöneticinin onayına talep olarak gider. || The delay shows by itself; here you record its reason, its source and what will be done. The revised deadline goes to the manager as a request.
Ne oldu, neden gecikti (zorunlu) || What happened, why it is late (required)
Hangi birim / tedarikçi || Which unit / supplier
Etkisi (örn. Hat 1 planlı duruşa kaydı) || Its impact (e.g. Hat 1 moved to the planned stop)
Gecikmeyi gidermek için ne yapılacak (zorunlu) || What will be done to remove the delay (required)
— kaynak — || — source —
Etki || Impact
Aksiyon || Action
Revize termin || Revised deadline
Yeni termin || New deadline
Yapılacak aksiyonu yazın || Write the action to take
Yapılan iş, sonuç (zorunlu) || Work done, result (required)
— çözüm türü — || — solution type —
Çözüm || Solution
Gecikme nedeni || Delay reason
Neden geç bitti (zorunlu) || Why it finished late (required)
Gecikmenin nedenini yazın || Write the reason for the delay
İş doğrudan kapanır. || The task closes at once.
İş doğrudan kapanır. Gerçek bitiş tarihi ve yapılan iş zorunludur. || The task closes at once. The actual end date and the work done are required.
İş, birim yöneticisinin onayına gider. Gerçek bitiş tarihi ve yapılan iş zorunludur. || The task goes to the unit manager for approval. The actual end date and the work done are required.
Termin ve sorumlu değişikliğine birim yöneticisi karar verir. Karar verilene kadar iş olduğu gibi kalır. || The unit manager decides on a deadline or owner change. Until then the task stays as it is.
Yeni sorumlu || New owner
Gerekçe (zorunlu) || Reason (required)
Gerekçe || Reason
Gönder || Send
Not yazın: ilerleme, sorun… (Enter ile ekle) || Write a note: progress, a problem… (Enter to add)
Gecikme ve bekleme || Delays and holds
Gecikme ve bekleme ({}) || Delays and holds ({})
Talepler || Requests
Talepler ({}) || Requests ({})
Talepler ({} açık) || Requests ({} open)
Gecikme kayıtları || Delay records
Bekleme ve askı dönemleri || Hold and suspension periods
Başladı || Started
Beklenen || Waiting for
Bitti || Ended
İsteyen || Requested by
Karar || Decision
çözüldü || resolved
sürüyor || ongoing
karar bekliyor || waiting for a decision
reddedildi || rejected
Reddet || Reject
Planı onayla || Approve the plan
İş planlanmış iş olur; termin ilk termin olarak sabitlenir. || The task becomes a planned task; the deadline is fixed as the first deadline.
Devam ettir || Resume
İş yeniden 'Devam ediyor' olur; bekleme dönemi kapanır. || The task is 'In progress' again; the hold period ends.
Engel nasıl çözüldü || How the obstacle was removed
Askıya al || Suspend
Yönetici kararıyla durdurulur; ilk termin silinmez, gecikme sayılmaya devam eder. || Stopped by a manager's decision; the first deadline stays and the delay keeps being counted.
Askıya alma nedeni || Reason for the suspension
Öneriyi reddet || Reject the proposal
Reddetme nedeni || Reason for the rejection
Reddetme gerekçesi || Reason for the rejection
İş silinmez; nedeniyle birlikte kayıtta kalır. || The task is not deleted; it stays on record with its reason.
Talebi onayla || Approve the request
Talebi reddet || Reject the request
Önce karar bekleyen bir talep seçin || First choose a request waiting for a decision
Talep onaylandı || Request approved
Talep reddedildi || Request rejected
Talep yöneticiye gönderildi || Request sent to the manager
Öneri reddedildi || Proposal rejected
İş devam ediyor || The task is going on
Gecikme kaydedildi || Delay recorded
İş öner || Propose a task
Onaya gönder || Send for approval
Kendi işinizi açın; plan yöneticinin onayına gider || Open your own task; the plan goes to the manager for approval
İlk termin || First deadline
Güncel termin || Current deadline
{} ({} revizyon) || {} ({} revisions)
Gecikme (ilk termine göre) || Delay (from the first deadline)
⛔ Termin {} iş günü önce geçti; iş hâlâ bitmedi. || ⛔ The deadline passed {} work days ago; the task is still not done.
⛔ Termin geçti; iş hâlâ bitmedi. || ⛔ The deadline passed; the task is still not done.
⛔ Termin {} iş günü önce geçti; iş hâlâ bitmedi. Gecikme nedeni ve aksiyonu girilmedi — 'Gecikme bildir' ile kaydedin. || ⛔ The deadline passed {} work days ago; the task is still not done. The delay reason and action are missing — record them with 'Report a delay'.
⛔ Termin geçti; iş hâlâ bitmedi. Gecikme nedeni ve aksiyonu girilmedi — 'Gecikme bildir' ile kaydedin. || ⛔ The deadline passed; the task is still not done. The delay reason and action are missing — record them with 'Report a delay'.
Bu iş önerildi; birim yöneticisinin plan onayını bekliyor. || This task was proposed; it waits for the unit manager's plan approval.
Takip tarihi ({}) geçti; durumu güncelleyin. || The follow-up date ({}) passed; update the status.
Termine {} iş günü kaldı. || {} work days left to the deadline.
{}: {} · bekleniyor: {} || {}: {} · waiting for: {}
Öncelikli işlerim || My priority tasks
Önce yapılacaklar: gecikme nedeni eksik, takibi gelen, geciken, bugün biten, yeni · satıra tıklayınca iş açılır || What to do first: delay reason missing, follow-up due, overdue, due today, new · click a row to open the task
Bu haftaki iş yoğunluğum || My workload this week
Termini bu hafta olan açık işlerim, güne göre || My open tasks due this week, by day
İşlerimin durum dağılımı || My tasks by state
Bana atanan bütün işler || All tasks assigned to me
bu hafta {} iş || {} tasks this week
{} devam ediyor || {} going on
bana atanan || assigned to me
Açık işlerim || My open tasks
Bugünkü termin || Due today
Bekleyen || On hold
Kararımı bekleyen || Waiting for my decision
Kararımı bekleyenler || Waiting for my decision
Plan onayı, kapanış onayı ve talepler || Plan approvals, closing approvals and requests
Kararınızı bekleyen bir şey yok. ✓ || Nothing waits for your decision. ✓
{} önerdi · termin {} || proposed by {} · deadline {}
{} işte neden eksik || reason missing on {} tasks
termin geçti || deadline passed
beklemede / askıda || on hold / suspended
kapanış onayı || closing approval
plan onayı || plan approval
plan onayında || in plan approval
neden eksik || reason missing
takip geçti || follow-up passed
{} · sıradaki: {} || {} · next: {}
sıradaki: || next:
Yüksek + kritik || High + critical
Yüksek / kritik || High / critical
Yüksek / kritik (açık) || High / critical (open)
İlk termin başarısı || First-deadline success
{} iş günü gecikti · neden yok || {} work days overdue · no reason
gecikti · neden yok || overdue · no reason
Pzt,Sal,Çar,Per,Cum,Cmt,Paz || Mon,Tue,Wed,Thu,Fri,Sat,Sun
Pzt || Mon
Sal || Tue
Çar || Wed
Per || Thu
Cum || Fri
Cmt || Sat
Paz || Sun
İş kuralları kaydedildi || Task rules saved
Yöneticiye || To the manager
Çalışma günleri || Work days
Pazartesi – Cuma || Monday – Friday
Pazartesi – Cumartesi || Monday – Saturday
Her gün || Every day
İş oluşturur, sorumlu atar, takip eder; tamamlanan işi onaylar veya geri gönderir. Bütün işleri, Yönetim panelini, raporları ve denetim kaydını görür. || Creates tasks, assigns owners, follows them up; approves or returns completed tasks. Sees every task, the management dashboard, the reports and the audit log.
Sistem yöneticisi her şeyi yapar. Birim yöneticisi iş açar, atar ve onaylar; bütün işleri, Yönetim panelini, raporları ve denetim kaydını görür. Personel yalnız kendine atanan işleri görür ve günceller. || The system administrator does everything. The unit manager opens, assigns and approves tasks, and sees every task, the management dashboard, the reports and the audit log. Staff see and update only the tasks assigned to them.
Süreler ve gecikmeler iş günüyle sayılır. Termine bu kadar iş günü kalan açık işler 'Yaklaşan' sayılır; geciken iş belirtilen iş günü sayısında birim yöneticisine, sonra bütün yöneticilere bildirilir (0 = kapalı). || Durations and delays are counted in work days. Open tasks this many work days before their deadline count as 'Due soon'; an overdue task is reported to the unit manager, then to every manager, after the given number of work days (0 = off).
Bütün yöneticilere || To every manager
Bütün yöneticilere gecikme uyarısı || Delay alert to every manager
Bütün işleri görmek || See every task
Yönetim paneli, raporlar, denetim kaydı || Management dashboard, reports, audit log
Tatil günleri — her satıra bir tarih: 01.01.2027 || Holidays — one date per line: 01.01.2027
{} iş günü önce || {} work days before
iş günü önce || work days before
iş kuralları: yaklaşan {} iş günü, uyarı {}/{} iş günü, çalışma günleri {}, {} tatil günü || task rules: due soon {} work days, alerts {}/{} work days, work days {}, {} holidays
Tatil günleri (iş günü sayılmaz) || Holidays (not work days)
Her satıra bir tarih: 01.01.2027 || One date per line: 01.01.2027
Birim yöneticisine gecikme uyarısı || Delay alert to the unit manager
iş günü gecikince (0 = kapalı) || work days late (0 = off)
Tarih okunamadı: {} (gg.aa.yyyy yazın) || Date not readable: {} (write dd.mm.yyyy)
Gecikme kaydı yok. || No delay record.
Bekleme dönemi yok. || No hold period.
Talep yok. || No request.
Açıklamayı yazın || Write the explanation
Kendi işini önerme (yönetici onayıyla) || Proposing one's own task (with manager approval)
Kendisine atanan işleri görür; başlatır, bekletir, gecikme bildirir, tamamlandı bildirir. Kendi işini önerir; plan ve kapanış birim yöneticisinin onayına gider. || Sees the tasks assigned to them; starts them, puts them on hold, reports delays and completion. Proposes their own tasks; the plan and the closing go to the unit manager for approval.
Düşük,Normal,Yüksek,Kritik || Low,Normal,High,Critical
Öncelikli → Yüksek || Öncelikli → High
İlk termin güncel terminden sonra; ilk termin olarak güncel termin alındı || The first deadline is after the current one; the current deadline was taken as the first
Excel'de termin revize edilmiş || The deadline was revised in Excel
Excel'de tamamlanmış ({}) || Completed in Excel ({})
Excel'den aktarıldı; gecikme nedeni dosyada yok || Imported from Excel; the delay reason is not in the file
Gecikme nedeni Excel'de yok || Delay reason not in Excel
Excel'de 'Tamamlandı' ama bitiş tarihi yok || 'Completed' in Excel but no end date
{}. satır ({}): {} — hiçbir satır aktarılmadı || Row {} ({}): {} — no row was imported
'Tamamlandı' ama bitiş tarihi yok → Devam ediyor; veri kalitesi listesinde görünür, sorumlusu gerçek tarihle kapatır || 'Completed' but no end date → In progress; it shows in the data quality list, the owner closes it with the real date
Plan süresi (iş günü) || Planned duration (work days)
Gerçek süre (iş günü) || Actual duration (work days)
Sapma (iş günü) || Variance (work days)
Gecikme (iş günü) || Delay (work days)
Sapma || Variance
İş önerildi: #{} · yönetici onayına gitti || Task proposed: #{} · sent for the manager's approval
Termin ve gecikme || Deadlines and delays
İlk termin iş atanınca sabitlenir, değişmez; güncel termin yalnız nedeni yazılarak değiştirilir (personel talep eder, yönetici karar verir). Termini geçen iş kendiliğinden 'Gecikti' olur; nedeni, kaynağı, aksiyonu ve takip tarihi 'Gecikme bildir' ile kaydedilir. İlk terminden sonra biten işte gecikme nedeni zorunludur. Bütün süreler iş günüyle sayılır (Ayarlar → İş kuralları). || The first deadline is fixed when the task is assigned and never changes; the current deadline changes only with a written reason (staff ask, a manager decides). A task past its deadline becomes 'Overdue' by itself; its reason, source, action and follow-up date are recorded with 'Report a delay'. A task finished after its first deadline needs a delay reason. Every duration is counted in work days (Settings → Task rules).
1) Yönetici işi açar: tanım, birim, sorumlu, öncelik, termin; kapanışın onayına gelip gelmeyeceğini seçer. Personel kendi işini önerebilir; planı yöneticinin onayına gider. 2) Sorumlu işi başlatır, 'Güncelle' ile ilerlemesini, sıradaki adımı ve takip tarihini girer; ilerleyemiyorsa 'Beklet' der. 3) Bitirince gerçek bitiş tarihi ve yapılan işle 'Tamamlandı' der. 4) Birim yöneticisi onaylar ya da nedenini yazarak geri gönderir. 5) Onaylanan iş raporlara ve arşive geçer. || 1) A manager opens the task: description, unit, owner, priority, deadline; and chooses whether its closing comes to them for approval. Staff can propose their own task; its plan goes to the manager for approval. 2) The owner starts it and enters progress, the next step and the follow-up date with 'Update'; if the work cannot go on, 'Put on hold'. 3) When done, 'Completed' with the actual end date and the work done. 4) The unit manager approves it or sends it back with a reason. 5) The approved task goes to the reports and the archive.
Program bu sayfayla açılır ve yalnız sizi ilgilendirenleri gösterir: açık, tamamlanan, geciken, bugün biten, bekleyen ve yeni işleriniz; önce yapılacaklar sırasıyla işleriniz (gecikme nedeni eksik, takibi gelen, geciken, bugün biten, yeni); bu haftaki yoğunluğunuz ve okunmamış bildirimleriniz. || The app opens on this page and shows only what concerns you: your open, completed, overdue, due today, on hold and new tasks; your tasks in the order to do them (delay reason missing, follow-up due, overdue, due today, new); your workload this week and your unread notifications.
'Atadığım işler' başkasına verdiğiniz açık işleri ve kişinin işi görüp görmediğini gösterir; 'Kararımı bekleyenler' plan onayı, kapanış onayı ve termin / devir taleplerini gösterir. || 'Tasks I assigned' shows the open tasks you gave to others and whether the person has seen them; 'Waiting for my decision' shows plan approvals, closing approvals and deadline / transfer requests.
Toplam, tamamlanan, devam eden, geciken, iptal edilen ve yüksek / kritik iş sayıları. Karta tıklayınca o işlerin listesi açılır. Toplam = tamamlanan + devam eden + geciken + iptal + öneri. || Total, completed, ongoing, overdue, cancelled and high / critical task counts. A click on a card opens the list of those tasks. Total = completed + ongoing + overdue + cancelled + proposals.
Tamamlanma oranı tamamlanan ÷ (tamamlanan + açık) işlerdir; iptal ayrı. İlk termin başarısı biten işlerin yüzde kaçının İLK terminde ya da önce bittiğidir: termin revizyonu bu oranı iyileştirmez. Hiç iş yoksa '—' görünür. || Completion rate = completed ÷ (completed + open) tasks; cancelled apart. First-deadline success is the share of finished tasks done by their FIRST deadline or earlier: a deadline revision never improves it. With no tasks '—' is shown.
Üstteki sekmeler: Açık, Bana atanan, Geciken, Yaklaşan, Beklemede, Onay bekleyen (kapanış ve plan onayı), Tamamlanan, İptal, Tümü. Birim, hat, sorumlu, öncelik ve kategori ile daraltabilir, arama kutusuna iş no, makine veya kelime yazabilirsiniz. || The tabs at the top: Open, Assigned to me, Overdue, Due soon, On hold, Waiting for approval (closing and plan approval), Completed, Cancelled, All. Narrow by unit, line, owner, priority and category, or type a task no, machine or word in the search box.
Yönetici: 'Yeni iş' — tanım, birim, sorumlu, talep eden, öncelik (düşük / normal / yüksek / kritik), hat, makine, kategori, plan başlangıcı ve termin; 'Tamamlanınca onayıma gelsin' kutusuyla kapanış onayını seçer. Personel: 'İş öner' — plan ve kapanış birim yöneticisinin onayına gider. || Manager: 'New task' — description, unit, owner, requester, priority (low / normal / high / critical), line, machine, category, plan start and deadline; the 'Send it to me for approval when completed' box chooses closing approval. Staff: 'Propose a task' — the plan and the closing go to the unit manager for approval.
Satıra çift tıklayın: ilk ve güncel termin, süreler (iş günü), sıradaki adım, gecikme kayıtları, bekleme dönemleri, talepler, notlar, dosyalar ve değişiklik geçmişi. Yalnız yapabileceğiniz işlemlerin düğmeleri görünür: Planı onayla, Başlat, Güncelle, Beklet, Devam ettir, Gecikme bildir, Talep, Tamamlandı, Onayla, Geri gönder, Askıya al, İptal, Yeniden aç. || Double-click a row: first and current deadline, durations (work days), the next step, delay records, hold periods, requests, notes, files and the change history. Only the buttons of what you may do are shown: Approve the plan, Start, Update, Put on hold, Resume, Report a delay, Request, Completed, Approve, Send back, Suspend, Cancel, Reopen.
Aynı anda düzenleme || Editing at the same time
Siz kartı açtıktan sonra başka biri işi değiştirdiyse kaydınız reddedilir ve kart en son hâliyle yenilenir; kimsenin değişikliği sessizce kaybolmaz. || If someone else changed the task after you opened the card, your save is refused and the card reloads its latest state; nobody's change is silently lost.
Her birim / kişi için toplam, tamamlanan, açık (başlanmamış, devam eden, bekleyen, geciken), yüksek / kritik açık iş; tamamlanma ve ilk termin başarısı, ortalama verilen termin ve sonuçlandırma süresi (iş günü). İş sayısı performans puanı değildir. || For every unit / person: total, completed, open (not started, ongoing, on hold, overdue), open high / critical tasks; completion and first-deadline success, average given time and time to finish (work days). Task counts are not a performance score.
Biten her işin planlanan süresi, gerçekleşen süresi ve aradaki fark (sapma) ayrı ayrı, iş günüyle hesaplanır. || The planned duration, the actual duration and their difference (variance) of every finished task are computed separately, in work days.
Görünüm ve dil, iş kuralları (çalışma günleri, tatiller, yaklaşan iş ve gecikme uyarıları), yedekleme ve geri yükleme, e-posta bildirimleri, arka planda çalışma, web sunucusu, destek. || Appearance and language, task rules (work days, holidays, due-soon and delay alerts), backup and restore, email notifications, running in the background, web server, support.
Kapanış || Closing
<span style='color:{}; font-weight:700'>⛔ Gecikme:</span> <b>{}</b> iş termini geçti{} || <span style='color:{}; font-weight:700'>⛔ Overdue:</span> <b>{}</b> tasks are past their deadline{}
iş termini geçti || tasks are past their deadline
Aktarım bulgusu || Import finding
Aynı tanımlı işlerden fazla olanı iptal edin || Cancel the extra one of the tasks with the same description
Açık yüksek / kritik işler · gri: ilk plan · kırmızı çizgi: bugün || Open high / critical tasks · grey: first plan · red line: today
Açık yüksek / kritik işler · gri: ilk plan · kırmızı: gecikme || Open high / critical tasks · grey: first plan · red: delay
Açık yüksek / kritik iş yok || No open high / critical task
Açılan ve biten işler, hafta sonunda açık iş (son 12 hafta) || Tasks opened and finished, open at the end of the week (last 12 weeks)
Başlanmamış || Not started
Biten (veya onay bekleyen) ve plan başlangıcı olan işler. Sapma = gerçekleşen süre − planlanan süre (iş günü); artı değer işin planından uzun sürdüğünü gösterir. Çift tıklayınca iş açılır. || Finished (or waiting for approval) tasks with a plan start. Variance = actual duration − planned duration (work days); a plus means the task took longer than planned. Double-click opens the task.
Bu ay || This month
Bu yıl || This year
Geçen ay || Last month
Son 3 ay || Last 3 months
Dönem performansı || Period performance
Dönemde biten + bugün açık işler, duruma göre || Finished in the period + open today, by state
Düzeltilmesi gereken kayıtlar || Records to fix
Eksiksizlik {} · {} / {} işte bulgu || Completeness {} · findings on {} / {} tasks
Gantt özeti || Gantt summary
Geciken iş || Late tasks
Geciken iş sayısına göre, en çok görülen önce || By the number of late tasks, the most frequent first
Gecikme bildir ile neden, aksiyon ve takip tarihi girin || Enter the reason, action and follow-up date with 'Report a delay'
Gecikmeli işler en son girilen nedenlerine göre; her iş bir kez sayılır. Kümülatif yüzde, en çok görülen nedenlerin gecikmelerin ne kadarını açıkladığını gösterir. || Late tasks by their latest reason; every task counts once. The cumulative share shows how much of the delays the most frequent reasons explain.
Gecikme nedenleri || Delay reasons
Gecikmeler || Delays
Gerçek (iş günü) || Actual (work days)
Plan (iş günü) || Plan (work days)
Güncel aşım || Current overrun
İlk termin aşımı || First-deadline overrun
Güncelle ile sıradaki adımı ve takip tarihini girin || Enter the next step and the follow-up date with 'Update'
Güncelle ile yeni takip tarihini ve sıradaki adımı girin || Enter the new follow-up date and the next step with 'Update'
Hafta sonunda açık iş: {} || Open at the end of the week: {}
Haftalık faaliyet || Weekly activity
Açık (hafta sonu) || Open (week end)
Kapanış sonucu eksik || Closing result missing
Kümülatif % || Cumulative %
Kümülatif % (gün) || Cumulative % (days)
Ne yapılmalı || What to do
Bulgu || Finding
Olası mükerrer iş || Possible duplicate task
Ort. gecikme süresi || Avg. delay
Ort. sonuçlandırma || Avg. time to finish
Ort. tamamlama süresi || Avg. time to complete
Ort. verilen süre || Avg. given time
Personel iş yükü || Staff workload
İş yükü dağılımı || Workload
Plan başlangıcı geçti, başlanmadı || Plan start passed, not started
Sonucu iş notlarına yazın || Write the result in the task's notes
Tamamlanma = tamamlanan ÷ (tamamlanan + açık); iptal ayrı. İlk termin başarısı = ilk terminde ya da önce biten işlerin oranı (revizyon iyileştirmez). Verilen süre = ilk termin − atama; sonuçlandırma = bitiş − atama; hepsi iş günü. İş sayısı performans puanı değildir. || Completion = completed ÷ (completed + open); cancelled apart. First-deadline success = share finished by the first deadline or earlier (a revision never improves it). Given time = first deadline − assignment; time to finish = end − assignment; all in work days. Task counts are not a performance score.
Termin, plan başlangıcından önce olamaz || The deadline cannot be before the plan start
Termini geçmiş açık işler || Open tasks past their deadline
Termini geçmiş açık işler ve ilk terminden sonra biten işler. İlk termin aşımı revizyonla sıfırlanmaz; güncel aşım ayrıca gösterilir (iş günü). Nedeni girilmemiş gecikme kırmızı görünür ve gizlenmez. || Open tasks past a deadline and tasks finished after their first deadline. A revision never resets the first-deadline overrun; the current overrun is shown apart (work days). A delay without a reason is shown in red, never hidden.
Termini yaklaşan iş yok. || No task due soon.
Tüm makineler || All machines
Uzun süredir güncellenmedi || Not updated for a long time
Veri eksiksizliği || Data completeness
Veri kalitesi || Data quality
Yaklaşan terminler || Upcoming deadlines
Yüksek / kritik açık || Open high / critical
açık · yüksek / kritik || open · high / critical
bugün açık || open today
bulgu (bir işte birden çok olabilir) || findings (a task can have several)
bulgulu iş · {} iş denetlendi || tasks with findings · {} tasks checked
dönemde biten || finished in the period
geçerlilik {} || validity {}
geçerlilik: bulgusuz işler || validity: tasks without findings
eksiksizlik: dolu zorunlu alanlar || completeness: required fields filled
hepsi kayıtlı || all recorded
ilk terminde ya da önce biten || finished by the first deadline or earlier
iş günü (biten işler) || work days (finished tasks)
iş günü (geciken işler) || work days (late tasks)
plan başlangıcı {} || plan start {}
plan, kapanış, talep || plan, closing, request
son değişiklik {} || last change {}
{} biten iş içinde || among {} finished tasks
{} iş günü gecikme || {} work days late
{} iş denetlendi, {} işte en az bir bulgu var. Eksiksizlik = dolu zorunlu alanlar ÷ uygulanabilir zorunlu alanlar ({}); geçerlilik = bulgusuz işler ÷ denetlenen işler ({}). Satıra çift tıklayınca iş açılır. || {} tasks checked, {} have at least one finding. Completeness = filled required fields ÷ applicable required fields ({}); validity = tasks without findings ÷ tasks checked ({}). Double-click opens the task.
önceki dönem: {} · değişmedi || previous period: {} · unchanged
önceki dönem: {} · {} {} || previous period: {} · {} {}
İş kartındaki veri kalitesi notuna göre düzeltin || Fix it as the data quality note on the task card says
İşi başlatın ya da planı güncelleyin || Start the task or update the plan
İşi bir kişiye atayın || Assign the task to someone
İşin durumunu güncelleyin || Update the task's status
İşin kategorisini ve makinesini seçin || Choose the task's category and machine
Kategori / makine eksik || Category / machine missing
Sonraki aksiyon / takip tarihi yok || No next action / follow-up date
✓ Bulgu yok. || ✓ No findings.
neden girilmedi || no reason entered
Neden girilmedi || No reason entered
önümüzdeki 7 gün || next 7 days
geciken işte neden yok || late tasks without a reason
Karar bekleyen || Waiting for a decision
termin {} || deadline {}
{} · termin {} || {} · deadline {}
İş ve süreç performansı, gecikmeler ve nedenleri, veri kalitesi · bütün süreler iş günü || Task and process performance, delays and their reasons, data quality · all durations in work days
bulgulu iş · || tasks with findings ·
{} iş · {} işte bulgu || {} tasks · findings on {}
Hesaplanamadı || Not computable
{} – {} · süreler iş günü || {} – {} · durations in work days
Her iş bir satır: açık renkli çubuk planlanan, koyu çubuk gerçekleşen süredir. Termin revize edildiyse gri çizgi ilk termini gösterir. Kırmızı kesikli çizgi gecikmeyi, dikey çizgi bugünü gösterir. || One row per task: the light bar is the planned span, the dark bar the actual one. If the deadline was revised, a grey line marks the first deadline. The dashed red line is the delay, the vertical line today.
İlk termin: {} || First deadline: {}
Aksiyon (örn. Duruş tarihini üretimle teyit et) || Action (e.g. Confirm the stop date with production)
Aksiyon yapıldı || Action done
Aksiyon yok. || No actions.
Aksiyonu doğrula || Verify the action
Aksiyonu iptal et || Cancel the action
Aksiyonu yalnız işin yöneticisi doğrular || Only the task's manager verifies the action
Aksiyonu yalnız işin yöneticisi iptal eder || Only the task's manager cancels the action
Aksiyonu yazın || Write the action
Aksiyon kaydedildi || Action recorded
Aksiyon gecikti || Action overdue
Aksiyon ekle || Add an action
Aksiyonun terminini girin || Enter the action's deadline
Aksiyonlar || Actions
Alternatif plan (isteğe bağlı) || Fallback plan (optional)
Alternatif || Fallback
Açık risk || Open risks
Açık riskler · olasılık × etki · hücreye tıklayınca liste süzülür || Open risks · probability × impact · click a cell to filter the list
Açık ve doğrulama bekleyen aksiyonlar; termini geçen kırmızı. Yapıldı / doğrulama iş kartının 'Risk ve aksiyon' sekmesinden. || Open actions and actions waiting for verification; overdue ones in red. Done / verify from the task card's 'Risks and actions' tab.
Bağımlı açık işler, bugünden itibaren iş günüyle: bolluk = geç başlangıç − erken başlangıç; 0 kritik yoldur, eksi değer termine plana göre yetişilemeyeceğini gösterir. Tarihler kendiliğinden değiştirilmez. || Dependent open tasks, in work days from today: float = late start − early start; 0 is the critical path, a negative value means the deadline cannot be met as planned. Dates are never changed by themselves.
Bağımlılık || Dependency
Bağımlılık ekle || Add a dependency
Bağımlılık eklendi || Dependency added
Bağımlılık kaldırıldı || Dependency removed
Bağımlılık yok. || No dependencies.
Bağımlılıklar || Dependencies
Bağımlılık bulunamadı || Dependency not found
Bağımlılığı yalnız işin yöneticisi ekleyebilir || Only the task's manager can add a dependency
Bağımlılığı yalnız işin yöneticisi kaldırabilir || Only the task's manager can remove a dependency
Başlangıç → başlangıç || Start → start
Başlangıç → bitiş || Start → finish
Bitiş → başlangıç || Finish → start
Bitiş → bitiş || Finish → finish
Beklenen karar (örn. Revizyon mu, yeni parça mı?) || Decision needed (e.g. Overhaul or a new part?)
Beklenen karar || Decision needed
Beklenen kararı yazın || Write the decision that is needed
Bir iş kendisine bağlanamaz || A task cannot depend on itself
Bu aksiyonu yalnız sorumlusu veya işin yöneticisi tamamlayabilir || Only its owner or the task's manager can complete this action
Bu bağımlılık bir döngü oluşturur (işler birbirini bekler); eklenmedi || This dependency would make a cycle (the tasks would wait for each other); not added
Bu bağımlılık zaten var || This dependency already exists
Bu iş, seçilen işe bağlıdır (ön koşul). Döngü oluşturan bağımlılık eklenmez; tarihler kendiliğinden değişmez. || This task depends on the chosen one (prerequisite). A dependency that makes a cycle is not added; dates do not change by themselves.
Bu karar zaten verilmiş || This decision has already been made
Bu kararı yalnız işin yöneticisi kaydedebilir || Only the task's manager can record this decision
Bu işte değişiklik yetkiniz yok || You may not change this task
Karar kaydı bulunamadı || Decision record not found
Aksiyon bulunamadı || Action not found
Risk bulunamadı || Risk not found
Doğrula || Verify
Doğrulandı || Verified
Yapıldı || Done
Durum ve önlem sonrası kalan risk || Status and the remaining risk after the measures
Düzeltici / önleyici aksiyon: kim, neyi, ne zamana kadar yapacak. Sorumlusu 'Yapıldı' der, işin yöneticisi doğrular. Termini geçen aksiyon için sorumluya bildirim gider. || Corrective / preventive action: who does what by when. Its owner says 'Done', the task's manager verifies it. The owner is notified of an overdue action.
Düzeltici / önleyici aksiyon: kim, neyi, ne zamana kadar yapacak. Yapılınca yönetici doğrular. || Corrective / preventive action: who does what by when. When done, the manager verifies it.
En erken başlangıç || Earliest start
En erken bitiş || Earliest finish
Bolluk || Float
Tahmini bitiş || Estimated finish
Erken uyarı || Early warnings
Erken uyarılar || Early warnings
Erken uyarılar risk sinyalidir, kesin gecikme tahmini değildir. || Early warnings are risk signals, not a forecast of a delay.
Gecikme / örtüşme (iş günü) || Lag / overlap (work days)
Gecikme / örtüşme iş günü olarak yazılmalı || The lag / overlap must be in work days
Gerekçe: neden bu olasılık ve etki (isteğe bağlı) || Reason: why this probability and impact (optional)
Gerçekleşmeden önce riskler, düzeltici / önleyici aksiyonlar, bekleyen kararlar ve kritik yol || Risks before they happen, corrective / preventive actions, pending decisions and the critical path
Gerçekleşti || Occurred
Kapatıldı || Closed
Kontrol altında || Under control
Geçersiz aksiyon durumu || Invalid action status
Geçersiz bağımlılık türü || Invalid dependency type
Geçersiz risk durumu || Invalid risk status
Haftalık toplantıda karar gerektiren işler ayrı gündemdir; hedef tarihi geçen kırmızı. || Tasks needing a decision are a separate item of the weekly meeting; those past their target date in red.
Henüz gerçekleşmemiş olası bir olay. Seviye nitel matristen gelir (puan değildir); kritik riskte yöneticiye hemen bildirim gider. || A possible event that has not happened yet. The level comes from the qualitative matrix (not a score); a critical risk is reported to the manager at once.
Henüz gerçekleşmemiş olası olaylar. Olasılık ve etki seçilir; seviye nitel matristen gelir (Düşük, Orta, Yüksek, Kritik — puan değildir). Matristeki hücreye tıklayınca liste süzülür. Kritik riskte yöneticiye hemen bildirim gider; kritik güvenlik riskinde İSG prosedürü beklenmeden uygulanır. || Possible events that have not happened yet. Probability and impact are chosen; the level comes from the qualitative matrix (Low, Medium, High, Critical — not a score). A click on a matrix cell filters the list. A critical risk is reported to the manager at once; for a critical safety risk the OHS procedure applies without waiting.
Kalan olasılık || Remaining probability
Kalan etki || Remaining impact
— kalan risk değerlendirilmedi — || — remaining risk not assessed —
Karar talebi || Decision request
Karar talebi gönderildi || Decision request sent
Karar talebi yok. || No decision requests.
Kararı kaydet || Record the decision
Karar kaydedildi || Decision recorded
Karar bekleniyor || Decision waiting
Kararlar || Decisions
Verilen karar || The decision made
Verilen kararı yazın || Write the decision made
Kritik iş bekliyor veya başlamadı || A critical task is waiting or has not started
Kritik yoldaki iş || Tasks on the critical path
Kritik yol || Critical path
Kritik risk || Critical risks
Ne oldu / neden (gerçekleşti ve kapatıldı için zorunlu) || What happened / why (required for occurred and closed)
Ne olduğunu kısaca yazın || Write briefly what happened
Ne yapıldı / kanıt (isteğe bağlı) || What was done / proof (optional)
Olasılık || Probability
Seviye || Level
Olasılık / etki || Probability / impact
Olasılık \ Etki || Probability \ Impact
Olasılık \\ Etki || Probability \\ Impact
Plan başlangıcı ({}) geçti, başlanmadı || Plan start ({}) passed, not started
Plan başlangıcı geçen, termini yaklaşıp açık aksiyonu olan, takibi geçen, iki kez revize edilen, ön koşulu bitmeyen işler ve bir kişide yığılan terminler. Sinyaldir, kesin gecikme tahmini değildir. || Tasks past their plan start, due soon with an open action, past their follow-up, revised twice, with an unfinished prerequisite, and deadlines piling up on one person. Signals, not a forecast of a delay.
Risk (örn. Yedek parça tedarikinde gecikme) || Risk (e.g. Delay in the supply of a spare part)
Risk bu işe ait değil || The risk does not belong to this task
Risk güncellendi || Risk updated
Risk kaydedildi || Risk recorded
Risk kategorisini seçin || Choose the risk category
Risk kaydı yok. || No risks recorded.
Risk ve aksiyon || Risks and actions
Risk ve aksiyon ({}) || Risks and actions ({})
Riski güncelle || Update the risk
Riskin tanımını yazın || Write what the risk is
Risk ekle || Add a risk
Riskler || Risks
Risk matrisi || Risk matrix
Seviye nitel matristen gelir (puan değildir). Kritik güvenlik riskinde matris beklenmeden İSG prosedürü uygulanır. || The level comes from the qualitative matrix (not a score). For a critical safety risk the OHS procedure applies without waiting for the matrix.
Size aksiyon atandı || An action was assigned to you
Termin yaklaştı ve açık aksiyon var || The deadline is near and an action is open
Veri güvenliği || Data security
İSG || OHS
Üretim || Production
Ekipman || Equipment
Kalite || Quality
Tedarik || Supply
Personel / yetkinlik || Staff / competence
Maliyet || Cost
Çok az || Very little
Az || Little
Ciddi || Serious
Çok ciddi || Very serious
Çok düşük || Very low
Çok yüksek || Very high
Orta || Medium
Yalnız açık aksiyon tamamlanır || Only an open action can be completed
Yetkili (örn. Birim yöneticisi, Satın alma) || Authority (e.g. Unit manager, Purchasing)
Yetkili || Authority
Hedef || Target
Hedef tarih || Target date
Yön || Direction
bekliyor (ön koşul) || waits for (prerequisite)
bunu bekliyor || waits for this
bitmedi || not finished
hepsinde önlem var || all have a measure
sinyal, kesin gecikme değil || a signal, not a certain delay
tahmini bitiş {} || estimated finish {}
yönetim kararı bekleniyor || waiting for a management decision
{} açık aksiyon || {} open actions
{} olasılık · {} etki · {} risk || {} probability · {} impact · {} risks
{} seçin || Choose the {}
{} · şu an {} || {} · now {}
{}: önümüzdeki 7 günde {} termin || {}: {} deadlines in the next 7 days
Ön koşul işi || Prerequisite task
Ön koşul işi bitmedi: {} || Prerequisite not finished: {}
Ön koşul işini seçin || Choose the prerequisite task
Önce aksiyonun yapıldığı bildirilmeli || The action must be reported done first
Önce bekleyen bir karar seçin || First choose a pending decision
Önce bir aksiyon seçin || First choose an action
Önce bir bağımlılık seçin || First choose a dependency
Önce bir risk seçin || First choose a risk
Önlem || Measure
önlem yok || no measure
{} riskte önlem yok || {} risks without a measure
Önleyici aksiyon (örn. İkinci tedarikçiden teklif) || Preventive action (e.g. A quote from a second supplier)
İş kartından eklenen bağımlılıklarla (ön koşul) bağlı açık işler, iş günüyle: bolluğu 0 olan işler kritik yoldadır; eksi bolluk termine plana göre yetişilemeyeceğini gösterir. Döngü oluşturan bağımlılık eklenmez, tarihler kendiliğinden değişmez. || Open tasks linked by the dependencies (prerequisites) added on the task card, in work days: tasks with 0 float are on the critical path; a negative float means the deadline cannot be met as planned. A dependency that makes a cycle is not added; dates do not change by themselves.
İşin ilerlemesi için beklenen yönetim kararları; yönetici kararı kaydedene kadar açık kalır. || Management decisions a task waits for; open until the manager records the decision.
İşin ilerlemesi için beklenen yönetim kararı; yönetici karar verene kadar açık kalır. || The management decision the task waits for; open until the manager decides.
— bir riske bağlı değil — || — not linked to a risk —
kritik seviyede || at critical level
Geciken aksiyon || Overdue actions
Bekleyen karar || Pending decisions
Sinyal || Signal
 · doğrulama bekliyor ||  · waiting for verification
{} · doğrulama bekliyor || {} · waiting for verification
+{} iş günü || +{} work days
Risk: {} || Risk: {}
#{} {} · kritik risk: {} || #{} {} · critical risk: {}
#{} {} · aksiyon: {} · termin {} || #{} {} · action: {} · deadline {}
#{} {} · aksiyon gecikti: {} || #{} {} · action overdue: {}
#{} {} · karar bekleniyor: {} || #{} {} · decision waiting: {}
#{} {} · karar gecikti: {} || #{} {} · decision overdue: {}
Termin {} kez revize edildi || Deadline revised {} times
Seçilen kişi bulunamadı veya pasif || The chosen person was not found or is inactive
Bağlanacak başka açık iş yok || There is no other open task to link
Akış ve darboğaz || Flow and bottlenecks
Kapanış kalitesi || Closing quality
Kümülatif akış || Cumulative flow
Hafta sonlarında durumlara göre iş sayısı (son 12 hafta) || Tasks per state at the end of each week (last 12 weeks)
Devam / bekleme || Going on / on hold
Aşama || Stage
Şu an bekleyen || Waiting now
Ort. bekleme (şu an) || Avg. wait (now)
En uzun (şu an) || Longest (now)
Biten bekleme || Finished waits
Ort. bekleme || Avg. wait
Medyan || Median
En uzun || Longest
Plan onayı || Plan approval
Başlama || Start
Bekleme (engel) || On hold (obstacle)
Askı (karar) || Suspended (decision)
Yönetim kararı || Management decision
Kapanan iş (tamamlandı) || Closed tasks (completed)
Onaylanmış, kapalı işler || Approved, closed tasks
Yeniden açılan iş || Reopened tasks
En az bir kez yeniden açılan benzersiz işler || Unique tasks reopened at least once
Yeniden açılma oranı || Reopening rate
Yeniden açılan ÷ kapanmış işler || Reopened ÷ closed tasks
Kapanışta kalıcı çözüm seçilen işler || Tasks closed with a permanent solution
Kalıcı çözüm için ayrıca iş / aksiyon açılmalı || A separate task / action is needed for a permanent solution
Çözüm türü girilmemiş || Solution type not entered
Kapanışta çözüm türü seçilmemiş || No solution type chosen at closing
Sonuç yazılmadan kapanmış (eski kayıtlar) || Closed without a result (old records)
Ort. onay süresi || Avg. approval time
Gerçek bitiş → onay, iş günü; termin başarısını değiştirmez || Actual end → approval, work days; does not change deadline success
Son 4 hafta: yeni iş || Last 4 weeks: new tasks
Açılan işler || Tasks opened
Son 4 hafta: yeniden açılan || Last 4 weeks: reopened
Yeniden açılma olayları || Reopening events
Son 4 hafta: biten || Last 4 weeks: finished
Gerçek bitişi bu dönemde olan işler || Tasks whose actual end is in this period
Son 4 hafta: iptal || Last 4 weeks: cancelled
İptal edilen işler || Cancelled tasks
Son 4 hafta: net iş birikimi || Last 4 weeks: net backlog
Yeni + yeniden açılan − biten − iptal; artı değer birikimin büyüdüğünü gösterir || New + reopened − finished − cancelled; a plus means the backlog grows
Son 4 hafta: iş karşılama oranı || Last 4 weeks: intake coverage
Biten ÷ yeni; yeni iş yoksa hesaplanamaz || Finished ÷ new; not computable without new tasks
Kapanış kalitesi ve iş akışı dengesi. Oranlarda payda yoksa '—' görünür; iş sayıları puan değildir. || Closing quality and the balance of the work flow. A rate without a denominator shows '—'; task counts are not scores.
Gecikmeler ve nedenleri || Delays and their reasons
Gecikmeler raporu termini geçen ve ilk terminden sonra biten işleri, ilk ve güncel aşımı, neden, kaynak, aksiyon ve takip tarihiyle gösterir; nedeni girilmemiş gecikme kırmızıdır. Gecikme nedenleri raporu nedenleri en çok görülenden başlayarak sıralar (Pareto). || The delays report shows tasks past a deadline and tasks finished after their first deadline, with the first and current overrun, reason, source, action and follow-up date; a delay without a reason is red. The delay reasons report lists the reasons from the most frequent (Pareto).
Akış ve kapanış || Flow and closing
Akış ve darboğaz: her aşamada şu an bekleyen iş ve bekleme süreleri, darboğaz, kümülatif akış, haftalık gelen ve biten iş, teslim süresi. Kapanış kalitesi: yeniden açılan işler, kalıcı / geçici çözüm, onay süresi, son 4 haftanın iş birikimi. || Flow and bottlenecks: the tasks waiting now and the waiting times in every stage, the bottleneck, the cumulative flow, arrived and finished tasks per week, the lead time. Closing quality: reopened tasks, permanent / temporary solutions, approval time, the backlog of the last 4 weeks.
Düzeltilmesi gereken kayıtlar ve ne yapılacağı; eksiksizlik ve geçerlilik oranları ayrı. || The records to fix and what to do; completeness and validity rates apart.
Rapor tabloları ekrandakiyle aynı hesaplamayla Excel'e aktarılır. || Report tables go to Excel with the same computation as on screen.
Kayıtlı sürümler || Saved versions
Kayıtlı rapor sürümleri || Saved report versions
Raporun bu hâlini değişmez bir sürüm olarak sakla || Keep the report as it is now as a version that never changes
Kaydedildiği andaki hâliyle; sonradan değişen veriler kayıtlı sürümü değiştirmez. || As it was when saved; data changed later does not change a saved version.
Kaydedildiği andaki hâliyle; sonradan değişen veriler kayıtlı sürümü değiştirmez. Açmak için satıra çift tıklayın. || As it was when saved; data changed later does not change a saved version. Double-click a row to open it.
Kayıtlı sürüm yok. || No saved versions.
Formül || Formula
Veri sürümü || Data version
formül sürümü || formula version
süreler iş günü · {} satır || durations in work days · {} rows
{} · formül sürümü {} · süreler iş günü · {} satır || {} · formula version {} · durations in work days · {} rows
#{} · {} · {} · {} · formül {} · veri sürümü {} || #{} · {} · {} · {} · formula {} · data version {}
Önce bir sürümü açın || Open a version first
Rapor sürümü kaydedildi: #{} || Report version saved: #{}
Kapanış kanıtı || Closing evidence
Kapanış kanıtı (fotoğraf / belge) || Closing evidence (photo / document)
Kapanışta fotoğraf / belge (kanıt) hangi işlerde zorunlu || For which tasks a photo / document (evidence) is required at closing
Kanıt zorunlu değil || Evidence not required
Kritik ve İSG işlerinde zorunlu || Required for critical and OHS tasks
Bütün işlerde zorunlu || Required for every task
Bu işin kapanışı için kanıt gerekli: önce fotoğraf veya belge ekleyin || Closing this task needs evidence: add a photo or document first
Birim yöneticisi karar verir; karar verilene kadar iş olduğu gibi kalır. Parça, servis ve duruş talepleri onaylanınca yöneticiye aksiyon açılır. || The unit manager decides; until then the task stays as it is. An approved part, service or stop request opens an action for the manager.
Ne gerekiyor (örn. 6205 rulman, 2 adet) || What is needed (e.g. 6205 bearing, 2 pcs)
Yeni öncelik || New priority
Destek verenler işi görür, not ve dosya ekler; iş sorumlusunun kalır, destek verenin iş sayısına eklenmez. || Supporters see the task and add notes and files; the task stays its owner's and does not count among the supporter's tasks.
Çıkar || Remove
Destek personeli || Support staff
Destek personeli çıkarıldı || Support staff removed
Destek personeli eklendi || Support staff added
Yedek parça || Spare part
Duruş || Stop
Açan || Opened by
İşi yalnız sorumlusu başlatır || Only the owner starts the task
İlerlemeyi yalnız işin sorumlusu girer || Only the task's owner enters progress
Sıradaki adımı ve takip tarihini yalnız işin sorumlusu girer || Only the task's owner enters the next step and the follow-up date
İşi yalnız sorumlusu tamamlar || Only the owner completes the task
İşi yalnız sorumlusu bekletir || Only the owner puts the task on hold
Gecikme kaydını yalnız işin sorumlusu girer || Only the task's owner records a delay
Talebi yalnız işin sorumlusu yapar || Only the task's owner makes a request
Geç başlama || Late start
Takip hedefi kaçtı || Follow-up target missed
Termin aşıldı || Deadline passed
Geç bitiş || Late finish
İş plan başlangıcından ({}) {} iş günü sonra başlıyor: geç başlamanın nedenini girin || The task starts {1} work days after its planned start ({0}): enter the reason for the late start
Takip tarihi ({}) ve termin ({}) geçti: önce nedenini girin || The follow-up date ({}) and the deadline ({}) have passed: enter the reason first
Takip tarihi ({}) geçti: önce nedenini girin || The follow-up date ({}) has passed: enter the reason first
Termin ({}) geçti: önce nedenini girin || The deadline ({}) has passed: enter the reason first
Geçersiz gecikme türü || Invalid delay type
Termin geçti: gecikmeyi gidermek için sıradaki adımı ve takip tarihini de girin || The deadline has passed: also enter the next step and the follow-up date to recover
Geç başlama ve hedefler || Late starts and targets
Ne kaçtı || What was missed
{} geç başlama, {} kaçan takip hedefi kayıtlı; {} işte takip tarihi geçti ve neden henüz girilmedi. Geç başlayan iş, başlatılırken; takip tarihi ya da termin geçen iş, güncellenirken nedenini ister. || {} late starts and {} missed follow-up targets recorded; in {} tasks the follow-up date has passed and no reason is entered yet. A task started late asks for the reason when it is started; a task past its follow-up date or deadline asks for it when it is updated.
Ne oldu, neden kaydı (zorunlu) || What happened, why it slipped (required)
Takip tarihi ({}) geçti: nedenini girin || The follow-up date ({}) has passed: enter the reason
Termin ({}) geçti: nedenini, sıradaki adımı ve takip tarihini girin || The deadline ({}) has passed: enter the reason, the next step and the follow-up date
Termin geçti: sıradaki adımı ve takip tarihini girin || The deadline has passed: enter the next step and the follow-up date
Plan başlangıcı {} idi: geç başlamanın nedenini girin. || The planned start was {}: enter the reason for the late start.
Plan başlangıcı geçti: ilerleme girince iş başlar, geç başlamanın nedenini girin. || The planned start has passed: entering progress starts the task, enter the reason for the late start.
kayıtlı || recorded
Nedenin açıklamasını yazın || Write what happened
Önceki iş uzadı, ertesi gün başlanabildi || The previous job ran long, work could start the next day
Sorumlu || Owner
Personel || Staff
Notlar || Notes
Devam ediyor || In progress
Devam eden || Ongoing
Takvim || Calendar
Birimler || Units
Geciken || Overdue
Gecikti || Overdue
Biten || Finished
Makine || Machine
Bana atananlar || Assigned to me
Bilinmeyen liste || Unknown list
Bilinmeyen rapor || Unknown report
Birim raporu || Unit report
Personel raporu || Staff report
Boyut || Size
Destek veren || Supporter
Destek vermeniz istendi || You were asked to support
Dosya || File
Dosyalar || Files
Dosya eklendi || File attached
Dosya eklendi: {} || File attached: {}
Dosya yok. || No files.
Ekleyen || Added by
Eksiksizlik || Completeness
Eski || Old
Filtreleri temizle || Clear filters
Gecikme || Delay
Gecikme: {} || Delay: {}
Geri || Back
Gizle || Hide
HATA || ERROR
Kaydeden || Saved by
Kopya: {} || Copy: {}
Ne gerekiyor || What is needed
Not eklendi || Note added
Onay bekleyen: {} || Waiting for approval: {}
Onay: {} || Approval: {}
Onaylayan || Approved by
Ortalama sapma || Average variance
Toplam gecikme || Total delay
Tamamlanma || Completion
Plan: {} || Plan: {}
Raporu {} olarak kaydet || Save the report as {}
Tabloyu kopyala ({}) || Copy table ({})
Tekrar dene || Try again
Veri kalitesi: {} || Data quality: {}
Takip tarihi ({}) || Follow-up date ({})
Termin ({}) || Deadline ({})
yok || none
Ay || Month
Termin değişti || Deadline changed
İş başkasına devredildi || Task handed over to someone else
Termin ({}) geçmiş: yeniden açılan iş için yeni termin girin || The deadline ({}) has passed: enter a new deadline for the reopened task
İş tamamlandı; talep geçersiz || Task completed; the request no longer applies
Termin geçmiş: yeniden yapılacak iş için yeni termin seçin. || The deadline has passed: pick a new deadline for the rework.
Sorumluya bildirilir. || The owner is notified.
İşi yapan kişi. || The person who does the work.
Panelim'i açın: 'Yapmanız gerekenler' size bugün ne yapacağınızı söyler. || Open My panel: 'Your to-do' tells you what to do today.
Yeni işinizi açıp okuyun; başladığınızda 'Başlat' deyin. || Open and read your new task; press 'Start' when you begin.
İş ilerledikçe 'Güncelle' ile yüzdeyi, sıradaki adımı ve takip tarihini girin. || As the work goes on, use 'Update' to enter the percentage, the next step and the follow-up date.
Bitince 'Tamamlandı' deyin: gerçek bitiş tarihi ve ne yaptığınızı yazın. || When finished, press 'Completed': enter the actual end date and what you did.
İşi planlayan, atayan ve onaylayan kişi. || The person who plans, assigns and approves the work.
Panelim'de 'Yapmanız gerekenler' ve 'Kararımı bekleyenler'e bakın: onaylar ve talepler. || On My panel, check 'Your to-do' and 'Waiting for my decision': approvals and requests.
'Yeni iş' ile işi açın: sorumlu, öncelik, plan başlangıcı ve termin; kapanış onayınıza gelsin mi seçin. || Open the task with 'New task': owner, priority, planned start and deadline; choose whether closing needs your approval.
'Atadığım işler'de sorumlunun işi görüp görmediğini izleyin. || In 'Tasks I assigned', see whether the owner has seen the task.
Tamamlanan işi kontrol edin: onaylayın ya da nedenini yazarak geri gönderin. || Check the completed task: approve it, or return it with the reason.
Haftada bir Yönetim paneli ve Raporlar'a bakın: gecikmeler, nedenleri, iş yükü. || Once a week, look at the Management dashboard and Reports: delays, their reasons, workload.
Bütün birimleri izleyen kişi. || The person who follows every unit.
Yönetim paneli ile açılır: açık, geciken, yaklaşan işler ve önceki dönemle farkı. || Opens on the Management dashboard: open, overdue and upcoming tasks and the change from the previous period.
Gecikme nedenleri (Pareto) raporuyla en sık nedeni görün. || See the most frequent reason in the delay reasons (Pareto) report.
Risk ve aksiyon sayfasında kritik riskleri ve bekleyen kararları izleyin. || Follow the critical risks and pending decisions on the Risks and actions page.
Raporları Excel, CSV veya PDF olarak alın; bir sürümü kaydedip sonra karşılaştırın. || Download reports as Excel, CSV or PDF; save a version and compare it later.
Programı kuran ve ayakta tutan kişi. || The person who sets up the program and keeps it running.
Birimler: birimleri açın ve her birime bir birim yöneticisi seçin. || Units: create the units and choose a unit manager for each.
Kullanıcılar: yöneticileri ve personeli ekleyin, birimini ve rolünü seçin. || Users: add the managers and staff, choose their unit and role.
Listeler: kategoriler, hatlar / bölgeler ve makineler. || Lists: categories, lines / areas and machines.
Panelim'deki kurulum maddeleri bitince program kullanıma hazırdır. || When the setup items on My panel are done, the program is ready to use.
Personelin önerdiği iş; birim yöneticisi planı onaylayınca planlanır. || A task a staff member proposed; it becomes planned when the unit manager approves the plan.
İş açıldı, sorumlusu belli, ilk termin sabitlendi. || The task is open, its owner is set, the first deadline is fixed.
Sorumlu: Başlat || Owner: Start
İş yapılıyor; sorumlu ilerlemeyi, sıradaki adımı ve takip tarihini girer. || The work is being done; the owner enters the progress, the next step and the follow-up date.
Sorumlu: Güncelle, Tamamlandı || Owner: Update, Completed
Yönetici kararıyla durduruldu; nedeni yazılıdır. || Stopped by a manager's decision; the reason is written down.
Birim yöneticisi: Devam ettir || Unit manager: Resume
Sorumlu bitirdi; kapanış onayı istenmişse yöneticiye gider. || The owner finished; if closing approval was asked for, it goes to the manager.
Birim yöneticisi: Onayla / Geri gönder || Unit manager: Approve / Return
İş kapandı, raporlara ve arşive geçti. Gerekirse nedeniyle yeniden açılır. || The task is closed and in the reports and archive. It can be reopened with a reason.
İş silinmez, nedeni yazılarak iptal edilir. Gerekirse yeniden açılır. || A task is never deleted; it is cancelled with a reason. It can be reopened.
İş açmak || Open a task
öneri || proposal
Sorumlu atamak, planı ve termini değiştirmek || Assign the owner, change the plan and the deadline
Başlatmak, güncellemek, bekletmek, tamamlamak || Start, update, put on hold, complete
kendi işi || own tasks
Gecikme nedeni girmek, talep açmak || Enter a delay reason, make a request
Onaylamak, geri göndermek, askıya almak, iptal etmek, yeniden açmak || Approve, return, suspend, cancel, reopen
Birimler, kullanıcılar, ayarlar, yedekleme || Units, users, settings, backup
Plan başlangıcından sonra 'Başlat' denince || When 'Start' is pressed after the planned start
Neden kodu ve açıklama || Reason code and explanation
Takip tarihi geçmiş işte bir sonraki güncellemede || At the next update of a task whose follow-up date passed
Termin geçti || Deadline passed
Termini geçmiş işte bir sonraki güncellemede || At the next update of a task whose deadline passed
Neden, sıradaki adım ve yeni takip tarihi || Reason, next step and new follow-up date
İlk terminden sonra 'Tamamlandı' denince || When 'Completed' is pressed after the first deadline
Gecikme nedeni (önceden girilmediyse) || Delay reason (if not entered before)
Askıya alma, iptal, geri gönderme, yeniden açma || Suspending, cancelling, returning, reopening
Yazılı neden || A written reason
İş atanınca sabitlenen bitiş tarihi. Hiç değişmez; zamanında bitirme oranı buna göre hesaplanır. || The end date fixed when the task is assigned. It never changes; the on-time rate is computed from it.
Nedeni yazılarak değiştirilmiş termin. Gecikme buna göre de gösterilir. || A deadline changed with a written reason. Delays are also shown against it.
Sıradaki adımın hedef tarihi; işin ara hedefidir. Geçerse nedeni sorulur. || The target date of the next step: the task's intermediate target. If it passes, the reason is asked for.
Bütün süreler ve gecikmeler çalışma günüyle sayılır (Ayarlar → İş kuralları); aynı gün 0'dır. || Every duration and delay is counted in work days (Settings → Task rules); the same day is 0.
Beklemede / Askıda || On hold / Suspended
Beklemede: işi yapan engel bildirdi. Askıda: yönetici durdurdu. İkisinde de ilk termin değişmez. || On hold: the person doing the work reported an obstacle. Suspended: a manager stopped it. The first deadline changes in neither.
İşe yardım eden kişi: işi görür, not ve dosya ekler; iş sorumlusunda kalır. || A person who helps with the task: sees it, adds notes and files; the task stays its owner's.
Kalıcı / geçici çözüm || Permanent / temporary solution
Kapanışta seçilir; geçici çözümle kapanan işler kapanış kalitesi raporunda görünür. || Chosen at closing; tasks closed with a temporary solution appear in the closing quality report.
Mühür || Seal
Geçmiş, notlar ve denetim kaydı değiştirilemez; değiştirilmeye çalışılırsa bütünlük kontrolü bunu gösterir. || The history, notes and audit log cannot be changed; if anyone tries, the integrity check shows it.
İşi yanlışlıkla tamamlandı yaptım. || I marked a task completed by mistake.
Onay bekliyorsa yöneticinize geri göndermesini, onaylandıysa yeniden açmasını söyleyin; ikisi de geçmişe nedeniyle yazılır. || If it is waiting for approval, ask your manager to return it; if it was approved, ask them to reopen it. Both are written to the history with the reason.
Termin yetişmeyecek, ne yapayım? || The deadline cannot be met. What should I do?
İşte 'Talep' → Termin değişikliği açın, yeni tarihi ve nedenini yazın; yöneticiniz karar verir. İlk termin değişmez. || In the task, open 'Request' → Deadline change, enter the new date and the reason; your manager decides. The first deadline does not change.
Neden bir işi silemiyorum? || Why can't I delete a task?
İşler silinmez ki geçmiş kaybolmasın. Gereksiz işi yöneticiniz nedeniyle iptal eder. || Tasks are never deleted so the history is never lost. Your manager cancels an unneeded task with a reason.
Evet: web adresini tarayıcıda açın. Sistem yöneticisi web erişiminizi açmış olmalıdır. || Yes: open the web address in a browser. The system administrator must have given you web access.
Panelim'deki bildirimler her zaman gelir. E-posta için adresiniz kayıtlı ve e-posta ayarlanmış olmalı; web'de 'Masaüstü bildirimlerini aç' deyin. || Notifications on My panel always arrive. For email, your address must be saved and email set up; on the web, press 'Turn on desktop notifications'.
Yapmanız gerekenler || Your to-do
En üstteki liste sizi bekleyenleri önce yapılacak sırayla, her biri için ne yapacağınızı tek cümleyle gösterir: gecikme nedeni, takip tarihi, onaylar, talepler, aksiyonlar; sistem yöneticisine kurulum eksikleri (birim yöneticisi, tatiller, yedek, e-posta). Satıra tıklayınca ilgili sayfa açılır. Liste boşsa sizi bekleyen bir şey yoktur. || The list at the top shows what waits for you in the order to do it, each with one sentence on what to do: delay reasons, follow-up dates, approvals, requests, actions; for the system administrator also what the setup still needs (unit managers, holidays, backup, email). Click a row to open its page. An empty list means nothing waits for you.
'Kararımı bekleyenler' plan onayı, kapanış onayı ve talepleri; 'Atadığım işler' başkasına verdiğiniz açık işleri ve kişinin işi görüp görmediğini gösterir. Kendine ait işi olmayan yöneticide kişisel kartlar ve grafikler gösterilmez, kararlar öne çıkar. || 'Waiting for my decision' shows plan approvals, closing approvals and requests; 'Tasks I assigned' shows the open tasks you gave to others and whether the person has seen them. A manager with no tasks of their own sees no personal tiles and charts: the decisions come first.
Süzgeçler || Filters
Dönem (bu hafta, bu ay, son 3 ay…), sorumlu, makine ve kategori seçin; bütün kartlar ve grafikler buna göre hesaplanır. || Choose the period (this week, this month, last 3 months…), owner, machine and category; every tile and chart is computed for it.
Açık işler, tamamlanan, geciken, yaklaşan terminler, karar bekleyenler ve gecikme nedeni eksik işler; altında önceki dönemle farkı. Karta tıklayınca o işlerin listesi açılır. || Open tasks, completed, overdue, upcoming deadlines, waiting for a decision and tasks missing a delay reason, with the change from the previous period below. Click a tile to open the list of those tasks.
Haftalık faaliyet (açılan, biten, hafta sonunda açık iş), personel / birim / hat / makineye göre iş yükü, açık yüksek ve kritik işlerin zaman çizelgesi, dönem performansı ve veri kalitesi. || Weekly activity (opened, finished, open at week end), workload per person / unit / line / machine, a timeline of the open high and critical tasks, period performance and data quality.
Yönetici: 'Yeni iş' — tanım, birim, sorumlu, öncelik (düşük / normal / yüksek / kritik), hat, makine, kategori, plan başlangıcı ve termin; 'Tamamlanınca onayıma gelsin' kutusuyla kapanış onayını seçer. İş hemen planlanır, sorumluya bildirim gider. Personel: 'İş öner' — plan ve kapanış birim yöneticisinin onayına gider. || Manager: 'New task' — description, unit, owner, priority (low / normal / high / critical), line, machine, category, planned start and deadline; the 'Send it to me for approval when completed' box chooses closing approval. The task is planned at once and the owner is notified. Staff: 'Propose task' — the plan and the closing go to the unit manager for approval.
İşi kim yürütür || Who does the work
İşi yalnız sorumlusu başlatır, günceller, bekletir, gecikme bildirir, talep açar ve tamamlar. Yönetici planlar, atar, askıya alır, karar verir, onaylar, geri gönderir, iptal eder ve yeniden açar. || Only the owner starts, updates, holds, reports a delay, makes a request and completes a task. A manager plans, assigns, suspends, decides, approves, returns, cancels and reopens.
Termini geçen işinize nedenini, sıradaki adımı ve takip tarihini girin. || Enter the reason, the next step and the follow-up date for your overdue task.
İşi açıp 'Güncelle' ile sıradaki adımı ve yeni takip tarihini girin. || Open the task and use 'Update' to enter the next step and a new follow-up date.
Geri gönderilen iş || Returned task
Yöneticinin notuna göre eksiği tamamlayıp işi yeniden 'Tamamlandı' yapın. || Finish what is missing according to the manager's note and mark the task 'Completed' again.
Başlaması gereken iş || Task to start
Plan başlangıcı geldi: işe başladıysanız 'Başlat' deyin. || The planned start has come: if you have started, press 'Start'.
Termini bugün || Due today
Bugün bitirin ya da durumunu güncelleyin. || Finish it today or update its status.
Yeni atanan iş || Newly assigned task
Size verilen işi açıp inceleyin; açtığınızda yöneticiniz gördüğünüzü bilir. || Open and review the task given to you; when you open it, your manager knows you have seen it.
Aksiyonu yapıp 'Yapıldı' deyin (Risk ve aksiyon sayfası). || Do the action and press 'Done' (Risks and actions page).
Plan onayı bekleyen öneri || Proposal waiting for plan approval
Personelin önerdiği işi inceleyip planını onaylayın ya da reddedin. || Review the task a staff member proposed and approve or reject its plan.
Kapanış onayı bekleyen iş || Task waiting for closing approval
Tamamlanan işi kontrol edip onaylayın ya da nedenini yazarak geri gönderin. || Check the completed task and approve it, or return it with the reason.
Termin, devir, destek, parça… taleplerine onay ya da ret verin. || Approve or reject the deadline, handover, support, part… requests.
Termini geçmiş ve nedeni girilmemiş işleri sorumlusundan isteyin. || Ask the owners of overdue tasks without a reason to enter it.
Sorumlusu olmayan iş || Task without an owner
Açık işlere sorumlu atayın; sorumlusuz iş takip edilemez. || Assign owners to open tasks; a task without an owner cannot be followed.
Doğrulanacak aksiyon || Action to verify
'Yapıldı' denen aksiyonları kontrol edip doğrulayın. || Check and verify the actions marked 'Done'.
Gecikmiş yönetim kararı || Overdue management decision
Hedef tarihi geçen kararları kaydedin (Risk ve aksiyon sayfası). || Record the decisions past their target date (Risks and actions page).
Birim tanımlı değil || No units defined
Önce birimleri açın (Mekanik, Elektrik…); işler birimlere bağlanır. || Create the units first (Mechanical, Electrical…); tasks belong to units.
Her birime bir birim yöneticisi seçin: iş açar, atar ve onaylar. || Choose a unit manager for each unit: they open, assign and approve tasks.
Kullanıcı yok || No users
Birim yöneticilerini ve personeli ekleyin; her kullanıcıya birimini seçin. || Add the unit managers and staff; choose each user's unit.
Birimi seçilmemiş kullanıcı || User without a unit
Personel ve birim yöneticilerine birimini seçin; görecekleri işler buna göre belirlenir. || Choose the unit of staff and unit managers; it decides which tasks they see.
Tatiller girilmemiş || Holidays not entered
Bu yılın resmî tatillerini girin; gecikme ve süreler iş günüyle sayılır. || Enter this year's public holidays; delays and durations are counted in work days.
Veritabanının yedeğini alın ve yedeğin başka bir diske de kopyalandığını kontrol edin. || Back up the database and check that the backup is also copied to another disk.
E-posta ayarlanmamış || Email not set up
İsterseniz e-posta sunucusunu girin: atama, gecikme ve onay bildirimleri e-postayla da gider. || If you like, enter the email server: assignment, delay and approval notifications are then also sent by email.
İşlerin planlanması, sorumlusuna atanması, zamanında bitirilmesi ve yönetim tarafından anlık izlenmesi için kısa rehber. || A short guide to planning tasks, assigning them to their owners, finishing them on time and following them as management.
Kılavuzda ara… (örn. termin, onay, yedek) || Search the guide… (e.g. deadline, approval, backup)
Yazdır / PDF || Print / PDF
İçindekiler || Contents
Önceki || Previous
Sonraki || Next
Tarayıcıda aç / yazdır || Open in the browser / print
Bölüm ara… || Search sections…
Bölüm bulunamadı || No section found
{} bölüm · {} ekran görüntüsü || {} chapters · {} screenshots
Programı açtığınızda Panelim gelir. En üstteki Yapmanız gerekenler listesi, sizi bekleyenleri önce yapılacak sırayla gösterir; satıra tıklamanız yeter. || The program opens on My panel. The 'Your to-do' list at the top shows what waits for you in the order to do it; just click a row.
İpucu: Ctrl+K ile her yerden iş, kişi, birim ve sayfa arayabilirsiniz. Her sayfadaki ⓘ düğmesi o sayfanın kısa yardımını açar. || Tip: Ctrl+K searches tasks, people, units and pages from anywhere. The ⓘ button on every page opens that page's short help.
Rolünüze göre ilk adımlar || First steps for your role
Rolünüzü bulun ve sırayla yapın. || Find your role and follow the steps in order.
Bir işin yolculuğu || The life of a task
Her işin bir durumu vardır; durumu yalnız yetkili kişi, düğmesine basarak değiştirir. || Every task has a state; only the person allowed to changes it, with its button.
İşi yapan kişi işin alanlarını doldurur; yönetici planlar, karar verir ve onaylar. || The person doing the work fills in the work; the manager plans, decides and approves.
Her kaymanın bir nedeni olur ve o anda sorulur; nedenler raporlarda Pareto olarak görünür. || Every slip has a reason, asked for at that moment; the reasons appear in the reports as a Pareto.
İlk termin hiçbir zaman değişmez: termin revize edilse de zamanında bitirme oranı ilk termine göre hesaplanır. || The first deadline never changes: even when the deadline is revised, the on-time rate is computed from the first one.
Sözlük || Glossary
Her sayfanın ne işe yaradığı ve nasıl kullanıldığı. Size açık olmayan sayfalar menünüzde görünmez. || What each page is for and how to use it. Pages not open to you do not appear in your menu.
Sık sorulanlar || Frequently asked questions
Sizi bekleyen işler, önce yapılacaklar üstte · satıra tıklayınca ilgili sayfa açılır || What waits for you, the first things first · click a row to open its page
Şu an sizi bekleyen bir şey yok. ✓ || Nothing is waiting for you right now. ✓
{} gecikmiş || {} late
Ne || What
Başlarken || Getting started
Sayfa sayfa || Page by page
Kim ne yapar || Who does what
Gecikme ve nedenleri || Delays and their reasons
Yan durumlar: || Side states:
Ne demek || What it means
Kim ilerletir || Who moves it on
Ne oldu || What happened
Ne zaman sorulur || When it is asked
Ne girilir || What is entered
Ekipte nedeni eksik gecikme || Team delays without a reason
Termin geçti (0 iş günü) || Past deadline (0 working days)
İş ekleri: {} mevcut · {} yedekten kopyalanacak · {} eksik || Attachments: {} available · {} to copy from backup · {} missing
Eksik ekler açılamayacak. Yedeğin files klasörünü getirebilir veya bu ekler olmadan devam edebilirsiniz. || Missing attachments cannot be opened. Bring the backup's files folder or continue without those attachments.
Onay için geçerli bir bitiş tarihi gerekiyor || A valid finish date is required for approval
Termin başlangıçtan önce olamaz || The deadline cannot precede the start date
Durum tanınmadı: {} || Unknown status: {}
Eksik eklerle geri yükle || Restore with missing attachments
Aktarmak için başlangıçtan önceki terminleri düzeltin. || To import, correct deadlines earlier than their start dates.
Birim ve sorumlu eşleştirmeleri || Unit and owner mapping
Ek dosyası klasör dışında || Attachment is outside the files folder
Yedekte geçersiz ek dosya adı var || The backup contains an invalid attachment filename
Bazı iş ekleri eksik. Yedeğin yanındaki files klasörünü kontrol edin. || Some task attachments are missing. Check the files folder beside the backup.
Ek dosyasının boyutu beklenenden farklı || The attachment size does not match the recorded size
Excel aktarımı · Beklemede || Excel import · On hold
Excel aktarımı · Askıda || Excel import · Suspended
Termin: {} || Deadline: {}
{} iş günü gecikti (plan {}) || {} working days overdue (planned {})
Dosya boş oluşturuldu || The output file is empty
Yazdırma tamamlanamadı || Printing could not be completed
PDF oluşturulamadı || The PDF could not be created
Yedek eski || Backup is old
Mühendis || Engineer
Mühendis sorumlulukları || Engineer responsibilities
Mühendis sorumluluğu || Engineer responsibility
Sorumlu mühendis || Responsible engineer
Mühendisin birimi || Engineer’s unit
Mühendis seçin || Select an engineer
Hat seçin || Select a line
Atanmış hat yok || No assigned lines
Hat geneli / makine seçilmedi || Whole line / no machine selected
Hat geneli || Whole line
Sorumluluk ata || Assign responsibility
Atamayı kaldır || Remove assignment
Önce bir atama seçin || Select an assignment first
Sorumluluklar güncellendi || Responsibilities updated
Aktif bir mühendis seçin || Select an active engineer
Sorumlu mühendis seçin || Select the responsible engineer
Bu hat mühendisin sorumluluk alanında değil || This line is outside the engineer’s assigned area
Makine seçilen mühendis ve hatta atanmamış || The machine is not assigned to this engineer on this line
Hat ve makineler mühendisin sorumluluklarından gelir. Hat genelindeki işler için makineyi boş bırakın. || The lines and machines come from the engineer’s assignments. Leave the machine empty for line-wide tasks.
Bir hat seçin. Mühendis belirli makinelerde çalışıyorsa her makineyi ayrı atayın. || Select a line. Assign each machine the engineer works on individually.
Kayıt düzeltmesinin nedeni (zorunlu) || Reason for correcting the record (required)
Kayıt düzeltmesinin nedenini yazın || Enter the reason for correcting the record
Kayıt düzeltmesi || Record correction
Sorumlu mühendisler || Responsible engineers
Sorumlu mühendis eşleştirmeleri || Map responsible engineers
Sorumlusu boş satırlar || Rows without an owner
Her sorumlu kodunu bir mühendisle eşleyin. Birim mühendisten, hat ve makine dosyadan alınır. || Map each owner code to an engineer. The engineer determines the unit. The file supplies the line and machine.
Kullanıcıları ve mühendis sorumluluklarını yönetir. Hatalı iş kayıtlarını geçmişi koruyarak düzeltir. || Manages users and engineer assignments. Corrects task records while preserving their history.
İşi sorumlu mühendise atar, ilerlemeyi takip eder ve kapanışı onaylar. || Assigns tasks to engineers, monitors progress and approves closure.
Sorumlu olduğu hat ve makinelerde iş önerir, kendisine atanan işleri yürütür ve tamamlandığını bildirir. || Proposes work on assigned lines and machines, carries out assigned tasks and reports completion.
Sorumluluk atamasını yalnız admin değiştirebilir || Only an admin can change responsibility assignments
Listelerden geçerli bir hat ve makine seçin || Select a valid line and machine from the lists
Geçerli bir atama işlemi seçin || Select a valid assignment action
Hesaplar ve sorumluluklar || Accounts and responsibilities
Ayrılan kullanıcının hesabını pasife alın. Mühendisin hat ve makinelerini Mühendis sorumlulukları bölümünde atayın. || Deactivate the account when someone leaves. Assign lines and machines under Engineer responsibilities.
Yönetici sorumlu mühendisi seçer. Birimi otomatik gelir. Hat ve makine seçenekleri mühendisin atamalarına göre gösterilir. Mühendisin önerdiği iş yöneticinin plan onayına gider. || The manager selects the engineer. Their unit appears automatically. The available lines and machines come from the engineer’s assignments. The manager approves work proposed by an engineer.
Yönetici (Admin) || Administrator
Müdür || Manager
Ekip Lideri || Team Lead
Sorumlu ekip lideri || Responsible team lead
Ekip liderinin birimi || Team lead’s unit
Ekip lideri seçin || Select a team lead
Ekip lideri sorumlulukları || Team lead responsibilities
Hat ve makine ata || Assign lines and machines
Hat genelindeki işler için makineyi boş bırakın. || Leave the machine empty for line-wide work.
Bu ekip lideri için hat bulunamadı. Birimler ekranındaki hat bağlantılarını kontrol edin. || No lines are available for this team lead. Check the line links on the Units page.
Aktif bir ekip lideri seçin || Select an active team lead
Sorumlu ekip lideri seçin || Select the responsible team lead
Bu hat ekip liderinin sorumluluk alanında değil || This line is outside the team lead’s assigned area
Makine seçilen ekip liderine bu hatta atanmamış || This machine is not assigned to the team lead on this line
Bir hat seçin. Ekip lideri belirli makinelerde çalışıyorsa her makineyi ayrı atayın. || Select a line. Assign each machine the team lead works on individually.
Hat ve makineler ekip liderinin sorumluluklarından gelir. Hat genelindeki işler için makineyi boş bırakın. || The lines and machines come from the team lead’s assignments. Leave the machine empty for line-wide tasks.
Sorumlu ekip lideriler || Responsible team leads
Sorumlu ekip lideri eşleştirmeleri || Map responsible team leads
Her sorumlu kodunu bir ekip lideriyle eşleyin. Birim ekip liderinden, hat ve makine dosyadan alınır. || Map each owner code to an team lead. The team lead determines the unit. The file supplies the line and machine.
Kullanıcıları ve ekip lideri sorumluluklarını yönetir. Hatalı iş kayıtlarını geçmişi koruyarak düzeltir. || Manages users and team lead assignments. Corrects task records while preserving their history.
İşi sorumlu ekip liderine atar, ilerlemeyi takip eder ve kapanışı onaylar. || Assigns tasks to team leads, monitors progress and approves closure.
Ayrılan kullanıcının hesabını pasife alın. Ekip liderinin hat ve makinelerini Ekip lideri sorumlulukları bölümünde atayın. || Deactivate the account when someone leaves. Assign lines and machines under Team lead responsibilities.
Yönetici sorumlu ekip liderini seçer. Birimi otomatik gelir. Hat ve makine seçenekleri ekip liderinin atamalarına göre gösterilir. Ekip liderinin önerdiği iş yöneticinin plan onayına gider. || The manager selects the team lead. Their unit appears automatically. The available lines and machines come from the team lead’s assignments. The manager approves work proposed by an team lead.
Bu hatta kayıtlı makine yok || No machines recorded on this line
Personel çalışma günleri || Staff working days
Üretim 7 gün sürer. Aşağıdaki takvim çalışanların iş süreleri ve gecikmeleri içindir. || Production runs seven days a week. This calendar applies to staff work durations and delays.
Atadığım geciken işler || Overdue tasks I assigned
Okunmamış bildirimler || Unread notifications
Tüm dönemler || All periods
Rapor ayrıntısı || Report details
Yerel yayın adı || Local hostname
Yerel adı uygula || Apply local hostname
Yerel DNS kaydı bu bilgisayara yönlendirilmelidir. Ad değişirse cihazlarda sertifikayı yeniden yüklemek gerekebilir. || Point the local DNS record to this computer. Devices may need to reinstall the certificate after a hostname change.
Yerel ad .internal veya .home.arpa ile bitmeli (ör. operix.internal). || The local hostname must end in .internal or .home.arpa (e.g. operix.internal).
örn. operix.internal || e.g. operix.internal
Bu bölüm nasıl kullanılır? || How do I use this section?
İşi etkileyebilecek bir olay için Risk ekle seçeneğini kullanın. Seviye, seçtiğiniz olasılık ve etkiden hesaplanır. || Use Add risk to record a potential event that could affect the task. The level is calculated from probability and impact.
Önlem, olayın olasılığını veya etkisini azaltmak içindir. B planı, olay gerçekleşirse ne yapılacağını belirtir. Takip tarihi, riski yeniden değerlendireceğiniz gündür. || Prevention reduces the probability or impact. Plan B describes what to do if the event happens. The follow-up date is when to review the risk.
Yapılacak somut işi, sorumlusunu ve terminini kaydedin. Aksiyonu isterseniz bir riske bağlayabilirsiniz. || Record the action, its owner and its deadline. You can link it to a risk.
İş tamamlanınca Yapıldı ile bildirin. Müdür veya Yönetici (Admin), sonucu kontrol edip Doğrula ile kaydeder. İptal için gerekçe gerekir. || Use Done to report completion. The manager or administrator checks the result and records it with Verify. Cancellation requires a reason.
Yönetim kararı gerektiren bir konu için Karar talebi açın. Beklenen kararı yazın, gerekiyorsa yetkiliyi ve hedef tarihi belirtin. || Open a decision request for matters that need management approval. State what must be decided and, if needed, add the authority and target date.
Müdür veya Yönetici (Admin), seçili talebe verilen yanıtı Kararı kaydet ile iş geçmişine işler. || The manager or administrator records the response to the selected request in the task history using Record decision.
Bu iş başka bir işe bağlıysa öncül işi ve bağlantı türünü seçin. Örneğin Bitiş → başlangıç, öncül iş tamamlanınca bu işin başlayabileceğini ifade eder. || If this task depends on another task, select its predecessor and the relationship. Finish to start means this task can start after the predecessor is complete.
Gecikme alanı iki iş arasındaki zaman farkını iş günü olarak gösterir. Bağlantıyı işin yönetim yetkisine sahip kişi düzenler. || Lag is the offset between the tasks in workdays. A person who manages the task can edit the link.
Yeni neden || New reason
Gecikme nedenini düzelt || Edit delay reason
Gecikme nedenleri güncellendi || Delay reasons updated
Pasif nedenler önceki kayıtlarda görünür. Yeni kayıtlarda etkin nedenler seçilir. || Inactive reasons remain visible in earlier records. New records use active reasons.
Gecikme nedenlerini yalnız Yönetici (Admin) düzenleyebilir || Only administrators can edit delay reasons
Yeni gecikme nedeni kodu kalmadı || No delay reason codes are available
Gecikme nedeni bulunamadı || Delay reason not found
Gecikme nedeni 3 ile 100 karakter arasında olmalı || A delay reason must have 3 to 100 characters
Bu gecikme nedeni zaten listede || This delay reason is already in the list
Gecikme nedenini yazın || Enter the delay reason
G16, Excel aktarımında kullanıldığı için etkin kalır || G16 stays active because it is used by Excel import
Geçmişte ara… || Search history…
Önce || Before
Sonra || After
Planlanan süreye göre fark || Difference from planned duration
Gecikme nedeni ve aksiyonu bekleniyor. || The delay reason and action are pending.
revizyon || revision(s)
Hücreyi kopyala || Copy cell
Tümünü seç || Select all
Temizle || Clear
Tamam || OK
Sıfırlanacak kullanıcı adını girin || Enter the username to reset
Sıfırlanacak kullanıcı bulunamadı || User to reset was not found
Güvenli yerel oturum || Secure local session
Parolamı unuttum? || Forgot password?
Parola kurtarma || Password recovery
Yönetici onayıyla geçici parola oluşturun; ilk girişte yeni parolanızı belirlersiniz || Create a temporary password with administrator approval; you will set a new password at next sign-in
Yönetici onayı ile parola sıfırla || Reset password with administrator approval
Parolası sıfırlanacak kullanıcı adı || Username to reset
Yönetici kullanıcı adı || Administrator username
Yönetici parolası || Administrator password
En az 8 karakter, harf + rakam || At least 8 characters, letters + digits
Güçlü geçici parola üret || Generate a strong temporary password
Geçici parolayı kopyala || Copy temporary password
Yönetici kullanıcı || Administrator user
Hesap kilitliyse kilit de açılır. Geçici parolayı kullanıcıya güvenli yoldan iletin. || If the account is locked, it will also be unlocked. Share the temporary password with the user securely.
Parolayı sıfırla || Reset password
Parola sıfırlandı || Password reset
{} kullanıcısı için geçici parola tanımlandı. || A temporary password was set for {}.
Kullanıcı bir sonraki girişte kendi parolasını belirleyecektir. || The user will choose their own password on next sign-in.
Hesap güvenliğiniz için güçlü bir parola seçin || Choose a strong password for your account security
Kullanıcı bilgileri, rol, birim ve açık sayfalar || User details, role, unit and enabled pages
Yeni kullanıcı hesabı ve erişim yetkileri || New user account and access permissions
Hesap bilgileri || Account details
Bulgu yok, kayıtlar eksiksiz. || No findings, records are complete.
Geciken iş yok. || No overdue tasks.
Birimlerin açık iş yükünü, ilk termin başarısını ve toplam gecikmesini karşılaştırır. Gecikmesi yüksek birimlerdeki işleri görmek için İşler sayfasına geçebilirsiniz. || Compares each unit's open workload, first-deadline success and total delay. Open the Tasks page to review units with high delays.
İşleri aç || Open tasks
Hat ve bölgelere göre iş yoğunluğunu ve ortalama tamamlama sürelerini özetler. Sık iş biriken hatları takvimde görerek planı dengeleyebilirsiniz. || Summarizes task volume and average completion time by line and area. Open the calendar to balance busy lines.
Takvimi aç || Open calendar
En fazla bakım/arıza işi üreten makine ve ekipmanları sıralar. Tekrarlayan arızaları incelemek için Gecikme nedenleri raporuna geçin. || Lists machines and equipment generating the most maintenance and breakdown tasks. Switch to Delay reasons to investigate recurring issues.
Personele göre mevcut iş yükünü gösterir (performans puanı değildir). Aşırı yüklenen kişilerin işlerini yeniden dengelemek için İşler sayfasını açın. || Shows current workload per person (not a performance score). Open Tasks to rebalance overloaded owners.
İş kategorilerine göre dağılımı ve gerçekleşen süreleri karşılaştırır. Plan/gerçek sapması yüksek kategorileri incelemek için Plan / gerçek süre raporuna geçin. || Compares task distribution and actual durations by category. Switch to Plan vs actual duration to review categories with high variance.
Biten işlerde planlanan süre ile gerçekleşen süre arasındaki sapmayı gösterir. Satıra çift tıklayarak ilgili iş kartını ve zaman çizelgesini açabilirsiniz. || Shows the variance between planned and actual duration on finished tasks. Double-click a row to open its task card and timeline.
Gecikmelere geç || Go to delays
Geciken işleri, gecikme nedenini, kaynağını ve alınan aksiyonları listeler. Nedeni eksik satırlara çift tıklayıp gecikme bilgisini tamamlayın. || Lists overdue tasks with their delay reason, source and actions. Double-click rows missing a reason to complete the delay details.
Geciken işler || Overdue tasks
En sık tekrarlanan gecikme nedenlerini kümülatif yüzdeyle sıralar. İlk birkaç nedene odaklanarak toplam gecikmenin büyük bölümünü azaltabilirsiniz. || Ranks the most frequent delay reasons with cumulative percentages. Addressing the top reasons eliminates most total delay.
Gecikmeler raporu || Delays report
Planlanan tarihte başlayamayan işleri ve kaçan takip hedeflerini gösterir. Takvimden plan tarihlerini gözden geçirip güncelleyebilirsiniz. || Shows tasks that started late and missed follow-up targets. Review and adjust planned dates on the calendar.
İşlerin hangi aşamada beklediğini ve haftalık gelen/biten dengesini gösterir. Bekleme süresi uzayan aşamadaki işleri açarak darboğazı çözün. || Shows where tasks wait and the weekly arrived vs finished balance. Open tasks in slow stages to clear bottlenecks.
Kapanış onayı, geri gönderme ve yeniden açılma oranlarını özetler. Geri dönen işlerin nedenlerini incelemek için satırlara çift tıklayabilirsiniz. || Summarizes closing approvals, returns and reopenings. Double-click rows to inspect why tasks were returned.
Eksik veya çelişkili kayıtları kural bazında listeler. Bir satıra çift tıklayıp ilgili iş kartını açarak eksik bilgiyi hemen düzeltebilirsiniz. || Lists missing or inconsistent records by rule. Double-click any row to open the task card and fix it immediately.
Ayar bölümü || Settings section
Ayarlar bu bilgisayar ve OPERIX veritabanı için yönetilir. || Settings are managed for this computer and the OPERIX database.
Şu an sizi bekleyen bir şey yok. || Nothing is waiting for you right now.
Size atanmış açık iş yok. || You have no open tasks assigned.
Yeni bildirim yok. || No new notifications.
Kararınızı bekleyen bir şey yok. || Nothing is waiting for your decision.
Temizle ({}) || Clear ({})
Seçili filtrelere uyan iş yok — filtreleri temizleyin || No tasks match the selected filters — clear filters
Bu görünümde henüz iş yok || No tasks in this view yet
Plan, sorumlu ve kapsam bilgilerini güncelleyin || Update the plan, owner and scope details
İşi tanımlayın, sorumlu ve termin belirleyin || Describe the task, assign an owner and set the deadline
Kendi iş önerinizi oluşturun; plan yönetici onayına gider || Create your task proposal; the plan goes to the manager for approval
İş tanımı ve kapsam || Task description and scope
Sorumluluk ve plan || Ownership and plan
Süzgeci kaldır || Clear filter
Birim adı ve onay yetkisine sahip yöneticiyi belirleyin || Set the unit name and the manager with approval authority
Birime tıklayınca bağlı hatlar / bölgeler sağda açılır || Click a unit to view its linked lines / areas on the right
Örnek Teknoloji A.Ş. || Sample Technology Inc.
Yeni iş aç / iş öner || Create or propose a new task
Hızlı gezinme ve günlük işlemler || Quick navigation and daily actions
Yedek ilişki bütünlüğü kontrolünden geçemedi || Backup failed foreign-key integrity check
Sıradaki adım || Next step
Yönetici planı onaylayınca iş başlar || The task starts once the manager approves the plan
Sorumlu işi başlatabilir || The owner can start the task
Önce gecikme nedenini bildirin || Record the delay reason first
İlerlemeyi güncelleyin veya tamamlayınca onaya gönderin || Update progress or submit for approval when finished
İlerlemeyi güncelleyin veya tamamlandı olarak kapatın || Update progress or mark completed to close
Engel kalkınca işi devam ettirin || Resume the task once the blocker is cleared
Yönetici kapanış onayı bekleniyor || Waiting for manager closing approval
İş tamamlandı ve kapatıldı || Task completed and closed
İş iptal edildi || Task cancelled
İş numarasını kopyala || Copy task number
Kopyalandı: #{} || Copied: #{}
"""
