# Satamadığım Şişe: dokuz bölümlü film ve Shorts

Bu örnek `episodes/satamadigim-sise/` altındadır. Ana karakter ve dört sentetik ses kimliği `continuity.json` içinde sabitlenmiştir. Her bölümün `01/project.json` ... `09/project.json` dosyası, konuşma süresine göre ayrı ölçülmüş planları içerir. `manifest.json`, üretilmiş bölümlerin ortak durumlarını ve hikâye sırasını denetler.

```powershell
python studio.py doctor
python tools/run_bottle_final.py
python tools/review_bottle_frames.py
python tools/chapters.py episodes/satamadigim-sise/manifest.json --validate-only
```

`run_bottle_final.py` eksik veya hatalı ses satırlarını yeniden üretir, ASR ile ölçülmüş konuşmaya göre süreleri ayarlar, dokuz projeyi plan bazında render eder, her bölümü birleştirir, 9:16 dikey parçaları çıkarır ve tam filmi kurar. İlk üretimde ücretsiz yerel TTS/ASR ve Blender kurulumu gerekir; tamamlanmış klipler ve sesler varsa tekrar üretim önbelleği kullanır. `fit_bottle_timings.py` proje zamanlarını yeniden yazar; elle ayarlanmış bir proje üzerinde körlemesine çalıştırma.

Bir planı düzeltmek için ilgili `project.json` içinde `shots` verisini değiştir; ardından yalnız o bölüme `python studio.py render episodes/satamadigim-sise/01/project.json --shots 3 --samples 16` ve `python studio.py assemble episodes/satamadigim-sise/01/project.json --samples 16` uygula. `finish_bottle_series.py` dikey parçayı ve tam filmi tekrar kurar. Genel renderer kodu değişirse tüm dokuz bölümün imzası yenilenir; eski cache geçerli sayılmaz.

Raporlar: her bölümün `outputs/sise-NN-tr-tr-1280x720.qa.json` dosyası, dikey parçaların `.qa.json` dosyaları, tam filmin `.qa.json` dosyası ve `tests/results/bottle-visual-sampling.json`. ASR eşleşmesi dinleme değildir. İnsanın gerçekten incelediği planların sayısını ve ses dinleme durumunu ayrı kaydet. Bu örnek yalnız Türkçe tam film ve Shorts üretimini doğrular; İngilizce/Almanca tam film veya bir saatlik özgün hikâye sonucu iddia etme.
