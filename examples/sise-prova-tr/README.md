# Satamadığım Şişe: ses provası

Anlatıcı (Eren), Mert (Mert), Duru (Ada) ve satıcı (Kaan) için dört ayrı sentetik referans kullanılır. Önceki iki film tek sesli kalır. Bu örnek 15–20 dakikalık filmin ve tam hikâyeyi kapsayan dikey parçaların ses yaklaşımını dener; tamamlanmış film değildir. Projedeki sahneler henüz görselleştirilmemiş taslaktır.

Kaynak: Robert Louis Stevenson, [The Bottle Imp](https://www.gutenberg.org/files/329/329-h/329-h.htm). Yeni Türkçe diyaloglarla serbest Minecraft uyarlaması. Ses atıfları: [NOTICES.md](../../NOTICES.md).

Proje kökünde, yerel runtime hazırken:

```powershell
python studio.py validate examples/sise-prova-tr/project.json
python studio.py speech examples/sise-prova-tr/project.json
python studio.py audio examples/sise-prova-tr/project.json
python studio.py audio-export examples/sise-prova-tr/project.json
python tools/test_multivoice.py
```

MP3: `outputs/sise-prova-tr-tr.mp3`; teknik rapor: aynı adla `.qa.json`. `speech-qa.json` hatalı bir satır gösterirse yalnız o satırı yeni seed ile tekrar üret. `tools/test_multivoice.py` bu prova ve ilk iki filmin yerel üretim önbelleğini gerektirir.

`speaker`, her satırın sesini seçer ve ölçülmüş kelime zamanlarına taşınır. Ses dosyası/konuşmacı değiştiğinde önbellek geçersiz olur. Mevcut Blender renderer konuşmacı kimliğine göre ağız seçmez; diyalog animasyonu ayrıca uygulanıp incelenmelidir. Türkçe ses testi İngilizce/Almancayı, çok sesli bir dakikalık prova da uzun filmi doğrulamaz. Dinleme değerlendirmesi yapılmadıkça raporda `not_performed` kalır.
