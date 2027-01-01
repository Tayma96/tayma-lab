# Çekim planı: Bölüm 1, sahne 2 (uyanış ve goblin)

Toplam **1718 kare, 71,6 saniye, 30 plan**. 24 kare/sn, 960x480 (2:1). Ortalama plan 2,4 saniye. Kare numaraları 1 ile başlar.

Kare taslağı (bütün planların ilk ve son karesi, gerçek mercek ve konumla hesaplandı): `kare_taslagi.png`. Yer planı: `yer_plani.png`. Kamera değerleri makine için: `kameralar.json`. Veri ve denetim: `uret/planlar.py`, `uret/uret.py`, `uret/md.py` (süre veya konum değişirse yalnız `planlar.py` düzeltilir, `md.py` çalıştırılır).

## 1. Yer ve yön
Yerel koordinat: yer z=0, Göktürk'ün uyandığı nokta (0; 0), +Y çalı ve orman, +X kamera tarafı. Birim metre.

**Doğa dosyasına yerleştirme** (`s2/doga/sahne1.py` dosyasının 1 Ocak sabahki hâlinden hesaplandı, çizilerek denenmedi): yerel (x; y) noktası dünyada **(13 + y; 8 - x)** olur, yani sağ orman kenarı. Yerel dünya -90° döndürülür. Böylece:
- Güneş çalının arkasında, solda: yönü +Y'den 34° sola, 9,5° yüksek. Goblin ters ışıkta siluet, Göktürk'ün yüzü sıcak ¾ ön ışıkta.
- Taş kapı (-8; -16): Göktürk'ün arkasında, yüz planlarında başının çevresinde bulanık çerçeve.
- İki ay, karlı dağ ve vadi -X yönünde: bütün yan planların arka planı.
- Zemin (arazi işleviyle hesaplandı, `uret/arazi.py`): H(13; 8) = -0,05. Yol boyunca fark -3..+9 cm, kapıda +5 cm. Düz sayılır, ayaklar yine de zemine oturtulur.
- **Aylar kapanıyor:** dünya (23; 33), (24,5; 39), (26; 29) ve (20,5; 20) noktasındaki dört ağaç P08, P19 ve P28'de büyük ayın önüne geliyor veya kenarına değiyor. Bu sahnede gizlenir veya 8 m sağa alınır. Güneşin yönünde (±10°) yakın ağaç yok; dal gölgesi çizimde bakılmalı.
- Otların sık halkası dünya (0; 0) çevresinde kurulu. Halka merkezi (13; 8) noktasına taşınmalı.

**Hayvan patikası** (zorunlu): x -0,9..+0,9, y -9..+6,5 arasında ot 6-10 cm. Gerekçesi var (goblinin yolu), yüz ve ayak görünür, ot bedene girmez, çizim ucuzlar. Uzun ot ve çiçek bunun dışında, yalnız her kameranın önünde 5-10 tane. Yattığı yerde 0,6 m yarıçap basık çim.

**Çalı:** iki ayrı küme, merkezleri (-1,35; 5,35) ve (0,62; 5,45), arada 55 cm boşluk. Goblin yalnız bu boşluktan geçer, öndeki eğreltiler ayrı parça ve elle oynatılır.

![Yer planı](yer_plani.png)

```
          +Y  orman, güneş 34° solda
     [çalı A]  G  [çalı B]        y=5,4
               |
               v  goblinin yolu
               o  (0; 0) uyanma       <- kameralar hep bu tarafta (+X) ->
               |
               |  kaçış
      -3,5  1. düşüş (bacağa çizik)
      -6,8  2. düşüş, geri sürünme -7,45
  okçu (-5,5; -15,5)
 [taş kapı (-8; -16)]
          -Y        -X: vadi, dağ, iki ay
```

**180 derece:** çizgi, Göktürk ile çalı arasındaki Y eksenidir. Kamera hep +X tarafında veya çizginin üstünde. Göktürk solda ve sağa bakar, goblin sağda ve sola gider. P29'da başını okçuya çevirir, çizgi onun bakışıyla birlikte taşınır: ilk kez sola bakar.

**Ölçüler:** plan, Göktürk'ü yaklaşık 1,50 m (göz 1,40), goblini 1,45 m (kambur, baş merkezi 1,20) sayar. Model farklıysa kamera yüksekliği aynı farkla kaydırılır.

## 2. Kamera kurulumları (ışık ve ot bir kez ayarlanır, tekrar kullanılır)
| Kurulum | Planlar | Kare |
|---|---|---|
| Ü (üstten) | P01, P02 | 132 |
| Y (yan, yere yakın) | P03 | 60 |
| A (yüz, ¾) | P04, P06, P11, P16 | 252 |
| D (ayrıntı) | P05, P21 | 48 |
| B (orta plan, ayakta) | P07, P13 | 156 |
| G (geniş, vinç) | P08 | 84 |
| N (çizginin üstü) | P09 | 90 |
| O (omuz üstü) | P10 | 30 |
| Ç (çalı, tele) | P12, P14 | 86 |
| L (yere yakın, goblin) | P15, P18 | 96 |
| T (yer, ayaklar) | P17 | 40 |
| Y (yan, kayan kamera) | P19, P23 | 110 |
| K (karşıdan, yerde) | P20 | 30 |
| K (karşıdan, geri kaçan) | P22 | 62 |
| Z (Göktürk'ün gözü) | P24, P26 | 126 |
| H (goblinin üstünden) | P25 | 44 |
| Y2 (yan, goblin) | P27 | 78 |
| Y (yan) | P28 | 50 |
| S (arkadan, yerde) | P29 | 84 |
| Z2 (Göktürk'ün gözü) | P30 | 60 |

## 3. Özet tablo
| Plan | Ad | Kare | Saniye | Süre | Mercek | Çizim | Bulanıklık |
|---|---|---|---|---|---|---|---|
| P01 | Beyazdan göze | 1-54 | 0,00-2,25 | 54 | 100 mm | ucuz | kapalı |
| P02 | Çiçeklerin içinde | 55-132 | 2,25-5,50 | 78 | 35 mm | orta | açık |
| P03 | Doğruluş, yandan | 133-192 | 5,50-8,00 | 60 | 35 mm | ucuz | kapalı |
| P04 | Ahh, başım | 193-258 | 8,00-10,75 | 66 | 75 mm | ucuz | kapalı |
| P05 | Toprak | 259-288 | 10,75-12,00 | 30 | 85 mm | pahalı | kapalı |
| P06 | Neredeyim lan ben? | 289-354 | 12,00-14,75 | 66 | 65 mm | ucuz | kapalı |
| P07 | Memur beeey! | 355-414 | 14,75-17,25 | 60 | 40 mm | ucuz | kapalı |
| P08 | İki ay | 415-498 | 17,25-20,75 | 84 | 24 mm | pahalı | kapalı |
| P09 | Öldüm mü yoksa? | 499-588 | 20,75-24,50 | 90 | 85 mm | ucuz | kapalı |
| P10 | Çalı oynadı | 589-618 | 24,50-25,75 | 30 | 40 mm | orta | kapalı |
| P11 | Merhaba? | 619-660 | 25,75-27,50 | 42 | 65 mm | ucuz | kapalı |
| P12 | Siluet | 661-704 | 27,50-29,33 | 44 | 70 mm | ucuz | kapalı |
| P13 | Ufaklık, iyi misin? | 705-800 | 29,33-33,33 | 96 | 45 mm | ucuz | kapalı |
| P14 | Kulaklar açılır | 801-842 | 33,33-35,08 | 42 | 85 mm | ucuz | kapalı |
| P15 | Goblin çıkar | 843-908 | 35,08-37,83 | 66 | 24 mm | orta | kapalı |
| P16 | Hasiktir | 909-986 | 37,83-41,08 | 78 | 50 mm | ucuz | kapalı |
| P17 | Koca ayakkabı | 987-1026 | 41,08-42,75 | 40 | 32 mm | orta | kapalı |
| P18 | Haykırış | 1027-1056 | 42,75-44,00 | 30 | 55 mm | ucuz | açık |
| P19 | Kaçış ve düşüş | 1057-1118 | 44,00-46,58 | 62 | 28 mm | pahalı | açık |
| P20 | Goblin havada | 1119-1148 | 46,58-47,83 | 30 | 24 mm | orta | açık |
| P21 | İnce çizik | 1149-1166 | 47,83-48,58 | 18 | 60 mm | ucuz | açık |
| P22 | Kalk, kalk | 1167-1228 | 48,58-51,17 | 62 | 32 mm | orta | açık |
| P23 | Bacak boşalır | 1229-1276 | 51,17-53,17 | 48 | 38 mm | orta | açık |
| P24 | Onun gözünden | 1277-1348 | 53,17-56,17 | 72 | 24 mm | orta | açık |
| P25 | Dur! Yapma! | 1349-1392 | 56,17-58,00 | 44 | 50 mm | ucuz | kapalı |
| P26 | Bıçak kalkar, ok gelir | 1393-1446 | 58,00-60,25 | 54 | 24 mm | ucuz | açık |
| P27 | Goblin anlamaz | 1447-1524 | 60,25-63,50 | 78 | 60 mm | ucuz | açık |
| P28 | Düşüş | 1525-1574 | 63,50-65,58 | 50 | 36 mm | orta | açık |
| P29 | Memur... bey? | 1575-1658 | 65,58-69,08 | 84 | 50 mm | ucuz | kapalı |
| P30 | Sisteki karaltı | 1659-1718 | 69,08-71,58 | 60 | 35 mm | ucuz | kapalı |

"Çizim" sütunu tahmindir, ölçülmedi. Hareket bulanıklığı yalnız hızlı planlarda açılır (rehber, bölüm 10: yakın planda çizim süresini 2-3 kat artırdı).

## 4. Bütün planlar için kurallar
- **Durağan olmasın:** rüzgâr kesintisiz (otta dalga, saçta, yakada). Her planda üç hareket: karakter, çevre, kamera. Tek istisna P26'daki 13 karelik bilerek donma.
- **Konuşma belli olsun:** ağız `s2/konusma/konus2.py` ile, kayıt gelince kaydın yüksekliğiyle sürülür. Söz ağzı açık gösteren planda söylenir, el ağzın önüne gelmez. Her replikte kaş, baş ve el de konuşur. İç seste ağız kapalı.
- **Sıra:** göz, nefes, kaş, ağız, baş, omuz, el. Sağ ve sol aynı karede başlamaz (1-2 kare fark). Göz 1-2 karede sıçrar.
- **Ağırlık:** ayak önce basar, beden sonra durur. Basan ayak kaymaz.
- **Kumaş:** her plan 20 kare önceden başlatılır (kumaş oturmuş olsun). Yırtık paça P21'den sonra hep yırtık, düşük omuz P22'den sonra hep düşük, çamurlu sağ el P06'dan sonra hep çamurlu.
- **Yara:** yalnız 5-6 cm'lik ince çizik. P21'de kansız, P24'te ince kırmızı çizgi. Yakın plan yok.
- **Çarpışma:** her hareketten sonra `animation-clip-check`. En tehlikeli yerler: P04 parmak-saç, P05 parmak-toprak, P15 goblin-dal, P21 bıçak-paça, P26-P28 ok-kumaş.

## 5. Planlar
Oyunculuk kareleri sahne numarasıdır.

### P01 Beyazdan göze  |  kare 1-54  |  0,00-2,25 sn  |  54 kare

- **Ölçek ve açı:** Çok yakın plan (tek göz). Tam tepeden, göz düzlemine dik. 100 mm, f/4. Kurulum Ü (üstten).
- **Kamera:** (0,10; -0,70; 0,62) → (0,08; -0,71; 0,53), baktığı nokta (0,03; -0,72; 0,16) → (0,03; -0,72; 0,16), resmin üstü -Y. 9 cm yavaş alçalma, hiç durmaz.
- **Yerler (kalça):** Göktürk (0,00; 0,00).
- **Çizgi:** Nötr (tepeden). Resmin üstü = başının tepesi.
- **Odak:** İris. Kirpik ucu hafif dışarıda.
- **Işık:** Başta pozlama +5 durak (açılış filminin beyazı), 1-26 arasında normale iner. Güneş -34° soldan, 9,5° yükseklikte: kirpik gölgesi yanağa uzun düşer.
- **Replik:** 1. "Ben... masumum..." kare 51-91
- **Oyunculuk:**
  - 1-14: Resim neredeyse tam beyaz. Yalnız kapalı göz kapağının ince çizgisi seçilir.
  - 15-26: Beyaz çekilir. Kapak titrer, göz küresi kapağın altında iki kez sağa sola kayar (rüyadaki gibi).
  - 27-30: Göz 4 karede açılır: önce üst kapak, 1 kare sonra alt kapak.
  - 30-38: Göz bebeği büyükten küçüğe iner. Gözün üstünde parlak gökyüzü yansır.
  - 39-42: Yavaş, ağır bir kırpma.
  - 43-54: Göz odağını arar: 3 küçük sıçrama (her biri 1-2 kare). Kaş içe çekilir, ağrı başlar.
- **Kumaş:** Yakanın ucu resmin alt köşesinde nefesle 2-3 mm kalkar.
- **Çevre:** Bir çiy damlası bulanık ön planda ottan kayar (30-44). Bir saç teli rüzgârla kirpiğe değer.
- **Efekt:** Beyazdan çıkış, çiy damlası.
- **Kesme nedeni:** "Ben..." sesi bu planın son 4 karesinde başlar (J kesme), göz sesi arar.
- **Neden durağan değil:** Pozlama, göz bebeği, kirpik, damla ve kamera aynı anda oynuyor.
- **Risk:** Gözün yakın plan dokusu. **Ucuz yedek:** Mercek 70 mm, iki göz ve kaş birlikte.

### P02 Çiçeklerin içinde  |  kare 55-132  |  2,25-5,50 sn  |  78 kare

- **Ölçek ve açı:** Orta genişten yakına (o kameraya doğru kalkar). Tam tepeden başlar, önden üstten bakışla biter. 35 mm, f/4. Kurulum Ü (üstten).
- **Kamera:** (0,05; -0,30; 2,55) → (0,12; 1,35; 1,55), baktığı nokta (0,02; -0,38; 0,00) → (0,00; -0,05; 0,62), resmin üstü -Y. 1-46 çok yavaş süzülür ve 8° döner (baş dönmesi), 47-78 hızlı bir yayla önüne iner: o kalkarken kamera onu karşılar.
- **Yerler (kalça):** Göktürk (0,00; 0,00) → (0,00; 0,00).
- **Çizgi:** Nötr. Dönüş sonunda başı resmin üstünde, hafif solda.
- **Odak:** Yüz. 56. kareden sonra yüzle birlikte 0,6 m yaklaşır.
- **Işık:** Alçak güneş soldan yalar: her çiçeğin ve otun uzun gölgesi üstünden geçer. Sis gölgeleri yumuşatır.
- **Replik:** 2. "Ben bir şey yapmadım!" kare 112-141
- **Oyunculuk:**
  - 55-66: Sırtüstü. Kocaman gömleğin içinde küçük bir beden. Gözler yarım. Sağ eli alnına gider, kol yeni parmaklarını geçtiği için alnına önce kumaş değer.
  - 55-92: "Ben... masumum..." Ağız uykulu ama belli açılır. "m" seslerinde dudak tam kapanır. Başını iki yana sallar, sol elin parmakları otu çimdikler.
  - 93-109: Susar. Gözler bir anda kocaman. Göğüs dolar, hatırladı: polis.
  - 110-132: Yüzü kameraya doğru fırlar: önce karın kasılır, baş öne gelir, sonra dirsekler iter. "BEN BİR ŞEY YAPMADIM!" cümlesi 58. karede başlar, ağız en geniş açıklığında.
- **Kumaş:** Gömleğin etekleri çiçeklerin üstüne yayılmış. Kalkarken göğüste gerilir, sırtı ottan 3-4 kare geç ayrılır, üstündeki yapraklar kayar.
- **Çevre:** Kenardaki çiçekler içeri eğilir, bir kelebek resmin bir köşesinden çıkar. Kalkışta çevredeki otlar dışa açılır.
- **Efekt:** Kalkarken 15-20 çiy damlası sıçrar.
- **Kesme nedeni:** Hareketin üstünde, cümlenin ortasında kes (78. kare): bağırış yandan sürer.
- **Neden durağan değil:** Kamera döner ve alçalır, karakter kameraya fırlar.
- **Risk:** Kumaş ile ot iç içe geçebilir. **Ucuz yedek:** Gövdenin altındaki 0,6 m yarıçapta ot yerine basık, kısa çim ağı.

### P03 Doğruluş, yandan  |  kare 133-192  |  5,50-8,00 sn  |  60 kare

- **Ölçek ve açı:** Orta geniş. Yerden 42 cm, hafif alttan. 35 mm, f/2,8. Kurulum Y (yan, yere yakın).
- **Kamera:** (2,75; 0,50; 0,42) → (2,35; 0,42; 0,50), baktığı nokta (0,00; -0,05; 0,58) → (0,00; -0,05; 0,62). 40 cm yavaş yaklaşma.
- **Yerler (kalça):** Göktürk (0,00; 0,00).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında. Yüzü sağa bakar.
- **Odak:** Göktürk. Ön plandaki iki çiçek bulanık.
- **Işık:** Güneş arka sağdan: saçta, omuzda ve nefesinde altın kenar. Yüz gölge tarafında, gökten soğuk dolgu.
- **Replik:** 3. "Ahhh... başım..." kare 185-230
- **Oyunculuk:**
  - 133-143: "...YAPMADIM!" biter. İki eli teslim olur gibi havada, kol yenleri sallanır.
  - 144-158: Ağzı açık kalır. Soluk soluğa. Gözleri sağa, sola: polis yok, oda yok. Eller yavaşça iner.
  - 159-166: Ağrı vurur: bir göz kısılır, omuzlar kulaklara çıkar.
  - 167-192: İki eliyle başını kavrar, öne katlanır. 53. karede inleme başlar.
- **Kumaş:** Gömlek omuzdan kayar, yaka bir yana düşer. Öne katlanınca sırtta büyük kıvrımlar açılır.
- **Çevre:** Bağırışla 9 kuş ağaçlardan havalanıp resmi soldan sağa keser (4-40). Arkada sis ve karlı dağ. Aylar bu planda resim dışında, sürpriz saklanır.
- **Efekt:** Soğuk havada hafif nefes buharı.
- **Kesme nedeni:** Ağrı başlayınca yüze geçilir: geniş plandan yakına.
- **Neden durağan değil:** Kuşlar, sis, yaklaşan kamera, katlanan beden.
- **Risk:** Profilde saç ve kulak kenarı. **Ucuz yedek:** Kuş sürüsü yerine düşen yapraklar.

### P04 Ahh, başım  |  kare 193-258  |  8,00-10,75 sn  |  66 kare

- **Ölçek ve açı:** Yakın orta (göğüs üstü). Göz hizası, ¾ önden. 75 mm, f/2,8. Kurulum A (yüz, ¾).
- **Kamera:** (0,75; 1,28; 0,80) → (0,68; 1,14; 0,77), baktığı nokta (0,00; -0,05; 0,72) → (0,00; -0,05; 0,71). 16 cm çok yavaş yaklaşma.
- **Yerler (kalça):** Göktürk (0,00; 0,00).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında. Yüzü sağa bakar.
- **Odak:** Yakın göz.
- **Işık:** Güneş yüzün ¾ önünden gelir (kameradan 66° yana): yanak sıcak, öbür yanak soğuk. Otların gölgesi yüzünde gezinir.
- **Oyunculuk:**
  - 193-230: "Ahhh... başım..." "A" seslerinde çene iyice açılır, dişler görünür. Gözler sımsıkı, alın kırışık. Baş küçük bir daire çizer.
  - 231-240: Nefes verir. Sağ eli başından iner, destek almak için yere uzanır (resmin altından çıkar).
  - 241-244: El yere değer. Yüz donar, nefes kesilir.
  - 245-258: Gözler önce açılır, sonra aşağı iner. Kaşlar çatılır: bu halı değil.
- **Kumaş:** Kolunu indirince yen kayar, omuz dikişi göğsüne doğru çekilir.
- **Çevre:** Arkada, bulanıkta taş kapının kemeri başının çevresinde çerçeve olur. Tohumlar ışıkta süzülür.
- **Efekt:** Yok.
- **Kesme nedeni:** Gözü nereye bakıyorsa oraya kes.
- **Neden durağan değil:** Yüz her an değişiyor, ışık lekeleri geziniyor, kamera yaklaşıyor.
- **Risk:** Başını tutan parmaklar saçın içine girer. **Ucuz yedek:** Eller şakakta ve alında, saçın kenarında dursun.

### P05 Toprak  |  kare 259-288  |  10,75-12,00 sn  |  30 kare

- **Ölçek ve açı:** Ayrıntı (el). Yerden 15 cm. 85 mm, f/4. Kurulum D (ayrıntı).
- **Kamera:** (0,72; 0,42; 0,17) → (0,66; 0,34; 0,15), baktığı nokta (0,32; -0,05; 0,03) → (0,32; -0,05; 0,03). 10 cm kayma, ön plandaki ot hızlı geçer.
- **Yerler (kalça):** Göktürk (0,00; 0,00).
- **Çizgi:** El resmin ortasında, +X tarafından.
- **Odak:** Parmak uçları.
- **Işık:** Arkadan alçak güneş: otların kenarı ve kulak memesi gibi parmak kenarı kızıl parlar.
- **Oyunculuk:**
  - 259-266: Uzun yenden çıkan küçük parmaklar yosuna basar, et hafifçe ezilir, toprak kabarır.
  - 267-275: Parmaklar yoklar: ot, ıslak toprak, minik bir çiçek.
  - 276-281: Küçük bir böcek işaret parmağına çıkar.
  - 282-288: El yanmış gibi geri çekilir, kol yeni savrulur.
- **Kumaş:** Yenin ucu ıslanmış, koyu leke. Çekilirken toprağı süpürür.
- **Çevre:** Ot basınca eğilir, el kalkınca yavaşça doğrulur.
- **Efekt:** Çiy damlası parmağa akar, 5-6 toprak kırıntısı düşer.
- **Kesme nedeni:** El resimden fırlar, hareketin üstünde kes.
- **Neden durağan değil:** Parmak, böcek, damla.
- **Risk:** Yakın ot pahalı, parmak otun içine girer. **Ucuz yedek:** 30 kare. Yalnız 40x40 cm yosunlu toprak parçası ve 25 ot; böcek çıkarılabilir.

### P06 Neredeyim lan ben?  |  kare 289-354  |  12,00-14,75 sn  |  66 kare

- **Ölçek ve açı:** Yakın orta. Göz hizası, ¾ önden. 65 mm, f/2,8. Kurulum A (yüz, ¾).
- **Kamera:** (0,70; 1,16; 0,77) → (0,76; 1,30; 0,95), baktığı nokta (0,00; -0,05; 0,72) → (0,00; 0,00; 0,95). 52. kareye kadar 4 cm süzülür, sonra onunla birlikte kalkar.
- **Yerler (kalça):** Göktürk (0,00; 0,00).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında.
- **Odak:** Önce çamurlu el, 8. karede göze geçer.
- **Işık:** P04 ile aynı.
- **Replik:** 4. "Neredeyim lan ben?" kare 309-339
- **Oyunculuk:**
  - 289-300: Çamurlu elini yüzünün önüne getirir, sanki başkasının eliymiş gibi bakar. Parmaklarını açıp kapar.
  - 301-308: Gözler elden uzağa: ağaç, sis, dağ. Her bakışta baş biraz geriden gelir.
  - 309-339: "Neredeyim... lan ben?" Kaşların içi kalkar, ses fısıltıdan inceye kayar, "lan" kelimesinde baş öne çıkar, boş eli "ne bu" diye açılır.
  - 340-354: Dizini altına çeker, kalkmaya başlar, resmin üstünden çıkar.
- **Kumaş:** El açılınca yen bileğe sıvanır, sonra tekrar parmakların üstüne düşer.
- **Çevre:** Bir uçan tohum yüzünün önünden geçer, gözü bir an ona takılır.
- **Efekt:** Avuçtan çamur damlar.
- **Kesme nedeni:** Kalkış hareketinin üstünde.
- **Neden durağan değil:** El, göz, söz, kalkış. Yüzde dört ayrı düşünce.
- **Risk:** El yüze yakın: çarpışma. **Ucuz yedek:** El yüzden 20 cm uzakta dursun.

### P07 Memur beeey!  |  kare 355-414  |  14,75-17,25 sn  |  60 kare

- **Ölçek ve açı:** Orta plan (diz üstü). Hafif alttan. 40 mm, f/4. Kurulum B (orta plan, ayakta).
- **Kamera:** (1,25; 2,30; 0,90) → (1,05; 2,05; 1,12), baktığı nokta (0,00; 0,10; 0,95) → (0,00; 0,20; 1,08). 22 cm yükselir, 32 cm yaklaşır.
- **Yerler (kalça):** Göktürk (0,00; 0,10) → (0,00; 0,20).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında. Çalıya doğru bağırır: sesi goblini uyandıracak.
- **Odak:** Yüz.
- **Işık:** Güneş yüze ¾ önden. Arkasında gölgeli ormansız çayır, sis.
- **Replik:** 5. "Memur beeey!" kare 374-409
- **Oyunculuk:**
  - 355-368: Sendeleyerek doğrulur. Ayakkabı ayağında oynar, kollarını açıp dengelenir.
  - 369-373: Derin nefes. Yenleri düşmüş ellerini ağzının iki yanına koyar.
  - 374-410: "Memur beeey!" Çene en geniş açıklığında, boyun gerilir, "m" ve "b"de dudak tam kapanır. Bağırırken gövdesi öne eğilir.
  - 411-414: Eller ağızda kalır, kulak kesilir.
- **Kumaş:** Gömlek ilk kez tam boyuyla görünür: dizine kadar. Rüzgâr eteğini yana şişirir. Yenler eldiven gibi sallanır.
- **Çevre:** Rüzgâr dalga dalga otlardan geçer, ağaçtan iki yaprak düşer.
- **Efekt:** Nefes buharı.
- **Kesme nedeni:** Ses bitince boşluk geniş planla cevap verir.
- **Neden durağan değil:** Kalkış, rüzgârda gömlek, bağırış, yükselen kamera.
- **Risk:** Elin ağzı kapatması: konuştuğu görünmez. **Ucuz yedek:** Eller yanaklardan 5 cm önde ve açık, ağız tam görünür. Gerekirse tek el.

### P08 İki ay  |  kare 415-498  |  17,25-20,75 sn  |  84 kare

- **Ölçek ve açı:** Çok geniş (görsel şölen). Arkadan, yükselerek üstten. 24 mm, f/8. Kurulum G (geniş, vinç).
- **Kamera:** (5,50; -1,60; 1,45) → (7,30; -2,15; 2,55), baktığı nokta (-4,00; 0,90; 1,75) → (-4,00; 1,10; 2,45). 1,9 m geriye, 1,1 m yukarı: karakter küçülür, dünya açılır.
- **Yerler (kalça):** Göktürk (0,00; 0,20).
- **Çizgi:** Kamera +X tarafında kalır. O yankıya dönünce sırtı ¾ bize gelir, aylar başının üstünde.
- **Odak:** Her şey net.
- **Işık:** Güneş resmin dışında sağda, otların ucunu ve sisin üstünü yakar. Aylar soluk gündüz ayı.
- **Oyunculuk:**
  - 415-426: Ağzının iki yanındaki elleri iner. Ayakta, bekler.
  - 424-464: Yankı geri gelir: "...bey... bey..." İnce bir çocuk sesi. Başı, sonra omuzları sesin geldiği sola (-X) döner.
  - 460-474: Eli boğazına gider. O ses benden mi çıktı?
  - 475-498: Başı ağır ağır yukarı kalkar. Gökte iki ay. Kollar iki yana düşer, bir adım geri basar.
- **Kumaş:** Etek ve yenler rüzgârda aynı yöne akar, uzaktan okunan tek hareketli siluet.
- **Çevre:** Rüzgâr çayırda dalga gibi ilerler, vadide sis akar, kuşlar ayların önünden geçer.
- **Efekt:** Kamera yükselirken sis tabakası açılır.
- **Kesme nedeni:** Ayları gördüğü an, yüzünü görmek isteriz.
- **Neden durağan değil:** Vinç, sis, ot dalgası, kuşlar, dönen karakter.
- **Risk:** En geniş alan: bellek ve titreme. **Ucuz yedek:** Karakter ön planda, arkası (dağ, ay, vadi) tek kare resim olarak çizilip kaydırılır.

### P09 Öldüm mü yoksa?  |  kare 499-588  |  20,75-24,50 sn  |  90 kare

- **Ölçek ve açı:** Yakın plan. Göz hizası, neredeyse tam önden. 85 mm, f/2,8. Kurulum N (çizginin üstü).
- **Kamera:** (0,24; 1,95; 1,41) → (0,18; 1,62; 1,41), baktığı nokta (0,00; 0,20; 1,39) → (0,00; 0,20; 1,39). 33 cm yavaş yaklaşma. 73. karede durur: çalı sesiyle birlikte kamera da donar.
- **Yerler (kalça):** Göktürk (0,00; 0,20).
- **Çizgi:** Çizginin üstünde, nötr. Aylara sağ üste bakar, çalı sesinde merceğin hemen sağına döner.
- **Odak:** Gözler.
- **Işık:** Güneş yüzün solundan, iki gözde parlama noktası. Arkası sisli ve soğuk.
- **Replik:** 6. "Öldüm mü yoksa?" kare 532-567
- **Oyunculuk:**
  - 499-509: Elleri hâlâ boğazında. Gözler yukarı sağda (aylar). Ağız aralık.
  - 510-517: Sol gözünü kapatır, öbürüyle bakar.
  - 518-526: Değiştirir: sağ gözü kapalı. Kaş kalkar. Hâlâ iki tane.
  - 527-531: İkisini de açar. Yutkunur. Dudak kapanır ve kapalı kalır.
  - 532-570: İÇ SES: "Öldüm mü... yoksa?" Ağız oynamaz. Gözler yavaşça dolar, çene hafif titrer, burun delikleri nefesle açılır.
  - 571-574: Çalı hışırtısı. Nefes kesilir, yalnız gözler sıçrar (2 kare).
  - 575-588: Baş gözlerin peşinden döner, omuzlar kalkar, saç savrulur.
- **Kumaş:** Açık yaka boynunda yutkunmayla oynar.
- **Çevre:** Saç telleri rüzgârda, arkada sis kayar, iki tohum geçer.
- **Efekt:** Yok.
- **Kesme nedeni:** Başı dönerken, baktığı yere.
- **Neden durağan değil:** Göz oyunu, iç ses, irkilme. Yüz hiç boş kalmaz.
- **Risk:** Tek göz kapatma kanalı, gözün dolması. **Ucuz yedek:** Göz dolması çıkarılır, tek göz kırpma yeterli.

### P10 Çalı oynadı  |  kare 589-618  |  24,50-25,75 sn  |  30 kare

- **Ölçek ve açı:** Omuz üstü geniş. Omuz hizası. 40 mm, f/2,8. Kurulum O (omuz üstü).
- **Kamera:** (0,62; -1,25; 1,46) → (0,56; -1,02; 1,42), baktığı nokta (-0,15; 5,20; 0,98) → (-0,15; 5,20; 0,98). 24 cm omuza doğru süzülme.
- **Yerler (kalça):** Göktürk (0,00; 0,20). Goblin (-0,35; 6,90).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında.
- **Odak:** Çalı. Omuz ve kulak bulanık önde.
- **Işık:** Güneş çalının arkasından solda: yaprak kenarları yanar, gövdelerin arasından huzmeler iner. Çalının içi karanlık.
- **Oyunculuk:**
  - 589-598: Göktürk kıpırdamaz, omzu nefesle bir kalkar.
  - 592-606: Çalının SAĞ yanı sarsılır, damlalar düşer. Bir dal geri yaylanır.
  - 607-618: Sessizlik. Sonra bu kez ORTADAKİ aralıkta bir eğrelti kıpırdar: her neyse, yer değiştiriyor.
- **Kumaş:** Yakası rüzgârda titrer.
- **Çevre:** Huzmelerin içinde böcek ve toz.
- **Efekt:** Işıkta düşen 20-30 damla.
- **Kesme nedeni:** Kısa tut, merak yüzde kalsın.
- **Neden durağan değil:** Çalı iki ayrı yerden oynar, damlalar parlar.
- **Risk:** Çalı yaprağı sayısı. **Ucuz yedek:** Damla yok, yalnız iki dal hareketi.

### P11 Merhaba?  |  kare 619-660  |  25,75-27,50 sn  |  42 kare

- **Ölçek ve açı:** Yakın orta. Göz hizası, ¾ önden. 65 mm, f/2,8. Kurulum A (yüz, ¾).
- **Kamera:** (0,95; 1,95; 1,38) → (0,90; 1,80; 1,38), baktığı nokta (0,00; 0,20; 1,32) → (0,00; 0,25; 1,32). 16 cm yaklaşma.
- **Yerler (kalça):** Göktürk (0,00; 0,20).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında.
- **Odak:** Yakın göz.
- **Işık:** P04 ile aynı, ayakta. Arkada taş kapı.
- **Replik:** 7. "Merhaba?" kare 628-647
- **Oyunculuk:**
  - 619-627: Boynu uzanır, gözler kısık, iki kez kırpar. Dudaklarını yalar.
  - 628-648: "Merhaba?" Ses "ha"da çatlar. Son hecede kaşlar ve çene soru gibi kalkar, eli selam verir gibi yarım kalkar.
  - 649-660: Cevap bekler. Kendi eline bakar (selam verdi), indirir. Küçük bir utanma.
- **Kumaş:** Kalkan elin yeni sarkar, parmakları görünmez: elsiz bir selam.
- **Çevre:** Rüzgâr kesilir, tohumlar havada yavaşlar: orman da dinliyor.
- **Efekt:** Yok.
- **Kesme nedeni:** Cevap yerine ses gelir (dal kırılır), L kesme.
- **Neden durağan değil:** Söz, el, utanma.
- **Risk:** Düşük. **Ucuz yedek:** Gerek yok.

### P12 Siluet  |  kare 661-704  |  27,50-29,33 sn  |  44 kare

- **Ölçek ve açı:** Orta plan, yaprakların arasından. Çocuğun göz hizası. 70 mm, f/2,8. Kurulum Ç (çalı, tele).
- **Kamera:** (0,35; 0,60; 1,22) → (0,30; 0,95; 1,16), baktığı nokta (-0,35; 5,70; 0,92) → (-0,35; 5,70; 0,95). 35 cm ilerleme: Göktürk'ün merakı gibi.
- **Yerler (kalça):** Goblin (-0,35; 6,70) → (-0,35; 6,05).
- **Çizgi:** Onun bakışı, çizgiye yapışık (+X).
- **Odak:** Aradaki yapraklar, sonra silueti (20. kare).
- **Işık:** Tam ters ışık: siluet simsiyah, çevresi altın. Yüz hiç okunmaz.
- **Oyunculuk:**
  - 661-672: Ağır ve ıslak bir adım sesi. Dal kırılır.
  - 673-690: Yaprakların arkasında yuvarlak küçük bir baş yükselir, omuzlar dar. Kulaklar başa yapışık: çocuk sanılır.
  - 691-704: Siluet yana bir adım atar, iki çalının aralığına gelir ve durur. Nefesiyle omuzları inip kalkar.
- **Kumaş:** Goblinin omzundaki yırtık paçavranın ipleri ışıkta sallanır.
- **Çevre:** Eğreltiler öne eğilir, huzme siluetin başının çevresinden sızar.
- **Efekt:** Nefes buharı siluetin önünde parlar.
- **Kesme nedeni:** Göktürk onu çocuk sandı: rahatlamasını gör.
- **Neden durağan değil:** Yükselen siluet, buhar, ilerleyen kamera.
- **Risk:** Goblin yaprakların içinden geçer. **Ucuz yedek:** Goblin iki çalının arasındaki 55 cm boşlukta durur, öndeki eğreltiler kameraya yakın ayrı parça.

### P13 Ufaklık, iyi misin?  |  kare 705-800  |  29,33-33,33 sn  |  96 kare

- **Ölçek ve açı:** Orta plan. Göğüs hizası, ¾ önden. 45 mm, f/3,2. Kurulum B (orta plan, ayakta).
- **Kamera:** (1,20; 2,65; 1,25) → (1,15; 3,25; 1,15), baktığı nokta (0,00; 0,25; 1,14) → (0,00; 0,95; 1,08). 60 cm geri çekilir, o yürüdükçe aynı uzaklıkta kalır.
- **Yerler (kalça):** Göktürk (0,00; 0,20) → (0,00; 0,90).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında.
- **Odak:** Yüz.
- **Işık:** Öne geldikçe huzmenin içine girer, yüzü ilk kez tam sıcak ışıkta.
- **Replik:** 8. "Ufaklık... iyi misin?" kare 714-749 / 9. "Napıyosun orda?" kare 762-788
- **Oyunculuk:**
  - 705-713: Omuzları düşer, nefes verir: "Çocukmuş." Yüz yumuşar, yarım gülümseme.
  - 714-750: "Ufaklık... iyi misin?" Bir adım atar, dizlerini hafif kırıp boyunu küçültür. Büyük adam tavrı, çocuk sesi. Baş yana yatar.
  - 751-761: Cevap yok. Gülümseme yarım kalır. İkinci adım.
  - 762-789: "Napıyosun orda?" Avucunu açıp uzatır, kaşlar kalkar, "gel" der gibi parmaklarını oynatır.
  - 790-800: Burnuna koku gelir: burnu kırışır, uzanan eli havada yavaşlar.
- **Kumaş:** Uzatılan kolun yeni elinin 10 cm önünden sarkar. Koca ayakkabı her adımda topuktan kalkar.
- **Çevre:** Ayağının altında çiy yolu kalır. Kelebek önünden kaçar.
- **Efekt:** Yok.
- **Kesme nedeni:** Gülümsemesi düşerken çalıya.
- **Neden durağan değil:** Yürüyüş, iki replik, el, duygunun dönmesi.
- **Risk:** Büyük ayakkabıyla kayan ayak. **Ucuz yedek:** Kadraj bel üstüne çıkarılır, ayak görünmez.

### P14 Kulaklar açılır  |  kare 801-842  |  33,33-35,08 sn  |  42 kare

- **Ölçek ve açı:** Yakın orta. Göz hizası. 85 mm, f/2,8. Kurulum Ç (çalı, tele).
- **Kamera:** (0,30; 1,00; 1,15) → (0,28; 1,18; 1,14), baktığı nokta (-0,35; 5,90; 1,02) → (-0,35; 5,90; 1,05). 18 cm ilerleme.
- **Yerler (kalça):** Goblin (-0,35; 6,05).
- **Çizgi:** Onun bakışı (+X).
- **Odak:** Siluetin başı.
- **Işık:** Ters ışık. 22. karede güneş huzmesi gözlere değer: iki sarı parıltı.
- **Oyunculuk:**
  - 801-810: Siluetin başı yana yatar, biraz fazla yatar.
  - 811-821: Başa yapışık kulaklar iki yana açılır: kocaman, sivri, damarları güneşte kızıl parlar. Bu bir çocuk değil.
  - 822-830: Gözler açılır: sarı. Kırpmaz.
  - 831-842: Dudak kalkar, hırıltı başlar. Omuzlar yükselir, elindeki bıçağın ağzı ışığı yakalar.
- **Kumaş:** Yok denecek kadar az.
- **Çevre:** Yapraklar hırıltıyla titrer, damla düşer.
- **Efekt:** Kulaklarda arkadan ışık geçişi.
- **Kesme nedeni:** Hırıltı biterken o çıkar.
- **Neden durağan değil:** Üç aşamalı dönüşüm: baş, kulak, göz.
- **Risk:** Kulağın yarı saydamlığı. **Ucuz yedek:** Kulak yalnız siyah siluet olarak açılır, o da okunur.

### P15 Goblin çıkar  |  kare 843-908  |  35,08-37,83 sn  |  66 kare

- **Ölçek ve açı:** Orta genişten orta plana. Yerden 45 cm, alttan: küçük ama tehlikeli. 24 mm, f/4. Kurulum L (yere yakın, goblin).
- **Kamera:** (1,05; 2,75; 0,45) → (0,85; 2,55; 0,52), baktığı nokta (-0,30; 5,20; 0,85) → (-0,28; 4,60; 0,88). 28 cm geri süzülür, goblin üstüne gelir.
- **Yerler (kalça):** Goblin (-0,35; 5,95) → (-0,30; 4,60).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında. Goblin sola bakar.
- **Odak:** Goblinin yüzü.
- **Işık:** Arkadan altın kenar, ıslak deri parlar. Çayırdan yansıyan yumuşak ışık yüzü okutur.
- **Oyunculuk:**
  - 843-856: Önce bıçaklı el eğreltileri yana iter. Sonra omuz. Dallar üstünde yaylanır.
  - 857-876: Aralıktan çıkar: dört ağır adım, ağırlık parmak ucunda, kambur. Burun havayı koklar.
  - 877-892: Gözleri Göktürk'ü bulur. Kaşlar iner, üst dudak sağdan kalkar, dişler ve salya.
  - 893-908: Bıçağı ters tutuşa çevirir. Başını alçaltır, boynu öne uzar: avlanan hayvan.
- **Kumaş:** Yırtık paçavra dala takılır, gerilir, 24. karede kurtulup geri savrulur.
- **Çevre:** Eğreltiler arkasından kapanır. İki kuş çalıdan kaçar.
- **Efekt:** Salya ipi, omuzdan düşen damlalar.
- **Kesme nedeni:** Göktürk'ün görünce ne yaptığı, goblinden daha önemli.
- **Neden durağan değil:** Çıkış, koklama, kumaşın takılması, bıçağın dönmesi.
- **Risk:** Dal, kumaş ve goblin birlikte. **Ucuz yedek:** Kumaşın takılması çıkarılır, dal yalnız goblin geçince sallanır (temas yok).

### P16 Hasiktir  |  kare 909-986  |  37,83-41,08 sn  |  78 kare

- **Ölçek ve açı:** Orta plandan yakın plana. Göz hizası, ¾ önden. 50 mm, f/2,8. Kurulum A (yüz, ¾).
- **Kamera:** (0,72; 2,50; 1,40) → (0,55; 1,25; 1,38), baktığı nokta (0,00; 0,90; 1,36) → (0,00; 0,10; 1,36). 1,25 m ileri: o geri kaçar, kamera daha hızlı yaklaşır, yüz büyür.
- **Yerler (kalça):** Göktürk (0,00; 0,90) → (0,00; 0,10). Okçu karaltısı (-5,50; -15,50).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında.
- **Odak:** Gözler.
- **Işık:** Yüz sıcak ışıktan geri, gölgeye çekilir: renk soğur.
- **Replik:** 10. "Hasiktir..." kare 920-939 / 11. "Hasiktir, bu ne lan?" kare 946-979
- **Oyunculuk:**
  - 909-913: Hiçbir şey. Uzattığı el havada. Yalnız göz bebekleri büyür.
  - 914-919: Göz kapakları geri çekilir, kaşlar yavaşça kalkar. El, sahibine sormadan geri gelir.
  - 920-939: "Hasiktir..." Ağzı az açık, neredeyse sessiz ama dudaklar belli: "s"de dişler, "k"de boğaz. İlk geri adım.
  - 940-945: Goblin bir adım attı (ses). Yutkunur. İkinci adım.
  - 946-980: "Hasiktir, bu ne lan?" Ses incelip yükselir. Eliyle goblini gösterir, sanki yanında biri varmış gibi yana bakar: kimse yok. Üçüncü, dördüncü adım.
  - 981-986: Topuğu takılır gibi olur, kolları açılır.
- **Kumaş:** Geri adımda etek öne savrulur, sonra dizine çarpar.
- **Çevre:** 55. kareden sonra arkadaki taş kapının yanında bulanık, ince bir karaltı vardır, ilk izleyişte fark edilmez (okçu).
- **Efekt:** Yok.
- **Kesme nedeni:** Takılan topuğa.
- **Neden durağan değil:** Geri adımlar, hızlanan kamera, iki replik.
- **Risk:** Yakın yüz ve geri yürüyüş birlikte. **Ucuz yedek:** Kadraj göğüs üstü, ayaklar P17'de görünür.

### P17 Koca ayakkabı  |  kare 987-1026  |  41,08-42,75 sn  |  40 kare

- **Ölçek ve açı:** Ayrıntı, derin sahne. Yerden 14 cm. 32 mm, f/2,8. Kurulum T (yer, ayaklar).
- **Kamera:** (0,95; -1,05; 0,14) → (0,88; -1,25; 0,14), baktığı nokta (-0,05; 0,75; 0,30) → (-0,10; 0,75; 0,38). 21 cm geri süzülür, ayaklar kameraya doğru gelir.
- **Yerler (kalça):** Göktürk (0,00; 0,10) → (0,00; -0,30). Goblin (-0,30; 4,60) → (-0,28; 4,00).
- **Çizgi:** Kamera +X tarafında. Ayaklar önde solda, goblin arkada.
- **Odak:** 1-20 ayakkabı, 21-26 odak goblinin ayaklarına kayar.
- **Işık:** Güneş tam karşıda: mercek parlaması, otların ucu ateş gibi.
- **Oyunculuk:**
  - 987-1000: Topuk ayakkabının içinden kalkar, ayakkabı yerde kalır, sonra geri oturur. Ayakkabı ona çok büyük.
  - 1001-1012: İkinci geri adım: kıvrık paça açılıp ayakkabının üstüne düşer (düşüşün sebebi burada görünür).
  - 1007-1026: Arkada çıplak, pençeli ayaklar: bir adım, bir adım daha. Sonra çömelir: yay gibi.
- **Kumaş:** Paça kıvrımı çözülür, ucu çiyle ağırlaşır.
- **Çevre:** Basılan otlar yatar, çiy sıçrar.
- **Efekt:** Mercek parlaması, çiy.
- **Kesme nedeni:** Çömelme atlayış demektir, yüzüne.
- **Neden durağan değil:** Odak kayması, iki ayrı çift ayak.
- **Risk:** Yere yakın ot. **Ucuz yedek:** Yol boyunca ot 6-8 cm, yalnız kameranın yanında 10 uzun ot.

### P18 Haykırış  |  kare 1027-1056  |  42,75-44,00 sn  |  30 kare

- **Ölçek ve açı:** Yakın plan. Hafif alttan. 55 mm, f/2,8. Kurulum L (yere yakın, goblin).
- **Kamera:** (0,45; 2,15; 0,95) → (0,38; 2,50; 1,00), baktığı nokta (-0,28; 4,00; 1,12) → (-0,28; 3,95; 1,12). 36 cm ileri atılma.
- **Yerler (kalça):** Goblin (-0,28; 4,00).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında. Goblin sola haykırır.
- **Odak:** Gözler.
- **Işık:** Arkadan kenar, ağzın içi yansıyan ışıkla kızıl.
- **Oyunculuk:**
  - 1027-1033: Kısa sessizlik. Nefes alır: burun delikleri, kaburgalar açılır. Kulaklar geri yatar.
  - 1034-1056: Haykırır. Çene sonuna kadar açık, dil ve dişler, salya uçar. Boyun damarları gerilir, baş titrer.
- **Kumaş:** Paçavra göğsünde titrer.
- **Çevre:** Arkadaki kuşlar dağılır.
- **Efekt:** 8-10 salya damlası.
- **Kesme nedeni:** Ses sürerken geniş plana (L kesme).
- **Neden durağan değil:** Yüzün en uç ifadesi, ileri atılan kamera.
- **Risk:** Ağız içi ve dişler. **Ucuz yedek:** Ağız bir süre ters ışıkta, 24 kare.

### P19 Kaçış ve düşüş  |  kare 1057-1118  |  44,00-46,58 sn  |  62 kare

- **Ölçek ve açı:** Geniş. Bel hizası, yandan. 28 mm, f/5,6. Kurulum Y (yan, kayan kamera).
- **Kamera:** (5,40; 1,50; 0,90) → (5,20; -1,90; 0,75), baktığı nokta (0,00; 1,75; 0,75) → (0,00; -1,50; 0,60). 3,4 m sola kayar, kaçanla birlikte.
- **Yerler (kalça):** Göktürk (0,00; -0,30) → (0,00; -3,50). Goblin (-0,28; 4,00) → (-0,10; 1,60).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında. Koşu sağdan sola.
- **Odak:** Göktürk.
- **Işık:** Arkadan: koşan iki siluetin kenarı altın, sis arkada aydınlık.
- **Oyunculuk:**
  - 1057-1065: Göktürk bir kare geç kalır, sonra döner: önce baş, sonra omuz, en son ayak. Kollar açık.
  - 1066-1095: Koşar: üç büyük, beceriksiz adım. Ayakkabı "şap şap" vurur, gömlek arkasında şişer.
  - 1083-1118: Goblin fırlar: alçak, öne yatık, dört adımda en hızlı hâli.
  - 1096-1100: Açılan paçaya basar. Ayak durur, beden gitmeye devam eder.
  - 1101-1110: Uçar, elleri öne uzanır, yere serilir: avuç, göğüs, karın sırayla değer.
  - 1111-1118: Sekip durur. Goblin arkadan büyür.
- **Kumaş:** Gömlek koşuda yelken, düşüşte başının üstüne kapanır, sonra iner.
- **Çevre:** Koşunun yardığı otlar yaylanır, kamera önünden bulanık çiçekler hızla geçer.
- **Efekt:** Çiy izi, düşüşte toprak ve damla sıçraması.
- **Kesme nedeni:** Yere çarpınca yer hizasına.
- **Neden durağan değil:** Sahnenin en hızlı planı.
- **Risk:** Geniş alan, iki hareketli karakter, kumaş. **Ucuz yedek:** Kadraj 45 mm'ye daralır, goblin yalnız ilk 10 karede ve sonda görünür.

### P20 Goblin havada  |  kare 1119-1148  |  46,58-47,83 sn  |  30 kare

- **Ölçek ve açı:** Yakın ön plan, geniş arka plan. Yerden 22 cm. 24 mm, f/5,6. Kurulum K (karşıdan, yerde).
- **Kamera:** (0,42; -5,05; 0,22) → (0,42; -5,05; 0,24), baktığı nokta (-0,05; -3,40; 0,62) → (-0,05; -3,40; 0,72). Sabit, ama çarpışta 3 karelik sarsıntı ve otların sallanması.
- **Yerler (kalça):** Göktürk (0,00; -3,50). Goblin (-0,10; 1,60) → (-0,08; -2,30).
- **Çizgi:** Çizginin üstünde, kaçış yönünden geriye bakar. Nötr.
- **Odak:** Yüz, 10. karede goblin.
- **Işık:** Güneş goblinin arkasında solda: havada simsiyah bir bıçaklı siluet.
- **Oyunculuk:**
  - 1119-1126: Çenesi otların üstünde, toprağa bulanmış. Gözler açık, nefesi çıkmamış.
  - 1127-1131: Omzunun üstünden geriye bakmaya çalışır.
  - 1130-1143: Arkasında goblin sıçrar: dizler karında, bıçak iki elle başın üstünde. 13 kare havada, kalçası 36 cm yükselir.
  - 1138-1148: Göktürk sol bacağını kendine çekmeye başlar. Bu çekiş onu kurtaracak.
- **Kumaş:** Goblinin paçavrası havada iki kanat gibi açılır.
- **Çevre:** Ot ve çiçek kadrajın alt kenarında sallanır.
- **Efekt:** Yerden kalkan toprak tozu ışıkta.
- **Kesme nedeni:** İniş anında ayrıntıya.
- **Neden durağan değil:** İki derinlikte iki eylem, sıçrayış.
- **Risk:** İki karakter aynı kadrajda. **Ucuz yedek:** Temas yok, aralarında 60 cm kalır. Goblin ayrı katman olarak çizilebilir.

### P21 İnce çizik  |  kare 1149-1166  |  47,83-48,58 sn  |  18 kare

- **Ölçek ve açı:** Ayrıntı (paça ve bıçak). Yerden 16 cm. 60 mm, f/4. Kurulum D (ayrıntı).
- **Kamera:** (0,72; -3,45; 0,17) → (0,66; -3,42; 0,16), baktığı nokta (0,11; -3,03; 0,07) → (0,11; -3,03; 0,07). 7 cm itilme, saplanmada 2 karelik sarsıntı.
- **Yerler (kalça):** Göktürk (0,00; -3,50). Goblin (-0,05; -2,35).
- **Çizgi:** +X tarafı. Bıçak sağ üstten iner.
- **Odak:** Bıçağın ucu.
- **Işık:** Arkadan alçak güneş, paslı demirde tek çizgi parıltı.
- **Oyunculuk:**
  - 1149-1152: Bacak sola kayıyor.
  - 1153-1155: Bıçak iner, kumaşı yarar, baldırın yanından sıyırır.
  - 1156-1158: Toprağa saplanır, sapına kadar titrer.
  - 1159-1166: Bacak kurtulur, paça bıçağa takılıp yırtılır: "cırt". Yarıktan incecik bir çizik görünür, kan daha çıkmamış.
- **Kumaş:** Hazır yarık 6. karede açılır, 8 cm, kenarında 6-7 iplik sarkar.
- **Çevre:** Ot iki yana yatar.
- **Efekt:** Toprak kırıntısı, çiy. Kan yok.
- **Kesme nedeni:** Ağrı yüzde görünür, yarada değil.
- **Neden durağan değil:** 18 karede bıçak, yırtılma, kurtuluş.
- **Risk:** Bıçak, kumaş ve bacak arasında iç içe geçme. **Ucuz yedek:** Kadrajda bacak yok: yalnız paça kumaşı ve bıçak.

### P22 Kalk, kalk  |  kare 1167-1228  |  48,58-51,17 sn  |  62 kare

- **Ölçek ve açı:** Yakın plandan orta plana. Yerden yükselerek, omuzda kamera. 32 mm, f/4. Kurulum K (karşıdan, geri kaçan).
- **Kamera:** (0,62; -5,95; 0,42) → (0,55; -7,05; 1,15), baktığı nokta (0,00; -4,00; 0,35) → (0,00; -5,20; 1,10). Yerden kalkar, 1,1 m geri kaçar, 3-4° eğik ve hafif sarsıntılı.
- **Yerler (kalça):** Göktürk (0,00; -3,50) → (0,00; -5,20). Goblin (-0,05; -2,45) → (-0,05; -2,60).
- **Çizgi:** Çizginin üstünde, o kameraya doğru kaçar. Geriye sol omzundan (+X) bakar.
- **Odak:** Yüz, 30-40 arası goblin.
- **Işık:** Arkadan güneş, yüz toprağın yansımasıyla.
- **Oyunculuk:**
  - 1167-1175: Gecikmiş çığlık: "Aah!" Dişler sıkılır, gözler bacağına gider.
  - 1176-1190: Elleriyle toprağı iter, diz, ayak. Sendeler, bir el yerden destek alır.
  - 1186-1212: Bu sırada arkada goblin: bıçak toprağa saplı kaldı. İki eliyle asılır, hırlar. Göktürk'ün kaçabilmesinin sebebi bu.
  - 1191-1216: Topallayarak kameraya gelir. Her iki adımda bir arkasına bakar, saç yüzüne yapışmış.
  - 1213-1218: Bıçak "çat" diye çıkar, goblin geri sendeler, sonra başını kaldırır.
  - 1217-1228: Göktürk bunu görür: gözler büyür, öne dönüp hızlanmaya çalışır, sol ayağı tam basmaz.
- **Kumaş:** Gömlek bir omuzdan düşmüş, yırtık paça her adımda açılıp kapanır.
- **Çevre:** Kameraya çiçekler çarpar, geçer.
- **Efekt:** Bıçak çıkarken toprak saçılır.
- **Kesme nedeni:** Sol ayağı basarken.
- **Neden durağan değil:** Elde kamera, iki derinlikte yarış.
- **Risk:** Yerden kalkış hareketi ile koşunun birleşmesi. **Ucuz yedek:** Kalkış kadraj dışında biter: kamera yüzde kalır, beden görünmez.

### P23 Bacak boşalır  |  kare 1229-1276  |  51,17-53,17 sn  |  48 kare

- **Ölçek ve açı:** Geniş orta. Diz hizası, yandan. 38 mm, f/4. Kurulum Y (yan, kayan kamera).
- **Kamera:** (4,70; -5,50; 0,72) → (4,40; -6,35; 0,52), baktığı nokta (0,00; -5,45; 0,68) → (0,00; -6,35; 0,50). 85 cm sola kayar, onunla birlikte alçalır.
- **Yerler (kalça):** Göktürk (0,00; -5,20) → (0,00; -6,80). Goblin (-0,05; -2,90) → (-0,08; -4,30).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında. Kaçış sağdan sola.
- **Odak:** Göktürk.
- **Işık:** Arkadan altın kenar. Arkada sisli vadi, sağ üstte büyük ayın kenarı.
- **Oyunculuk:**
  - 1229-1244: Üç topal adım: sol ayağa yük binince kalça düşer, omuz telafi eder.
  - 1245-1248: Dördüncü adımda sol diz boşalır. Eli bacağına gider.
  - 1249-1258: Yana ve öne düşer: sağ avuç, omuz, kalça.
  - 1259-1276: Sürünmez, döner: sağ kalçası üstünde kendini çevirip yüzünü gobline verir, dirseklerine yaslanır. Goblin sağdan girer, artık koşmuyor. Acelesi yok.
- **Kumaş:** Gömlek dönüşte bedenine dolanır, bir düğmesi kopacak gibi gerilir.
- **Çevre:** Düştüğü yerden tohumlar havalanır, sis yere yakın akar.
- **Efekt:** Toz ve tohum bulutu.
- **Kesme nedeni:** Yüzü gobline dönünce onun gözüne geçilir.
- **Neden durağan değil:** Düşüş, dönüş, yaklaşan goblin.
- **Risk:** Elle yapılacak düşüş. **Ucuz yedek:** Düşüşün ortasında bulanık çiçek kameranın önünden geçer, iki hareket orada birleşir.

### P24 Onun gözünden  |  kare 1277-1348  |  53,17-56,17 sn  |  72 kare

- **Ölçek ve açı:** Öznel plan. Yerden yarım metre, hafif yukarı. 24 mm, f/5,6. Kurulum Z (Göktürk'ün gözü).
- **Kamera:** (0,00; -7,50; 0,54) → (0,00; -8,12; 0,50), baktığı nokta (-0,15; -5,30; 0,62) → (-0,12; -6,20; 0,80). Üç itişle 62 cm geri: her itişte öne yatar, 3° yana kayar, geri toparlar. Nefesle inip kalkar.
- **Yerler (kalça):** Göktürk (0,00; -6,80) → (0,00; -7,45). Goblin (-0,08; -4,50) → (-0,10; -6,00).
- **Çizgi:** Öznel: kamera çizginin üstünde, yüzü goblinde.
- **Odak:** Kendi ayakları, 24. karede goblin, hep onda kalır.
- **Işık:** Güneş goblinin arkasında solda. Goblinin uzun gölgesi bacaklarından yukarı tırmanır.
- **Oyunculuk:**
  - 1277-1298: Kendi bacakları, kocaman ayakkabılar. Topuklar toprağı iter, kayar. Yırtık sol paçada ince kırmızı bir çizgi.
  - 1284-1348: Goblin ağır ağır gelir. Omuzları oynar, başı hiç oynamaz, gözü hep merceğe bakar.
  - 1299-1322: İkinci itiş. Sol eli resmin köşesinde otları yolar, kökünden çıkar.
  - 1323-1336: Üçüncü itiş: ayakkabı ıslak toprakta boşa kayar. Kaçış bitti.
  - 1337-1348: Goblin ayakkabısına basar gibi yanından geçer, dibinde durur. Dişlerini gösterir: neredeyse gülümseme.
- **Kumaş:** Gömlek eteği dizlerinin arasında, çamurlu.
- **Çevre:** Yanlarda çiçekler yukarıdan sarkar, tohumlar güneşte.
- **Efekt:** Topuktan toprak saçılır. Nefes sesi çok yakın, kalp atışı.
- **Kesme nedeni:** Gölge merceğe ulaşınca.
- **Neden durağan değil:** Öznel kamera hiç durmaz, goblin büyür.
- **Risk:** Öznel planda kendi bedeninin oranı. **Ucuz yedek:** Gövde ve baş gizli, yalnız bacaklar ve bir el çizilir.

### P25 Dur! Yapma!  |  kare 1349-1392  |  56,17-58,00 sn  |  44 kare

- **Ölçek ve açı:** Yakın plan. Yukarıdan, goblinin bakışı. 50 mm, f/2,8. Kurulum H (goblinin üstünden).
- **Kamera:** (0,42; -6,35; 1,22) → (0,36; -6,55; 1,16), baktığı nokta (0,00; -8,10; 0,48) → (0,00; -8,10; 0,48). 21 cm ağır yaklaşma.
- **Yerler (kalça):** Göktürk (0,00; -7,45).
- **Çizgi:** +X tarafı. Yüzü kameranın hemen sağına, yukarı bakar.
- **Odak:** Gözler.
- **Işık:** Goblinin gölgesi göğsünden yüzüne çıkar: 30. karede yalnız gözleri ışıkta.
- **Replik:** 12. "Dur... dur! Yapma!" kare 1354-1387
- **Oyunculuk:**
  - 1349-1353: Elini siper eder, yen sarkar.
  - 1354-1388: "Dur... dur! Yapma!" Her kelimede ağız ayrı açılır, "p" ve "m"de kapanır. Baş iki yana sallanır, gözler bıçak elinde.
  - 1384-1392: Gözler yukarı çıkar (bıçak kalkıyor). Çene titrer. Ağız açık kalır, ses gelmez.
- **Kumaş:** Siper eden kolun yeni dirseğe kayar, ince kolu görünür.
- **Çevre:** Gölge ilerler, ot titrer.
- **Efekt:** Yok.
- **Kesme nedeni:** Gözü bıçağı izler, biz de.
- **Neden durağan değil:** Konuşma, el, tırmanan gölge.
- **Risk:** Elin yüzü kapatması. **Ucuz yedek:** El yüzün solunda ve 25 cm önde.

### P26 Bıçak kalkar, ok gelir  |  kare 1393-1446  |  58,00-60,25 sn  |  54 kare

- **Ölçek ve açı:** Öznel, alttan. Yerden yarım metre, dik yukarı. 24 mm, f/5,6. Kurulum Z (Göktürk'ün gözü).
- **Kamera:** (0,00; -8,15; 0,50) → (0,03; -8,22; 0,48), baktığı nokta (-0,10; -6,45; 0,85) → (-0,10; -6,45; 1,18). Bıçağı izleyerek 10° yukarı döner. 31-43 arası tamamen donar.
- **Yerler (kalça):** Göktürk (0,00; -7,45). Goblin (-0,10; -6,45) → (-0,10; -6,45).
- **Çizgi:** Öznel.
- **Odak:** Goblinin yüzü, bıçak ucu, göğüs.
- **Işık:** Güneş bıçağın ağzında tek bir yıldız parıltı.
- **Oyunculuk:**
  - 1393-1422: Goblin bıçağı iki eliyle başının üstüne kaldırır. Gövde geriye yaylanır, kaburgalar açılır.
  - 1423-1435: Tepede durur, bıçağın ucu aşağı, merceğe bakar. Ses kesilir: nefes yok, kalp yok, yalnız rüzgâr. Ekranın altında Göktürk'ün titreyen parmakları.
  - 1436-1437: Sol kenardan bir çizgi. Ok goblinin göğsünde.
  - 1438-1446: Beden yarım adım geri sarsılır, kollar havada kalır. Yüzü hâlâ öfkeli: daha anlamadı.
- **Kumaş:** Paçavra okun girdiği yerde içeri çekilir, çevresi titrer.
- **Çevre:** Okun rüzgârıyla sol alttaki ot yatar.
- **Efekt:** Ok tek karede hareket bulanıklığıyla geçer, göğüste 12-14 cm içeride (sırttan çıkmaz), tüyleri titrer (5 kare söner). Kan sıçramaz.
- **Kesme nedeni:** Çarpıştan 10 kare sonra: şaşkınlığı yandan gör.
- **Neden durağan değil:** Yükselen bıçak, sonra ani durgunluk, sonra ok. Buradaki sessizlik bilerek.
- **Risk:** Okun giriş noktası ve kumaş. **Ucuz yedek:** Ok iki parça: gövdeden çıkan kısım çarpma karesinde görünür olur.

### P27 Goblin anlamaz  |  kare 1447-1524  |  60,25-63,50 sn  |  78 kare

- **Ölçek ve açı:** Yakın orta. Goblinin göz hizası. 60 mm, f/2,8. Kurulum Y2 (yan, goblin).
- **Kamera:** (2,05; -7,15; 1,10) → (1,72; -7,02; 1,08), baktığı nokta (-0,12; -6,58; 1,20) → (-0,12; -6,58; 1,10). 35 cm yavaş yaklaşma.
- **Yerler (kalça):** Goblin (-0,10; -6,45) → (-0,10; -6,38).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında. Goblin sola bakar, oklar soldan gelir.
- **Odak:** Yüz, 16-28 ok, yüz.
- **Işık:** Arkadan altın kenar, yüzde soğuk gölge.
- **Oyunculuk:**
  - 1447-1456: Kollar havada. Bir nefes alamaz.
  - 1457-1472: Gözler aşağı, sonra baş. Oka bakar. Kaşlar çözülür: öfke gider, şaşkın bir hayvan kalır.
  - 1473-1483: Bir parmağıyla oka dokunur. Kollar ağırlaşıp iner.
  - 1484-1498: Ağzı açılır, hırıltı boğulur. Dudağının kenarından ince, koyu bir damla çeneye iner.
  - 1499-1503: Gözleri Göktürk'e kalkar.
  - 1504-1506: İkinci ok. Beden bir daha sarsılır.
  - 1507-1524: Gözlerin odağı dağılır, kulaklar iki yana düşer.
- **Kumaş:** Paçavra okla bedene zımbalanmış gibi gergin.
- **Çevre:** Arkada sis parlak, tohumlar aldırmadan süzülür.
- **Efekt:** İkinci ok soldan, tek karede. Kan yalnız ağız kenarında bir iz.
- **Kesme nedeni:** Ağırlığı geriye gidince geniş plana.
- **Neden durağan değil:** Öfkeden şaşkınlığa beş ayrı yüz hâli.
- **Risk:** Goblin yüz ifadesi sahneyi taşır. **Ucuz yedek:** Kan izi kaplama üstünde açılan boya, sıvı değil.

### P28 Düşüş  |  kare 1525-1574  |  63,50-65,58 sn  |  50 kare

- **Ölçek ve açı:** Geniş. Diz hizası, yandan. 36 mm, f/5,6. Kurulum Y (yan).
- **Kamera:** (5,50; -7,90; 0,72) → (5,00; -7,60; 0,78), baktığı nokta (0,00; -6,90; 0,62) → (0,00; -6,70; 0,55). 58 cm ağır yaklaşma.
- **Yerler (kalça):** Göktürk (0,00; -7,45). Goblin (-0,10; -6,38) → (-0,20; -5,70).
- **Çizgi:** Göktürk solda, çalı/goblin sağda. Kamera +X tarafında.
- **Odak:** İkisi de net.
- **Işık:** Arkadan. Arkada vadi ve sis, büyük ayın alt kenarı resmin üstünde.
- **Oyunculuk:**
  - 1525-1533: Bıçak parmaklarından kayar.
  - 1534-1537: Bıçak Göktürk'ün ayakkabısının yanına düşer, otların arasına yatar.
  - 1536-1556: Goblin geriye devrilir: dizler, kalça, sırt, en son baş. Göktürk'ten uzağa.
  - 1532-1550: Göktürk iki koluyla yüzünü kapatıp büzülür.
  - 1557-1574: Hiçbir şey olmaz. Kollarının arasından bir göz bakar.
- **Kumaş:** Goblinin paçavrası bedenden 4-5 kare sonra iner.
- **Çevre:** Düşen beden otları yatırır, yüzlerce tohum güneşin içine kalkar: sahnenin en güzel ve en sessiz anı.
- **Efekt:** Tohum bulutu, sessizlik.
- **Kesme nedeni:** Sessizlikte nefesini duyunca yaklaş.
- **Neden durağan değil:** Devrilme, büzülme, tohum bulutu.
- **Risk:** Devrilmede okların yere girmesi. **Ucuz yedek:** Sırtüstü düştüğü için oklar göğüste yukarı bakar, yere değmez.

### P29 Memur... bey?  |  kare 1575-1658  |  65,58-69,08 sn  |  84 kare

- **Ölçek ve açı:** Yakın plan. Göz hizası, yerden 60 cm. 50 mm, f/2,8. Kurulum S (arkadan, yerde).
- **Kamera:** (-0,32; -9,75; 0,64) → (-0,24; -9,50; 0,62), baktığı nokta (0,00; -8,10; 0,50) → (-0,02; -8,10; 0,50). 26 cm yaklaşma.
- **Yerler (kalça):** Göktürk (0,00; -7,45). Goblin (-0,20; -5,70).
- **Çizgi:** Yeni çizgi: Göktürk - okçu. Başını çevirmesi çizgiyi bizimle birlikte taşır. Artık SOLA bakar: tehlike sağdaydı, kurtuluş solda.
- **Odak:** Saç, 30. karede yüz.
- **Işık:** Güneş sol arkadan, yanağında ve kulağında kızıl kenar. Yüze yumuşak dolgu.
- **Replik:** 13. "Memur... bey?" kare 1624-1652
- **Oyunculuk:**
  - 1575-1590: Ensesi bize dönük, omuzları hızla inip kalkar. Arkada goblin yatıyor, iki ok havaya dikili.
  - 1591-1598: Donar. Oklar... arkamdan geldi.
  - 1599-1620: Başını ağır ağır sol omzunun üstünden çevirir: önce kulak, yanak, sonra göz. Yüzü toprak ve çiy.
  - 1621-1623: Gözleri bir şeyi bulur. Nefes durur.
  - 1624-1653: "Memur... bey?" Fısıltı, umut ve korku birlikte. Dudaklar açıkça okunur, "m" ve "b"de kapanır, kaşların içi kalkar.
  - 1654-1658: Dudak aralık kalır.
- **Kumaş:** Düşmüş yaka ensesini açık bırakır, gömlek nefesle şişer.
- **Çevre:** Tohumlar hâlâ iner, goblinin paçavrası rüzgârda bir kez kıpırdar.
- **Efekt:** Nefes buharı.
- **Kesme nedeni:** Sorunun cevabına.
- **Neden durağan değil:** Dönüş, nefes, söz. Arkada inen tohumlar.
- **Risk:** Baş ve gövde dönüşü (boyun 70°yi geçmesin). **Ucuz yedek:** Gövde 50°, boyun 65°, kalanı göz.

### P30 Sisteki karaltı  |  kare 1659-1718  |  69,08-71,58 sn  |  60 kare

- **Ölçek ve açı:** Öznel, uzak. Yerden 60 cm. 35 mm, f/4. Kurulum Z2 (Göktürk'ün gözü).
- **Kamera:** (-0,10; -8,35; 0,60) → (-0,16; -8,45; 0,62), baktığı nokta (-6,10; -15,60; 1,75) → (-6,10; -15,60; 1,80). 12 cm süzülme, nefes gibi.
- **Yerler (kalça):** Göktürk (0,00; -7,45). Okçu karaltısı (-5,50; -15,50).
- **Çizgi:** Onun bakışı: yeni çizginin tam üstünde.
- **Odak:** Karaltı, hep biraz yumuşak.
- **Işık:** Yüzü hiç ışık almaz. Taş kapı arkasında, sis güneşle beyazlar.
- **Oyunculuk:**
  - 1659-1688: Taş kapının yanında, sisin içinde tek bir insan karaltısı. Elinde uzun bir yay, yavaşça iner. Kirişi bir an parlar.
  - 1668-1684: Uzaktan yankı: "...bey..." İnce çocuk sesi.
  - 1678-1700: Karaltı başını hafifçe yana eğer. Kim olduğu söylenmez.
  - 1701-1718: Sis kabarır, karaltıyı ve kapıyı yutar. Resim beyaza gider: sahne başladığı beyazlıkta biter.
- **Kumaş:** Pelerinin ucu rüzgârda bir kez açılır.
- **Çevre:** Sis akar, su birikintisi kapının önünde parlar.
- **Efekt:** Beyaza kapanış (son 18 kare). Ön planda yakın otlar bulanık.
- **Kesme nedeni:** Son.
- **Neden durağan değil:** Akan sis, inen yay, kapanan beyaz.
- **Risk:** Karaltının fazla belli olması. **Ucuz yedek:** Okçu düz, karanlık bir siluet ağı: ayrıntı gerekmez.

## 6. Ok hesabı
Okçu (-5,5; -15,5), yay hizası 1,35 m. Goblinin göğsü (-0,1; -6,45; 1,0). Uzaklık 10,6 m, 48 m/sn hızla 5-6 kare uçuş, karede 2 m: görüntüde tek karelik bir çizgi. Ok, Göktürk'ün başının 1,1 m solundan geçer, onu vurmaz. Goblinin göğsünde ok, önden 31° sağdan girer (goblinin sağı). İkinci ok ilkinden 68 kare (2,8 sn) sonra, 6-7 cm yanına.

## 7. Çizim sırası (kart süresi biterse elde kalan film yine anlaşılsın)
1. Yüz ve söz: P04, P06, P07, P09, P11, P13, P16, P25, P29
2. Goblin: P12, P14, P15, P18, P26, P27
3. Hareket: P24, P22, P19, P20, P23, P28
4. Görsel şölen ve ayrıntı: P08, P02, P01, P30, P03, P10, P17, P05, P21

**Süre azaltılacaksa** ilk çıkarılacaklar: P05 (30), P17 (40), P10 (30). Toplam 100 kare, olay sırası bozulmaz. P05 çıkarsa toprağı hissetme P06'daki çamurlu elle anlatılır.

## 8. Kendi denetimim
Betikle ölçüldü: toplam süre, oyunculuk karelerinde boşluk veya taşma, repliklerin çakışması, kameranın bedene 30 cm'den yakın olması, çalının içine girmesi, iki karakterli planlarda Göktürk'ün solda kalması. Sonuç: hata yok. Kare taslağına bakılarak düzeltilenler: P02'de baş kesiliyordu, P20'de bıçak resmin dışındaydı, P23'te goblin erken görünüyordu, P27'de baş kesiliyordu, P30'da omuz görünmediği için plan öznel bakışa çevrildi. P02'de tam tepeden bağırırken yüz görünmeyecekti, kamera önüne iner hâle getirildi.

Denenmeyenler: dalların güneşi kesip kesmediği, yüzün aydınlığı, otun yüksekliği, kumaş, çizim süreleri. İlk iş her planın ilk, orta ve son karesini 480x240 çizip bakmak.

## Yönetmen düzeltmesi (kullanıcı notu, 1 Ocak 2027)
"Dümdüz arazide 2 çalı olması goblininde o çalıda olması" saçma durur. Kare taslağındaki iki çalı yalnız yer göstericidir. Gerçek sahnede:
- Göktürk, orman kenarındaki küçük bir açıklıkta uyanır. Orman çalı yönünde en az üç katman: önde eğrelti ve 8-12 farklı çalı, ortada genç ağaç, kök, devrik kütük, kaya, arkada dev gövdeler ve karanlık.
- Arazi düz değil: hafif tümsek, çukur, kök kabartısı, taş.
- Goblinin 55 cm'lik geçidi bu sık çalılığın içinde belli olmayan bir aralıktır. P10'da hışırtı önce başka bir çalıdan gelir, sonra yer değiştirir: izleyici nereden çıkacağını bilmez.
- Açıklığın öbür yanlarında da tek tük çalı, ağaç ve kaya vardır, kimse boş ovada durmaz.

## İkinci düzeltme (kullanıcı notu, 1 Ocak 2027)
- Repliklerde cümle içi es yok: üç nokta yazıda kalsa bile tek nefeste söylenir.
- P22 (1184-1226): bıçak bacağını çizdikten sonra kalkar, sendeleyerek koşarken öleceğini sanıp haykırır: "İmdaaaat!" Yüzü kameraya dönük, ağız sonuna kadar açık. P23'te düşerken ikinci "İmda-" yarım kalır (1234-1246).
- Akıcılık: hareketler kesik kesik olmaz, duruştan duruşa geçişte duraklama yok, hızlanma ve yavaşlama yumuşak.
