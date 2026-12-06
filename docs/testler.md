# Testler ve kanıt

[Üretim raporu](../SONUC.md) teknik dosya doğrulamasını, görsel örnekleme incelemesini ve yapılmayan ses dinlemesini ayrı tutar. `tests/results/` ilk üretim kanıtlarını ve bu GitHub paketinin testlerini içerir.

## Git deposu üzerinde

```powershell
python studio.py validate 01-cizgiler
python studio.py validate 02-kumanda
python tools/check_distribution.py
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python tools/validate_docs.py
```

Dağıtım kontrolü film/hash, referans/hash, proje şeması, skill ZIP CRC/içerik uyumu ve büyük/özel dosya kurallarını denetler. Dokümantasyon testi dosyadan açılışı, linkleri, masaüstü/telefon taşmalarını, kısa sessiz video başlangıçlarını ve eşli oynatma/durdurmayı sınar. Tam görsel oynatma ve dinleme değildir.

## Hazır önbellek içeren tam ZIP üzerinde

```powershell
python tools/test_contract.py
python studio.py assemble 01-cizgiler --samples 96
python studio.py assemble 02-kumanda --samples 96
```

Blender ayarlandıysa `python tools/test_cache.py` gerçek kısa renderlarla önbellek ve bozuk kare kurtarmayı sınar. `python tools/test_hour.py` tekrarlı bir saatlik teknik testi yeniden üretir; bu uzun ve disk kullanan testi her küçük değişiklikte çalıştırmak gerekmez.

## Dağıtım paketi oluşturma

Hazır `build/` önbelleği olan proje kökünde:

```powershell
python tools/build_bundle.py
python tools/test_package.py
```

Paket testi ZIP'i farklı klasöre çıkarır ve iki filmi yeniden birleştirip hash'leri karşılaştırır. Aynı makinedeki mevcut Python/FFmpeg'i kullanır. Yeni bilgisayarda model kurulumu testi değildir. Geçici klasörler `tests/artifacts/` altında, Git dışında kalır.
