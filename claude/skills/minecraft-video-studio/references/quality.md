# Kanıt ve kalite kapsamı

- Teknik: `outputs/*.qa.json` ve `*.audio-measurements.txt`; tam FFmpeg decode, çözünürlük, fps, kare sayısı, A/V süre farkı, SHA256 ve plan listesi. Teknik başarı görsel/işitsel kalite değildir.
- Görsel: `build/ID/review/final-*.jpg`, `compare-*.jpg`, `motion-final-*.jpg`. İncelenen dosyaları ve zamanı `tests/results/visual-review.json` içine yaz. Düzeltme sonrası eski kanıta dayanma. Kare dizisi incelemesi normal hızda baştan sona oynatma değildir.
- Ses: `speech-qa.json`, her repliğin ham/fitted dosyası ve ölçümleri. ASR telaffuz bozukluklarını, vurguyu ve oyunculuğu kusursuz değerlendirmez. Ses gerçekten dinlenmediyse bu durumu açıkça belirt.
- Cache: `python tools/test_cache.py`; iki sessiz düşük çözünürlüklü planda cache, bozuk kare onarma ve tek plan değiştirme davranışını test eder. Bu test yapay bir yarım kalma durumu kurar; elektrik kesintisi testi değildir.
- TR tam filmler, EN/DE kısa provalar ve bir saatlik tekrarlı birleştirme ayrı kapsamdır. Birinin başarısını diğerine taşıma.
- Son doğrulanmış durumu `index.html` ve `tests/results/` üzerinden oku; SKILL.md içinde sabit başarı iddiası tutulmaz.
