# Loudness of every track in the built course

Target -23 LUFS (EBU R128) by plain gain, true peak at or below -1 dBTP; the build fails outside 1 LU unless a track declares `loudness_exception`. Measured with ffmpeg's ebur128 filter on the built files.

## american-roots: 17 of 18 within 1 LU

| file | LUFS | dBTP |
|---|---|---|
| demo-group.mp3 | -23.0 | -9.8 |
| demo-major.mp3 | -23.0 | -10.9 |
| demo-oom.mp3 | -23.0 | -12.7 |
| demo-oompah.mp3 | -23.0 | -13.1 |
| demo-pentatonic.mp3 | -23.0 | -12.0 |
| demo-solo.mp3 | -23.0 | -13.2 |
| georgia-camp-meeting.mp3 | -23.0 | -6.7 |
| old-folks.mp3 | -25.4 **(exception)** | -1.7 |
| real-althorn.mp3 | -23.0 | -6.7 |
| real-clarinet.mp3 | -23.0 | -7.7 |
| real-cornet.mp3 | -23.0 | -6.6 |
| real-euphonium.mp3 | -23.0 | -4.2 |
| real-piccolo.mp3 | -24.0 | -1.6 |
| real-snare.mp3 | -23.3 | -1.5 |
| real-trombone.mp3 | -23.0 | -5.1 |
| real-tuba.mp3 | -23.0 | -3.2 |
| stars-stripes.mp3 | -23.0 | -3.8 |
| swing-low.mp3 | -23.0 | -4.6 |

Explorer note samples: 272 files; 13 measured range -32.3 to -8.2 LUFS (single notes at the renderer's levels; not matched).

## blues-and-jazz-age: 19 of 19 within 1 LU

| file | LUFS | dBTP |
|---|---|---|
| crazy-blues.mp3 | -23.0 | -6.2 |
| demo-blue.mp3 | -23.0 | -9.6 |
| demo-call.mp3 | -23.0 | -7.2 |
| demo-chords.mp3 | -22.9 | -9.3 |
| demo-plain.mp3 | -23.0 | -9.5 |
| demo-response.mp3 | -23.0 | -9.1 |
| demo-tune.mp3 | -23.0 | -8.4 |
| dippermouth.mp3 | -23.0 | -9.0 |
| down-hearted.mp3 | -24.0 | -1.6 |
| real-banjo.mp3 | -22.9 | -3.8 |
| real-clarinet.mp3 | -23.0 | -10.8 |
| real-cornet.mp3 | -23.0 | -11.1 |
| real-drums.mp3 | -23.0 | -5.2 |
| real-piano.mp3 | -23.0 | -5.2 |
| real-saxophone.mp3 | -23.0 | -8.6 |
| real-trombone.mp3 | -23.0 | -5.1 |
| real-tuba.mp3 | -22.9 | -2.0 |
| real-voice.mp3 | -23.8 | -1.5 |
| st-louis.mp3 | -23.0 | -9.6 |

Explorer note samples: 389 files; 13 measured range -34.2 to -12.0 LUFS (single notes at the renderer's levels; not matched).

## how-to-listen: 20 of 20 within 1 LU

| file | LUFS | dBTP |
|---|---|---|
| bach-prelude.mp3 | -23.0 | -4.2 |
| blue-danube.mp3 | -23.0 | -5.3 |
| brass-1917.mp3 | -23.0 | -4.0 |
| demo-alone.mp3 | -23.0 | -11.4 |
| demo-chords.mp3 | -23.0 | -9.0 |
| demo-duple.mp3 | -23.0 | -12.1 |
| demo-major.mp3 | -23.0 | -7.9 |
| demo-minor.mp3 | -23.0 | -8.5 |
| demo-triple.mp3 | -23.0 | -10.6 |
| real-bassoon.mp3 | -23.0 | -5.5 |
| real-cello.mp3 | -23.0 | -7.1 |
| real-clarinet.mp3 | -23.0 | -10.5 |
| real-flute.mp3 | -23.0 | -5.6 |
| real-horn.mp3 | -23.0 | -7.2 |
| real-oboe.mp3 | -23.0 | -3.5 |
| real-piano.mp3 | -23.0 | -7.0 |
| real-timpani.mp3 | -23.0 | -7.0 |
| real-trumpet.mp3 | -23.0 | -7.4 |
| real-violin.mp3 | -23.0 | -7.8 |
| stars-and-stripes.mp3 | -23.0 | -6.4 |

Explorer note samples: 446 files; 13 measured range -31.1 to -8.1 LUFS (single notes at the renderer's levels; not matched).

## new-music-1600: 10 of 10 within 1 LU

| file | LUFS | dBTP |
|---|---|---|
| amarilli.mp3 | -23.0 | -2.8 |
| demo-four-voices.mp3 | -23.0 | -11.1 |
| demo-ground-alone.mp3 | -23.0 | -12.3 |
| demo-ground-tune.mp3 | -23.0 | -12.0 |
| demo-painted.mp3 | -23.0 | -12.3 |
| demo-plain.mp3 | -23.0 | -12.5 |
| demo-voice-and-bass.mp3 | -23.0 | -12.1 |
| et-resurrexit.mp3 | -23.0 | -7.0 |
| real-voice.mp3 | -23.0 | -8.2 |
| sances-nonsia.mp3 | -23.0 | -7.3 |

Explorer note samples: 293 files; 13 measured range -21.6 to -12.2 LUFS (single notes at the renderer's levels; not matched).

## ragtime-to-jazz: 16 of 16 within 1 LU

| file | LUFS | dBTP |
|---|---|---|
| castle-house.mp3 | -23.0 | -5.1 |
| demo-even.mp3 | -23.0 | -12.0 |
| demo-ragged.mp3 | -23.0 | -11.9 |
| demo-straight.mp3 | -23.0 | -11.8 |
| demo-swung.mp3 | -23.0 | -11.7 |
| livery-stable.mp3 | -23.0 | -5.0 |
| maple-leaf.mp3 | -23.0 | -9.0 |
| memphis-blues.mp3 | -23.0 | -3.5 |
| real-banjo.mp3 | -22.9 | -3.8 |
| real-clarinet.mp3 | -23.0 | -7.7 |
| real-cornet.mp3 | -23.0 | -6.6 |
| real-drums.mp3 | -23.0 | -5.2 |
| real-piano.mp3 | -23.0 | -1.4 |
| real-trombone.mp3 | -23.0 | -5.1 |
| real-tuba.mp3 | -22.9 | -2.0 |
| real-voice.mp3 | -23.0 | -6.6 |

Explorer note samples: 369 files; 13 measured range -33.3 to -12.0 LUFS (single notes at the renderer's levels; not matched).

