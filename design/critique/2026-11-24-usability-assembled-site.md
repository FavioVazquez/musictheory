# Usability tasks on the assembled site, through the real doors (2026-11-24)

**Site.** `http://localhost:8917/release/out/musictheory/site/index.html`, the director's assembly: release e1331a6
plus studio out-public, hero dist and course out. listen/, explore/ and experiment/ all return 200, and the link check
reports 0 broken. Note: the studio part's `public-build.json` says `"with_model_samples": false` (built 14:04).

**Method.**
- A scripted visitor (`design/scripts/tasks.mjs`) starts on the home page and uses only visible controls: the doors,
  the page's own inputs, rows and buttons.
- Per step it records clicks or taps, scroll distance, wall time, and whether sound actually started. "Started"
  means a Web Audio source started, or a media element's `play()` resolved.
- Browser: headless Chromium in a 4-core scope, with hardware GL through ANGLE on the machine's GPU, as the gate
  captures use.
- **Desktop:** 1440 × 900, local network.
- **Mid-phone:** 390 × 844 at 3×, touch, CPU 4× slower, 1.6 Mbps down, 150 ms RTT (the profile of `perf.mjs`).
- Times are a script's times: no reading or hesitation. They are a floor for a person.
- **What this cannot show:** whether a person understands what they read, and whether sound is audible. A
  started source is not proof of audible output.
- Reports: `design/out/_usability/run4/{desktop,mobile}.json`, with a screenshot per step.
- A software-GL run (`run3`) is kept for finding 3.

## Results

| Task | Profile | Result | Time (script) | Clicks / taps | Scroll |
|---|---|---|---|---|---|
| 1. Why ragtime mattered (Listen) | desktop | **pass** | 10.4 s | 3 | 3,166 px |
| | phone | **pass** | 27.1 s | 3 | 6,622 px |
| 2. Find and hear an 1880s piece (Explore) | desktop | **fail** | gave up after 40 rows (67.5 s) | 44 | 1,272 px |
| | phone | **fail** | gave up after 40 rows (86.7 s) | 44 | 1,827 px |
| 3. See what the model made and how it compares (Experiment, then home) | desktop | **pass, by a detour** | 25.1 s | 3 | 16,569 px |
| | phone | **partial**: the piece found; no map to compare on | 72.1 s | 3 | 43,220 px |

**Task 1 works.**
- The Listen door opens the chapter in 1.4 s on desktop and 10.5 s on the phone.
- The answer is on the first screen on both profiles. The intro ("Between those two dates American popular music
  learned to rag, to sing the blues and to improvise together, and the music the world would call jazz came into
  being") sits at y 291 to 432 on desktop and y 258 to 511 on the phone.
- Scene 1, "Ragged time", is one scroll down.
- The Maple Leaf Rag recording plays on both profiles.

## Findings, most serious first

1. **Explore: the obvious path to an 1880s piece never reaches one that plays** (both profiles).
   - Setting the years to 1880 and 1889 gives "1,123 of 15,044 pieces in the filter". The list view shows "the first
     400, by year".
   - **None of those 400 rows can be played.** Each opens a drawer reading "licence: restricted", with no Play
     button.
   - The data holds 257 open (playable) pieces from those years, but none is among the first 400 rows.
   - The rows do not say which can play. No curated ▶ button on the page is from the 1880s.
   - A visitor's only other route is clicking stars on the map blind.
   - Fix, from the inner-sections spec (§3, §5):
     - a "Can be heard" facet, on by default;
     - ● or ○ on every row;
     - playable rows first within a year;
     - a restricted drawer that says why there is no Play ("research-only licence").
   - Owner of the fix: the studio lane.
2. **Experiment: the door does not lead to what the model made.**
   - The Experiment door opens the showcase. It says: "The model's own pieces are not on this public site. It learned
     from a corpus of which about half is licensed for research use only."
   - The home page does show one model sample: "What the model wrote", one of ten, with "Play the opening".
   - A visitor who wants it has to find it 28 two-notch wheel turns down the home page (16 s of scripted scrolling)
     on desktop, or 17 swipes on the phone.
   - **This is a policy question for the director, not a design one:** may that sample be public? Either the home
     page's sample comes off, or the Experiment page links to it and says it is the one public sample. The new
     Experiment landing (spec §6) is drawn for the second case, and marked pending your ruling.
3. **The home page is close to unusable when WebGL falls back to software.**
   - With software GL (SwiftShader), a click on a home-page door takes **30 to 40 s** before navigation starts:
     Listen 30.5 s, Explore 38.6 s, Experiment 40.6 s.
   - With the GPU, the same doors take 0.3 to 0.8 s.
   - The destinations load in 0.3 to 1.3 s either way.
   - So it is the home page's render loop starving input, not the doors.
   - Any visitor whose browser has no usable GPU hits this: virtual machines, remote desktops, blocklisted drivers.
   - **Fix:** detect a software renderer (`failIfMajorPerformanceCaveat`, or the renderer string) and serve the
     static tier the page already has.
   - Owner: the hero lane.
4. **Phone: the comparison step has no destination.**
   - The after-1909 world does reach the phone. Then the page goes straight to the list of pieces and the credits:
     there is no sky and no map.
   - So "how it compares" on a phone is one sentence in the list entry.
   - Two craft faults in the same screens:
     - the ribbon's years are cut to two digits ("16 16 16 17 17 18 18");
     - the "Turn the sound on" ring overlaps the "What the model wrote / our phase-one model" caption.
   - Owner: the hero lane.
5. **Phone load times through the doors:**
   - Listen: 10.5 s;
   - Experiment: 5.5 s;
   - Explore: **17.5 s**. Its `atlas-data.js` is 2.6 MB at 1.6 Mbps.
   - The inner-sections spec sets a budget of 900 KB before interaction. Explore needs its data split or streamed.
6. **Home sound.**
   - Desktop: after "Turn the sound on", the after-1909 world started note sources (4 in the step).
   - Phone: no sources started after the tap and two swipes. That is not confirmed either way: the tap may have
     landed on the overlapping caption (finding 4).
   - Worth one check on a real phone.

## What passes cleanly

- All three doors respond and land on the right page (with the GPU), and the link check holds.
- Task 1 needs no scrolling to find the answer. The chapter's own sub-navigation (The story, Listening guide, Hear
  the ideas, The band, Meanwhile, Sources) works as an index.
- The map's caption on desktop states the comparison plainly: "The red point is the model's piece; it is not in the
  corpus, so it has no place on the map."
