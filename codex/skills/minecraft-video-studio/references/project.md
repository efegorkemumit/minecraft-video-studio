# Proje sözleşmesi

`schema_version: 1`, güvenli ve benzersiz `id`, `title`, `language` (`tr`, `en`, `de`), `fps`, çift `width/height`, kaynak zaman ölçeğinde `duration`, `voice` veya `voices`, `narration`, `shots` gerekir.

- `voice`: `id`, proje köküne göre `reference` WAV yolu, `engine`, tekrar üretim için `seed`.
- Çok sesli projede `voices`, kararlı konuşmacı kimliğini (`mert`, `duru` vb.) aynı ses alanlarına eşleyen sözlüktür. Her `narration` satırında zorunlu `speaker` bu sözlükte bulunmalıdır. Eksik konuşmacı sessizce anlatıcıya dönüştürülmez. Ses referansı ve konuşmacı cümle önbelleği imzasına dahildir; kadro değişince speech/audio adımlarını yenile. Timeline satırları ve kelimeleri `speaker` taşır. Çalışan ses provası: `examples/sise-prova-tr/project.json`; teknik test: `python tools/test_multivoice.py` (yerel üretilmiş ses önbelleğini gerektirir). Bu ses özelliği sahnede konuşmacıya özel ağız animasyonunu henüz doğrulamaz.
- `narration`: benzersiz `id`, artan `start`, `text`. Sonraki cümlenin başlangıcı ses slotunun sınırıdır. Uzun ses en fazla 1.25 kat hızlandırılır; gerekiyorsa sahneler uzar. `audio` adımı gerçek ASR kelime zamanlarını ve kaynak→yeni zaman haritasını yazar.
- `shots`: benzersiz `id`, `start/end`. İlk plan 0'dan başlar; boşluk/çakışma yok; son `end`, `duration` ile aynı. `place`, `camera`, `action`, `actors` gerekir.
- `actors`: `kind`, `x/y/z`, isteğe bağlı `heading` (radyan), `lines`, `remote`, `mute`, `seated`, `lying`, `tired`, `tear`.
- Plan özellikleri: `night`, `label`, `bubble`, `lines` (görsel işaret sayısı), `reflection_lines`, `line_reveal` (plan başlangıcından kaynak saniye), `covered`, `towel_floor`, `shadow`, `particles`.

Hazır görünüm listesi: boy, boy2, pajamas, mother, nightmother, father, grandpa, grandma, teacher, realtor, orange, phone, friend, driver, shadow. `none` boş plan içindir. Yeni görünümler PALETTES ve doğrulama listesine eklenir; tek karakter zorunluluğu yoktur.

Mekânlar: town, clocktown, kitchen, living, classroom, mirror, bathroom, hall, stairs, bedroom, shed, yard, exterior. Kamera ve hareket presetlerinin tam listesi `tools/project_checks.py` içinde.

312 / 4.000 gibi hikâye sayıları etiketle belirtilir; yüz üstündeki yoğun çizgiler okunaklı temsilî çizgilerdir, sayının tek tek tamamı değildir. Ayna sahnesi ayrı yansıma karakteriyle sahnelenir; hikâyenin farklı çizgi sayısını gösterir.

Bir bölüm manifesti: `id`, `language`, `continuity_id`, `output`, `chapters`. Her bölüm: `title`, `video`, `qa`, `language`, aynı `continuity_id`, `state_in`, `state_out`. Önceki state_out sonraki state_in ile eşleşmelidir. Proje köküne göre dosya yolları kullan. Ortak continuity_id tek başına görsel devamlılık kanıtı değildir; karakter/voice JSON'larını ve kareleri karşılaştır.

## İzole sahne düzeltmeleri

Projenin yanında `overrides.json` varsa `studio.py render` temel sahnelerden sonra bu tarifleri işler. `writing_table` tarifi, 02-kumanda 42. plandaki kâğıt, kalem ve el temasını; `reading_table` tarifi iki filmde gazete tutuşunu düzeltir. `tools/render_overrides.py` bu planı bağımsız üretir. Temel render, düzeltme tarifi ve uygulayıcı kodunun ayrı hash imzaları vardır; assemble yalnızca güncel düzeltmeyi seçer. Genel motoru değiştirmeyen bu düzeltme diğer sahneleri geçersiz kılmaz. Yeni tarif eklerken yalnız etkilenen planın tamamını yeniden üretip incele.

`scene_details` tarifi ek kübik dekorları (`boxes`), mevcut nesne konumlarını (`move`) ve sahne içi metin çevirilerini (`texts`) veriden uygular. Örnekler dedenin oturduğu bank ve televizyondaki sunucunun yüzüdür. Sahne içindeki sabit metinler de dil uyarlamasında çevrilmelidir; yalnızca anlatımı değiştirmek yeterli değildir.

`sit_up` tarifi bacakları yatakta tutup gövdeyi belden doğrultur; `blocking_walk` tarifi masanın arkasındaki geçişte gerçek bacak adımları kullanır. Hareket düzeltmesini tek bir orta kareyle onaylama: başlangıç, ara ve bitiş karelerini birlikte incele. Tarif uygulayıcısının kodu değişirse bütün override imzaları yenilenir; tarif verisi değişirse yalnız ilgili plan etkilenir.
