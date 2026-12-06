# Minecraft Video Studio

Yerel Blender sahneleri ve ücretsiz sentetik seslerle Minecraft tarzı videolar üretmek için **Codex ve Claude Code skill paketi**. [Stüdyoyu aç](index.html) · [English](README.en.md) · [İndirme paketleri](https://github.com/efegorkemumit/minecraft-video-studio/releases/latest)

Çöp Adam Studio ile aynı kullanım düzeni: paketi çıkar, **`index.html` dosyasına çift tıkla**. Videolar, yan yana referans karşılaştırması, kurulum, örnek istemler ve test raporları aynı sayfada. GitHub dosya görünümü HTML kodunu gösterir; sayfa yerel dosya olarak açılır. Hazır filmleri izlemek için Blender veya Python kurulumu gerekmez.

| Film | Dil / süre | Dosya |
|---|---|---|
| Alnındaki Çizgiler | Türkçe · 103,93 sn · 48 plan | [1080 × 1920 MP4](outputs/01-cizgiler-tr-1080x1920.mp4) |
| Sessize Alınan Kasaba | Türkçe · 112,43 sn · 54 plan | [1080 × 1920 MP4](outputs/02-kumanda-tr-1080x1920.mp4) |
| Satamadığım Şişe | Türkçe · 17:59,94 · 9 bölüm / 138 plan | [Tam film ve 9 sıralı Shorts](series.html) |

İkisi de 30 fps, H.264 + AAC. Hikâye sırası verilen referanslardan yeniden sahnelendi; oyun kaydı gerekmez. [Üretim ve kalite raporu](SONUC.md) · [Kaynaklar ve atıflar](NOTICES.md).

**Yeni: dört sesli uzun hikâye.** [Satamadığım Şişe'yi izle](series.html) · [9 Shorts yayın sırası](episodes/satamadigim-sise/YAYIN-SIRASI.md) · [tam film teknik raporu](tests/results/bottle-technical-summary.json). Robert Louis Stevenson'ın *The Bottle Imp* öyküsünden yeni Türkçe Minecraft uyarlaması; 17:59,94 süreli film ve 9 sıralı 9:16 parça üretildi. Anlatıcı, Mert, Duru ve yan roller dört ücretsiz yerel sentetik ses kullanır. 138 planın orta kareleri ve her Short'un iki karesi görsel olarak incelendi; gerçek ses dinleme yapılmadı. [Görsel kapsam](tests/results/bottle-visual-sampling.json) · [ses makine kontrolü](tests/results/bottle-audio-summary.json).

Git deposu yeni büyük videoları içermez. [v0.2.0 medya ZIP'ini](https://github.com/efegorkemumit/minecraft-video-studio/releases/download/v0.2.0/satamadigim-sise-media.zip) indirip proje köküne çıkar; ardından `series.html` dosyasını yerelde aç. ZIP tam filmi, 9 Shorts'u ve ayrı kalite raporlarını içerir. [Tam filmi tek dosya olarak indir](https://github.com/efegorkemumit/minecraft-video-studio/releases/download/v0.2.0/satamadigim-sise-tr-1280x720.mp4). Ses provası [burada](outputs/sise-prova-tr-tr.mp3), üretim komutları [skill örneğinde](codex/skills/minecraft-video-studio/references/series.md).

## İndir ve aç

- **Tam çalışma paketi:** Releases içindeki `minecraft-video-studio-kit.zip`. Kaynak kod, filmler, sesler, zaman çizelgeleri, düzenlenebilir `.blend` sahneleri ve hazır plan klipleri dahildir. Modeller ve Blender uygulaması dahil değildir.
- **Git deposu / Code → Download ZIP:** Kod, web sayfası, ilk iki örnek film, referanslar, skill paketleri ve raporlar bulunur. Yeni 18 dakikalık film ve Shorts için yukarıdaki ayrı medya ZIP'ini çıkar. Büyük `build/` önbelleği Git'te bulunmaz.
- **Skill ZIP'leri:** [Codex](downloads/minecraft-video-studio-codex.zip) · [Claude Code](downloads/minecraft-video-studio-claude.zip). Skill tek başına renderer veya model ağırlıklarını içermez; çalışma projesiyle birlikte kullanılır.

```powershell
git clone https://github.com/efegorkemumit/minecraft-video-studio.git
cd minecraft-video-studio
python studio.py install codex
python studio.py install claude
python studio.py validate 01-cizgiler
```

[Codex kurulum sayfası](codex/kurulum.html) · [Claude Code kurulum sayfası](claude/kurulum.html). Kurulum proje içindeki `.agents/skills/` veya `.claude/skills/` dizinini oluşturur. Mevcut farklı bir skill dosyasının üzerine yazılmaz.

## Hazır filmi yeniden birleştir

Tam çalışma ZIP'ini kullan. Python 3.10+ ve PATH üzerinde FFmpeg/ffprobe yeterlidir; hazır plan ve seslerden birleştirme TTS veya Blender çalıştırmaz.

```powershell
python studio.py assemble 01-cizgiler --samples 96
python studio.py assemble 02-kumanda --samples 96
```

Bu akış aynı Windows bilgisayarında ayrı klasörde, `runtime.local.json` olmadan denendi; çıkan dosyalar teslim edilen filmlerle byte düzeyinde eşleşti. [Paket testi](tests/results/package.json).

## Bir sahneyi yeniden üret

[Kurulum rehberi](docs/kurulum.md) ile Blender ve ihtiyaç duyduğun yerel ses araçlarını ayarla. Hazır sesler korunuyorsa TTS/ASR adımlarını tekrar çalıştırma.

```powershell
python -m pip install -r requirements.txt
python tools/bootstrap.py --download-blender
# doctor, henüz ayarlanmamış TTS/ASR için eksik bildirebilir.
python studio.py preview 01-cizgiler --shots 36 --scale .5 --samples 48
python studio.py render 01-cizgiler --shots 36 --samples 96
python studio.py assemble 01-cizgiler --samples 96
python studio.py review 01-cizgiler
```

Önce `episodes/01-cizgiler/project.json` içindeki ilgili planı değiştir. Diğer film için `02-kumanda`. Sahneye özel düzeltmeler `overrides.json` içinde; CLI bunları uygular. Motor kodu değişirse bütün planların imzası değişir. Yarım kalan render aynı komutla sürer; geçerli planlar yeniden üretilmez.

## Yeni bölüm veya dil

[Yeni video adımları ve örnek istemler](docs/yeni-video.md). Bölüm klasörünü yeni adla kopyala, `id` ve metinleri düzenle. Dil sürümlerinde ayrı kimlik ve ölçülmüş konuşma zamanlaması kullan.

```powershell
python studio.py validate YENI-BOLUM
python studio.py speech YENI-BOLUM
python studio.py audio YENI-BOLUM
python studio.py preview YENI-BOLUM --scale .5 --samples 48
python studio.py render YENI-BOLUM --samples 96
python studio.py assemble YENI-BOLUM --samples 96
python studio.py review YENI-BOLUM
```

Türkçe, İngilizce ve Almanca proje şeması desteklenir. Kelime oyunu ve kültürel uyarlamayı hedef dilde ayrıca hazırla. Uzun filmi ayrı bölüm projeleri ve ortak devamlılık durumlarıyla üret; `python tools/chapters.py examples/chapters/manifest.json` bölüm birleştirme örneğidir.

## Doğrulanan kapsam

- **Teknik:** İki tam Türkçe filmde tam decode, 30 fps kare zamanları, süre, ses/görüntü uyumu ve hash kontrolleri geçti.
- **Görsel:** 102 plan karesi, 102 referans eşleşmesi ve 14 hareket dizisi incelendi. Normal hızda bütün filmi baştan sona görsel oynatma yapılmadı.
- **Ses dinleme:** Yapılmadı. ASR, dalga biçimi ve ses seviyesi kontrolleri dinleme onayı değildir.
- **EN / DE:** Yalnızca ayrı 8 saniyelik provalar üretildi; tam dublaj doğrulanmadı.
- **Bir saat:** Tek 8 saniyelik klibin 450 kez birleştirilmesi teknik olarak denendi; bir saat özgün hikâye/animasyon üretimi doğrulanmadı.
- **Kurulum:** Mevcut yerel araçlarla üretim ve ayrı klasörde paket testi var. Yeni bilgisayarda sıfırdan TTS kurulumu ve yeni asistan oturumunda uçtan uca skill çalıştırma henüz test edilmedi.

[Test komutları](docs/testler.md) · [Teknik raporlar](tests/results) · [Proje sözleşmesi](codex/skills/minecraft-video-studio/references/project.md).
