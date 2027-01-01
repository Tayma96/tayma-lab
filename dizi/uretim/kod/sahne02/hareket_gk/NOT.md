# Genç Göktürk beden oyunu, sahne 2 (1718 kare, 24 fps)

## Dosyalar
- `hareket.npz`: kare -20..1718, 52 kemik adı, yerel dönüş (w,x,y,z), kalça konumu, göz hedefi, nefes, ayakkabı kayması. Modele bağlı değil.
- `uygula.py`: `import uygula; uygula.uygula(iskelet, zemin=f)`. `f(x,y)` plan yerel koordinatta zemin yüksekliği verir. Ayaklar, eller ve yatan gövde araziye tek tek oturur, taban eğime yatar (`araziye()`, Blender'sız da çalışır).
- `gk_hareket.blend`: iskelet, hareket, kaba gri beden. Blender'daki eklemler hesapla aynı (fark 0,0 mm, 13 karede).
- `temas.json` v2 (ikinci turda değişmedi) ve `gk_noktalar.json` (yenilendi): goblinle ortak noktalar, her kare göz, el, ayak, kalça.
- `kamera_oneri.json`: kamera önerileri. `onizleme.mp4`: bütün sahne, gri, goblin yalnız yer tutucu.
- Ölçüm betikleri: `akici.py` (akıcılık), `temasolc.py` (kayma, goblin teması), `zdene.py` (arazi). `yedek1/`: ilk sürüm.
- Yeniden üretme: `oyun.py` (oyun), `coz.py` (el içe girme düzeltmesi), `olc.py`, `carpis.py`, `teslim.py`, sonra `blendyap.py`.

## Kullanırken
- Koordinat plan yerelidir (z=0, +Y çalı). Dünyaya taşıma üst nesneyle yapılır.
- Gözler: `GK_goz_hedef` boşluğuna bakış kısıtı. Yüz ve ağız yok, `konusma/` tarafının işi.
- Ayakkabı ayaktan ayrı oynar (P17'de topuktan çıkar): ayakkabı nesnesi `GK_ayakkabi_L/R` boşluğuna bağlanmalı. Ayakkabı deriyle birlikte bağlı kalırsa bu ayrıntı kaybolur.
- Kumaş benzetimi kare -20'den başlayabilir, beden o karede hareketli.

## Plandan sapmalar
- Model 1,56 m, plan 1,50 m: P07 +7 cm, P09 P10 P11 P13 P16 +5 cm, P24 +8 cm kamera kayması.
- P06 kamerası yükselmiyor. Yükselince baş 348-354 arası kadraj dışında kalıyordu.
- P24 kamera hedefi yükseltildi, kendi dizleri ve pabuç uçları görünsün diye.
- P07'de tek el ağıza siper, iki elle ağız kapanıyordu.

## İkinci tur (kullanıcı notu)
- **Akıcılık:** bütün geçişler yumuşatıldı, çarpma anları sert bırakıldı. Omuz uzayındaki eller sönümlü yayla izliyor (az taşma, oturma). Gövde kalça ivmesine 2, baş 4 kare geriden uyuyor.
- **P22:** kalkarken sol el baldıra, sonra uyluğa yapışıyor. Sol ayak yalnız parmak ucuyla ve kısa basıyor, gövde o anda sola çöküyor, sağ ayak telaşla yetişiyor. Sağ el bir denge için açılıyor, bir yardım ister gibi uzanıyor.
- **Haykırış zamanı:** göğüs 1180-1188 dolar, 1226'ya kadar boşalır, 1231-1234 yeniden dolar, 1234-1246 "İmda-", düşüşle kesilir. Ağız ve ses bu karelere oturmalı.
- **Bakış:** baş iki yana yardım arıyor, 1229'da gobline bir kez dönüyor.

## Ölçümler
- Akıcılık (`akici.txt`, çarpma dışı): eklem ivmesi ortalama 0,92'den 0,70'e, en sert yüzde birde 10,9'dan 6,9'a derece/kare². 15'i aşan eklem-kare 165'ten 12'ye indi. Hiç donuk kare yok.
- Goblin teması (`temas_olcum.txt`): 1138-1166 arası sol diz en çok 3 mm, sol ayak 1 mm, kalça 1 mm oynadı. Bıçak baldır ekseninden 40-55 mm uzakta, ilk sürümle aynı. 1337-1718 arası ayaklar en çok 5 mm oynadı.
- **1179-1213 arası beden yeri değişti** (kalça en çok 146 mm, baş 361 mm, yeni topallama). Goblin bu karelerde gözüyle izliyorsa `gk_noktalar.json` yeniden okunmalı.
- Basan ayak: basış boyunca en çok 31 mm kayıyor (1023-1058, geri çekilme), ötekiler 14 mm altında.
- Yerdeki eller 1117'den sonra en çok 16 mm oynuyor (1148-1155). 1107-1117 arası kayış bilerek var (düşüşte avuç sürünüyor).
- Bilek bükülmesi 100 derecenin altında. Bacaklar birbirine girmiyor.
- Arazi (`arazi_olcum.txt`, 10 cm inişli çıkışlı deneme zemini): yere yakın bilek ve parmak ucu en çok 1,7 mm, el en çok 7,3 mm, yatan kalça en çok 15 mm sapıyor. Düz zeminde hareket hiç değişmiyor.

## Eksikler
- Sağ el 343-349 arası uyluğa giriyor (41 mm). P06'da kadrajın altında kalıyor.
- Çıplak beden yere giriyor: 322-328 (29 mm) ve 1258-1262 (30 mm). Kumaş yerin 64 mm altına kadar iniyor, kumaş benzetimi çözmeli.
- Sol el 1177-1187 arası yerden baldıra geçerken hedefin gerisinde, baldıra tam değmiyor. 1190'dan sonra uyluğu tutuyor, sarsıntıda en çok 56 mm geride kalıyor.
- Geri bakışlarda boyun açısı insan sınırında. Yaka ve boyun derisi son modelde denetlenmeli.
- `araziye()` sahnenin gerçek arazisiyle denenmedi, yalnız uydurma zeminle. Bıçağın ve goblinin yüksekliği de aynı `f` ile kaldırılmalı.
- Son kumaş ve yüzle, tam çözünürlükte hiç bakılmadı.

## CMU kayıtları
104_53 (koşu), 77_14 (P13), 76_09 (P16), 77_19 aynalı (topallama), 77_01 (duruş salınımı). Düşüşler, sürünme, doğrulma elle yazıldı.
Künye: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."

## Rehbere yazılabilecekler (kaynak: bu klasördeki ölçüm)
- Yerden başa giden elin ara pozu olmadan bilek bir karede 126 derece dönüyordu. Ön kol dik, avuç içe bakan ara poz konunca kare başına en çok 42 derece oldu (`yedek1/dene.py`, 24 seçenek).
- Eli yerdeyken parmak kıvrımı parmağı toprağa sokuyor. Kıvrım yere göre otomatik açılmalı.
- Anahtar kareler arasında PCHIP tek başına robotça: her anahtarda hız sıfıra yaklaşıyor. Geçiş sonrası 1,3-1,6 karelik yumuşatma ve yay izleme, 15 derece/kare² üstü ivmeleri 165'ten 12'ye indirdi.
- Kol ve bacak tam uzadığında eklem bir karede sıçrıyor. Uzanmayı yüzde 94'ten sonra yumuşak sınırlamak bunu çözüyor.
