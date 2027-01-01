# 2. TUR: YÜZ AJANI İÇİN DEĞİŞEN KARELER
Göktürk'ün bütün replikleri yeniden okundu (Bilal Uygur, perde işlemi yok). Eski ağız anahtarları geçersiz, yalnız iç ses (06) aynı. Kare = t*24+1. Kelime kelime: sozler.json.

| replik | söz | kare | plan (başı-sonu) |
|---|---|---|---|
| 01_ben_masumum | Ben masumum | 51-79 | P01-P02 |
| 02_ben_bir_sey_yapmadim | Ben bir şey yapmadım | 111-141 | P02-P02 |
| 03_ahh_basim_ya | Ahh başım ya | 179-231 | P03-P04 |
| 04_neredeyim_lan_ben | Neredeyim lan ben | 309-332 | P06-P06 |
| 05_memur_bey | Memur bey | 373-398 | P07-P07 |
| 06_ic_oldum_mu_yoksa | Öldüm mü yoksa | 533-563 | P09-P09 | (değişmedi, dudak yok)
| 07_merhaba | Merhaba | 628-649 | P11-P11 |
| 08_ufaklik_iyi_misin | Ufaklık iyi misin | 714-741 | P13-P13 |
| 09_napiyosun_orda | Napıyosun orda | 762-785 | P13-P13 |
| 10_hasiktir | Hasiktir | 919-942 | P16-P16 |
| 11_hasiktir_bu_ne_lan | Hasiktir bu ne lan | 947-978 | P16-P16 |
| 11b_aah | Aah | 1163-1179 | P21-P21 |
| 11c_imdat | İmdaaaat | 1185-1222 | P22-P22 |
| 11d_imda_yarim | İmda | 1234-1246 | P23-P23 |
| 12_dur_yapma | Dur yapma | 1353-1376 | P25-P25 |
| 13_memur_bey | Memur bey | 1622-1643 | P29-P29 |

- **Yeni:** 11c İmdaaaat (P22, ağız tam açık, hava çekişi kare 1179-1185) ve 11d yarım "İmda-" (P23, düşünce kesilir, kare 1249 soluğu). "Aah" artık replik olarak listede.
- **Kalktı:** P24'teki ilk "Dur". Artık tek cümle: "Dur yapma!" P25'te, ağız görünür.
- Cümle içi en uzun sessizlik `bosluk.py` ile replik replik ölçüldü: hepsi 120 ms altında.
- Scribe: 01, 03, 04, 07, 08, 09, 10, 13 doğru. D kaydı (02, 05, 11, 11b, 11c, 11d, 12) yazıya dökülmedi: benzer içerikli B dosyası daha önce ElevenLabs süzgecine takılmıştı, yeniden denenmedi.
- Aşağıdaki 1. tur notlarında Göktürk'ün sesi, replik denetimi ve süre/ölçüm satırları eskidir.

# Sahne 2 sesi, not
**Kulakla dinlenmedi.** Yalnız ölçüm ve spektrum var. Oyunculuk, goblinin korkunçluğu, çocuk sesinin doğallığı için bir insanın dinlemesi gerekir.

## Kullanım
- `python3 karma.py` : `liste.txt` → karma.wav, karma.m4a, stems/, olcum_karma.json. Bütün anlar tek dosyada: `liste.txt` (kural açıklaması karma.py başında). Kamera yönü/uzaklığı `../senaryo/kameralar.json`dan gelir.
- `python3 olc.py` : plan plan yükseklik, sessizlik, ham/karma.png. `uret.py`: kodla efekt ve müzik. `sesler.py`: replikler ve sozler.json.
- Dudak: `sozler.json` + `replikler/*.wav` (48 kHz mono). Süre uzatmaya gerek yok. "Dur" P24'te başlar (ağız görünmez), "dur, yapma" P25. P06 sözü plandan yaklaşık 5 kare erken başlar, 5 kare geç biter. İç ses `ic_ses: true`, dudak oynamaz.

## Sesler
- Göktürk: Efe (nhdKQlPtAiGaPMemdVVb), eleven_v4, sonra Praat ile perde x1,07-1,14 ve formant x1,08. Kütüphane aramasında Türkçe çocuk sesi bulunmadı.
- İç ses: Orhan (y6X1mFgtBqHFtQwrOezf), %15 yavaşlatıldı.
- Goblin: hayvan+insan istemli üretilmiş efektler (gerçek hayvan kaydı değil), farklı hızlarda 2-3 kat.
- Ok ıslığı, gövde titremesi, böcek, çınlama, müzik: kod. Rüzgâr, kalp, tarla kuşu, damla, gövde vuruşu: sahne 1'den kopya.

## Söyleyiş denetimi
- Scribe, yüklenen dosyadan: 1-5 ve 7. replik (A dosyası) ile iç ses kelime kelime doğru ("Ahhh" yazılmadı). "Memur bey" A'daki yorumdan denetlendi, filmde kullanılan uzun yorum (M.mp3) denetlenmedi.
- B dosyası (8-13: Ufaklık, Napıyosun, Hasiktir x2, Dur/Yapma, son Memur bey) **denetlenemedi**: ElevenLabs süzgeci dosyayı "kullanım koşulları" gerekçesiyle engelledi, başka yol denenmedi. Nedenini bilmiyorum.
- Dinlenen kayıt çocuk sesine çevrilmeden önceki hâl.
- Öğrenilen: konuşma düğümü doğrudan Scribe'a bağlanınca istem metni aynen dönüyor ([childlike voice] etiketleriyle), denetim yerine geçmez. Kaynak: bu oturumdaki çalıştırma.

## Bilinen eksikler
- Orman yankısı uydurma model, ölçülmüş yankı değil. Yutkunma için gerçek kayıt yok, boğuk kısa bir ses kondu.
- Anlar çekim planına göre. Çizilen görüntüde kare kayarsa liste.txt'teki k### sayısı değiştirilir.
- Kurma süresi: 55-61 sn (makinede 4 çekirdeğe 13 iş düşerken), işlemci 36-39 sn. Sonuç: -15,7 LUFS, gerçek tepe -2,0 dB (wav), 71,5833 sn.

## Sistem sesi 2. tur (v2): ölçülenler (kaynak: bant.py, onizle.py, sistem_v2.py, v2_olc.py)
- Eski adaylarda bant DARALMAMIŞTI (8 kHz üstü payı hamla 0,4 dB içinde aynı). Ölçülen farklar: 11/17 ms gecikmeli çift her 91 Hz'te 3,5 dB dalga yapıyor; yankı, kelime aralarını -49..-69 dB'den -30 dB'ye dolduruyor; aday 2'de perde aralığı 31 yarım tondan 10'a inmiş; ham sesler de alçak (105-200 Hz) ve yavaş (2,6-3,7 hece/sn). "Telefon" izleniminin nedeni bunlar olabilir, kulakla doğrulanmadı.
- Yeni zincir: 80 Hz altı kesik, 190 Hz gövde, 3,8 kHz netlik, 9,5 kHz üstü hava, 2,2:1 sıkıştırma, s/ş/ç freni (16 kHz'e kadar), tek kanalda silinen ince geniş çift. 8 kHz üstü payı hamdan 0,7-4,8 dB yüksek.
- ElevenLabs Scribe ön tahmini yanıltıyor: 2,7 gösterdi, 9 sn'lik dosya başına 48-49 kesti.
