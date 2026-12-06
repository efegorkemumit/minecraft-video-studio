# Kurulum

[Stüdyoya dön](../index.html#kurulum). Windows üzerinde test edildi. Sayfa ve hazır videolar internet veya üretim ortamı gerektirmez.

## Hazır paket

GitHub Releases içindeki `minecraft-video-studio-kit.zip` dosyasını çıkar. Python 3.10+, FFmpeg ve ffprobe ile hazır filmleri `python studio.py assemble 01-cizgiler` komutuyla yeniden birleştirebilirsin. Bu yol model indirmez. Git deposundaki `build/` önbelleği eksikse tam ZIP'i ayrı bir klasöre çıkar; kendi çalışmalarının üzerine kopyalama.

## Blender ile görüntü üretimi

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python tools/bootstrap.py --download-blender
```

Bootstrap resmi Blender 4.5.17 Windows arşivini indirip sabit SHA256 ile doğrular. Mevcut Blender için `--blender 'D:/Tools/Blender/blender.exe'` kullan. `runtime.local.json` kişisel yolları tutar ve Git'e eklenmez. `doctor` bütün üretim zincirini kontrol ettiği için yalnızca Blender ayarladığında eksik ses araçlarını bildirmesi beklenir. Hazır seslerle render için bu araçları çalıştırman gerekmez.

## Yeni konuşma üretimi

Mevcut test ortamı Chatterbox Multilingual V3 ve yerel Whisper small kullanır; ücretli API anahtarı yoktur. TTS, CUDA üzerinde çalışacak şekilde yazılmıştır. Model ağırlıkları ve ayrı TTS/ASR Python ortamları pakete dahil değildir. İlgili projelerin kurulumlarını kendi makinene yaptıktan sonra yollarını ver:

```powershell
python tools/bootstrap.py --blender 'D:/Tools/Blender/blender.exe' `
  --tts-python 'D:/Tools/tts/Scripts/python.exe' `
  --tts-models 'D:/Models/chatterbox' `
  --asr-python 'D:/Tools/asr/Scripts/python.exe' `
  --asr-deps 'D:/Tools/asr/Lib/site-packages' `
  --asr-models 'D:/Models/whisper'
python studio.py doctor
```

Bunlar **örnek yollardır**, kurulumu yapılmış dosyaların yoluyla değiştir. `asr.models`, `faster-whisper` tarafından indirilen small modelinin önbellek köküdür; sentez ve çözümleme üretim sırasında çevrimdışı çalışır. `runtime.example.json` şablonu mevcut.

[Chatterbox](https://github.com/resemble-ai/chatterbox) · [faster-whisper](https://github.com/SYSTRAN/faster-whisper) · [Gözlenen ortam sürümleri](../tests/results/runtime-inventory.json). Bu sürüm listesi çalışan mevcut ortamın kaydıdır, sıfırdan kurulum için sınanmış bağımlılık kilidi değildir. Temiz bilgisayarda TTS kurulumu henüz test edilmedi.

## Skill kurulumu

```powershell
python studio.py install codex
python studio.py install claude
```

Codex için `.agents/skills/minecraft-video-studio`, Claude Code için `.claude/skills/minecraft-video-studio` oluşturulur. Projeyi ilgili asistanda aç. Örnek: “Minecraft Video Studio ile 01-cizgiler projesini incele, 36. planı düzelt ve kontrolleri ayrı raporla.” Yeni bir asistan oturumunda uçtan uca görev testi yapılmadı; paket yapısı, kurulum ve CLI sarmalayıcıları sınandı.
