# Görsel efekt notları

## Referans: üç aşamalı kılıç kombosu
Instagram reel Df4_dnEuxcr (vl.wolf, Unreal Engine 5 Niagara). Tasarımı kopyalanmaz, zamanlaması ve katmanları örnek alınır.

| An | Ne oluyor | Neden iyi |
|---|---|---|
| 3,5-7 sn | Kılıç elde yavaşça tutuşuyor, çatlaklarından kor yayılıyor | Güç bir bedel gibi toplanıyor |
| 15,0-16,4 sn | İki savuruş, büyüyerek uzaklaşan ateş hilalleri | Hilal önce kopup inceliyor, sonra ince çizgiler halinde ölüyor |
| 17,6-19,1 sn | Yere vuruş, ileri doğru sırayla fışkıran ateş sütunları | Hepsi birden değil, art arda; taşlar havalanıyor, yerde kor halkalar kalıyor |
| 19,3 sn | Kısa duraklama | Sessizlik asıl patlamayı büyütüyor |
| 19,5-19,7 sn | Kubbe patlama, iki üç karede bembeyaz | Çok kısa olduğu için ağır hissettiriyor |
| 19,9-21,8 sn | Yerde parlayan çatlaklar, yavaş sönüş | Vuruşun izi sahnede kalıyor |

## Kurallar
1. Hazırlık, vuruş, iz: uzun hazırlık, 2-3 karelik parlama, 1-2 saniyelik sönüş.
2. Renk ömrü: beyaz, sarı, turuncu, koyu kırmızı, kül.
3. Işık yere, yüze ve kıyafete vurur. Reel'de sadece yer aydınlanıyor, biz yüzü de aydınlatacağız.
4. Kopan taş ağırdır: yükselir, döner, düşer, seker.
5. Efekt kumaşı, saçı, otu ve tozu iter.
6. Alev ve duman hacmi, ışık, taş: Blender. Kıvılcım, parıltı: three.quarks, postprocessing.

## Dizideki karşılığı
Göktürk'ün Kut gücü altın ve turkuaz. Hilal yerine boz kurdun pençe izi, sütunlar yerine yerden yükselen balballar (taş dikitler), çatlaklar yerine yere yayılan Göktürk harfleri. Seviye 1'de sadece avuçta sönen bir kıvılcım, tam kombo ancak yüksek seviyede.

## Three.js nerede kullanılır
Kullanıcının kararı: görsel efekt gerekince bu araçlar unutulmaz. Kaynak: instagram.com/reel/Dhh4ITWtFWs, lisanslar npm'de 31 Aralık 2026'da okundu. Henüz denenmedi.
- **three.quarks** (MIT): kıvılcım, patlama, parçacık; büyü ve seviye atlama.
- **postprocessing** (Zlib): stat penceresinin ışıması ve parlaklık.
- **@takram/three-clouds, @takram/three-atmosphere** (MIT): yeni dünyanın geniş gökyüzü ve bulutları için denenecek.
- Efekt, arkası saydam ayrı katman olarak çizilir ve Blender görüntüsünün üstüne konur. Efektin yüze ve çevreye vurduğu ışık Blender'da, aynı zamanlamayla yapılır.
- Yüz, ten, kumaş, mekân ve mum ışığı Blender'da kalır.
