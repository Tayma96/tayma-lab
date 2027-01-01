# Sistem penceresi, yeni tasarım (1 Ocak 2027)

Eski altın çerçeveli, vitraylı tasarımın yerine geçer. Her şey ücretsiz araçla bu makinede çizildi: HTML/SVG + Chromium, numpy/scipy, Blender 5.3.1.

## Dosyalar
| Dosya | Ne |
|---|---|
| `durum.png`, `yetenek.png`, `bildirim_*.png` | 1920x1080 tanıtım kareleri |
| `bildirim_seviye / gorev / basarili / basarisiz / yetenek.mp4` | beş bildirim, 2,4 sn, 24 kare/sn, 1920x1080, ormanda ve parıltılı |
| `saydam/AD/f_*.png`, `saydam/AD.mov` | aynı bildirimlerin saydam katmanı (PNG dizisi ve ProRes 4444). Parıltı içinde değildir, onu `kareler.py` ya da Blender'daki parlama ekler |
| `pencere.mp4` | 9,9 sn, 24 kare/sn, 1920x1080: çizgiden açılma, sayma, sekme geçişi, EXP dolması, seviye atlama, kapanma |
| `sahne.png` | pencere Blender'daki ormanda, ışığı çevreye ve ele vuruyor |
| `pencere.html` | tasarımın kendisi: `kur(t, veri, mod)` t saniyesindeki görüntüyü çizer |
| `veri/*.json` | içerik. Yazı ve sayı yalnız buradan değişir |
| `ciz.cjs` | `node ciz.cjs MOD VERI KLASOR t0 t1 [fps] [kat]` saydam PNG kareler. Mod: film, durum, yetenek, seviye, bildirim (veri `b_gorev` vb). `kat` 0 arka, 1 cam, 2 yazı |
| `kareler.py` | `kareler.py KARELER CIKTI.mp4 FON.png` buzlu cam, parıltı, çevreye vuran ışık |
| `sahne_yeni.py` | Blender: `pencere(ad, klasor, yer, yon, en, kare=N)` üç katmanlı pencere kurar. `kare=N` verilirse dizi oynar |
| `film.sh`, `bildirim.sh [ad...]` | ana videoyu ve bildirimleri baştan üretir |

## Kullanım kuralları (kullanıcı kararı)
- Görünüş onaylandı ("Pencere görünüşü iyi"), tasarım değişmez.
- Pencere Göktürk "Özellikler" deyince açılır. `pencere.mp4` kare 1, sözün bittiği kareye konur; ışık çizgisi sonraki karede başlar.
- Sistem isim söylemez, hitap etmez, öğüt vermez. Yalnız beş kalıp: SEVİYE ATLADIN, YENİ GÖREV AKTİF, GÖREV BAŞARILI, GÖREV BAŞARISIZ, YENİ YETENEK AÇILDI. Kalıplar `pencere.html` içinde sabittir, altına yalnız ad, ödül, seviye ve sayı yazılır. İsim sadece durum penceresindeki ad alanında durur.
- Eski "UYARI / Yaralandın" ekranı bu listede olmadığı için kaldırıldı. Yaralanma CAN barından okunur.
- Bildirim daha uzun dursun istenirse `veri/b_AD.json` içine `"kapan": 3` (saniye), `bildirim.sh` içinde 2.4 yerine 3.45 yazılır. Seviye için `durum.json` içinde `kapanS`. Ses vuruşu için: başlık 0,35-0,70 sn'de akar, simge 0,25'te oturur, seviye rakamı 0,62-0,90'da çarpar, kapanma 1,95'te başlar (seviyede 2,0).

## Üç yön ve seçim (`d/yon.jpg`)
- **A, kesik plakalar (seçildi):** ayrı ayrı eğik cam plakalar. Silueti uzaktan tanınıyor, plakalar tek tek açılabildiği için hareketi en zengin olan bu.
- **B, altıgen grafik:** orta boş kalıyor, seviye 1'in düşük sayıları grafikte sönük duruyor, bu grafik türü çok kullanılmış.
- **C, ışık sütunları:** güzel, ama "DAYANIKLILIK" sütun altına sığmak için 28 px'in altına iniyor.

Özgünlük: düz dikdörtgen mavi çerçeve yerine 12 derece eğik, kesik köşeli plakalar; simgeler bu iş için sıfırdan çizildi.

## Ölçülen
- En küçük yazı: 30,6 px (1920 genişlikte, sınır 28).
- Yazı çakışması: `ciz.cjs` her karede bütün yazı kutularını 8 px payla karşılaştırır. Duran ekranlarda ve dört görev/yetenek bildiriminde çakışma çıkmadı. Seviye atlamada arkadaki pencere %6 saydamlığa çekilir. Sekme geçişinde iki sekme birbirinin içinden kayarken birkaç kare üst üste gelir, biri saydamlaşırken öteki açılır.

## Kurallarla ilgili, karar gereken
`dizi/stat-sistemi.md` eski statları (İrade, Kavrayış, Kut) ve "bedava puan dağıtımı yoktur" kuralını taşıyor. İstenen yeni pencerede altı stat ve dağıtılabilir puan var. Burada şu varsayımlar kullanıldı:
- Zeka = eski Kavrayış, Şans = eski Kut, Algı yeni (seviye 1'de 5, seviye 2'de 6: benim önerim). İrade pencereden çıktı.
- Seviye 1: Güç 4, Dayanıklılık 3, Çeviklik 5, Zeka 6, Şans 1, Algı 5. Seviye 2: 6, 7, 9, 9, 3, 6 (bölüm 3 satırı).
- CAN = Dayanıklılık x 10, MANA = Zeka x 5: öneri, kaynağı yok.
- Puan: "ne yaparsan o artar" kalsın, seviye atlayınca ayrıca 3 puan gelsin: öneri.
- Yetenek yüzdeleri (14, 9, 2), kilit seviyeleri (3, 5, 6), 20 EXP ödülü ve "Diğer Dünyalı" unvanı örnektir. Bölüm 1'de Ateş %1, öbürleri %0 olmalı.

## stat-sistemi.md'ye girecek metin
> **Görünüş.** Pencere havada duran üç ayrı koyu cam plakadır: üstte ad ve seviye, altta solda barlar, sağda statlar. Plakalar 12 derece eğik, köşeleri kesiktir. Kenar ışığı buz mavisinden mora geçer, üzerinde bir ışık noktası sürekli dolaşır. Üç katman vardır: arkada ızgara, yankı çizgileri ve parçacık, ortada cam, önde yazı. Altın yalnız yeni kazanılan şeyde görünür (artan stat, puan, ödül). Kırmızı yalnız CAN barında ve başarısız görevde kullanılır.
>
> **Hareket.** Pencere ince bir ışık çizgisinden açılır, yazılar soldan akar, sayılar sayar, barlar dolar (yaklaşık 1,3 saniye). Açıkken hafifçe süzülür ve titreşir. Kapanırken yine çizgiye iner (yarım saniye).
>
> **Sekmeler.** DURUM: ad, sınıf, unvan, seviye, EXP, CAN, MANA, altı stat (Güç, Dayanıklılık, Çeviklik, Zeka, Şans, Algı), dağıtılabilir puan. YETENEKLER: simge, ad, seviye, ustalık yüzdesi, kilitli yuvalar.
>
> **Açılış.** Göktürk "Özellikler" deyince açılır, sözün bittiği karede başlar.
>
> **Sistemin dili.** Sistem isim söylemez, hitap etmez, öğüt vermez, sohbet etmez. Yalnız şu kalıpları kullanır: SEVİYE ATLADIN, YENİ GÖREV AKTİF, GÖREV BAŞARILI, GÖREV BAŞARISIZ, YENİ YETENEK AÇILDI. Kalıbın altında yalnız veri durur: görev veya yetenek adı, ödül, seviye, sayı, bar.
>
> **Bildirimler.** Hepsi aynı plakanın tek parça halidir ve yaklaşık 2,4 saniye sürer. Yeni görev ve yeni yetenek buz mavisi ve mor. Başarılı görev altın ve mavi: ışık halkası yayılır, parçacık saçılır. Başarısız görev kırmızı: bir kez sarsılır, ışığı titreyip söner ve çizgiye inmeden aşağı düşer. Seviye atlama rakamın çarpmasıyla gelir, ardından artan statlar altına döner.
>
> **Okunurluk.** 1920 genişlikte en küçük yazı 28 px. Hiçbir yazı sayıya değmez.

## Lisans
Yazı tipi Saira, SIL Open Font License 1.1 (Google Fonts, `font/saira_OFL.txt`): ticari videoda kullanılabilir. Simge ve çizimler bu iş için yazıldı. Orman sahnesinin Poly Haven varlıkları CC0, ayrıntı `../LISANS.md`. Sahnedeki el Humanoit taslağından: depoya konmaz.
