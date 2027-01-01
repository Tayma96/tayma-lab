# Genç Göktürk beden oyunu, sahne 2 (1718 kare, 24 fps)

## Dosyalar
- `hareket.npz`: kare -20..1718, 52 kemik adı, yerel dönüş (w,x,y,z), kalça konumu, göz hedefi, nefes, ayakkabı kayması. Modele bağlı değil.
- `uygula.py`: `import uygula; uygula.uygula(iskelet, zemin=f)`. `f(x,y)` zemin yüksekliği verirse bütün beden yumuşakça kalkar.
- `gk_hareket.blend`: iskelet, hareket, kaba gri beden. Blender'daki eklemler hesapla aynı (fark 0,0 mm, 13 karede).
- `temas.json` v2 ve `gk_noktalar.json`: goblinle ortak noktalar, her kare göz, el, ayak, kalça.
- `kamera_oneri.json`: kamera önerileri. `onizleme.mp4`: bütün sahne, gri, goblin yalnız yer tutucu.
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

## Ölçümler (`olcum.txt`, `carpisma.txt`)
- Ayakkabı yere girmiyor.
- Çıplak beden yere giriyor: yalnız 322-328, 28 mm. Kumaş parçaları yerin 64 mm altına kadar iniyor (yatış ve oturuş), bunu kumaş benzetimi çözmeli.
- El, baş ve gövde çakışmaları `coz.py` ile azaltıldı (ilk turda en derin 75 mm). Kalanlar aşağıda.
- Ayakta duruşta ayak kayması: en çok 46 mm (kare 453, adım inişi), çoğu 10-35 mm.
- Havada kalma: yalnız koşu adımlarında (1082, 1088-1090).

## Eksikler
- Sağ el, diz üstünden kalkarken uyluğa giriyor: 343-349, 49 mm. P06'da kadrajın altında kalıyor.
- İki bacak birbirine giriyor: 346-349 (36 mm), 1201 (18 mm), 1252-1255 (40 mm). P23 uzak planında kaba modelde seçilmiyor, son modelde yeniden bakılmalı.
- El hedefe yetişmiyor: 1104-1106 sol 81 mm (düşüş), 1169-1187 sol 68 ve sağ 54 mm. Yerdeki el bu karelerde kayar. Bacak 1098-1104 sağ 210 mm: takılan ayak geride sürükleniyor.
- Bilek fazla bükülüyor: 1256-1264 sağ (156 derece), 1534-1536 sol (134 derece). Uzak plan, yakın çekimde kullanılmasın.
- Geri bakışlarda boyun açısı 82-88 derece (1118-1201, 1619-1718): insan sınırında. Yaka ve boyun derisi son modelde denetlenmeli.
- Koşuda ve topallamada dizler bükük. Sol bacağın topallığı uzak planda az okunuyor.
- Engebeli zeminde denenmedi. `zemin` işlevi yazıldı, ayakları tek tek eğime oturtmuyor.
- Son kumaş ve yüzle, tam çözünürlükte hiç bakılmadı.

## CMU kayıtları
104_53 (koşu), 77_14 (P13), 76_09 (P16), 77_19 aynalı (topallama), 77_01 (duruş salınımı). Düşüşler, sürünme, doğrulma elle yazıldı.
Künye: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."

## Rehbere yazılabilecekler (kaynak: bu klasördeki ölçüm)
- Yerden başa giden elin ara pozu olmadan bilek bir karede 126 derece dönüyordu. Ön kol dik, avuç içe bakan ara poz konunca kare başına en çok 42 derece oldu (`dene.py`, 24 seçenek).
- Eli yerdeyken parmak kıvrımı parmağı toprağa sokuyor. Kıvrım yere göre otomatik açılmalı.
