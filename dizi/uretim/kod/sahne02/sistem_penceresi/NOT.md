# Sistem penceresi, yeni tasarım (1 Ocak 2027)

Eski altın çerçeveli, vitraylı tasarımın yerine geçer. Her şey ücretsiz araçla bu makinede çizildi: HTML/SVG + Chromium, numpy/scipy, Blender 5.3.1.

## Dosyalar
| Dosya | Ne |
|---|---|
| `durum.png`, `yetenek.png`, `seviye_atlama.png`, `gorev.png`, `hasar.png` | 1920x1080 tanıtım kareleri |
| `pencere.mp4` | 9,9 sn, 24 kare/sn, 1920x1080: çizgiden açılma, sayma, sekme geçişi, EXP dolması, seviye atlama, kapanma |
| `sahne.png` | pencere Blender'daki ormanda, ışığı çevreye ve ele vuruyor |
| `pencere.html` | tasarımın kendisi: `kur(t, veri, mod)` t saniyesindeki görüntüyü çizer |
| `veri/*.json` | içerik. Yazı ve sayı yalnız buradan değişir |
| `ciz.cjs` | `node ciz.cjs MOD VERI KLASOR t0 t1 [fps] [kat]` saydam PNG kareler. Mod: film, durum, yetenek, seviye, bildirim. `kat` 0 arka, 1 cam, 2 yazı |
| `kareler.py` | `kareler.py KARELER CIKTI.mp4 FON.png` buzlu cam, parıltı, çevreye vuran ışık |
| `sahne_yeni.py` | Blender: `pencere(ad, klasor, yer, yon, en, kare=N)` üç katmanlı pencere kurar. `kare=N` verilirse dizi oynar |
| `film.sh`, `durak.sh` | videoyu ve kareleri baştan üretir |

## Üç yön ve seçim (`d/yon.jpg`)
- **A, kesik plakalar (seçildi):** ayrı ayrı eğik cam plakalar. Silueti uzaktan tanınıyor, plakalar tek tek açılabildiği için hareketi en zengin olan bu.
- **B, altıgen grafik:** orta boş kalıyor, seviye 1'in düşük sayıları grafikte sönük duruyor, bu grafik türü çok kullanılmış.
- **C, ışık sütunları:** güzel, ama "DAYANIKLILIK" sütun altına sığmak için 28 px'in altına iniyor.

Özgünlük: düz dikdörtgen mavi çerçeve yerine 12 derece eğik, kesik köşeli plakalar; simgeler bu iş için sıfırdan çizildi.

## Ölçülen
- En küçük yazı: 30,6 px (1920 genişlikte, sınır 28).
- Yazı çakışması: `ciz.cjs` her karede bütün yazı kutularını 8 px payla karşılaştırır. Duran ekranların beşinde çakışma 0. Seviye atlamada arkadaki pencere %6 saydamlığa çekilir. Sekme geçişinde iki sekme birbirinin içinden kayarken birkaç kare üst üste gelir, biri saydamlaşırken öteki açılır.

## Kurallarla ilgili, karar gereken
`dizi/stat-sistemi.md` eski statları (İrade, Kavrayış, Kut) ve "bedava puan dağıtımı yoktur" kuralını taşıyor. İstenen yeni pencerede altı stat ve dağıtılabilir puan var. Burada şu varsayımlar kullanıldı:
- Zeka = eski Kavrayış, Şans = eski Kut, Algı yeni (seviye 1'de 5, seviye 2'de 6: benim önerim). İrade pencereden çıktı.
- Seviye 1: Güç 4, Dayanıklılık 3, Çeviklik 5, Zeka 6, Şans 1, Algı 5. Seviye 2: 6, 7, 9, 9, 3, 6 (bölüm 3 satırı).
- CAN = Dayanıklılık x 10, MANA = Zeka x 5: öneri, kaynağı yok.
- Puan: "ne yaparsan o artar" kalsın, seviye atlayınca ayrıca 3 puan gelsin: öneri.
- Yetenek yüzdeleri (14, 9, 2), kilit seviyeleri (3, 5, 6), 20 EXP ödülü ve "Diğer Dünyalı" unvanı örnektir. Bölüm 1'de Ateş %1, öbürleri %0 olmalı.

## stat-sistemi.md'ye girecek metin
> **Görünüş.** Pencere havada duran üç ayrı koyu cam plakadır: üstte ad ve seviye, altta solda barlar, sağda statlar. Plakalar 12 derece eğik, köşeleri kesiktir. Kenar ışığı buz mavisinden mora geçer, üzerinde bir ışık noktası sürekli dolaşır. Üç katman vardır: arkada ızgara, yankı çizgileri ve parçacık, ortada cam, önde yazı. Altın yalnız yeni kazanılan şeyde görünür (artan stat, puan, ödül). Uyarıda bütün pencere kırmızıya döner ve bir kez sarsılır.
>
> **Hareket.** Pencere ince bir ışık çizgisinden açılır, yazılar soldan akar, sayılar sayar, barlar dolar (yaklaşık 1,3 saniye). Açıkken hafifçe süzülür ve titreşir. Kapanırken yine çizgiye iner (yarım saniye).
>
> **Sekmeler.** DURUM: ad, sınıf, unvan, seviye, EXP, CAN, MANA, altı stat (Güç, Dayanıklılık, Çeviklik, Zeka, Şans, Algı), dağıtılabilir puan. YETENEKLER: simge, ad, seviye, ustalık yüzdesi, kilitli yuvalar.
>
> **Bildirimler.** Görev, seviye atlama ve uyarı aynı plakanın tek parça halidir.
>
> **Okunurluk.** 1920 genişlikte en küçük yazı 28 px. Hiçbir yazı sayıya değmez.

## Lisans
Yazı tipi Saira, SIL Open Font License 1.1 (Google Fonts, `font/saira_OFL.txt`): ticari videoda kullanılabilir. Simge ve çizimler bu iş için yazıldı. Orman sahnesinin Poly Haven varlıkları CC0, ayrıntı `../LISANS.md`. Sahnedeki el Humanoit taslağından: depoya konmaz.
