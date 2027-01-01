# Yeni dünya: tasarım görevleri

Başlama şartı (kullanıcı): **açılış sahnesi bitip teslim edildikten sonra** alt ajanlarla başlanır.
Her ajan önce `CLAUDE.md`, `dizi/sinema-rehberi.md`, `dizi/hikaye.md`, `dizi/bolum-01.md` okur. Ajan kuyrukta beklemez, boş durmaz.

Skiller: goblin `blender-sculpting`, `blender-character-rigging`, `blender-facial-shapekeys`; genç Göktürk `blender-natural-hair`, `blender-clothing`, `blender-facial-shapekeys`; doğa `blender-environment-kits`, `blender-weather-fx`; köy `blender-hardsurface-modeling`, `blender-pbr-materials`; herkes `animation-clip-check`, `film-frame-qa`, `blender-asset-qa`.

| Ajan | İş |
|---|---|
| Goblin ve silahlar | Goblin gövdesi (boyu çocuk Göktürk kadar), yüz, deri, dişler, yırtık kumaş; paslı bıçak, sopa, taşlı gürz, sapan, kemikten eşyalar |
| Doğa | Çayır, dev ağaçlı orman, yol, dere, kaya kovuğu, sis, iki ay; rüzgârla hareket eden ot, yaprak, dal |
| Genç Göktürk | 12-15 yaş, sıfırdan, gerçekten yakışıklı yüz; doğal saç; kocaman gömlek, kıvrık pantolon; yüz ifadeleri |
| Köy | Ahşap iskeletli evler, ahır, kuyu, değirmen, çit, fener, tezgâh; yosunlu taş kapı; tekrar kullanılabilir parçalar |
| Stat penceresi | Ana pencere, yetenek, seviye, görev ve uyarı, sınıf; JSON'dan üreten betik, açılış animasyonu |

Ortak kurallar:
- **Çağ:** Orta Çağ sonu Avrupa havası (1400-1500'ler), elektrik ve ateşli silah yok. Kullanıcı onayladı: "Çağ iyi."
- **Titizlik:** "Ajanlar daha titiz ve detaycı çalışsın. Görsel şölen istiyorum." En az üç tur: bütün, yakın plan, ışık. Her parçada uzak, orta ve yakın ölçekte ayrıntı.
- **Sıra:** tasarımlar hazır olunca 1. bölümün senaryosu kullanıcıyla birlikte yazılır, sahne çekimi ondan sonra.
- **Durağan olmasın, konuşma belli olsun** (kullanıcı, 1 Ocak 2027): ses kapalıyken bile karakterin konuştuğu görülür (`kod/konusma/konus2.py`), çevrede ve karakterde her an bir hareket vardır. Yeni sahnede genç Göktürk oynar, 30 yaşındaki hâli kullanılmaz.
- Referans, internetteki gerçek fotoğraf ve müze görsellerinden bakılarak alınır. Referans görsel depoya konmaz, kaynağı yazılır. Yapay zekâ görseli ve hazır bir animenin tasarımı kopyalanmaz.
- Görüntü gerçekçi 3D. Ölçüler metre, gerçek boyutta. Karakterin elleriyle tuttuğu eşya iç içe geçmez.
- Yalnız ücretsiz ve ticari kullanıma açık kaplama veya model. Lisansı yazılır.
- Kullanıcı uyurken (1 Ocak 2027 gecesi) onay beklenmez: "Gösterme, ben uyuyor olacağım. Sen hepsini ben uyurken hazır et ajanlarla birlikte". Tasarımlar hazır edilir, yönetmen kontrol eder, sonuç sabah topluca gösterilir.
- Çizim bütçesi: aynı parça birçok bölümde kullanılacak, bellek sınırı 12 GB (ücretsiz ekran kartı makinesi).

Kullanıcının istediği diğer iş: genç Göktürk (12-15 yaş), gerçekten yakışıklı. 30 yaşındaki yüzüne sadık kalmak gerekmiyor, yüz sıfırdan tasarlanır.
Açılış filmi 1 Ocak 2027'de teslim edildi (62,4 sn). Geçişin son 4 saniyesi (bozkır ve dikili taş) ve geçişteki Orhun harfleri eski tasarım: yeni dünya hazır olunca çayır ve yosunlu taş kapıyla yeniden çizilir.
Kullanıcı cevap vermeden uyudu, yönetmenin geçici kararı: özgün büyü işaretleri. Soru açık: stat penceresindeki ve sınıf gücündeki Orhun harfleri de değişsin mi? (`stat-sistemi.md`, `efektler.md`, `hikaye.md` evrim tablosu)

## Çalışma yöntemi: karşılaştır ve düzelt
Kaynak: instagram.com/p/DhnU05pH5Zy (Dream Loop tanıtımı, kod incelenmedi). Her tasarımda: gerçek referansa bak, çiz, resmi referansla yan yana koy, farkları yaz, düzelt, yeniden çiz. En az iki tur.
Aynı gönderideki Hunyuan3D 2.1 (tek resimden 3D model) ayrıntısız eşyalar için işe yarayabilir. Lisansı ve ekran kartı ihtiyacı okunmadan kullanılmaz.

### img2threejs'ten alınan yöntem
Kaynak: npm `img2threejs` 0.3.0 README (Apache-2.0). Araç kurulmadı, çünkü çıktısı Three.js kodu ve biz aynı işi doğrudan Blender'da yapıyoruz. Yöntemi kullanılır:
1. **Önce ayrıntı listesi:** referansa bakıp eşyayı tanıtan küçük ayrıntılar yazılır (pah, çivi, çizik, pas, leke, parlaklık). Her ayrıntının modelde veya kaplamada bir karşılığı olmadan çizime geçilmez.
2. **Sırayla yap:** kaba şekil, ana parçalar, biçim, malzeme, yüzey, ışık. Her adımda referansla karşılaştır.
3. **Görünmeyen yüzü uydurduğunu yaz:** tek fotoğraf arka tarafı göstermez, ikinci açı ara.

### Galatea: incelendi, yüz için kullanılmayacak
Kaynak: github.com/Unified-Source/Galatea, MIT (README, heads.md, hair-and-skin.md, rig.md, setup.md okundu; çalıştırılmadı). Linux'ta denenmemiş.
- `heads.md`: diş ve dil yok, göz kırpma ve gülümseme yok, gövde yok. Göktürk konuşup ağlayacağı için uymuyor. Yüz Humanoit ile tasarlanır.
- **Alınan ten bilgisi:** ten iki kez parlar, biri geniş, biri alın, burun ve çenede yağdan gelen dar parlama. Gözenekler bu parlamayı böler. Işık tende en derine kırmızı, sonra yeşil, sonra mavi girer. İnce kırışıklık boya değil kabartma olmalı.
- **Işık denemesi:** yüz en az beş ışıkta denenir (yumuşak, Rembrandt, pencere, akşam güneşi, iki arka ışık). Tek ışıkta iyi duran ten boyanmıştır.
- **Yedek:** düz veya plastik duran eşyaya kabartma ve pürüz veren `surface` adımı ve iki ayaklı yaratık iskeleti (`rig`), goblin ve eşyalarda takılırsak denenir.

### Telefon videosundan oyunculuk (fikir, denenmedi)
Kaynak: instagram.com/reel/DhQxJyKzkBC (priyanshwhy; yalnız kapak ve açıklama okundu) ve cgchannel.com/2026/06/get-the-free-metahuman-animator-markerless-mocap-plugin. MetaHuman Animator telefon videosundan yüz ve gövde hareketi çıkarıyor, eklenti ücretsiz. Unreal 5.8, Windows ve DirectX 12 kart istiyor, bizde çalışmaz.
Denenecek karşılığı: aynı işi Linux'ta yapan açık kaynak yüz takibi (örneğin MediaPipe yüz ifadesi değerleri) ve Humanoit yüzüne aktarma. Kullanıcı isterse iPhone ile kendi oynadığı videoyu gönderir. Kullanıcının videosu depoya ve başka yere konmaz.

### Ten, göz ve el için deneme listesi
Kaynak: instagram.com/reel/Dhm6htBIPbZ (ai.farm.club; 24 kare ve açıklama metni incelendi, sesi dinlenmedi). Kendi motorları "Dokkaebi" ile yapılmış, indirilebilir bağlantı görülmedi. Açıklamaya göre yüz ve el hazır model, kodla yapılan ten, hareket, ışık ve kumaş. Videodaki kod satırlarının gerçek kod olup olmadığı bilinmiyor, kopyalanmaz. Aynı işler Blender'da denenir:
- Arkadan ışıkta kulak kızıl ve yarı saydam görünür. Dudak ve burun kenarında da ışık tenin içine girer.
- Göz bebeği ışıkta küçülür, karanlıkta büyür. İriste lif ve halka vardır.
- Elde parmak izi ve eklem çizgisi kabartma, damarlar parmak ucuna doğru incelir.
- Parmak bir şeye basınca et ezilir, iç içe geçmez.
- Ten rengi tek boya değil, melanin miktarıyla değişir.
- Pelerin omuzdan bağlı, rüzgârda vücuda çarparak dalgalanır.
- Açıklamada adı geçen hareket kaynağı: ACCAD, Ohio State University, CC BY 3.0 (bizce lisans sayfası henüz okunmadı, kullanılırsa adı yazılır).
