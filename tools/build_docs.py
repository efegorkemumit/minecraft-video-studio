"""Build a file:// friendly local studio guide from actual output and test evidence."""
import html
import json
from pathlib import Path
import shutil
import cv2
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]

def read(path,default=None):
    p=ROOT/path
    return json.loads(p.read_text('utf8')) if p.exists() else default

def h(x):return html.escape(str(x))

def video_name(p):return f'{p["id"]}-{p["language"]}-{p["width"]}x{p["height"]}'

def media(project):
    stem=video_name(project);file=ROOT/'outputs'/(stem+'.mp4');poster=ROOT/'site'/(project['id']+'.jpg')
    if file.exists():
        cap=cv2.VideoCapture(str(file));cap.set(cv2.CAP_PROP_POS_MSEC,700);ok,frame=cap.read();cap.release()
        if ok:Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)).resize((540,960)).save(poster,quality=90)
        return f'<video controls playsinline preload="metadata" poster="site/{project["id"]}.jpg" src="outputs/{stem}.mp4"></video>'
    preview=ROOT/'build'/project['id']/'preview/shot-001/preview.png'
    if preview.exists():Image.open(preview).convert('RGB').resize((540,960)).save(poster,quality=90)
    return f'<div class="rendering"><img src="site/{project["id"]}.jpg" alt="Sahne önizlemesi"><span>Tam film üretiliyor</span></div>'

def main():
    (ROOT/'site').mkdir(exist_ok=True)
    projects=[read('episodes/'+name+'/project.json') for name in ['01-cizgiler','02-kumanda']]
    cards=[];comparisons=[];data=[]
    for i,p in enumerate(projects):
        stem=video_name(p);qa=read('outputs/'+stem+'.qa.json',{})
        timeline=read(f'build/{p["id"]}/audio/{p["language"]}/timeline.json',read(f'examples/audio/{p["id"]}/timeline.json',{}))
        evidence=read('tests/results/visual-review.json',{}).get(p['id'],{})
        complete=qa.get('technical')=='passed'
        duration=qa.get('duration',timeline.get('duration',p['duration']))
        status='Tam dosya üretildi' if complete else 'Render sürüyor'
        cards.append(f'''<article class="film"><div class="movie">{media(p)}</div><div class="filmtext"><p class="eyebrow">REFERANS {i+1:02}</p><h3>{h(p['title'])}</h3>
        <p>{'Her yalan bir çizgi bırakıyor. Bir sabah annesinin çizgileri kaybolunca çocuk sorular sormaya başlıyor.' if i==0 else 'Bir kumanda, gece yarısına kadar birini susturuyor. Çocuğun sesi kapının dışından duyulunca kuralın gerçek bedeli ortaya çıkıyor.'}</p>
        <div class="pills"><span>{duration:.2f} sn</span><span>1080 × 1920</span><span>30 fps</span><span>Türkçe</span></div>
        <p class="state {'ok' if complete else 'wait'}">{status} · {len(p['shots'])} plan</p>
        <div class="links"><a href="outputs/{stem}.mp4" download>MP4 dosyası ↗</a><a href="episodes/{p['id']}/script.tr.txt">Metin ↗</a><a href="episodes/{p['id']}/project.json">Proje ↗</a><a href="outputs/{stem}.qa.json">Teknik rapor ↗</a></div>
        <dl class="checks"><div><dt>Teknik dosya</dt><dd>{'Tam decode ve süre kontrolleri geçti' if complete else 'Tam dosya bekleniyor'}</dd></div><div><dt>Görsel inceleme</dt><dd>{h(evidence.get('summary','Önizlemeler incelendi; final kare kontrolü bekleniyor'))}</dd></div><div><dt>Ses dinleme</dt><dd class="amber">Yapılmadı. ASR ve ölçüm ayrı kontrol edildi.</dd></div></dl></div></article>''')
        if complete:
            comparisons.append(f'''<div class="comparison" data-compare="{i}"><h3>{h(p['title'])}</h3><div class="paired"><label>Verilen referans · {p['duration']:.2f} sn<video class="source" controls preload="metadata" src="{h(p['source_reference'])}"></video></label><label>Yeni üretim · {duration:.2f} sn<video class="output" controls preload="metadata" src="outputs/{stem}.mp4"></video></label></div><button class="pair-play">Birlikte başlat</button><button class="pair-pause secondary">İkisini durdur</button><p class="small">Yeni dosyanın süre haritası kullanılır. Karşılaştırmada yalnızca bir ses açılır; oynatıcı hızı uyarlanır. Bu araç otomatik kalite onayı vermez.</p><a href="build/{p['id']}/review/compare-1.jpg">Eşleştirilmiş kareler ↗</a> · <a href="build/{p['id']}/review/motion-final-1.jpg">Hareket incelemesi ↗</a></div>''')
        data.append(dict(anchors=timeline.get('anchors',[[0,0],[p['duration'],duration]])))
    probes=[]
    for lang,name in [('en','English'),('de','Deutsch')]:
        p=read(f'examples/probe-{lang}/project.json');stem=video_name(p);qa=read('outputs/'+stem+'.qa.json',{});speech=read(f'build/probe-{lang}/audio/{lang}/speech-qa.json',read(f'examples/audio/probe-{lang}/speech-qa.json',{}))
        probes.append(f'''<article><h3>{name}</h3>{media(p) if qa else '<p>Prova üretiliyor.</p>'}<p class="small">8 saniyelik bağımsız dil testi · 576 × 1024</p><p>{h(speech.get('lines',[{}])[0].get('text',''))}</p><p class="small">ASR kelime farkı: {speech.get('lines',[{}])[0].get('word_error_rate','—')}. Dinleme yapılmadı; tam film dublajı test edilmedi.</p><a href="examples/probe-{lang}/project.json">Dil projesi ↗</a></article>''')
    cache=read('tests/results/cache.json',{});hour=read('tests/results/hour-stress.json',{})
    content='''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Yerel Blender sahneleriyle tekrar kullanılabilir Minecraft video üretim sistemi."><title>Minecraft Video Studio</title><link rel="stylesheet" href="site/style.css"></head><body>
    <header><a class="brand" href="#"><span class="cube">m.</span> Minecraft <b>Video Studio</b></a><nav><a href="#filmler">İki film</a><a href="#karsilastir">Karşılaştır</a><a href="#kurulum">Kurulum</a><a href="#uretim">Üretim</a><a href="#testler">Testler</a></nav></header>
    <main><section class="hero"><div><p class="eyebrow">YEREL ÜRETİM · BLENDER · ÜCRETSİZ SES</p><h1>Aynı dünya.<br>Yeni bir <em>sahne.</em></h1><p class="lead">İki referans hikâyesi, düzenlenebilir karakterler ve ayrı üretilen planlar. Videoyu izle, kaynağıyla karşılaştır, istediğin sahneyi değiştir.</p><div class="actions"><a class="button" href="#filmler">Filmleri aç ↓</a><a class="button secondary" href="#kurulum">Stüdyoyu kullan</a></div><p class="small">Oyun kaydı gerektirmez. Üretim bu bilgisayardaki yerel araçlarla çalışır.</p></div><div class="heroart"><img src="site/01-cizgiler.jpg" alt="Çizgiler hikâyesinin blok karakteri"><span>01 / ALNINDAKİ ÇİZGİLER</span></div></section>
    <section id="filmler"><div class="sectionhead"><div><p class="eyebrow">İLK ÜRETİMLER</p><h2>Önce referanslar.</h2></div><p>Hikâye ve olay sırası kaynak videolardan. Yeni sentetik anlatım, yeniden kurulan dekorlar ve karakter animasyonları.</p></div>'''+''.join(cards)+'''</section>
    <section id="karsilastir"><p class="eyebrow">YAN YANA İNCELEME</p><h2>Referans ve yeniden üretim.</h2><p class="intro">Sahne düzenini, olay anını ve karakter hareketlerini karşılaştır. Konuşma doğal biçimde tamamlanabilsin diye yeni sesin uzun sürdüğü planlar uzatıldı. Bu yüzden iki videonun saniye değerleri birebir aynı değil.</p>'''+(''.join(comparisons) or '<p class="notice">Tam render tamamlandığında eşzamanlı karşılaştırma oynatıcıları burada açılır.</p>')+'''<details><summary>Uyarlama kararları ve sınırlar</summary><p>Kaynakların biçimine yakın kübik 3B sahneler yeniden oluşturuldu. Kostüm aileleri, yalan çizgileri, ayna ayrımı, kumanda, kapı ve yaratığın hikâyedeki görevleri korundu. Geometri ve kamera kadrajları birebir kopya değil. Yoğun çizgi sayıları görsel olarak temsil edildi; hikâye sayısı etiket ve anlatımda yer alıyor.</p><p>İki Türkçe filmde tek sentetik anlatıcı kullanılıyor. Ağız hareketleri kelime zamanları içindeki yaklaşık harf fazlarına dayanıyor; fonem düzeyinde doğrulanmış lip-sync değil. İki cümlede telaffuz için küçük ifade değişiklikleri yapıldı: “omuz silktim” → “omuzlarımı hafifçe kaldırdım”, “eli kilitteydi” → “eli kilidin üzerindeydi”.</p></details></section>
    <section id="kurulum"><p class="eyebrow">BAŞLANGIÇ</p><h2>Stüdyonu aç.</h2><p><a class="button secondary" href="downloads/minecraft-video-studio-kit.zip" download>Tam çalışma paketi ↓</a> <a href="downloads/kit-manifest.json">Paket içeriği ve doğrulama ↗</a></p><div class="platforms"><a href="codex/kurulum.html"><strong>Codex</strong><span>Skill, komutlar ve örnek istemler ↗</span></a><a href="claude/kurulum.html"><strong>Claude Code</strong><span>Proje içinde skill kurulumu ↗</span></a></div><div class="twocol"><div><h3>Bu bilgisayarda hazır</h3><p>Blender taşınabilir olarak proje içinde. Mevcut ücretsiz Chatterbox ses ortamı ve Whisper modeli kullanılıyor. API anahtarı gerekmiyor.</p><pre><code>Set-Location '.'
python studio.py doctor
python studio.py install codex
python studio.py install claude</code></pre></div><div><h3>Başka bilgisayara taşıma</h3><p>Tüm proje klasörünü taşı. Python, FFmpeg, yerel TTS/ASR ortamları ve model yollarını ayarla. Yalnızca skill ZIP dosyası renderer ve büyük model ağırlıklarının yerine geçmez.</p><p>Mevcut ortamda gerçek üretim denendi. Yeni bir bilgisayarda temiz TTS kurulumu henüz test edilmedi.</p><a href="README.md">Ayrıntılı kurulum ↗</a> · <a href="runtime.example.json">Yol şablonu ↗</a><pre><code>python -m pip install -r requirements.txt
python tools/bootstrap.py --help</code></pre></div></div></section>
    <section id="uretim"><p class="eyebrow">TEKRAR KULLANILABİLİR AKIŞ</p><h2>Bir planı değiştir. Filmi güncelle.</h2><ol class="workflow"><li><b>Proje</b><span>Hikâye, karakter, kamera, hareket ve kaynak zamanlarını JSON içinde tanımla.</span></li><li><b>Ses ve süre</b><span>Her dilin sesini üret. Ölçülen konuşmaya göre bağımsız timeline hazırla.</span></li><li><b>Önizleme</b><span>Planları gör. El temasını, ayakları, aynayı ve kritik nesneleri kontrol et.</span></li><li><b>Render ve kurgu</b><span>Planları ayrı üret. Değişen planı yenile, kalanını cache'den kullan.</span></li><li><b>Kontrol</b><span>Teknik dosya, görsel değerlendirme ve ses dinlemeyi ayrı raporla.</span></li></ol><pre><code>python studio.py validate 01-cizgiler
python studio.py speech 01-cizgiler
python studio.py audio 01-cizgiler
python studio.py preview 01-cizgiler --scale .5 --samples 48
python studio.py render 01-cizgiler --samples 96
python studio.py assemble 01-cizgiler --samples 96
python studio.py review 01-cizgiler</code></pre><details><summary>Yalnızca bir sahneyi düzeltmek</summary><p>Örnek: masa altı planı 36. JSON içinde düzelt, seçili planı üret ve filmi yeniden birleştir. Ses süresi değişirse renderı filtresiz çalıştır; etkilenen diğer planların süreleri de güncellensin.</p><pre><code>python studio.py render 01-cizgiler --shots 36 --samples 96
python studio.py assemble 01-cizgiler</code></pre><p>Genel motor kodu değişirse bütün planların sürüm imzası değişir. Yarım kalan üretim aynı komutla sürdürülür. Her planın düzenlenebilir <code>scene.blend</code> dosyası kendi build klasöründedir. İkinci filmin 42. planındaki kâğıt ve kalem düzeltmesi, bağımsız <code>overrides.json</code> tarifiyle üretilir; diğer sahneleri yeniden hesaplatmaz.</p></details><h3>Örnek istemler</h3><div class="prompts"><blockquote>Minecraft Video Studio ile 01-cizgiler projesinin 36. planını incele. Masa altındaki baş ve el temasını düzelt, ilgili planı üret, filmi yeniden birleştir ve değişikliği önceki sürümle karşılaştır.</blockquote><blockquote>02-kumanda için ayrı İngilizce proje oluştur. Hikâye sırasını koru; metinleri ve konuşma balonlarını uyarla. Sesi ayrı üret, yeni zamanlamayı ölç ve önce üç temsilî planı kontrol et.</blockquote><blockquote>Bu referans için bir proje hazırla. Karakterleri, mekânları, plan sırasını ve hareketleri çözümle; ücretsiz mevcut araçlarla önce önizlemeleri, ardından tam filmi üret. Teknik, görsel ve dinleme kontrollerini ayrı raporla.</blockquote></div><p><a href="codex/skills/minecraft-video-studio/references/project.md">Proje alanları ↗</a> · <a href="episodes/01-cizgiler/project.json">Birinci örnek JSON ↗</a> · <a href="episodes/02-kumanda/project.json">İkinci örnek JSON ↗</a></p></section>
    <section id="diller"><p class="eyebrow">BAĞIMSIZ ZAMANLAMA</p><h2>Her dil kendi temposunda.</h2><p class="intro">Tam örnek filmler Türkçe. Aşağıdaki kısa İngilizce ve Almanca denemeleri aynı giriş fikrini ayrı metin, ses ve kelime zamanlarıyla sınar. Bunlar tam dublaj veya doğal telaffuz onayı değildir.</p><div class="probes">'''+''.join(probes)+'''</div></section>
    <section id="uzun"><p class="eyebrow">BÖLÜMLÜ ÜRETİM</p><h2>Otuz saniyeden uzun filme.</h2><p class="intro">Uzun filmi bölümlere ayır. Her bölüm ayrı proje; karakter görünümü ve ses kimliği ortak. Bölüm çıkış durumunu sonraki bölümün girişine taşı. Değişiklik sadece ilgili sahne ve bölümün yeniden birleştirilmesini gerektirir.</p><pre><code>python tools/chapters.py examples/chapters/manifest.json --validate-only
python tools/chapters.py examples/chapters/manifest.json</code></pre><p>Manifest denetimi açık durum sözlüklerini ve dosya özelliklerini karşılaştırır. Hikâyedeki duygu, kostüm ve mekân tutarlılığını görsel olarak ayrıca incelemek gerekir.</p></section>
    <section id="testler"><p class="eyebrow">KANIT VE KAPSAM</p><h2>Neyi gerçekten kontrol ettik?</h2><div class="tablewrap"><table><thead><tr><th>Kontrol</th><th>Durum</th><th>Kapsam</th></tr></thead><tbody><tr><td>Türkçe tam dosyalar</td><td>'''+str(sum(bool(read('outputs/'+video_name(p)+'.qa.json',{}).get('full_decode')) for p in projects))+''' / 2 üretildi</td><td>1080 × 1920, 30 fps; hash, kare sayısı, A/V süreleri, tam decode</td></tr><tr><td>Önbellek ve sahne kurtarma</td><td>'''+('Geçti' if cache.get('status')=='passed' else 'Bekleniyor')+'''</td><td>İki sessiz 320 × 568 test planı; tek bozuk kare ve tek sahne değişikliği</td></tr><tr><td>Codex / Claude paketleri</td><td>Yapı ve CLI doğrulandı</td><td>İki skill doğrulandı, proje içine kuruldu, sarmalayıcı doctor çalıştırdı</td></tr><tr><td>Ses dinleme</td><td class="amber">Yapılmadı</td><td>ASR ve ses ölçümleri var; oyunculuk/doğallık dinleyerek onaylanmadı</td></tr><tr><td>Bir saatlik kurgu</td><td>'''+('Teknik stres testi geçti' if hour.get('status')=='passed' else 'Henüz doğrulanmadı')+'''</td><td>Tekrarlı kısa kliplerle birleştirme; bir saatlik yeni hikâye/animasyon üretimi değil</td></tr></tbody></table></div><p><a href="tests/results/audio-machine.json">Ses ölçümü ↗</a> · <a href="tests/results/contract.json">Proje sözleşmesi testi ↗</a> · <a href="tests/results/cache.json">Cache testi ↗</a> · <a href="tests/results/skills.json">Skill testi ↗</a> · <a href="tests/results/runtime-inventory.json">Çalışma ortamı ↗</a> · <a href="tests/results/visual-review.json">Görsel inceleme ↗</a> · <a href="tests/results/hour-stress.json">Uzun kurgu testi ↗</a></p></section></main><footer><b>Minecraft Video Studio</b><span>Yerel çalışma projesi · <a href="NOTICES.md">Kaynaklar ve ses atıfları</a> · <a href="README.md">README</a></span></footer>
    <script>window.COMPARISONS='''+json.dumps(data)+''';</script><script src="site/app.js"></script></body></html>'''
    from distribution_docs import portable_page
    content=portable_page(content)
    bottle=ROOT/'outputs/satamadigim-sise/satamadigim-sise-tr-1280x720.mp4'
    bottle_qa=read('outputs/satamadigim-sise/satamadigim-sise-tr-1280x720.qa.json',{})
    audition=ROOT/'outputs/sise-prova-tr-tr.mp3'
    if bottle.is_file() and bottle_qa.get('technical')=='passed':
        section='''<section id="yeni-seri"><p class="eyebrow">YENİ HİKÂYE · 4 AYRI SES</p><h2>Satamadığım Şişe</h2><p class="intro">Robert Louis Stevenson'ın The Bottle Imp öyküsünden yeni Türkçe Minecraft uyarlaması. Tam film ve hikâye sırasındaki dokuz dikey parça hazır.</p><div class="actions"><a class="button" href="series.html">Tam filmi ve 9 parçayı izle ↗</a><a href="episodes/satamadigim-sise/YAYIN-SIRASI.md">Yayın sırası</a><a href="outputs/satamadigim-sise/satamadigim-sise-tr-1280x720.qa.json">Teknik rapor</a></div></section>'''
        content=content.replace('<a href="#filmler">İki film</a>','<a href="#filmler">İki film</a><a href="series.html">Yeni seri</a>',1)
        content=content.replace('<section id="karsilastir">',section+'<section id="karsilastir">',1)
    elif audition.is_file():
        section='''<section id="ses-provasi"><p class="eyebrow">YENİ HİKÂYE · 4 AYRI SES</p><h2>Satamadığım Şişe</h2><p class="intro">Anlatıcı, Mert, Duru ve şişe satıcısı. Ücretsiz yerel seslerle hazırlanan kısa açılış provasını dinle.</p><audio controls preload="metadata" aria-label="Satamadığım Şişe dört sesli prova" src="outputs/sise-prova-tr-tr.mp3"></audio><p class="small">Yalnız ses provasıdır. Tam film henüz tamamlanmadı. Teknik ve otomatik metin kontrolleri dinleme değerlendirmesi değildir.</p></section>'''
        content=content.replace('<section id="karsilastir">',section+'<section id="karsilastir">',1)
    (ROOT/'index.html').write_text(content,'utf8')
    for platform,command in [('codex','Codex'),('claude','Claude Code')]:
        page=f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{command} kurulumu · Minecraft Video Studio</title><link rel="stylesheet" href="../site/style.css"></head><body><header><a class="brand" href="../index.html">← Minecraft Video Studio</a></header><main class="guide"><p class="eyebrow">SKILL KURULUMU</p><h1>{command} ile<br><em>sahne üret.</em></h1><p class="lead">Projeyi aç, mevcut yerel araçları kontrol et ve skill paketini proje içine kur.</p><pre><code>Set-Location '.'
python studio.py doctor
python studio.py install {platform}
python studio.py validate 01-cizgiler
python studio.py preview 01-cizgiler --shots 1,36 --scale .5 --samples 48</code></pre><p>Hedef: <code>{'.agents' if platform=='codex' else '.claude'}/skills/minecraft-video-studio</code>. Skill açıklama, proje alanları, kalite rehberi ve çalıştırılabilir bir komut sarmalayıcısı içerir. Model dosyaları ZIP'e dahil değildir; çalışan proje ve runtime yolları gereklidir.</p><a class="button" href="../downloads/minecraft-video-studio-{platform}.zip" download>Skill ZIP dosyası ↓</a><h2>İlk istem</h2><blockquote>{'$minecraft-video-studio' if platform=='codex' else '/minecraft-video-studio'} ile 01-cizgiler örneğini incele. Hazır renderları kullan; önce teknik raporu ve final karelerini aç. Değişiklik gerekirse yalnızca etkilenen planları üret ve kontrolleri ayrı raporla.</blockquote><h2>Çalıştırılabilir paket</h2><pre><code>python {platform}/skills/minecraft-video-studio/scripts/studio.py doctor
python {platform}/skills/minecraft-video-studio/scripts/studio.py validate 02-kumanda</code></pre><p>Skill başka dizine taşınırsa sarmalayıcıya <code>--root TAM_PROJE_YOLU</code> ver. Bu sistemde iki paket yapısal doğrulamadan geçti; CLI sarmalayıcısı çalıştırıldı. Yeni bir Codex/Claude oturumunda uçtan uca otomatik görev ayrıca test edilmedi.</p><p><a href="skills/minecraft-video-studio/SKILL.md">SKILL.md ↗</a> · <a href="../index.html#uretim">Tam üretim akışı ↗</a></p></main></body></html>'''
        page=page.replace("Set-Location '.'", 'cd minecraft-video-studio')
        page=page.replace('Projeyi aç, mevcut yerel araçları kontrol et ve skill paketini proje içine kur.', 'Önce tam çalışma paketini indirip çıkar. Bu proje klasörünü asistanda aç, ardından skill’i kur. Git deposu büyük render önbelleğini içermez.')
        page=page.replace('<h2>İlk istem</h2>', '<p><a href="../docs/kurulum.md">Blender, hazır önbellek ve yeni ses kurulumu ↗</a>. Doctor tüm zinciri denetler; eksik TTS/ASR, hazır seslerden birleştirmeyi engellemez. Önizleme komutu için Blender ve hazır ses önbelleği gerekir.</p><h2>İlk istem</h2>')
        (ROOT/platform/'kurulum.html').write_text(page,'utf8')
    print(ROOT/'index.html')

if __name__=='__main__':main()
