# Compare audio in AI video editor exports

An edit can switch the picture while leaving the original narrator in place. To check the actual delivery, listen to the exported file just before and after the picture cuts. Use the same recording and brief when comparing editors.

Valmera, which sells an AI video editor, published these files and ran this check. The source is a screen recording with synthetic narration. The first request placed a supplied close-up from 4.50 to 6.30 seconds while retaining the original narration and click. The revision delayed the start to 4.80 seconds and kept the return at 6.30 seconds. [Play the original and the recorded edits](https://valmera.io/alternatives/best-ai-video-editors#same-footage)

## What the files contain

We decoded the 4.35–6.45 second window at 48 kHz in mono, using the same starting sample in every file. That gives 100,800 samples per file and covers the cutaway and both joins. The table reports the downloaded files in this exercise.

| Editor | First export | Revised export | Audio in the selected window |
| --- | --- | --- | --- |
| Valmera | [First MP4](https://valmera.io/examples/narrated-demo-b-roll/final.mp4) | [Revised MP4](https://valmera.io/examples/narrated-demo-b-roll/valmera-timing-revision.mp4) | Both exports had the same samples as each other. Their difference from the source measured −67.66 dBFS RMS. |
| MakeMyClip | [First MP4](https://valmera.io/examples/narrated-demo-b-roll/makemyclip-first-cut.mp4) | [Revised MP4](https://valmera.io/examples/narrated-demo-b-roll/makemyclip-revised-cut.mp4) | Both exports matched all 100,800 source samples. |
| Framely | [First MP4](https://valmera.io/examples/narrated-demo-b-roll/framely-first-cut.mp4) | [Revised MP4](https://valmera.io/examples/narrated-demo-b-roll/framely-revised-cut.mp4) | Both exports matched all 100,800 source samples. |
| Cutline, manually edited in Safari | [First MP4](https://valmera.io/examples/narrated-demo-b-roll/cutline-first-cut.mp4) | — | The downloaded file contained no audio stream. |

The difference measures the level of the sample-by-sample residual. Resampling and audio encoding can alter samples. Listen across both joins to check the delivery, and use the picture to judge the timing of the edit. This check covers one recorded test and the audio window around its cuts. The Valmera export adds a branded ending after the program. [Picture timing and export details](https://valmera.io/alternatives/best-ai-video-editors#same-footage)

## Run the check

Save the [original screen recording](https://valmera.io/examples/narrated-tutorial/source.mp4) as `source.mp4` and download the exports in the table, or extract them from the [comparison kit](https://valmera.io/downloads/ai-video-editor-comparison-kit.zip). Save the [checker](check_audio.py) with your files. Run it with Python 3 and FFmpeg on your path, using the names you saved.

```sh
python3 check_audio.py source.mp4 valmera-first.mp4 valmera-revised.mp4
python3 check_audio.py valmera-first.mp4 valmera-revised.mp4
```

For a video of your own, set `--start` and `--end` to a passage where the source audio should stay in place. Use `--ffmpeg` if the executable is outside your path. The published results include file checksums so you can compare the same downloads. [Sample measurements and SHA-256 digests](results.json)
