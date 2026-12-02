# Copyright (c) 2026 Selim Birincioğlu. MIT License.
# OPERIX — Digital Operations Management Platform. See LICENSE.
# SPDX-License-Identifier: MIT
"""English dictionary — core and service messages. Format: 'Turkish || English' (one entry per line).
Lines containing {} are templates: the value in place of {} is carried over as is (or translated); use {0} {1}…
if the order changes. UI texts: i18n_en_ui.py. To find missing entries: python tools/i18n_extract.py"""

DATA = r"""
Beklenmeyen bir hata oluştu, işlem tamamlanmadı. || An unexpected error occurred; the operation was not completed.
Ayrıntılar: {} || Details: {}
Sürerse Ayarlar → Destek → 'Destek paketi oluştur' ile paketi gönderin. || If it persists, send the pack from Settings → Support → 'Create support pack'.
Yedekler: {} || Backups: {}
Sorun sürerse son sağlam yedeğe dönün. || If the problem persists, restore the last good backup.
Veri koruması işlemi durdurdu, hiçbir şey kaydedilmedi: || Data protection stopped the operation; nothing was saved:
Veritabanı şu an başka bir bilgisayardaki işlem nedeniyle meşgul. || The database is busy with an operation on another computer.
İşleminiz kaydedilmedi; birkaç saniye sonra tekrar deneyin. || Your operation was not saved; try again in a few seconds.
Veritabanı kontrolünde sorun bulundu: || The database check found problems:
Yönetici || Administrator
Operatör || Operator
Denetim kaydı || Audit log
Kullanıcı yönetimi || User management
Ayarlar ve yedekleme || Settings and backup
adet || pcs
metre || m
rulo || roll
kutu || box
takım || set
litre || L
gram || g
paket || pack
çift || pair
Bu veritabanı daha yeni bir uygulama sürümüyle güncellenmiş (şema {}, bu sürüm {}). Uygulamayı güncelleyin. || This database was updated by a newer app version (schema {}, this version {}). Update the app.
Yedekleme yalnızca dosya tabanlı SQLite için destekleniyor || Backup is only supported for file-based SQLite
Dosya bulunamadı || File not found
Geri yükleme yalnızca dosya tabanlı SQLite için destekleniyor || Restore is only supported for file-based SQLite
Seçilen dosya zaten kullanılan veritabanı || The selected file is the database already in use
Yedek kopyası klasörüne ulaşılamıyor: {} || Backup copy folder not reachable: {}
{} kayıtta kopuk bağlantı (yabancı anahtar) || {} records with broken links (foreign key)
Şema modelle uyumsuz, eksik: || Schema does not match the model, missing:
Bu bir SQLite veritabanı dosyası değil || This is not an SQLite database file
Dosya okunamadı: {} || Could not read file: {}
İç içe veritabanı işlemi: açık bir işlem sürerken aynı yerde ikincisi açıldı (kilitlenirdi). Dış işlem bitince çalıştırılmalı. || Nested database transaction: a second one was opened while one was in progress (it would deadlock). Run it after the outer transaction finishes.
{} (tablo) || {} (table)
Veritabanı dosyasında bozulma: || Database file corruption:
Veritabanı korumaları eksik: || Database guards missing:
Yedek dosyası bozuk (bütünlük kontrolü geçmedi) || Backup file is corrupt (integrity check failed)
Yedek daha yeni bir uygulama sürümüne ait (şema {}); önce uygulamayı güncelleyin || The backup belongs to a newer app version (schema {}); update the app first
Programın amacı || Purpose of the program
Temel akış || Basic flow
Raporlar || Reports
Kullanıcılar || Users
Ayarlar || Settings
Başlarken || Getting started
Ne görürüm || What do I see
Kullanım || Usage
Ne işe yarar || What it is for
Roller || Roles
Önemli || Important
Hata || Error
Uyarı || Warning
Bilgi || Info
Aktif || Active
Giriş yaptı || Signed in
Hesap kilitlendi || Account locked
Kullanıcı oluşturdu || Created user
Kullanıcı güncelledi || Updated user
Kullanıcı sildi || Deleted user
Kilit açtı || Unlocked
Parola değişti || Password changed
Parola sıfırladı || Reset password
Ayar değiştirdi || Changed setting
Excel aktardı || Imported Excel
Pasif || Inactive
Kilitli || Locked
Parola bekliyor || Awaiting password
Kullanıcı adı veya parola hatalı || Wrong username or password
Parola en az {} karakter olmalı || Password must be at least {} characters
Parola hem harf hem rakam içermeli || Password must contain both letters and digits
Kullanıcı adı en az 3 karakter olmalı (harf, rakam, . veya _) || Username must be at least 3 characters (letters, digits, . or _)
Geçersiz rol || Invalid role
Bu kullanıcı adı zaten kayıtlı || This username is already registered
Çok fazla hatalı deneme. Hesap {} dk sonra tekrar denenebilir || Too many failed attempts. Try again in {} min
Bu hesap devre dışı. Yöneticinizle görüşün || This account is disabled. Contact your administrator
Mevcut parola hatalı || Current password is wrong
Yeni parola eskisiyle aynı olamaz || The new password cannot be the same as the old one
Kullanıcı bulunamadı || User not found
Kendi hesabınızı pasife alamaz veya yönetici rolünüzü kaldıramazsınız || You cannot deactivate your own account or remove your administrator role
rol {} → {} || role {} → {}
ad değişti || name changed
Kendi hesabınızı silemezsiniz || You cannot delete your own account
Stok || Stock
Hesap || Account
hatalı parola sınırı aşıldı || failed password limit exceeded
Son aktif yönetici devre dışı bırakılamaz, silinemez veya rolü değiştirilemez || The last active administrator cannot be disabled, deleted or have their role changed
aktifleştirildi || activated
pasife alındı || deactivated
ilk girişte parola değiştirmeli || must change password at first sign-in
parola zorunluluğu kaldırıldı || password change requirement removed
değişiklik yok || no change
Onay bekliyor || Awaiting approval
Onaylandı || Approved
Genel || General
Kategori || Category
Zaman || Time
İşlem || Operation
Kullanıcı || User
Not || Note
Açıklama || Description
Şifresiz (25) || Unencrypted (25)
Pazartesi || Monday
Salı || Tuesday
Çarşamba || Wednesday
Perşembe || Thursday
Cuma || Friday
Cumartesi || Saturday
Pazar || Sunday
{} günlük özet · {} || {} daily summary · {}
Parola şifrelenemedi / çözülemedi (başka Windows kullanıcısında kaydedilmiş olabilir) || Password could not be encrypted / decrypted (it may have been saved by another Windows user)
SMTP sunucusu boş || SMTP server is empty
Alıcı e-posta adresi yok || No recipient email address
Yedek kopyası alınamadı || Backup copy failed
<p>Bugün dikkat gerektiren bir durum yok.</p> || <p>Nothing needs attention today.</p>
Bugün dikkat gerektiren bir durum yok. || Nothing needs attention today.
Geçersiz e-posta adresi: {} || Invalid email address: {}
E-posta gönderilemedi: {} || Email could not be sent: {}
Açık || Open
Tamamlandı || Completed
İptal || Cancelled
kullanım || usage
Kritik || Critical
{} gün || {} days
Çıkış || Issue
{} ürün || {} products
Yaklaşan || Due soon
Stok kodu || Stock code
Toplam || Total
Değer || Value
Mevcut || Current
Durum || Status
Depo || Warehouse
İlk giriş || First receipt
Net || Net
Tarih || Date
İlk || First
Son || Last
UYARI || WARNING
Özet || Summary
Rapor || Report
Satır || Rows
Evet || Yes
Hayır || No
Uygulama || Application
Oluşturulma || Created
İşletim sistemi || Operating system
Veri klasörü || Data folder
Veritabanı || Database
Şema sürümü || Schema version
{} (uygulama {}) || {} (app {})
Son otomatik yedek || Last automatic backup
Sağlık kontrolü || Health check
(paketlenmiş) || (packaged)
Kayıtlar || Records
Veritabanı okuma || Database read
HATA: {} || ERROR: {}
sorun yok || no issues
okunamadı: {} || could not read: {}
Stok kodu || Stock code
"""
