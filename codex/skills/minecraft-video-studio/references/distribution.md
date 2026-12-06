# Dağıtım ve kurulum

- Tam proje: https://github.com/efegorkemumit/minecraft-video-studio . Releases içindeki tam çalışma ZIP’i sahne kliplerini, düzenlenebilir Blender dosyalarını ve ölçülmüş ses önbelleğini içerir.
- Git deposunda kod, filmler, referanslar, örnek veri ve inceleme kanıtları vardır. Büyük `build/` önbelleği Git dışında kalır. Önce hangi paketin açık olduğunu kontrol et.
- `python studio.py install codex` veya `python studio.py install claude` proje içine kurar. Farklı kurulu dosyayı otomatik ezmez.
- `index.html` yerelde açılır; `docs/kurulum.md` Blender ve mevcut TTS/ASR ortamlarını bağlama adımlarını açıklar. Model ağırlıkları, Python ortamları ve Blender uygulaması ZIP’te bulunmaz.
- Tam ZIP’te hazır iki filmi `python studio.py assemble 01-cizgiler --samples 96` ve ikinci proje komutuyla yeniden birleştirebilirsin. Görüntü yeniden üretimi Blender, yeni konuşma yerel Chatterbox ve Whisper gerektirir.
- İlk teslimin kare kanıtları `examples/review/` içinde; yeni incelemeler `build/ID/review/` altında oluşur. Üretim kapsamları `SONUC.md` ve `tests/results/` içinde ayrı tutulur.
