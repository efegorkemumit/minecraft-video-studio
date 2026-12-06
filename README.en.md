# Minecraft Video Studio

Local Blender animation and free synthetic speech, packaged for Codex and Claude Code. [Türkçe](README.md) · [Open the studio](index.html) · [Downloads](https://github.com/efegorkemumit/minecraft-video-studio/releases/latest)

Extract the package and open `index.html` locally. It includes both completed Turkish films, synchronized reference comparisons, installation guides, prompts, language probes and separate technical, visual and listening reports. GitHub displays HTML source; download the project to use the page. No game recording is required.

The repository contains source code, films and review evidence. The full release ZIP additionally contains editable Blender scenes, rendered shot caches and measured audio for reassembly. Blender, Python environments and model weights are external dependencies.

```powershell
python studio.py install codex
python studio.py install claude
python studio.py validate 01-cizgiler
# From the full working ZIP, using Python 3.10+ and FFmpeg/ffprobe:
python studio.py assemble 01-cizgiler --samples 96
python studio.py assemble 02-kumanda --samples 96
```

For rendering, install base dependencies, configure Blender and use `preview`, `render`, `assemble`, then `review`. Existing audio can be reused; new dialogue needs the configured local Chatterbox and Whisper environments. See the [installation guide](docs/kurulum.md), [new episode guide](docs/yeni-video.md), [Codex setup](codex/kurulum.html) and [Claude Code setup](claude/kurulum.html).

Both full Turkish films are 1080 × 1920 at 30 fps. Technical decoding and timing passed. Visual review covered 102 shot frames, 102 paired reference frames and 14 motion sequences; full normal-speed playback was not performed. **Audio listening was not performed.** English and German were tested only as separate eight-second probes. The one-hour test repeats one short clip 450 times and does not establish one hour of original storytelling or animation. Fresh-machine TTS installation remains untested.

[Detailed evidence](SONUC.md) · [Attribution and terms](NOTICES.md).
