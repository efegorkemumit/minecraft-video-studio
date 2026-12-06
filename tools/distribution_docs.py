"""Keep the existing studio design usable from a clone or an extracted release."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RELEASES = 'https://github.com/efegorkemumit/minecraft-video-studio/releases/latest'


def portable_page(content):
    start = content.index('    <section id="kurulum">')
    end = content.index('    <section id="uretim">', start)
    setup = '''    <section id="kurulum"><p class="eyebrow">BAŞLANGIÇ</p><h2>Stüdyonu aç.</h2>
<p><a class="button secondary" href="RELEASES">Tam çalışma paketini indir ↓</a> <a href="downloads/kit-manifest.json">Paket içeriği ve doğrulama ↗</a></p>
<div class="platforms"><a href="codex/kurulum.html"><strong>Codex</strong><span>Skill, komutlar ve örnek istemler ↗</span></a><a href="claude/kurulum.html"><strong>Claude Code</strong><span>Proje içinde skill kurulumu ↗</span></a></div>
<div class="twocol"><div><h3>İndir, aç, izle.</h3><p>Tam çalışma ZIP’ini bir klasöre çıkar ve index.html dosyasını aç. İki referans filmi ve karşılaştırma oynatıcıları hazır. 18 dakikalık Satamadığım Şişe filmi ile dokuz Shorts için <a href="https://github.com/efegorkemumit/minecraft-video-studio/releases/download/v0.2.0/satamadigim-sise-media.zip">ayrı medya ZIP'ini</a> aynı klasöre çıkar. İzlemek için Blender kurulumu gerekmez.</p><pre><code>cd minecraft-video-studio
python studio.py install codex
python studio.py install claude
python studio.py validate 01-cizgiler</code></pre><p>Git deposu kod, web sayfası, filmler ve raporları içerir. Düzenlenebilir Blender sahneleri, hazır sesler ve plan klipleri tam çalışma ZIP’indedir.</p></div>
<div><h3>Bir sonraki sahneyi üret.</h3><p>Hazır planlardan filmi birleştirmek için Python ve FFmpeg yeterli. Görüntü üretmek için Blender; yeni konuşma için ücretsiz yerel Chatterbox ve Whisper ortamlarını ayarla. API anahtarı gerekmiyor.</p><p>Yeni bilgisayarda temiz TTS kurulumu henüz test edilmedi.</p><a href="docs/kurulum.md">Kurulum rehberi ↗</a> · <a href="docs/yeni-video.md">Yeni video adımları ↗</a> · <a href="runtime.example.json">Yol şablonu ↗</a><pre><code>python -m pip install -r requirements.txt
python tools/bootstrap.py --help
python studio.py doctor</code></pre></div></div></section>
'''.replace('RELEASES', RELEASES)
    content = content[:start] + setup + content[end:]
    content = content.replace('Üretim bu bilgisayardaki yerel araçlarla çalışır.', 'Hazır filmleri izle; sahneleri yerel araçlarla yeniden üret.')
    for episode in ['01-cizgiler', '02-kumanda']:
        for name in ['compare-1.jpg', 'motion-final-1.jpg']:
            old = f'build/{episode}/review/{name}'
            if not (ROOT / old).is_file():
                content = content.replace(old, f'examples/review/{episode}/{name}')
    content = content.replace('Yerel çalışma projesi ·', '<a href="https://github.com/efegorkemumit/minecraft-video-studio">GitHub deposu</a> ·')
    return content
