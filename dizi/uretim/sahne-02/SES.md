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
