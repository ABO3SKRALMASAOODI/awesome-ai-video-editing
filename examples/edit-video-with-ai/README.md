# Edit video with AI or trim it by hand

Use this exercise to compare three manual browser trims with a prompt-based AI video edit. Start with a narrated screen recording and keep source **1.50–7.20 seconds** at normal speed. The retained picture should contain the click on Captions and the heading that follows. Check the export for the original words and for the sound of the click.

Valmera sells an AI video editor and ran this test on its own screen recording with synthetic narration. The results cover the files and workflows in the table. [Play all four edits and download the original](https://valmera.io/alternatives/best-ai-video-editors#browser-export-test)

| File | Workflow | What the trial delivered |
| --- | --- | --- |
| [source.mp4](https://valmera.io/examples/narrated-tutorial/source.mp4) | Original | A 10.83-second narrated recording at 1280 × 720. |
| [pixlab-manual.mp4](https://valmera.io/examples/narrated-tutorial/pixlab-manual.mp4) | PixLab, manual trim | A 5.70-second H.264/AAC MP4 with the original speech. It contained 171 frames at 30 fps and downloaded without sign-in. |
| [actlike-manual-trim.mp4](https://valmera.io/examples/narrated-tutorial/actlike-manual-trim.mp4) | ActLike AI, manual trim | The browser showed a 5.7-second timeline. The downloaded H.264/AAC MP4 played with the original speech. We made the trim and left captions out of the file. |
| [gptvideoedit-manual-trim.mp4](https://valmera.io/examples/narrated-tutorial/gptvideoedit-manual-trim.mp4) | GPTVideoEdit, manual trim | A 5.70-second H.264/AAC MP4 with 171 frames at 30 fps and the original speech. We used Video properties and downloaded the file signed out. |
| [valmera-captioned-final.mp4](https://valmera.io/examples/narrated-tutorial/valmera-captioned-final.mp4) | Valmera, prompt and approval | A 5.70-second cut with original audio and two captions, followed by a five-second Valmera ending. |

The manual trials ran signed out on November 30, 2026. In Valmera’s recorded session we asked for the same range and additional caption and approval steps. Download the file you would actually deliver and compare the words, picture and duration with the preview. [Request and Valmera edit record](https://valmera.io/examples/narrated-tutorial/valmera-captioned-evidence.json)

## Rerun the audio check

Save the five files above and [check_trim_audio.py](check_trim_audio.py) in the same folder. Use Python 3 with NumPy and FFmpeg on your path. Pass `--ffmpeg /path/to/ffmpeg` if needed.

```sh
python3 check_trim_audio.py source.mp4 valmera-captioned-final.mp4 actlike-manual-trim.mp4 pixlab-manual.mp4 gptvideoedit-manual-trim.mp4
```

The script downmixes decoded audio to mono at 48 kHz and compares every fourth sample. For each output window, it uses the requested source start as the reference and looks for the best mean-centered correlation within 200 ms on either side. A negative source offset means that the output window matches an earlier position in the original. [FFmpeg 7.1 results and SHA-256 digests](results.json)

| Window in the export | Valmera source offset | ActLike source offset | PixLab source offset | GPTVideoEdit source offset |
| --- | ---: | ---: | ---: | ---: |
| 0.32–2.10 s | 0.00 ms | −85.08 ms | 0.00 ms | −44.00 ms |
| 1.95–3.30 s | 0.00 ms | −85.00 ms | 0.00 ms | −44.00 ms |
| 3.10–5.00 s | 0.00 ms | −85.00 ms | 0.00 ms | −44.00 ms |

For ActLike and Valmera, we also ran a second decode. Apple’s `afconvert` placed the ActLike matches about 41 ms before the expected source positions in a separate decode of the same files. Both methods matched the original speech in all three windows, and both placed the Valmera windows at the expected source positions. Apple’s decode also placed the GPTVideoEdit matches at the expected source positions. The offsets for ActLike and GPTVideoEdit depend on the decoder. Use the numbers for these decoded passages and judge picture-to-sound sync with playback. [Apple decode and browser observations](https://valmera.io/examples/narrated-tutorial/browser-edit-trial.json)

If you are choosing a prompt-based editor, try a single change on your recorded footage and then ask for one revision. If a simple cut is all you need, a manual trim gives you direct control over the handles. [Describe your own edit in Valmera](https://valmera.io/ai-video-editor#start-editing)
