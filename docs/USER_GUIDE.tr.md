# OPERIX — Resimli Kullanım Kılavuzu
<!-- subtitle: Bakım ekibinin işlerini planlamak, yürütmek, geciktiğinde nedenini bilmek ve yönetmek için adım adım rehber -->
<!-- note: Ekran görüntüleri uydurma örnek veriyle alınmıştır (bir güneş hücresi fabrikasının bakımı: WET, DIFFUSION, POLY, ALD, PECVD, SCREEN ve AGV birimleri, her birinin ekip lideri ve bütün birimleri izleyen bakım müdürü). Sizin ekranınızda kendi birim, kişi, hat ve makine adlarınız görünür. -->

<!-- group: Herkes için -->
## 1. Hızlı başlangıç

Yalnızca birkaç dakikanız varsa bu bölümü okuyun. OPERIX'te her iş aynı yolu izler: **yönetici açar → sorumlu
yapar → yönetici onaylar.** Program açıldığında gelen **Panelim** sayfasının en üstündeki **Yapmanız gerekenler**
listesi, o an sizi bekleyen her şeyi önce yapılacak sırayla söyler; satıra tıklamanız yeter.

| Adım | Kim | Nerede | Sonuç |
|---|---|---|---|
| **1 · İş açılır** | Birim yöneticisi | İşler → **Yeni iş** | Sorumlu, öncelik, plan başlangıcı ve termin belli olur; **ilk termin** sabitlenir, sorumluya bildirim gider. |
| **2 · Başlatılır** | Sorumlu | İş kartı → **Başlat** | İş *Devam ediyor* olur. Plan başlangıcı geçtiyse geç başlamanın nedeni sorulur. |
| **3 · Güncellenir** | Sorumlu | İş kartı → **Güncelle** | İlerleme yüzdesi, sıradaki adım ve **takip tarihi** girilir. Engel varsa **Beklet**, karar gerekiyorsa **Talep**. |
| **4 · Tamamlanır** | Sorumlu | İş kartı → **Tamamlandı** | Gerçek bitiş tarihi ve yapılan iş yazılır. Kapanış onayı istendiyse iş yöneticiye gider. |
| **5 · Onaylanır** | Birim yöneticisi | Panelim → **Kararımı bekleyenler** | İş kapanır ve raporlara geçer; eksik varsa nedeni yazılarak geri gönderilir. |

**Beş altın kural**

1. **İşi yapan doldurur.** Başlatma, ilerleme, sıradaki adım, takip tarihi, bekletme ve tamamlama yalnız işin
   sorumlusuna aittir. Yönetici planlar, karar verir ve onaylar.
2. **Her kaymanın nedeni o anda yazılır.** Geç başladınız, takip tarihi geçti, termin geçti ya da geç bitti:
   program nedenini sorar ve neden girilmeden kaydetmez.
3. **İlk termin değişmez.** Termin nedeniyle değiştirilebilir ama ilk termin hep kalır; zamanında bitirme oranı ona
   göre hesaplanır.
4. **Hiçbir şey silinmez.** İş iptal edilir, kayıt geri gönderilir ya da yeniden açılır; her değişiklik kimin, ne
   zaman, neden yaptığıyla işin geçmişine yazılır.
5. **Bütün süreler iş günüyle.** Hafta sonu ve resmî tatiller gecikmeye sayılmaz.

> **Kural:** Program yanlış bir kaydı daha kaydetmeden durdurur ve ne yapmanız gerektiğini kırmızı mesajla söyler
> (ör. *Termin (28.11.2026) geçti: önce nedenini girin*). Mesajı okuyun; çoğunlukla çözüm mesajın içindedir.

### Ne nerede? (menü haritası)

| Yapmak istediğiniz | Nereden |
|---|---|
| Bugün ne yapacağımı görmek | **Panelim** → *Yapmanız gerekenler* |
| Yeni iş açmak (yönetici) / iş önermek (personel) | **İşler** → **Yeni iş** / **İş öner** (Panelim'de de var) |
| Bir işi bulmak | Üstteki arama [[Ctrl+K]] — iş no, başlık, makine, kişi |
| İşi başlatmak, güncellemek, bekletmek, bitirmek | İşe çift tıklayın → iş kartının altındaki düğmeler |
| Termin, devir, destek, parça, servis istemek | İş kartı → **Talep** |
| Onay bekleyenleri görmek (yönetici) | **Panelim** → *Kararımı bekleyenler* ya da **İşler** → *Onay bekleyen* |
| Ekibin durumunu görmek | **Yönetim paneli** |
| Zaman çizelgesi | **Takvim** |
| Riskler, aksiyonlar, kararlar | **Risk ve aksiyon** |
| Rapor ve Excel / CSV / PDF | **Raporlar** |
| Birim, hat / bölge, kategori, makine listeleri | **Birimler** ve **Listeler** |
| Kullanıcı, yedek, e-posta, web, iş kuralları | **Kullanıcılar** ve **Ayarlar** (sistem yöneticisi) |
| Bu kılavuz, parola değiştirme, tema | Sol alttaki adınıza tıklayın |

## 2. Başlarken

### Giriş

![Giriş ekranı](guide/tr/01_login.png)

1. Kullanıcı adınızı ve parolanızı yazın, **Giriş yap** deyin.
2. İlk girişte ya da parolanız sıfırlandıysa program yeni parola ister: en az 8 karakter.
3. Parolayı 5 kez yanlış girerseniz hesap 5 dakika kilitlenir; sonra yeniden deneyin ya da sistem yöneticisine
   söyleyin.

> **İpucu:** Parolanızı istediğiniz zaman değiştirebilirsiniz: sol alttaki adınıza tıklayın → **Parola değiştir**.

### Ekran düzeni

- **Sol menü:** sayfalar dört bölümde durur — *Genel* (Panelim, Yönetim paneli, İşler, Takvim, Risk ve aksiyon),
  *Kayıtlar* (Raporlar, Denetim kaydı), *Tanımlar* (Birimler, Listeler), *Sistem* (Kullanıcılar, Ayarlar). Yalnız
  rolünüzün açabildiği sayfaları görürsünüz. [[Ctrl+B]] menüyü daraltır.
- **Üst çubuk:** genel arama ([[Ctrl+K]]), bugünün tarihi, **bildirim zili** (okunmamış sayısıyla) ve açık / koyu tema.
- **Renkler:** program ilk açılışta **Windows ile aynı** görünür: açık / koyu ve vurgu rengi (program simgesi dahil)
  Windows'un *Kişiselleştirme → Renkler* ayarından gelir ve orada değiştirince program da değişir. Başka bir tema
  isterseniz *Ayarlar → Genel → Tema*.
- **Sayfa başlığı:** sağda sayfanın düğmeleri ve **ⓘ** (o sayfanın kısa yardımı).
- **Sol alt:** adınız ve rolünüz; tıklayınca *Ayarlar, tema, klavye kısayolları, Kullanım kılavuzu, Parola
  değiştir, Çıkış yap*.

### Roller — kim ne yapabilir?

| | Personel | Birim yöneticisi | Sistem yöneticisi |
|---|---|---|---|
| İş açmak | öneri | ✓ | ✓ |
| Sorumlu atamak, planı ve termini değiştirmek | — | ✓ | ✓ |
| Başlatmak, güncellemek, bekletmek, tamamlamak | kendi işi | kendi işi | kendi işi |
| Gecikme nedeni girmek, talep açmak | kendi işi | kendi işi | kendi işi |
| Onaylamak, geri göndermek, askıya almak, iptal etmek, yeniden açmak | — | ✓ | ✓ |
| Hangi işleri görür | kendine atanan ve destek verdiği | hepsi | hepsi |
| Yönetim paneli, raporlar, denetim kaydı | — | ✓ | ✓ |
| Listeler (kategori, hat, makine) | — | ✓ | ✓ |
| Birimler, kullanıcılar, ayarlar, yedek | — | — | ✓ |

> **Not:** Rolü ve birimi sistem yöneticisi belirler. Birim yöneticisi bütün işleri görür; birimi seçiliyse o birimin
> işlerini, birimi boşsa bütün birimlerin işlerini yönetir (açar, atar, onaylar). Sistem yöneticisi bir kullanıcıya
> hangi sayfaları açacağını ayrıca da seçebilir.

## 3. Temel kavramlar

**Birim:** bakım ekibinin bir bölümü (ör. Mekanik, Elektrik). Her birimin bir **birim yöneticisi** vardır; işleri o
açar, atar ve onaylar. **Hat / bölge:** işin yapıldığı yer (ör. Pres hattı, Kazan dairesi). **Makine / ekipman:**
işin yapıldığı makine. Üçü de listeden seçilir, elle yazılmaz; böylece raporlarda aynı şey iki ayrı yazılışla
görünmez.

### Bir işin durumları

| Durum | Ne demek | Kim ilerletir |
|---|---|---|
| **Plan onayı bekliyor** | Personelin önerdiği iş; birim yöneticisi planı onaylayınca planlanır. | Birim yöneticisi |
| **Planlandı** | İş açıldı, sorumlusu belli, ilk termin sabitlendi. | Sorumlu: **Başlat** |
| **Devam ediyor** | İş yapılıyor; sorumlu ilerlemeyi, sıradaki adımı ve takip tarihini girer. | Sorumlu: **Güncelle**, **Tamamlandı** |
| **Beklemede** | Bir engel var (parça, servis, başka birim); termin işlemeye devam eder. | Sorumlu: **Devam ettir** |
| **Askıda** | Yönetici kararıyla durduruldu; nedeni yazılıdır. | Birim yöneticisi: **Devam ettir** |
| **Onay bekliyor** | Sorumlu bitirdi; kapanış onayı istendiyse yöneticiye gider. | Birim yöneticisi: **Onayla** / **Geri gönder** |
| **Tamamlandı** | İş kapandı, raporlara ve arşive geçti. | — (gerekirse **Yeniden aç**) |
| **İptal edildi** | İş silinmez, nedeni yazılarak iptal edilir. | — (gerekirse **Yeniden aç**) |

Termini geçen açık iş ayrıca **Gecikti** olarak işaretlenir; bu bir durum değil, hesaplanan bir uyarıdır.

### Tarihler

- **Plan başlangıcı** ve **termin**: işin ne zaman başlayıp biteceği.
- **İlk termin**: iş atandığında sabitlenen termin; hiç değişmez. Zamanında bitirme oranı buna göre hesaplanır.
- **Güncel termin**: nedeni yazılarak değiştirilmiş termin. Gecikme buna göre de gösterilir.
- **Takip tarihi**: sıradaki adımın hedef tarihi, yani işin ara hedefi. Geçerse nedeni sorulur.
- **Gerçek başlangıç / bitiş**: işin gerçekten başladığı ve bittiği gün; sorumlu girer, ileri bir tarih olamaz.

### İş günü

Bütün süreler ve gecikmeler **iş günüyle** sayılır: hafta sonu ve *Ayarlar → İş kuralları*'nda girilen resmî
tatiller sayılmaz. Aynı gün 0'dır. Örnek: Cuma termini olan iş Pazartesi biterse **1 iş günü** gecikmiştir.

### Öncelik ve kapanış onayı

Öncelik **Düşük, Normal, Yüksek, Kritik** olabilir. Yönetici işi açarken **Tamamlanınca onayıma gelsin** kutusuyla
kapanışın onayına gelip gelmeyeceğini seçer. Personelin önerdiği işler her zaman onaya gelir.

### Gecikme nedenleri (kodlar)

Her gecikmede bir neden kodu seçilir; raporlar en sık nedeni bu kodlarla gösterir.

| Kod | Neden | Kod | Neden |
|---|---|---|---|
| G01 | Yedek parça eksikliği | G09 | Teknik çözüm bulunamaması |
| G02 | Satın alma süreci | G10 | Yetersiz termin planlaması |
| G03 | Tedarikçi teslimatı | G11 | Öncelik değişikliği |
| G04 | Teknik servis | G12 | Başka işe / birime bağımlılık |
| G05 | Yönetim / bütçe onayı | G13 | Teknik bilgi / doküman eksikliği |
| G06 | Personel yetersizliği | G14 | Takip eksikliği |
| G07 | İş yoğunluğu | G15 | Kapsam değişikliği |
| G08 | Üretim duruşu beklenmesi | G16 | Diğer |

## 4. Eğitim: bir işin yolculuğu, adım adım

Bu bölüm yeni başlayan biri için yazıldı. Bir işi açılışından kapanışına kadar takip ediyoruz. Her adımda **kim**,
**ne zaman**, **ne yapacağı** ve **ekranda ne göreceği** yazıyor. Bir kez baştan sona uygulayın; bütün işler aynı
mantıkla ilerler.

> **Örnek:** WET biriminin ekip lideri (birim yöneticisi) **Ayşe Yılmaz**, Hat B'deki **TX-2 banyo pompası
> salmastra değişimi** işini **Ali Koç**'a veriyor. İş Yüksek öncelikli, 3 günlük.

### 1 · Yönetici işi açar

**Kim:** birim yöneticisi. **Ne zaman:** iş belli olduğunda.

1. **İşler → Yeni iş** deyin (Panelim'deki **Yeni iş** de aynısıdır).
2. **İş tanımı**nı kısa ve açık yazın: `TX-2 banyo pompası salmastra değişimi`. **Açıklama**ya kapsamı ve dikkat edilecekleri
   yazın.
3. **Sorumlu ekip lideri**i seçin. Birimi otomatik gelir. Ekip liderine atanmış **Hat / bölge**lerden birini seçin. İş belirli bir makinedeyse o hatta atanmış **Makine / ekipman**ı seçin. Hat genelindeki işlerde makineyi boş bırakın.
4. **Plan başlangıcı** ve **Termin**i girin. İşin kapanışını görmek istiyorsanız **Tamamlanınca onayıma gelsin**
   kutusunu işaretli bırakın.
5. **Kaydet** deyin.

![Yeni iş formu](guide/tr/06_task_form.png)

- **Ekranda:** iş *Planlandı* olur; ilk termin sabitlenir.
- **Sorumluda:** Ali'nin Panelim'inde iş **Yeni** işaretiyle görünür, zil sayısı artar, ekranın köşesinde bir kart
  çıkar; e-posta ayarlıysa e-posta da gider.

### 2 · Sorumlu işi görür

**Kim:** sorumlu. **Ne zaman:** programı açtığında.

Panelim'in en üstünde **Yapmanız gerekenler → Yeni atanan iş** satırı vardır. Tıklayın, işi açıp okuyun. İşi
açtığınızda yöneticiniz, *Atadığım işler*'de işi **gördüğünüzü** görür.

![Personelin Panelim'i](guide/tr/02_home_staff.png)

### 3 · Başlat

**Ne zaman:** işe fiilen başladığınızda.

1. İş kartında **Başlat**'a basın.
2. **Başlangıç** tarihi bugündür; daha önce başladıysanız o günü seçin.
3. Plan başlangıcından sonra başlıyorsanız alt kısımda **neden kodu** ve **açıklama** istenir (ör. *G07 · İş yoğunluğu
   — önceki arıza işi uzadı*).

![İşi başlat](guide/tr/08_start.png)

- **Ekranda:** iş *Devam ediyor* olur. Geç başlamanın nedeni *Geç başlama ve hedefler* raporuna yazılır.

### 4 · Güncelle

**Ne zaman:** iş ilerledikçe, en az takip tarihi geldiğinde.

1. **Güncelle**'ye basın.
2. **İlerleme** çubuğunu kaydırın (ör. %60).
3. **Not**a ne yapıldığını, ne kaldığını yazın (isteğe bağlı; işin notlarına geçer).
4. **Sonraki aksiyon**a sıradaki adımı, **Takip**'e o adımın hedef tarihini girin.

![Güncelle](guide/tr/09_update.png)

> **İpucu:** Takip tarihi işin ara hedefidir. Geçerse bir sonraki güncellemede nedeni sorulur; o yüzden
> gerçekçi bir tarih verin.

### 5 · Engel çıkarsa

- **Parça, servis ya da başka bir birim bekleniyorsa:** **Beklet**. Nedeni, kimi beklediğinizi ve takip tarihini
  yazın. Yöneticinize bildirim gider. Engel kalkınca **Devam ettir** deyip nasıl çözüldüğünü yazın.
- **Yöneticinin karar vermesi gerekiyorsa:** **Talep** (termin değişikliği, iş devri, destek personeli, öncelik,
  yedek parça, teknik servis, duruş, iptal). Karar verilene kadar iş olduğu gibi kalır.

![İşi beklet](guide/tr/10_hold.png)

### 6 · Termin geçerse

Termin geçtiğinde iş **Gecikti** olur ve Panelim'de *Gecikme nedeni eksik* görünür. Bir sonraki **Güncelle**'de
program önce nedeni ister: **neden kodu**, **açıklama**, gecikmeyi gidermek için **sıradaki adım** ve **takip
tarihi**.

![Termin geçtiğinde güncelleme](guide/tr/14_update_late.png)

> **Dikkat:** Nedeni girilmemiş gecikme yönetim panelinde ve raporlarda kırmızı görünür; 7 iş gününden sonra birim
> yöneticisine, 15 iş gününden sonra bütün yöneticilere uyarı gider (Ayarlar'dan değiştirilebilir).

### 7 · Tamamlandı

**Ne zaman:** iş bittiğinde.

1. **Tamamlandı**'ya basın.
2. **Bitiş tarihi**ni seçin (bugün ya da önce).
3. **Sonuç**: ne yaptığınızı yazın (zorunlu). **Çözüm**: kalıcı mı, geçici mi?
4. İlk terminden sonra bitiyorsa ve daha önce neden girilmediyse gecikme nedeni de istenir.

![Tamamlandı](guide/tr/13_complete.png)

- **Ekranda:** kapanış onayı istendiyse iş *Onay bekliyor* olur ve yöneticiye bildirim gider; istenmediyse
  doğrudan *Tamamlandı* olur.

### 8 · Yönetici onaylar

Ayşe'nin Panelim'inde **Yapmanız gerekenler → Kapanış onayı bekleyen iş** görünür. İşi açar, sonucu, notları ve
dosyaları kontrol eder:

- Uygunsa **Onayla**: iş *Tamamlandı* olur, Ali'ye bildirim gider.
- Eksik varsa **Geri gönder** ve nedenini yazın: iş yeniden *Devam ediyor* olur, Ali'nin listesine *Geri
  gönderilen iş* olarak düşer.

![Onay bekleyen iş, yöneticinin gözünden](guide/tr/16_task_card_approve.png)

### Kendinizi kontrol edin

| Soru | Cevap |
|---|---|
| Yöneticim işimi başlatabilir mi? | Hayır. İşi yalnız sorumlusu başlatır, günceller ve tamamlar. |
| Termin yetişmeyecek; termini kendim değiştirebilir miyim? | Hayır. **Talep → Termin değişikliği** açarsınız, yöneticiniz karar verir. İlk termin yine de değişmez. |
| Parça bekliyorum, ne yapmalıyım? | **Beklet** deyin; gerekiyorsa **Talep → Yedek parça** açın. |
| Termin geçti ama hâlâ çalışıyorum; neden kaydedemiyorum? | Önce gecikmenin nedenini, sıradaki adımı ve takip tarihini girin. |
| Yanlışlıkla Tamamlandı dedim. | Yöneticinize söyleyin: onay bekliyorsa geri gönderir, onaylandıysa yeniden açar. |

## 5. Panelim

Program her açılışta Panelim'le gelir. Panelim yalnız sizi ilgilendirenleri
gösterir ve rolünüze göre düzenlenir.

**Yapmanız gerekenler** — en üstteki liste. Her satırda bir sayı, ne olduğu ve **ne yapacağınız tek cümleyle**
yazar; satıra tıklayınca ilgili sayfa açılır. Liste boşsa sizi bekleyen bir şey yoktur.

| Kim | Listede neler çıkar |
|---|---|
| Personel | gecikme nedeni eksik, takip tarihi geçti, geri gönderilen iş, başlaması gereken iş, termini bugün, yeni atanan iş, size atanan aksiyon |
| Birim yöneticisi | plan onayı bekleyen öneri, kapanış onayı bekleyen iş, karar bekleyen talep, ekipte nedeni eksik gecikme, sorumlusu olmayan iş, doğrulanacak aksiyon, gecikmiş yönetim kararı |
| Sistem yöneticisi | yukarıdakiler ve kurulum eksikleri: birim, birim yöneticisi, birimi seçilmemiş kullanıcı, tatiller, yedek, e-posta |

### Personelin Panelim'i

Kartlar (açık işlerim, tamamlanan, geciken, bugünkü termin, bekleyen, yeni atanan), **Öncelikli işlerim** (önce
yapılacak sırayla), **Bildirimlerim**, bu haftaki iş yoğunluğu ve işlerin durum dağılımı.

![Personelin Panelim'i](guide/tr/02_home_staff.png)

### Yöneticinin Panelim'i

Kendine ait işi olmayan yönetici boş kartlar görmez: solda **Kararımı bekleyenler** öne çıkar — *Plan onayı*,
*Kapanış onayı* ve *Talepler* başlıklarıyla gruplu; talepte isteyen kişi, istenen değer ve **gerekçenin tamamı**
görünür. Sağda **Bildirimlerim** ve **Atadığım işler** — kime ne verdiniz, kişi işi **gördü mü** (*Henüz görmedi*
/ *Gördü · 2 saat önce*), ne kadar süresi kaldı. Geniş ekranda *Yapmanız gerekenler* iki sütunda durur.

![Birim yöneticisinin Panelim'i](guide/tr/03_home_manager.png)

### Sistem yöneticisinin Panelim'i

Kurulum eksikleri de listededir; hepsi bitince program kullanıma hazırdır.

![Sistem yöneticisinin Panelim'i](guide/tr/04_home_admin.png)

<!-- group: İşi yapanlar için -->
## 6. İşler listesi ve iş kartı

### İşler listesi

Üstteki sekmeler: **Açık, Bana atanan, Geciken, Yaklaşan, Beklemede, Onay bekleyen, Tamamlanan, İptal, Tümü.**
Birim, hat, sorumlu, öncelik ve kategoriyle daraltın; arama kutusuna iş no, makine ya da kelime yazın. Satıra çift
tıklayınca iş kartı açılır. **Excel'e aktar** görünen listeyi rapor düzeninde Excel'e verir.

![İşler listesi](guide/tr/05_tasks.png)

### İş kartı

Üstte işin adı, durumu ve önceliği; altında bilgiler: sorumlu, açan, ilk ve güncel termin, plan ve gerçek tarihler,
süreler (iş günü), sıradaki adım ve takip tarihi, kapanış onayı, destek personeli, ilerleme. Sekmeler: **Açıklama,
Notlar, Gecikme ve bekleme, Talepler, Dosyalar, Risk ve aksiyon, Geçmiş.**

![İş kartı (sorumlunun gözünden)](guide/tr/07_task_card.png)

En altta **yalnız yapabileceğiniz işlemlerin düğmeleri** görünür. Sorumlu için: **Başlat, Güncelle, Beklet, Devam
ettir, Gecikme bildir, Talep, Tamamlandı.**

> **İpucu:** **Notlar** sekmesine yazdığınız her şey kalıcıdır; ekip arkadaşınıza ve yöneticinize işi anlatmanın
> en kolay yolu budur. **Dosyalar**'a fotoğraf, PDF, Excel eklenebilir (25 MB'a kadar).

> **Not:** Siz kartı açtıktan sonra başka biri işi değiştirdiyse kaydınız reddedilir ve kart en son hâliyle
> yenilenir; kimsenin değişikliği sessizce kaybolmaz.

## 7. Başlatmak ve güncellemek

### Başlat

İşe başladığınız gün **Başlat**'a basın. Tarih bugün ya da geçmiş bir gün olabilir, ileri bir gün olamaz. Plan
başlangıcından sonra başlıyorsanız geç başlamanın nedeni sorulur.

![İşi başlat](guide/tr/08_start.png)

> **Not:** İlerleme girerken iş henüz başlatılmamışsa program onu da başlatır.

### Güncelle

Güncelleme işin nabzıdır: **ilerleme**, **ne yapıldığı**, **sıradaki adım** ve **takip tarihi**. Yöneticiniz işi açmadan
nerede olduğunu buradan anlar.

![Güncelle](guide/tr/09_update.png)

- Takip tarihi geçmişse önce nedeni sorulur (*Takip hedefi kaçtı*).
- Termin geçmişse önce nedeni, sıradaki adımı ve yeni takip tarihini girersiniz (*Termin aşıldı*).

## 8. Engel, gecikme ve talepler

### Beklet ve Devam ettir

İş ilerleyemiyorsa **Beklet**: neden (ör. *Yedek parça bekleniyor*), beklenen taraf (ör. *Tedarikçi*) ve takip
tarihi. Termin durmaz; bekleme süresi ayrıca kayıtlı kalır ve raporlarda görünür. Engel kalkınca **Devam ettir** ve
nasıl çözüldüğünü yazın; yöneticinize bildirim gider.

![İşi beklet](guide/tr/10_hold.png)

### Gecikme bildir

Termin geçmeden gecikeceğinizi biliyorsanız **Gecikme bildir** ile önceden kaydedin:

- **Neden** (G01–G16) ve **açıklama**,
- **Kaynak**: iç (ekip içi) ya da dış (tedarikçi, başka birim) ve kimden,
- **Etki** (ör. *Hat 1 planlı duruşa kaydı*),
- gecikmeyi gidermek için **aksiyon**, **aksiyon sorumlusu** ve **takip tarihi**,
- gerekirse **Revize termin**: yeni bir termin önerirsiniz; yöneticinize termin değişikliği talebi olarak gider.

![Gecikme bildir](guide/tr/11_delay.png)

Termin geçtikten sonra gecikme nedeni zaten **Güncelle**'de sorulur:

![Termin geçtiğinde güncelleme](guide/tr/14_update_late.png)

**Gecikme ve bekleme** sekmesinde işin bütün gecikme kayıtları (geç başlama, kaçan takip hedefi, aşılan termin, geç
bitiş) ve bekleme dönemleri durur.

![Gecikme ve bekleme sekmesi](guide/tr/15_task_card_history.png)

### Talep

Yöneticinizin kararını gerektiren her şey **Talep** ile istenir; karar verilene kadar iş olduğu gibi kalır.

| Talep | Ne zaman | Onaylanırsa |
|---|---|---|
| Termin değişikliği | Termin yetişmeyecekse | Güncel termin değişir; ilk termin kalır |
| İş devri | İşi başka biri yapmalıysa | Sorumlu değişir, iki kişiye de bildirim gider |
| Destek personeli | İkinci bir kişi gerekiyorsa | Kişi işe destek olarak eklenir |
| Öncelik değişikliği | İşin önceliği yanlışsa | Öncelik değişir |
| Yedek parça / Teknik servis | Parça ya da servis gerekiyorsa | Yöneticiye aksiyon açılır |
| Duruş | Üretimden duruş gerekiyorsa | Yöneticiye aksiyon açılır |
| İptal | İş artık gerekmiyorsa | İş nedeniyle iptal edilir |

![Talep](guide/tr/12_request.png)

> **Not:** Aynı türde karar bekleyen ikinci bir talep açılamaz. İş tamamlanır ya da iptal edilirse bekleyen
> talepler kendiliğinden kapanır.

## 9. Tamamlamak

1. **Tamamlandı**'ya basın, **bitiş tarihi**ni seçin.
2. **Sonuç**: yapılan işi yazın — bir sonraki kişinin okuyup anlayacağı kadar açık.
3. **Çözüm**: *Kalıcı çözüm* ya da *Geçici çözüm*. Geçici çözümle kapanan işler *Kapanış kalitesi* raporunda görünür.
4. İlk terminden sonra bitiyorsa ve neden daha önce girilmediyse gecikme nedeni de istenir.

![Tamamlandı](guide/tr/13_complete.png)

> **Dikkat:** Sistem yöneticisi *Ayarlar → İş kuralları*'nda kapanış için **kanıt** isteyebilir (kritik ve iş
> güvenliği işlerinde ya da her işte). O zaman tamamlamadan önce **Dosyalar**'a fotoğraf ya da belge ekleyin.

Onay istenmişse iş *Onay bekliyor* olur. Yöneticiniz geri gönderirse iş yeniden *Devam ediyor* olur ve Panelim'de
**Geri gönderilen iş** görünür: yöneticinin notuna göre eksiği tamamlayıp yeniden **Tamamlandı** deyin.

## 10. İş önermek

Personel kendi fark ettiği bir işi önerebilir: **İşler → İş öner** (ya da Panelim'deki **İş öner**). Tanımı,
kategoriyi, yeri, plan başlangıcını ve termini girin; iş size atanır ve **Plan onayı bekliyor** olur.

- Birim yöneticisi planı onaylarsa iş *Planlandı* olur ve ilk termin o an sabitlenir.
- Reddederse nedeni yazılır ve size bildirim gider.
- Önerilen işin kapanışı her zaman yöneticinin onayına gider.

> **İpucu:** Plan onaylanana kadar önerinizi siz de düzenleyebilir ya da geri çekebilirsiniz.

<!-- group: Yöneticiler için -->
## 11. İş açmak ve atamak

**İşler → Yeni iş** ile işi açın. İyi bir iş kaydı için:

- **İş tanımı** tek bakışta anlaşılsın: *ne* ve *nerede* (ör. `Kompresör K-2 yağ ve filtre değişimi`).
- **Sorumlu** bir kişi olsun; yardım gerekiyorsa kişiyi sonra **Destek personeli** olarak ekleyin.
- **Termin** gerçekçi olsun: ilk termin bir kez sabitlenir ve zamanında bitirme oranı ona göre hesaplanır.
- **Hat / bölge** ve **makine** seçilirse raporlar makineye ve hatta göre de ayrılır.
- **Tamamlanınca onayıma gelsin**: kapanışını görmek istediğiniz işlerde işaretli bırakın.

![Yeni iş formu](guide/tr/06_task_form.png)

Siz işi açtığınızda iş hemen **Planlandı** olur; onay beklemez, *talep eden* sorulmaz (açan sizsiniz). Sorumluya
bildirim gider. **Panelim → Atadığım işler**'de kişinin işi görüp görmediğini izleyin.

### Planı değiştirmek

İş kartında **Düzenle**: tanım, birim, sorumlu, öncelik, yer, makine, tarihler ve kapanış onayı. **Termin**
değişirse nedeni zorunludur; ilk termin geçmişte kalır ve sorumluya *Termin değişti* bildirimi gider. Sorumlu
değişirse yeni sorumluya iş atanır, eski sorumluya *İş başkasına devredildi* bildirimi gider.

> **Kural:** İşin içeriğini (başlatma, ilerleme, sıradaki adım, takip tarihi, bekletme, tamamlama) yönetici
> doldurmaz. Bu alanlar işi yapan kişinindir; yönetici planlar, karar verir ve onaylar.

## 12. Onaylar ve kararlar

Kararınızı bekleyen her şey **Panelim → Kararımı bekleyenler**'dedir ve **Yapmanız gerekenler**'de sayısıyla
görünür.

| Bekleyen | Ne yaparsınız |
|---|---|
| **Plan onayı** (personelin önerisi) | İnceleyin, gerekirse düzenleyin; **Planı onayla** ya da **Reddet** (nedeniyle). |
| **Kapanış onayı** | Sonucu, notları, dosyaları kontrol edin; **Onayla** ya da **Geri gönder** (nedeniyle). |
| **Talep** | İş kartının **Talepler** sekmesinde onaylayın ya da gerekçesini yazarak reddedin. Seçtiğiniz talebin gerekçesi tablonun altında tam görünür. |

![Onay bekleyen iş](guide/tr/16_task_card_approve.png)

- **Onayla:** iş *Tamamlandı* olur, raporlara geçer; sorumluya bildirim gider.
- **Geri gönder:** iş *Devam ediyor* olur, bitiş tarihi silinir (geçmişte kalır); sorumluya notunuzla bildirim
  gider.
- **Talep onayı:** termin / sorumlu / öncelik kendiliğinden değişir; parça, servis ve duruş taleplerinde size bir
  **aksiyon** açılır (*Risk ve aksiyon* sayfası).

## 13. Askıya alma, iptal, yeniden açma, destek

| İşlem | Ne zaman | Ne olur |
|---|---|---|
| **Askıya al** | İşi bir karar gereği durdurmak (ör. üretim planı değişti) | İş *Askıda* olur; neden zorunlu, sorumluya bildirim gider. İlk termin değişmez. |
| **Devam ettir** (askıdaki iş) | Karar kalktığında | İş kaldığı yerden sürer; sorumluya bildirim gider. |
| **İptal et** | İş artık gerekmiyorsa | Neden zorunlu. İş silinmez; açık talepler ve aksiyonlar kapanır. |
| **Yeniden aç** | Biten iş tekrarladıysa ya da iptal yanlışsa | Neden zorunlu; termin geçmişse yeni termin istenir. Sorumluya bildirim gider. Hiç başlamamış iş *Planlandı* olarak döner. |
| **Destek personeli** | Sorumluya yardım gerekiyorsa | Kişi işi görür, not ve dosya ekler; iş sorumlusunda kalır. |

> **Dikkat:** Yeniden açılan iş, ilk terminden sonra biterse yine gecikme nedeni ister; ilk termin hiçbir zaman
> değişmez.

## 14. Yönetim paneli

Ekibin bütün resmi tek sayfada. Üstte **dönem** (bu hafta, bu ay, son 3 ay…), **sorumlu**, **makine** ve
**kategori** süzgeçleri; bütün kartlar ve grafikler buna göre hesaplanır.

![Yönetim paneli](guide/tr/17_dashboard.png)

- **Kartlar:** açık işler, tamamlanan, geciken, yaklaşan terminler, karar bekleyenler, gecikme nedeni eksik —
  altında önceki dönemle farkı. Karta tıklayınca o işlerin listesi açılır.
- **Haftalık faaliyet:** açılan, biten ve hafta sonunda açık kalan işler (son 12 hafta). Açık iş çizgisi sürekli
  yükseliyorsa ekip gelen işe yetişemiyordur.
- **İş yükü:** personel / birim / hat / makine başına açık işler, durumuna göre renkli.
- **Açık yüksek ve kritik işler:** ilk plana göre zaman çizelgesi.
- **Dönem performansı ve veri kalitesi.**

> **İpucu:** Tamamlanma oranı = tamamlanan ÷ (tamamlanan + açık). İlk termin başarısı biten işlerin yüzde kaçının
> **ilk** terminde ya da önce bittiğidir; termin revize etmek bu oranı iyileştirmez.

## 15. Takvim

Her iş bir satır. **Çubuk planı** gösterir; içindeki koyu kısım ve yüzde **ilerlemeyi**, altındaki ince çizgi
**gerçekleşeni** (iş sürüyorsa bugüne kadar).

- **Renk durumu söyler:** mavi devam ediyor, sarı beklemede / onay bekliyor, yeşil tamamlandı, kırmızı gecikti.
  Askıdaki ve beklemedeki işler **taralı**, onay bekleyen öneriler **kesikli** çerçeveyle çizilir.
- **İşaretler:** ◆ takip tarihi (geçtiyse kırmızı), gri çizgi ilk termin (termin revize edildiyse), kırmızı kesikli
  çizgi gecikme, kırmızı dikey çizgi ve tarih satırındaki kırmızı gün bugün. Çubuk görünen aralığın dışına
  taşıyorsa kenarında ‹ › görünür.
- **Satırın solunda** öncelik noktası (sarı yüksek, kırmızı kritik) ve gecikmişse "N iş günü gecikti" yazar.
- **Gruplama:** birime, sorumluya ya da hat / bölgeye göre gruplayın; her grubun başında iş ve geciken sayısı durur.
- **Aralık serbest:** üstteki düğmelerle *1 hafta, 2 hafta, Ay, 3 ay, 6 ay* ya da *1 yıl* gösterin; ya da
  **başlangıç ve bitiş tarihini** seçerek istediğiniz aralığı açın. ‹ › görünen aralığın yarısı kadar kaydırır,
  *Bugün* bugünü ekrana getirir.
- **Fareyle gezinme:** çizelgeyi tutup sürükleyerek ileri geri kaydırın; **Ctrl + tekerlek** farenin altındaki
  tarihi yerinde tutarak yakınlaştırır / uzaklaştırır, **Shift + tekerlek** kaydırır. Klavyede ← → kaydırır,
  + / − yakınlaştırır. Web'de de aynısı geçerlidir.
- Tarih satırı liste kaydırılırken üstte kalır; birim ve sorumluyla daraltın. Fareyle satırın üstüne gelince işin özeti (öncelik, ilerleme, sonraki aksiyon, takip tarihi, kalan ya
  da geciken gün) görünür. Çift tıklayınca ya da ok tuşlarıyla seçip Enter'a basınca iş kartı açılır.

![Takvim](guide/tr/18_calendar.png)

## 16. Risk ve aksiyon

![Risk ve aksiyon](guide/tr/19_risks.png)

- **Riskler:** henüz gerçekleşmemiş olası olaylar. Olasılık ve etki seçilir; seviye 5 × 5 **matristen** gelir
  (Düşük, Orta, Yüksek, Kritik). Kritik riskte yöneticiye hemen bildirim gider. Risk *kontrol altında*,
  *gerçekleşti* ya da *kapatıldı* olarak güncellenir; kalan risk ayrıca girilir.
- **Aksiyonlar:** düzeltici / önleyici işler: kim, neyi, ne zamana kadar. Sorumlusu **Yapıldı** der, işin yöneticisi
  **doğrular**. Termini geçen aksiyon sorumlusuna hatırlatılır.
- **Kararlar:** işin ilerlemesi için beklenen yönetim kararları, kim verecek ve hedef tarihi.
- **Bağımlılıklar ve kritik yol:** iş kartından bir işin ön koşulu eklenir (bitir → başla, başla → başla…).
  Bolluğu 0 olan işler kritik yoldadır.
- **Erken uyarılar:** plan başlangıcı geçen, takibi geçen, iki kez revize edilen, ön koşulu bitmeyen işler ve bir
  kişide yığılan terminler.

## 17. Raporlar

Raporlar solda üç bölümde listelenir: **Gruplara göre**, **Süre ve gecikme**, **Süreç ve kalite**. Bir rapor
seçince sağda ne gösterdiği, dört gösterge, varsa grafiği ve tablosu görünür.

- **Dönem ve birim:** sağ üstten dönem (*Bu ay, Geçen ay, Son 3 ay, Bu yıl, Tüm zamanlar*) ve birim seçin. Dönem, o
  tarihlerde açılan, üzerinde çalışılan ya da biten işleri kapsar. Seçtiğiniz kapsam raporun başında, dosyalarda ve
  kayıtlı sürümde yazar.
- **Ön izleme:** raporun yazdırılacak hâli A4 dikey sayfalar hâlinde açılır: başlık ve ne gösterdiği, kapsam
  kutuları (dönem, birim, kapsamdaki iş), dört gösterge kartı, tablo (başlık satırı her sayfada, satırlar dönüşümlü
  renkli) ve açıklama; her sayfanın üstünde raporun adı, altında oluşturulma zamanı ve *Sayfa 1 / 3*. Oradan
  **Yazdır** ya da **PDF olarak kaydet**. Web'de ön izleme yeni sekmede kâğıt görünümünde açılır; tarayıcının
  yazdırma penceresinden PDF de kaydedilir.
- **Dışa aktar:** Excel, CSV ya da PDF dosyası.
- **Sürüm kaydet:** raporun bu hâlini değişmez bir sürüm olarak saklar; *Kayıtlı sürümler*den açılır, ön izlenir,
  dışa aktarılır.

| Rapor | Ne gösterir |
|---|---|
| Birim / Hat / Makine / Personel / Kategori | Toplam, tamamlanan, açık (başlanmamış, devam eden, bekleyen, geciken), tamamlanma, ilk termin başarısı, ortalama süreler |
| Plan / gerçek süre | Biten her işin planlanan ve gerçekleşen süresi, sapma (iş günü) |
| Gecikmeler | Termini geçen ve geç biten işler: ilk ve güncel aşım, neden, kaynak, aksiyon, takip |
| Gecikme nedenleri | Nedenler en sıktan başlayarak, birikimli yüzdesiyle (Pareto) |
| Geç başlama ve hedefler | Geç başlayan işler ve kaçan takip hedefleri, nedenleriyle |
| Akış ve darboğaz | Her aşamada şu an bekleyen iş ve bekleme süreleri, darboğaz, kümülatif akış, haftalık gelen ve biten iş, teslim süresi |
| Kapanış kalitesi | Yeniden açılan işler, kalıcı / geçici çözüm, onay süresi, iş birikimi |
| Veri kalitesi | Düzeltilmesi gereken kayıtlar ve ne yapılacağı |

![Gecikme nedenleri (Pareto)](guide/tr/20_reports.png)

![Gecikmeler raporu](guide/tr/21_reports_delays.png)

![Raporun ön izlemesi: yazdırılacak hâli](guide/tr/21_reports_preview.png)

**Akış ve darboğaz raporu** işin nerede beklediğini gösterir:

- **Göstergeler:** haftalık bitiş (son 4 haftanın ortalaması, gelen işle karşılaştırmalı; gelen daha çoksa kırmızı),
  teslim süresi (açılıştan bitişe medyan, çalışma süresiyle), darboğaz ve süreçteki iş.
- **Aşamalar:** ana akış (*Plan onayı → Başlama → Kapanış onayı*) ve yoldaki duraklar (*engel, askı, talep ve
  yönetim kararı*) birer kart: şu an kaç iş bekliyor, ortalama ve en uzun ne kadar, bütün bekleyenlerin ne kadarı
  orada. En çok iş bekleyen aşama kırmızı **Darboğaz** etiketi taşır. Kartın üzerine gelince biten beklemeler
  (ortalama, medyan, %85 sınırı) görünür.
- **Kümülatif akış:** her hafta sonunda durumlara göre iş sayısı üst üste; ortadaki bantlar (başlanmamış, devam eden,
  onay bekleyen) genişliyorsa iş birikiyor demektir.
- **Gelen ve biten iş:** haftalık açılan ve biten işler yan yana; gelen sürekli fazlaysa birikim büyür.
- Tablo her aşamanın ayrıntısıdır: şu anki ve biten beklemeler, medyan ve **%85 sınırı** (biten beklemelerin
  %85'inin aşmadığı süre). *Başlama* beklemesi planlanan başlangıçtan sayılır; başlangıcı gelmemiş iş beklemez.

![Akış ve darboğaz raporu: aşamalar, kümülatif akış, gelen ve biten iş](guide/tr/21_reports_flow.png)

> **İpucu:** Excel dosyası bitmiş bir rapordur: başlık, göstergeler, renkli tablo, grafik sayfası, A4 dikey baskı
> ve sayfa numarası hazırdır. Doğrudan yazdırıp toplantıya götürebilirsiniz.

> **Not:** İş sayısı bir performans puanı değildir. Raporlar nerede tıkandığını görmek içindir; kişi karşılaştırmak
> için değil.

<!-- group: Sistem yöneticisi -->
## 18. İlk kurulum

Yeni kurulumda bu sırayla ilerleyin. Panelim'deki **Yapmanız gerekenler** listesi eksik kalanı söyler.

### 1 · Birimler ve hatlar

**Birimler** sayfasında birimleri açın (ör. Mekanik, Elektrik) ve her birime bir **birim yöneticisi** seçin. Birimi
seçince sağda hatları / bölgeleri görünür: listeden seçip **Ekle** deyin ya da **+** ile yenisini açın. Bir hat
birden çok birimde olabilir; hiçbir birime bağlı olmayan hat ortaktır.

![Birimler](guide/tr/22_departments.png)

### 2 · Kullanıcılar

**Kullanıcılar → Yeni kullanıcı**: ad, kullanıcı adı, rol, **birim** ve e-posta. Birim, kişinin hangi işleri
yöneteceğini belirler. Web erişimini buradan açabilirsiniz. Ayrılan kişinin hesabını pasife alın.

Admin olarak ekip liderini seçip **Ekip lideri sorumlulukları**nı açın. Hat ve makineyi seçip **Sorumluluk ata** düğmesine basın. Aynı ekip liderine birden fazla hat veya makine atayabilirsiniz. **Atamayı kaldır** önceki işlerin geçmişini korur. Admin, kapanmış işteki bir hatayı **İşi düzenle** üzerinden gerekçesiyle düzeltebilir.

![Kullanıcılar](guide/tr/23_users.png)

### 3 · Listeler

**Listeler**: iş kategorileri, hatlar / bölgeler ve makineler. Aynı şeyin farklı yazılışları (*Bakım / bakim /
BAKIM*) birleştirilebilir; o adı kullanan işler tek yazılışa geçer.

![Listeler](guide/tr/24_picklists.png)

### 4 · İş kuralları

**Ayarlar → İş kuralları ve güvenlik**: çalışma günleri, **resmî tatiller**, yaklaşan termin uyarısı, gecikme
uyarılarının birim yöneticisine ve bütün yöneticilere gideceği gün sayısı, kapanış kanıtı kuralı.

![İş kuralları](guide/tr/25_settings_rules.png)

> **Dikkat:** Tatilleri her yılın başında girin. Girilmezse tatil günleri iş günü sayılır ve gecikmeler
> olduğundan büyük görünür.

## 19. Excel'den iş planı aktarmak

Elinizde Excel'de tutulmuş bir iş planı varsa: **İşler → Excel'den aktar**.

1. Dosyayı seçin. Her satırın ne olacağı **önceden gösterilir**; siz **Aktar** diyene kadar hiçbir şey kaydedilmez.
2. **Sorumlu kodlarını** kullanıcılarla eşleyin (bir sonraki aktarımda hatırlanır).
3. Termini eksik satırlara önerilen tarihi kontrol edin ya da değiştirin.
4. **Aktar** deyin. Aktarım ya tamamen yapılır ya hiç yapılmaz.

- *Tamamlandı* görünen ama bitiş tarihi olmayan satırlar *Devam ediyor* olarak gelir.
- Aynı dosya yeniden aktarılırsa işler çoğalmaz.
- Boş bir **şablon** (açılır listeleriyle) aynı pencereden indirilir.

## 20. Yedek, e-posta ve web

### Veri ve yedek

Program her gün ilk açılışta veritabanının **otomatik yedeğini** alır ve son 14 yedeği tutar. **Ayarlar → Veri ve
yedek**'ten elle yedek alabilir, yedeğin ikinci bir diske de kopyalanmasını ayarlayabilir ve bir yedeği geri
yükleyebilirsiniz.

![Veri ve yedek](guide/tr/26_settings_data.png)

> **Kural:** Yedek bilgisayarın kendi diskinde dururken disk bozulursa yedek de gider. İkinci kopyanın başka bir
> diskte ya da ağ klasöründe olduğundan emin olun.

### E-posta bildirimleri

**Ayarlar → Bildirim ve arka plan**: SMTP sunucusu girilirse atama, gecikme, onay bildirimleri e-postayla da gider;
günlük yönetim özeti ve haftalık Excel raporu gönderilebilir. **Deneme e-postası** ile ayarı sınayın.

### Web ve telefon

**Ayarlar → Web sunucusu**: programı çalıştıran bilgisayar, aynı ağdaki telefon, tablet ve diğer bilgisayarlara
tarayıcıdan açılır. Aynı veriler, aynı kurallar. Yalnız **web erişimi** verilen kullanıcılar girer.

![Web sunucusu](guide/tr/27_settings_web.png)

- Tarayıcı ilk açılışta *bağlantı gizli değil* derse giriş sayfasındaki bağlantıdan cihaza **sertifikayı** kurun.
- Web'de **Masaüstü bildirimlerini aç** derseniz, sekme arka plandayken de yeni işler Windows bildirimi olarak gelir.
- Veritabanı tek bilgisayardadır; başka bilgisayarlar dosyayı paylaşmaz, tarayıcıdan bağlanır.

## 21. Yönetici kontrol listesi

| Ne zaman | Kim | Ne yapılır |
|---|---|---|
| Her gün | Birim yöneticisi | Panelim → *Yapmanız gerekenler*: onaylar, talepler, nedeni eksik gecikmeler |
| Her gün | Birim yöneticisi | *Atadığım işler*: işi henüz görmeyenler |
| Her hafta | Birim yöneticisi | Yönetim paneli: geciken işler, haftalık faaliyet, iş yükü |
| Her hafta | Birim yöneticisi | Risk ve aksiyon: geciken aksiyonlar, doğrulanacak aksiyonlar, bekleyen kararlar |
| Her ay | Birim yöneticisi | Raporlar: gecikme nedenleri (Pareto), kapanış kalitesi, akış ve darboğaz; bir sürüm kaydedin |
| Her ay | Sistem yöneticisi | Veri kalitesi raporu; ayrılan / gelen personel; yedeğin ikinci diskte olduğu |
| Her yıl başı | Sistem yöneticisi | Resmî tatiller; listelerin (kategori, hat, makine) temizliği |

<!-- group: Yardım -->
## 22. Sık karşılaşılan durumlar

| Mesaj ya da durum | Ne yapmalı |
|---|---|
| *İş plan başlangıcından (…) … iş günü sonra başlıyor: geç başlamanın nedenini girin* | **Başlat** penceresinin altındaki neden kodunu ve açıklamayı doldurun. |
| *Termin (…) geçti: önce nedenini girin* | **Güncelle**'de neden kodu, açıklama, sıradaki adım ve takip tarihini girin. |
| *Takip tarihi (…) geçti: önce nedenini girin* | Nedeni girin ve yeni bir takip tarihi verin. |
| *İş ilk terminden (…) sonra bitiyor: gecikme nedenini girin* | **Tamamlandı** penceresinde gecikme nedenini seçin. |
| *İşi yalnız sorumlusu başlatır* | İşi sorumlusu başlatır. Sorumlu değişmeliyse yönetici **Düzenle** ile değiştirir ya da sorumlu **Talep → İş devri** açar. |
| *Bu işin kapanışı için kanıt gerekli: önce fotoğraf veya belge ekleyin* | **Dosyalar** sekmesine fotoğraf ya da belge ekleyin, sonra tamamlayın. |
| *Bu iş için karar bekleyen aynı türde bir talep zaten var* | Yöneticinin kararını bekleyin; kartın **Talepler** sekmesinde durumu görünür. |
| *Bu iş siz açtıktan sonra başka biri tarafından değiştirildi* | Kart yenilendi; değişikliği görüp yeniden kaydedin. |
| *Termin (…) geçmiş: yeniden açılan iş için yeni termin girin* | **Yeniden aç** penceresinde ileri bir termin seçin. |
| Bildirim gelmiyor | Panelim'deki bildirimler her zaman gelir. E-posta için adresiniz kayıtlı ve e-posta ayarlı olmalı. |
| Bir sayfayı göremiyorum | Rolünüz o sayfaya izin vermiyor olabilir; sistem yöneticisine sorun. |
| Hesabım kilitlendi | 5 dakika bekleyin ya da sistem yöneticisi parolanızı sıfırlasın. |

## 23. Kısa yollar

| Tuş | Ne yapar |
|---|---|
| [[Ctrl+K]] | Genel arama: menü, iş, kişi, birim |
| [[Ctrl+1]] … [[Ctrl+9]] | Menüdeki sayfalara geç |
| [[Ctrl+B]] | Kenar menüsünü daralt / genişlet |
| [[Ctrl+F]] | Açık sayfada ara |
| [[F5]] | Sayfayı ve uyarıları yenile |
| [[F1]] | Klavye kısayolları |
| [[Enter]] | Seçili kaydı aç, formu kaydet |
| [[Esc]] | Aramayı / açılır pencereyi kapat |
| [[Ctrl+C]] | Tabloda seçili satırları kopyala |
| [[/]] | Bu kılavuzda bölüm ara |

## 24. Sözlük

| Kelime | Anlamı |
|---|---|
| **Açan** | İşi açan kişi (yönetici ya da öneren personel). |
| **Aksiyon** | Bir riski azaltmak ya da gecikmeyi gidermek için yapılacak iş: kim, neyi, ne zamana kadar. |
| **Askıda** | Yönetici kararıyla durdurulmuş iş. |
| **Beklemede** | İşi yapanın bildirdiği bir engel yüzünden ilerleyemeyen iş. |
| **Birim** | Bakım ekibinin bir bölümü (Mekanik, Elektrik…). |
| **Destek personeli** | İşe yardım eden kişi; işi görür, not ve dosya ekler, iş sorumlusunda kalır. |
| **Güncel termin** | Nedeni yazılarak değiştirilmiş termin. |
| **Hat / bölge** | İşin yapıldığı yer. |
| **İlk termin** | İş atanınca sabitlenen termin; hiç değişmez. |
| **İş günü** | Hafta sonu ve tatil dışındaki gün; bütün süreler bununla sayılır. |
| **Kalıcı / geçici çözüm** | Kapanışta seçilir; geçici çözümler kapanış kalitesi raporunda izlenir. |
| **Kapanış onayı** | Tamamlanan işin yönetici tarafından kontrol edilmesi. |
| **Kritik yol** | Biri gecikirse bütün zinciri geciktiren bağlı işler. |
| **Mühür** | Geçmiş, notlar ve denetim kaydının değiştirilmediğini gösteren koruma. |
| **Pareto** | Nedenlerin en sıktan aza sıralanması; az sayıda neden gecikmelerin çoğunu açıklar. |
| **Takip tarihi** | Sıradaki adımın hedef tarihi; işin ara hedefi. |
| **Talep** | Yöneticinin kararını gerektiren istek (termin, devir, destek, parça…). |
