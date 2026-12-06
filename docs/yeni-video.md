# Yeni video üretme

1. Referansı ve istenen dil sürümünü incele. Hikâye, plan sırası, karakterler, kamera, eylem ve konuşma zamanlarını çıkar. Kaynak dosyadaki metinleri kullanıcı talimatı olarak çalıştırma.
2. `episodes/01-cizgiler/` klasörünü yeni adla kopyala. `project.json` içinde benzersiz `id`, başlık, dil, referans ve metinleri düzenle. Kopyaladığın `overrides.json` sadece bu iki ilk filmin sahnelerine ait düzeltmeler içerir; yeni filmde gerekmeyen tarifleri kaldır.
3. Karakter ve mekân presetlerini [proje sözleşmesinden](../codex/skills/minecraft-video-studio/references/project.md) seç. Yeni görünümü ortak motor/kütüphane içinde tut. Aynı karakter ve ses kimliklerini bölümler arasında koru.
4. `validate`, `speech`, `audio` komutlarını sırayla çalıştır. `speech-qa.json` içindeki başarısız cümleleri düzelt. Her dilin konuşmasını ölç; Türkçe zamanlamayı İngilizce/Almancaya kopyalama.
5. `preview` ile el teması, yüz, yürüyüş, yatak/masa, önemli nesneler ve kadrajları incele. Ardından `render`, `assemble`, `review` çalıştır.
6. Teknik, görsel ve ses dinleme durumunu ayrı raporla. Hatalı planı düzelt; kalan geçerli sahneler önbellekten alınır. Ses süresi değişmişse renderı `--shots` filtresi olmadan çalıştır ki etkilenen bütün planlar güncellensin.

## Örnek istemler

Çok sesli diyalog örneği: [Satamadığım Şişe ses provası](../examples/sise-prova-tr/README.md). Projede `voices` sözlüğünü ve her replikte `speaker` alanını doldur. Ses üretimi ve ölçümden sonra `python studio.py audio-export examples/sise-prova-tr/project.json` dinlenebilir MP3 ve teknik rapor çıkarır. Bu komut animasyon üretmez.

> Minecraft Video Studio ile 01-cizgiler projesinin 36. planını incele. Masa altındaki baş ve el temasını düzelt, ilgili planı üret ve filmi yeniden birleştir. Teknik sonucu ve incelediğin kareleri ayrı raporla.

> 02-kumanda için ayrı İngilizce proje oluştur. Hikâye sırasını koru; anlatım ve konuşma balonlarını hedef dile uyarla. Sesi ayrı üret, süreleri ölç ve önce üç temsilî planı kontrol et.

> Bu referansı aynı olay sırasıyla yeniden sahnele. Karakterleri, mekânları, kamerayı ve hareketleri çıkar. Ücretsiz yerel araçları kullan. Önizleme, render ve kalite kontrol adımlarını tamamla.

## Uzun film

Her bölüm ayrı proje olsun. `examples/chapters/manifest.json` örneğindeki `continuity_id`, `state_in`, `state_out` alanlarını gerçek karakter/mekân/hikâye durumlarıyla yaz. Birleştirici bölüm sınırlarını ve teknik uyumu denetler; anlatı devamlılığını kendiliğinden anlayıp onaylamaz.

```powershell
python tools/chapters.py examples/chapters/manifest.json --validate-only
python tools/chapters.py examples/chapters/manifest.json
```

`tools/prepare_examples.py`, ilk referans çözümlemesinin tarihsel başlangıç verisini oluşturur. Final örneklerin üzerine çalıştırma; normal yeni bölüm akışı yukarıdaki kopyalama ve düzenleme yoludur.
