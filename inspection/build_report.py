"""Build the local, evidence-linked pre-production inspection report."""
from pathlib import Path
import html
import json

ROOT = Path(__file__).resolve().parent
REF = ROOT / 'reference-001'
SOURCE = Path(r'references/ssstik.io_1796497796984.mp4')
transcript = json.loads((REF / 'transcript.asr.json').read_text('utf8'))
probe = json.loads((REF / 'probe.json').read_text('utf8'))

beats = [
    ('00:00–00:04.8', 'Dünyanın kuralı', 'Yalan söyleyince alında kırmızı çizgi beliriyor; silme girişimi sonuç vermiyor.', 'Sokak, ön cephe yüz, yaklaşan kamera, çizgi ve köpük efektleri.'),
    ('00:04.8–00:16.6', 'Kısa örnekler', 'Dedede 4.000 çizgi/barkod; öğretmenin kâkülü; emlakçının beresi; evde “yoldayım” diyen adam.', 'Sokak → sınıf → sokak → oturma odası; alın yakın planı, oturma ve telefon tutuşu.'),
    ('00:16.6–00:25.7', 'Çocuk ve anne', 'Çocuk dürüstlüğünden değil sustuğundan çizgisiz. Annesinde 312 çizgi var; aynada sayıyor.', 'Sarı tişörtlü çocuk, öğretmene karşı plan; pembe giysili anne ve ayna köşesi.'),
    ('00:25.7–00:41.8', 'Şüpheler', 'Anne çizgisiz; baba yemeğe odaklı. Anne farklı hitap ediyor, gülmeyi deniyor; banyo aynası örtülü.', 'Mutfak/masa, yüz yakın planı, ayna ve örtü ayrıntısı, gece dış mekânı.'),
    ('00:41.8–00:57.9', 'İlk sınama', '“Beni seviyor musun?” çizgi üretmiyor. “Sen benim annem misin?” yanıtı ilk çizgiyi çıkarıyor.', 'Çocuk–anne karşı planları, konuşma balonları, ani alın yakın planı; aynaya bakış ve kapı tarafına hareket.'),
    ('00:57.9–01:09.5', 'Yerini bulma', 'Çatı ve bodrum sorularından sonra kulübe sorusuna verilen yanıt yeni çizgi oluşturuyor.', 'Tekrarlanan karşı planlar; el jestleri, değişen kaşlar, ter damlası ve çizgi efekti.'),
    ('01:09.5–01:16.4', 'Kaçış ve kavuşma', 'Çocuk masanın altından geçip kulübeye koşuyor; 312 çizgili annesini buluyor.', 'Alçak kamera, eğilmiş diz/kalça, kısa dış mekân koşusu; sıcak ışıklı kulübe, rahatlama ve kalp efektleri.'),
    ('01:16.4–01:31.6', 'Ayna ve final', 'Evde kadın yok; örtü düşmüş. Aynadaki annenin tek çizgisi var. Çocuk “hiç” diyerek kendi ilk çizgisini kazanıyor.', 'Banyo/ayna, 312–1 karşılaştırması, kısa sarılma pozu, omuz silkme, yaş ve son yüz yakın planı.'),
]
beat_rows = ''.join('<tr>' + ''.join(f'<td>{html.escape(v)}</td>' for v in row) + '</tr>' for row in beats)
lines = ''.join(f'<tr><td>{s["start"]:.2f}–{s["end"]:.2f}</td><td>{html.escape(s["text"].strip())}</td></tr>' for s in transcript['segments'])
gallery = ''.join(f'<a href="reference-001/visual-{i}.jpg"><img loading="lazy" src="reference-001/visual-{i}.jpg" alt="Referans zaman çizelgesi, sayfa {i}"></a>' for i in range(1, 5))

report = '''<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Minecraft Studio — Başlangıç incelemesi</title>
<style>
:root{color-scheme:dark;--bg:#101612;--panel:#1b251e;--ink:#eff4eb;--muted:#b6c4b5;--accent:#b7ee87;--line:#354638}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 system-ui,sans-serif}
main{max-width:1180px;margin:auto;padding:48px 28px 80px}h1{font-size:clamp(32px,5vw,58px);line-height:1.08;max-width:850px;margin:12px 0 22px}
h2{font-size:28px;margin:0 0 18px}h3{font-size:20px;margin-top:26px}.eyebrow{color:var(--accent);letter-spacing:.12em;text-transform:uppercase;font-size:12px}
p{max-width:95ch}a{color:var(--accent)}code{overflow-wrap:anywhere;color:#d3e5c9}section{border-top:1px solid var(--line);padding-top:30px;margin-top:38px}
.lead{font-size:20px;color:var(--muted)}.notice{border-left:4px solid var(--accent);padding:14px 20px;background:var(--panel)}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.card{background:var(--panel);padding:20px;border:1px solid var(--line);border-radius:10px}.card strong{display:block;font-size:24px}.card span{color:var(--muted)}
.reference{display:grid;grid-template-columns:280px 1fr;gap:32px;align-items:start}video{width:100%;max-height:500px;background:#000;border-radius:8px}
.table{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;vertical-align:top;padding:13px;border-bottom:1px solid var(--line)}th{color:var(--accent)}td:first-child{min-width:120px}
li{margin:10px 0}.gallery{display:grid;grid-template-columns:1fr 1fr;gap:16px}.gallery img{width:100%;display:block;border-radius:7px}.motion{width:100%;margin:12px 0}
summary{cursor:pointer;font-weight:650;padding:14px;background:var(--panel)}details{margin:16px 0}.tag{color:var(--accent);font-weight:650}.muted{color:var(--muted)}
@media(max-width:720px){main{padding:28px 18px}.cards,.reference,.gallery{grid-template-columns:1fr}video{max-width:280px}h2{font-size:24px}}
</style></head><body><main>
<p class="eyebrow">5 Aralık 2026 · Ön inceleme · Yerel çalışma</p>
<h1>Minecraft videoları için üretim sistemi</h1>
<p class="lead">Mevcut dosyalar, referans çözümlemesi, uygulanacak yaklaşım ve başlangıç kararları.</p>
<p class="notice"><strong>Durum:</strong> İnceleme tamamlandı; üretim sistemi henüz kurulmadı ve yeniden üretilmiş test filmi yok. Ücretli araç kullanılmadı. Aşağıdaki öneri, ölçülmüş bir render performansı veya onaylanmış ses kalitesi iddiası değildir.</p>
<div class="cards"><div class="card"><strong>1 referans</strong><span>91,605 saniye · 576 × 1024 · 30 fps</span></div><div class="card"><strong>Boş proje</strong><span>Mevcut Minecraft motoru veya varlık kütüphanesi bulunmadı.</span></div><div class="card"><strong>Yerel altyapı</strong><span>RTX 3070 / 8 GB · yaklaşık 32 GB RAM</span></div></div>

<section><h2>1. Mevcut durum</h2>
<p>Asıl proje olarak <code>.</code> incelendi. İnceleme başlamadan önce klasör boştu. Bu rapor ve kanıt dosyaları asıl projenin <code>inspection/</code> klasörüne yazıldı.</p>
<p>Sohbette paylaşılan dosya ve Downloads içindeki <code>ssstik*.mp4</code> araması bir referans gösterdi. Bu, başka yerde referans olmadığı anlamına gelmez. Belirtilen örnek projenin HTML sayfaları, kurulum betiği, render ve inceleme araçları, ses üretimi, örnek bölüm ayarları ve iki skill girişi okundu.</p>
<p>FFmpeg, ffprobe, Python, Node ve yerel Chromium mevcut. ASR modeli gerçekten çalıştırıldı. Chatterbox ortamı ve model dizini mevcut; modül bulunabilirliği kontrol edildi, yeni TTS üretimi yapılmadı. Blender, PATH ve kontrol edilen standart/yerel kurulum konumlarında bulunmadı. D: sürücüsünde kontrol sırasında yaklaşık 595 GB, C: üzerinde 26 GB boş alan vardı; büyük modeller ve render dosyaları için D: uygun aday.</p>

<h3>Çöp Adam Studio’dan yararlanılabilecek parçalar</h3>
<div class="table"><table><thead><tr><th>Parça</th><th>Bulgular ve kullanım</th></tr></thead><tbody>
<tr><td>Yerel dokümantasyon</td><td>Video ve ses oynatıcıları, ayrı Codex/Claude kurulum sayfaları, örnek bölüm ve istem yapısı yeni pakete uyarlanabilir.</td></tr>
<tr><td>Ses ve kontrol</td><td>tools/speak.py; ses kimliği kataloğu; yerel Whisper ile replik denetimi; dosya özetiyle ses önbelleği. Katalogda TR 28, EN 109 ve DE 29 kayıt var. Bunlar Minecraft karakterleri için yapılmış dinleme veya sentez testi değildir.</td></tr>
<tr><td>Görüntü kanıtları</td><td>tools/review.py, final MP4’ten eylem kareleri ve normal hızda sessiz hareket kesitleri çıkarıyor; çıktı hash’iyle kanıt bağlıyor.</td></tr>
<tr><td>Teknik doğrulama</td><td>tools/render.py tam decode, kare/süre/ölçü ve sahne geometri kontrolü içeriyor. Mevcut örnek 30 fps ve 1080×1920 varsayımlarına bağlı.</td></tr>
<tr><td>Yeniden yazılacak bölüm</td><td>Toon/Canvas karakter çizimi Minecraft yüz/beden rig’ini karşılamıyor. Render aracı tüm bölümün karelerini yeniden çiziyor; sahne bağımlılıklarına göre kısmi yeniden üretim ve dil başına zaman çizelgesi yeni tasarlanmalı.</td></tr>
</tbody></table></div>
<p class="muted">Örnek projedeki “özgün hikâye”, çöp adam görünümü ve yalnız yerel üretim tercihleri bu projeye otomatik taşınmayacak. Bu çalışma için kullanıcının referansı yeniden üretme hedefi ve henüz açık olan bütçe kararı esas alınacak.</p></section>

<section><h2>2. Referansın hikâyesi ve sahne akışı</h2>
<div class="reference"><video controls preload="metadata" src="__VIDEO__"></video><div>
<p><strong>Hikâye:</strong> Yalanların alında kalıcı çizgi oluşturduğu bir kasabada, çizgisiz bir çocuk annesinin değiştiğinden şüpheleniyor. Sorularıyla gerçeğe yaklaşıyor; son ayna görüntüsü belirsizliği geri getiriyor.</p>
<p>Metin birinci kişi anlatımıyla ilerliyor ve kısa konuşmaları aktarıyor. Gerçek ses sayısı, tınısı, müzik ve efektlerin niteliği dinleme olmadan doğrulanmadı. Görüntüdeki kelime altyazıları ve konuşma balonları incelendi.</p>
<p>Renkli, düz malzemeli kübik karakterler; değişken kaş, göz ve ağız şekilleri; iç ve dış mekânlar; sert kesmeler, kısa yaklaşmalar ve alın yakın planları var. Görüntüler özel animasyonla uyumlu; videodan kullanılan özgün yazılım kesin olarak saptanamaz.</p>
</div></div>
<p class="muted">Aşağıdaki aralıklar hikâye/sahne kümeleridir. Her kamera kesmesinin kesin kare sınırı değildir; üretimde plan listesi kare düzeyinde ayrılacaktır.</p>
<div class="table"><table><thead><tr><th>Zaman</th><th>Bölüm</th><th>İçerik</th><th>Görüntü / hareket</th></tr></thead><tbody>__BEATS__</tbody></table></div>
<h3>Karakter, mekân ve devamlılık</h3>
<p>En az sekiz görünüm ayırt ediliyor: yeşil giysili dede, turuncu giysili örnek karakter, kırmızı saçlı/gözlüklü öğretmen, mavi takımlı/bereli emlakçı, açık mavi giysili telefon kullanan adam, sarı tişörtlü çocuk, pembe giysili anne ve bıyıklı baba. Anne ile anneye benzeyen kadın aynı görünümü paylaşan ayrı hikâye kimlikleri olarak tutulmalı.</p>
<p>Mekân kütüphanesi sokak, sınıf, oturma odası, mutfak/yemek alanı, ayna köşesi, banyo ve gece bahçe/kulübe düzenlerini desteklemeli. “Alındaki çizgi sayısı” bir karakter özelliğinin yanında sahneye ve ayna görüntüsüne bağlı anlatı durumu. Gerçek anne, benzeri ve yansıma için tek ortak sayacı kullanmak finali bozabilir.</p>
<h3>Hareket ve kamera bulguları</h3>
<p>Altı kısa eylem aralığı daha sık karelerle örneklendi. Telefonu kulakta tutma, baş eğme, el jestleri, masanın altına çömelme, kısa koşu, sarılma pozu ve omuz silkme görülüyor. Öncelik çok sayıda hareketten önce poz, temas ve bakışın okunabilir olması. Özellikle masa altındaki kafa/masa açıklığı, sarılmada kol/gövde teması ve ayakların zemine basması üretim karşılaştırmasına alınmalı.</p>
<p>Karakter yüzleri sıkça ekranı dolduruyor. Bağımsız kaş kontrolü, göz yönü/kırpma, dikdörtgen ağız varyantları ve çizgi efektlerinin yüzle birlikte hareketi gerekir. Görsel örnekleme, tam hızda baştan sona izleme veya fonem düzeyinde dudak senkronu değerlendirmesi değildir.</p>
<details><summary>62 zaman örneği ve 6 eylemin kare dizileri</summary><div class="gallery">__GALLERY__</div><img class="motion" src="reference-001/motion-1.jpg" alt="Silme, telefon ve çizgi hareketlerinin kare dizileri"><img class="motion" src="reference-001/motion-2.jpg" alt="Masa altı, sarılma ve omuz silkme kare dizileri"></details>
<details><summary>Zamanlı Türkçe konuşma dökümü — otomatik, tam olarak doğrulanmadı</summary><p>Yerel faster-whisper small ile üretildi. Altyazılarda görülen “Ağlamamak için omuz silktim” ve “İlk çizgim” gibi ifadelerde ASR hataları var; kaynak döküm düzeltme izi kaybolmasın diye değiştirilmedi. Bu döküm dinleme onayı veya kusursuz senaryo değildir.</p><table><thead><tr><th>Saniye</th><th>Otomatik metin</th></tr></thead><tbody>__LINES__</tbody></table><p><a href="reference-001/transcript.asr.json">Kelime zamanları ve olasılıkları içeren JSON</a></p></details>
</section>

<section><h2>3. Önerilen yöntem</h2>
<p><strong>İlk aday: Blender tabanlı ayrı 3D animasyon; hızlı önizleme ve ilk kalite denemeleri için Eevee.</strong> Kübik bedenleri ve yüz rig’ini ayrı yönetmek, kamera/ışık/ayna üzerinde denetim sağlamak ve aynı sahneyi farklı dil süreleriyle tekrar üretmek bu referansa uygun. Son seçim kısa bir kalite ve hız ölçümünden sonra kesinleştirilmeli.</p>
<div class="table"><table><thead><tr><th>Seçenek</th><th>Bu işte karşılığı</th></tr></thead><tbody>
<tr><td>Oyun içi sahneleme + ReplayMod</td><td>Gerçek Minecraft dünyası ve oyun davranışları önemliyse uygun aday. ReplayMod kayıt, kamera yolu ve video dışa aktarımı sunuyor. Bu referanstaki özel yüzler, oturuşlar ve duygusal oyunculuk için ayrıca uygun mod/rig sistemi gerekecek.</td></tr>
<tr><td>Blender / Eevee</td><td>İlk öneri. Karakter, dekor, yüz, kamera ve eylemi tek sahne modelinde kontrol etmeye uygun. Komut satırında kare aralığı render edilebilir. Bu makinedeki hız ve nihai görünüm henüz ölçülmedi.</td></tr>
<tr><td>Yeni Three.js çizicisi</td><td>Mevcut pakette Three.js bulunuyor; hafif önizleme mümkün. Fakat 2D motorun üstüne eksiksiz 3D yüz/beden/ışık/ayna altyapısı kurmak ek geliştirme gerektirir. İlk ana üretim yolu olarak seçmiyorum.</td></tr>
<tr><td>Üretken video servisleri</td><td>Kullanılmadı. Bütçe seçilirse yardımcı üretim için değerlendirilebilir. Referansı aynı poz, karakter ve zamanlamayla tekrar üretme gereksinimi için ana omurgayı düzenlenebilir sahne dosyaları üzerine kurmayı öneriyorum.</td></tr>
</tbody></table></div>
<p>Kaynaklar: <a href="https://docs.blender.org/manual/en/latest/advanced/command_line/render.html">Blender komut satırı render kılavuzu</a>, <a href="https://www.replaymod.com/docs/">ReplayMod belgeleri</a>. Yöntem tercihi, bu yetenekler ile yerel referans incelemesinden çıkardığım mühendislik önerisidir.</p>

<h3>Üretim sisteminin omurgası</h3>
<ol>
<li><strong>Referans paketi:</strong> Kaynak hash’i, zamanlı metin, kamera planları, eylem vuruşları, karakter/mekân listesi ve karşılaştırma kareleri.</li>
<li><strong>Varlık kütüphanesi:</strong> Sürümlü karakter modelleri, kostümler, yüz rig’leri, ses kimlikleri, mekânlar ve yeniden kullanılabilir eylemler. Bölüme özgü çizgi sayacı gibi özellikler genel karakter yapısına zorunlu kılınmayacak.</li>
<li><strong>Sahne paketleri:</strong> Her sahnenin kimliği, giriş/çıkış devamlılık durumu, kamerası, oyunculuk anahtarları ve kullandığı varlık sürümleri ayrı tutulacak.</li>
<li><strong>TR / EN / DE:</strong> Ayrı metin, kayıt, gerçek ses süresi, hizalama ve zaman çizelgesi. Jest ve kesme zamanları o dilin kaydına göre hazırlanacak. Türkçe kelime zamanlarından türetilmiş yaklaşık ağız izleri “gerçek fonem hizalama” diye sunulmayacak.</li>
<li><strong>Kısmi yeniden üretim:</strong> Kaynak/ayar/varlık hash’lerine göre sahne ve dil bağımlılıkları; sağlam kareleri ve sesleri tekrar kullanma; yarıda kalan render’ı sürdürme; atomik çıktı değişimi. Bir replik değişince etkilenen sahneler belirlenecek.</li>
<li><strong>Birleştirme:</strong> Ses, müzik ve ortam devamlılığını koruyan film zaman çizelgesi; sahne kenarlarında ses/kare boşluğu denetimi. 30 saniye ile 60 dakika aynı bölümleme mantığını kullanacak.</li>
<li><strong>Dağıtım:</strong> Tek araç/örnek kaynağını kullanan Codex ve Claude Code skill girişleri; kurulum ve çalıştırma komutları; yerelde açılan HTML rehber; gerçek test videoları ve kontrol raporları. Claude Code’un destek dosyalı skill yapısı <a href="https://code.claude.com/docs/en/skills">resmî belgede</a> doğrulandı.</li>
</ol>
<p>İlk teslim varsayımı Windows üzerinde yerel komutlarla çalışan araçlar ve örnek projedeki gibi HTML dokümantasyon. İlk referansın kadrajı korunacak; genel sistem 9:16 ve 16:9 sahne kompozisyonlarını destekleyecek. Kalite karşılaştırması kaynak çözünürlüğünde de yapılacak; 1080p çıktı tek başına kalite artışı sayılmayacak.</p>
</section>

<section><h2>4. Test planı ve mevcut kanıt</h2>
<h3>Teknik dosya doğrulaması</h3>
<p><span class="tag">YAPILDI — kaynak referans.</span> Tam video/ses decode başarılı: 2.748 video karesi, 91,605 saniye; H.264 576×1024 / 30 fps, AAC stereo 44,1 kHz. <a href="reference-001/probe.json">Metadata ve kaynak hash’i</a> · <a href="reference-001/decode.json">Decode sonucu</a>.</p>
<p>Kaynak sesin ölçülen bütünleşik yüksekliği −18,9 LUFS; true peak +1,8 dBTP. Bunlar duyulan bozulma değerlendirmesi değildir. Yeni miksin taşma payı ayrıca denetlenecek. <a href="reference-001/audio-measurements.txt">Ölçüm çıktısı</a>.</p>
<h3>Görsel inceleme</h3>
<p><span class="tag">KISMEN YAPILDI — kaynak referans.</span> Tüm süreye yayılan 62 zaman noktası ve altı eylemden 36 daha sık örnek görsel olarak incelendi. Tam hızda kesintisiz oynatım, bütün plan sınırlarının kare kare doğrulanması ve dudak/ses karşılaştırması yapılmadı. Yeni üretim olmadığı için kaynak–çıktı karşılaştırması henüz yok.</p>
<h3>Ses dinleme değerlendirmesi</h3>
<p><span class="tag">YAPILMADI.</span> ASR dökümü ve ölçümler dinleme yerine geçmez. Telaffuz, duygu, müzik/efekt dengesi, replik kesilmesi ve sesin karaktere uygunluğu dinlenerek ayrıca değerlendirilmelidir.</p>
<h3>Üretim kabul sırası</h3>
<ol>
<li>Aynı referanstan yüz/çizgi/ayna/beden temasını sınayan kısa sahneler. Yeni hikâye yazılmayacak. Sorunlar aynı sahnelerde düzeltilip yeniden üretilecek.</li>
<li>91,6 saniyelik referansın tamamı: aynı olay sırası ve Türkçe zamanlama; kaynak ve çıktı yan yana karşılaştırma. Kaynak sesli deneme yapılırsa bunun yalnız görüntü/kurgu testi olduğu işaretlenecek.</li>
<li>Yeni üretilmiş TR, EN ve DE sesleriyle her dil için ayrı tam referans uyarlaması, ağız izi, kurgu ve dinleme durumu.</li>
<li>Sahne düzeltme, değişmeyen sahnelerin korunması, kesintiden devam ve yeniden birleştirme testleri; hangi dosyaların yeniden üretildiğinin ölçülmesi.</li>
<li>Gerçek 60 dakikalık çıktı üzerinden süre, bölüm birleşimi, uzun ses, kaynak tüketimi ve kesintiden devam denetimi. Tek kısa klibin döngüye alınması yalnız birleşim stres testi sayılacak; bir saatlik yeni sahne üretimini veya hikâye devamlılığını doğrulamış sayılmayacak.</li>
</ol>
<p>Şu anda bu beş üretim aşamasının hiçbiri tamamlanmış değildir. Eski Çöp Adam testleri Minecraft motorunun, üç dilin veya bir saatlik üretimin başarılı olduğuna kanıt olarak kullanılmayacak.</p>
</section>

<section><h2>5. Başlangıçta netleşmesi gerekenler</h2>
<ol>
<li><strong>Bütçe:</strong> Üretim tamamen yerel, ücretli API olmadan mı olacak? Yoksa ücretli araçlar da değerlendirilebilir mi? İkinci seçenekte ilk deneme ve aylık toplam üst sınır nedir? Bu yanıt yalnız medya üretim araçlarıyla ilgilidir; mevcut Codex/Claude kullanımını ücretsiz varsaymaz.</li>
<li><strong>Eksik referans veya proje:</strong> Bu videodan başka referansların ya da mevcut Minecraft çalışmaların varsa dosya/klasör yolları nedir? İncelenen Minecraft proje klasörü başlangıçta boştu. Başka dosya yoksa mevcut tek referansla başlanabilir.</li>
<li><strong>İlk karşılaştırmanın sesi:</strong> Önce kaynak videonun mevcut sesini kullanıp görüntü/hareket/kurgu eşleşmesini ayrı sınamayı, sonra yeni TR/EN/DE seslerini eklemeyi öneriyorum. Bunu mu, yoksa ilk denemeden itibaren yeni sentetik ses mi istersin?</li>
<li><strong>Üretim hızı:</strong> Öncelik kalite olup gece boyunca render alınabilir mi? Yoksa örneğin bir dakikalık video için bekleyebileceğin bir üst süre var mı? Hedef bilinmeden “seri üretim” hızını karşılanmış saymayacağım.</li>
<li><strong>Yöntem için kısıt:</strong> Ayrı Blender animasyonu önerisini engelleyen, videoların mutlaka gerçek Minecraft içinde çekilmesi gibi bir şart var mı? Yoksa motor seçimini referans kalitesi ve ölçülen hızla kesinleştireceğim.</li>
</ol>
<p>Hikâye önceliği, üç dil, kısa/uzun video desteği, sahne bazında düzeltme, iki skill paketi ve dokümantasyon beklentileri zaten belirli. Mizah sınırları, kanal kimliği ve altyazı tercihleri bu aşamada yeniden sorulmuyor.</p>
</section>
<footer><p class="muted">Bu rapor 5 Aralık 2026 tarihinde yerel dosyalardan ve belirtilen resmî belgelerden hazırlanmıştır. Yalnız inspection/ altında inceleme çıktıları oluşturuldu; kaynak video ve örnek proje değiştirilmedi.</p></footer>
</main></body></html>'''

report = report.replace('__VIDEO__', SOURCE.as_uri()).replace('__BEATS__', beat_rows).replace('__GALLERY__', gallery).replace('__LINES__', lines)
(ROOT / 'report.html').write_text(report, 'utf8')
print(ROOT / 'report.html')
