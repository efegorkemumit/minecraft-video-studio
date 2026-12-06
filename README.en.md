# Minecraft Video Studio

Local Blender animation and free synthetic speech, packaged for Codex and Claude Code. [Türkçe](README.md) · [Open the studio](index.html) · [Downloads](https://github.com/efegorkemumit/minecraft-video-studio/releases/latest)

Extract the package and open `index.html` locally. It includes two reference recreations, installation guides, prompts, language probes and separate technical, visual and listening reports. The new [Satamadığım Şişe](series.html) adaptation is a 17:59.94 Turkish feature with four free local synthetic voices and nine ordered vertical Shorts. Extract the [v0.2.0 media ZIP](https://github.com/efegorkemumit/minecraft-video-studio/releases/download/v0.2.0/satamadigim-sise-media.zip) into the project root to play those files locally. No game recording is required.

The repository contains source code, the first two short films and review evidence. The original full working ZIP additionally contains editable Blender scenes, rendered shot caches and measured audio for the two reference recreations. The feature film and its Shorts are distributed in the separate media ZIP. Blender, Python environments and model weights are external dependencies.

```powershell
python studio.py install codex
python studio.py install claude
python studio.py validate 01-cizgiler
# From the full working ZIP, using Python 3.10+ and FFmpeg/ffprobe:
python studio.py assemble 01-cizgiler --samples 96
python studio.py assemble 02-kumanda --samples 96
```

For rendering, install base dependencies, configure Blender and use `preview`, `render`, `assemble`, then `review`. Existing audio can be reused; new dialogue needs the configured local Chatterbox and Whisper environments. See the [installation guide](docs/kurulum.md), [new episode guide](docs/yeni-video.md), [Codex setup](codex/kurulum.html) and [Claude Code setup](claude/kurulum.html).

The first two short films are 1080 × 1920 at 30 fps; the new feature is 1280 × 720 at 24 fps, with nine 1080 × 1920 Shorts. Technical decoding and timing passed. The feature review covered one middle frame from each of 138 shots and two frames per Short; complete normal-speed playback was not performed. **Audio listening was not performed.** English and German were tested only as separate eight-second probes. The one-hour test repeats one short clip 450 times and does not establish one hour of original storytelling or animation. Fresh-machine TTS installation remains untested.

[Detailed evidence](SONUC.md) · [Attribution and terms](NOTICES.md).
