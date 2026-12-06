# Minecraft Video Studio — üretim ve kontrol raporu

Rapor: 2026-12-06 01:04 UTC+3. [Yerel stüdyoyu aç](index.html).

## Sonuç

Verilen iki referansın hikâyesi ve olay sırası temel alınarak iki Türkçe video yeniden sahnelendi. Blender 4.5.17 LTS / Eevee, yerel Chatterbox Multilingual V3 ve FFmpeg kullanıldı. Ücretli API kullanılmadı. Gerçek oyun kaydı gerekmedi.

| Film | Yeni video | Kaynak süre | Plan | Kare |
|---|---|---|---|---|
| Alnındaki Çizgiler | [103.93 sn](outputs/01-cizgiler-tr-1080x1920.mp4) | 91.61 sn | 48 | 3118 |
| Sessize Alınan Kasaba | [112.43 sn](outputs/02-kumanda-tr-1080x1920.mp4) | 103.62 sn | 54 | 3373 |

İki dosya da **1080 × 1920, 30 fps, H.264 + AAC**. Kısa sahneler ayrı render edildi; birleştirme sırasında görüntü yeniden sıkıştırılmadı. Her planın düzenlenebilir Blender dosyası `build/ID/shots/shot-NNN/scene.blend` içinde. İzole düzeltmeler `build/ID/overrides/` altında saklanır.

## Neden bu yöntem?

Bu referanslarda esas ihtiyaç, aynı karakterleri ve mekânları tekrarlamak; yüz ifadelerini, nesne temasını, aynayı, kamerayı ve sahne zamanını kontrol etmekti. Yerel Blender sahneleri bu parçaları tekrar üretilebilir biçimde tutuyor. Oyun içi çekimdeki oyuncu/mod/kamera kurulumuna bu iki örnek için ihtiyaç kalmadı. Ücretsiz ses ortamı mevcut bilgisayarda çalıştırıldı; yeni konuşma süresi ölçülerek sahne zamanına yansıtıldı.

## Teknik dosya doğrulaması

- İki tam film FFmpeg ile baştan sona decode edildi. Kare sayısı, çözünürlük, fps, ses/görüntü süre farkı ve SHA256 kaydedildi.
- Birleştirici, güncel proje/ses/motor imzasıyla uyuşmayan sahneyi reddeder. Sahne düzeltmeleri ayrıca imzalanır ve nihai plan listesinde `override` olarak gösterilir.
- Dört ses miksinde (iki Türkçe film, EN/DE kısa prova) sayısal taşma yok; PCM ses süresi timeline ile eşleşiyor. İki Türkçe projede yeniden üretim isteyen ASR satırı kalmadı. [Ses ölçüm raporu](tests/results/audio-machine.json).
- Birleştirmede süre yuvarlamasından kaynaklanan zaman damgası farkı düzeltildi. İki filmin bütün video karelerinin zamanları tam 30 fps ızgarasında doğrulandı; sıkıştırılmış görüntü verisi önceki görsel incelemeyle byte düzeyinde aynı kaldı. [Zamanlama testi](tests/results/timing.json).
- Cache entegrasyon testi: **passed**. İki sessiz düşük çözünürlüklü planda aynı kareler kullanıldı, bir bozuk PNG onarıldı, tek plan değişince diğerinin dosyası değişmedi. [Kanıt](tests/results/cache.json).
- Proje sözleşmesinin boşluk, çakışma, tekrarlı kimlik, eksik varlık ve eski ses sınamaları geçti. [Kanıt](tests/results/contract.json).

## Görsel inceleme

- **Alnındaki Çizgiler:** 48 final plan karesi, 48 kaynak karşılaştırması ve 5 hareket dizisi incelendi; kadraj, havlu ve temas sorunları düzeltildi. [Teknik rapor](outputs/01-cizgiler-tr-1080x1920.qa.json), [karşılaştırma kareleri](examples/review/01-cizgiler/compare-1.jpg).
- **Sessize Alınan Kasaba:** 54 final plan karesi, 54 kaynak karşılaştırması ve 9 hareket dizisi incelendi; yatak, kumanda ve yazı sahneleri düzeltildi. [Teknik rapor](outputs/02-kumanda-tr-1080x1920.qa.json), [karşılaştırma kareleri](examples/review/02-kumanda/compare-1.jpg).

Kaynak kareler ve tüm ilk plan önizlemeleri incelendi. Kamera tavanı, yüz yüzeyleri/kaşlar, masa altı poz, kumanda teması, gazete tutuşu, yazı sahnesi, oturma desteği ve TV sunucusu üzerinde düzeltmeler yapıldı. Kadraj dışında kalan yere düşmüş havlu görünür hale getirildi. Yatağa çakışan anne pozu, yatağın yanından kumandayı tutacak şekilde düzeltildi. Yataktan kalkış belden hareket edecek şekilde; masanın arkasındaki geçiş de gerçek adımlar ve kamera takibiyle yeniden üretildi. Dokuz izole düzeltme güncel imzalarıyla doğrulandı; sonraki çalıştırmada dokuzu da cache'den kullanıldı. [Değişiklik kaydı](tests/results/revision-history.json).

Bu inceleme, finalden alınan plan kareleri ve seçili hareket dizilerine dayanır. Normal hızda baştan sona kesintisiz oynatma yapılmadı. Referansla piksel düzeyinde eşitlik veya daha yüksek profesyonel kalite iddiası kurulmadı.

## Ses dinleme değerlendirmesi

**Yapılmadı.** ASR transkripsiyonu, kelime zamanları, dalga biçimi ve ses seviyesi ölçümleri kullanıldı. Bunlar telaffuzun doğallığını, vurguyu veya oyunculuğu dinleyerek onaylama yerine geçmez. Dinleme durumu bütün ilgili raporlarda `not_performed` bırakıldı.

## Referansla farklar

- Ana hikâye akışı, karakter/kostüm aileleri, çizgi/ayna ve kumanda/kapı/yaratık olayları korundu. Bazı kısa insertler birleştirildi; plan kesmeleri ve karakter pozları birebir eşleşmez. Geometri, kamera açıları ve yüz oyunculuğu yeniden oluşturuldu; birebir kopya değildir.
- Anlatım tek bir yeni sentetik sesle üretildi. Sesin uzun sürdüğü yerler kesilmedi; en fazla 1.25 kat tempo uygulanıp gerektiğinde sahneler uzatıldı. Kaynak ve yeni süreler üstte ayrı gösterilir.
- Yoğun çizgi sayıları görsel olarak temsilîdir; 312 ve 4.000 sayıları etiket ve anlatımda korunur. Ayna, bağımsız yansıma karakteriyle sahnelenir.
- Ağız hareketi kelime zamanları içindeki yaklaşık harf fazlarıdır; fonem bazlı lip-sync doğrulanmadı.
- Telaffuz için iki küçük ifade değişikliği yapıldı: “omuz silktim” yerine “omuzlarımı hafifçe kaldırdım”; “eli kilitteydi” yerine “eli kilidin üzerindeydi”. Hikâye olayı değişmedi.

## Diller ve uzun üretimin kapsamı

- **TR:** İki tam dosya üretildi ve teknik olarak doğrulandı; görsel incelemenin kapsamı yukarıda.
- **EN / DE:** Aynı giriş fikri için ayrı metin, ses ve kelime zamanlarıyla **8'er saniyelik, 576 × 1024** provalar üretildi. Her iki son provada ASR cümleyle eşleşti. Tam film çevirisi, kültürel uyarlama ve dinleme testi yapılmadı.
- **Uzun kurgu:** 450 bölümden 3600.021 saniyelik dosya oluşturuldu ve tam decode edildi. Kaynak, tekrar edilen **8 saniyelik tek kliptir**. Bir saatlik yeni hikâye/animasyon üretimi, uzun görsel devamlılık ve dinleme testi yapılmış sayılmaz. [Stres testi](tests/results/hour-stress.json).

## Yeniden kullanım ve teslimat

- Codex ve Claude Code skill paketleri, çalıştırılabilir CLI sarmalayıcısı, proje sözleşmesi, kalite rehberi ve örnek projeler hazır. İki paket yapısal doğrulamadan geçti; proje içine kuruldu ve sarmalayıcı komutları çalıştırıldı. Yeni bir asistan oturumunda uçtan uca otomatik görev ayrıca sınanmadı.
- Yerel HTML dokümantasyonu dosyadan açıldı; 57 bağlantı denetlendi, masaüstü/telefon genişliğinde taşma ve JavaScript hatası bulunmadı. Video oynatıcıları kısa, sessiz otomatik başlangıçlarla; eşli oynatma/durdurma kontrolleri de çalıştırılarak sınandı. [Dokümantasyon testi](tests/results/docs-final.json).
- [Tam çalışma paketi](https://github.com/efegorkemumit/minecraft-video-studio/releases/latest), [Codex skill](downloads/minecraft-video-studio-codex.zip), [Claude Code skill](downloads/minecraft-video-studio-claude.zip).
- Paket ayrı bir klasöre açıldı; iki film hazır sahne klipleri ve seslerden yeniden birleştirildi. Dosya hash'leri teslim edilen filmlerle eşleşti. Bu, aynı Windows bilgisayarında mevcut Python/FFmpeg ile yapılan taşıma ve yeniden birleştirme testidir; yeni bilgisayarda model kurulumu testi değildir. [Paket testi](tests/results/package.json).
- Model ağırlıkları ve büyük çalışma ortamları ZIP'e gömülmez. Mevcut bilgisayarda gerçek üretim çalışır; temiz başka bir bilgisayarda TTS kurulumu henüz test edilmedi. Kurulum yolları ve komutları [README](README.md) ve yerel dokümantasyonda.
- Kaynaklar ve sentetik ses atıfları [NOTICES.md](NOTICES.md) içinde.

## Ek üretim: Satamadığım Şişe

[Tam film ve dokuz sıralı Shorts](series.html), Robert Louis Stevenson'ın [The Bottle Imp](https://www.gutenberg.org/files/329/329-h/329-h.htm) öyküsünden bu proje için yazılmış Türkçe bir Minecraft uyarlamasıdır. Dört yerel sentetik ses kullanıldı; insan ses kaydı veya ücretli API gerekmedi. Dokuz bölümün 138 planı ayrı render edildi. Tam film **17:59,94, 1280 × 720, 24 fps**; Shorts dosyaları **1080 × 1920** ve her biri 110–136 saniye arasındadır. Bölümde tek bir sahne değişirse yalnız o bölüm ve ilgili Short ile ana film yeniden birleştirilir.

- **Teknik:** Dokuz yatay bölüm, dokuz dikey parça ve tam film dahil 19 MP4 tam decode, çözünürlük, süre ve SHA256 kontrolünden geçti. [Ayrı teknik rapor](tests/results/bottle-technical-summary.json). Medya ZIP'i ayrıca CRC ve içerik kontrolünden geçti; [paket manifesti](downloads/satamadigim-sise-media.manifest.json).
- **Görsel:** Her final planın bir orta karesi (138/138), dokuz Short'un açılış/orta kareleri (18 kare) ve sekiz bölüm geçişinin iki yanındaki kareler (16 kare) gerçekten incelendi. Açılış dükkânı, tüccar, tamirci ve şişenin el değiştirdiği planlar düzeltilip tekrar render edildi. Sürekli normal hızda tüm film/Shorts izlemesi yapılmadı. [Plan kareleri](tests/results/bottle-visual-sampling.json) · [Short kareleri](tests/results/bottle-shorts-visual.json) · [geçiş kareleri](tests/results/bottle-chapter-joins.json).
- **Ses:** 138 repliğin ASR metin eşleşmesi ve ölçülmüş zamanları denetlendi; ortalama kelime hata oranı 0,0489, yeniden üretim isteyen satır kalmadı. Gerçek dinleme değerlendirmesi **yapılmadı**. [Ses makine raporu](tests/results/bottle-audio-summary.json).
- **Kapsam:** Bu çalışma Türkçe 18 dakikalık üretimi ve sıralı Shorts'u doğrular. İngilizce/Almanca tam sürümler ve bir saatlik özgün film üretilmedi. [Seri durumu](docs/series-plan.json) · [Codex/Claude üretim örneği](codex/skills/minecraft-video-studio/references/series.md).
