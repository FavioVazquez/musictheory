# Verification: hero f328ff6 against the 3dab905 list (2026-11-24)

The director ruled that the hero gets no more jury rounds of its own: its open items are bugs, verified by the layout
audit and the regression list, and the jury runs once more at final assembly. This note does that verification, on a
build from `git archive f328ff6` (head 1fcfa35 adds only the record), on hardware GL.

| 3dab905 item | f328ff6 |
|---|---|
| Phone, after 1909: no title, label or stepper; nav dark on navy | **Fixed.** "What the model wrote", the research-output line and "Sample 5 of 10" with ‹ › all show. The nav and toggle are light on the navy (`out/_audit/hero-f328ff6/after-390.png`) |
| "hear all ten and how they compare" cut off at 1280 and 1440 | **Fixed.** No CLIP flags at any size |
| The doors screen: empty band, hidden heading, titles flush under the pictures | **Partly fixed.** "Three ways in" is shown, and the Experiment picture is the model's notes at full height. But measured at the five sizes, **an empty band of 196 px remains above the heading at 1440 × 900** (from the bar's bottom at 90 to the heading at 286; 128 px at 1280, 229 at 1920, 346 at 2560). The **gap from picture to title is 14 px**, under the 16 px asked (16 px on the phone). The director's own look agrees. **Still open** |
| The double rule unnamed | Labelled "31 December 1909" (by the hero's report; not re-checked frame by frame) |
| The sky's caption against the bottom edge at 1280 × 720; the phone's sky unexplained | **Fixed.** No EDGE flag at 1280 on the sky; the phone's sky has its caption again |
| Stray streaks outside the map | Not changed: the hero lane reports they are real atlas points at the map's edge. They stand as data |

**Layout audit** (five sizes, four states): clean on desktop. On the phone, 2 or 3 labels are under 12 px and the
ribbon's year labels and "Turn the sound on" sit within 12 px of the bottom edge. Those are minor, and left for the
final assembly.

**Regression list:**

| Result | Checks |
|---|---|
| PASS | R1 stars play (16 sources), R3, R4, R5 (desktop and phone), R6 (the stepper), R8 (151 ms) |
| N/A on the hero alone | R2 and R7: the sections are checked on the assembled site |

**5-second test** (3 critics; f328ff6's first screens): desktop 3 of 3, phone 3 of 3. **PASS.** All three said the
phone's lower half looks empty, and two that the red "after" at the end of the ribbon is unexplained.

**Verdict, per item:**

| Item | Result |
|---|---|
| Phone after-1909 state | PASS |
| The "hear all ten" link | PASS |
| The doors heading | PASS |
| The empty band above the doors heading | **FAIL** (196 px at 1440) |
| The picture-to-title gap | **FAIL** (14 px, under 16) |
| The sky caption | PASS |
| The rule's label | PASS |
| The regression list | PASS |
| The 5-second test | PASS |

**Open for the hero:**
- the doors band and gap;
- the phone's empty lower half on the first screen;
- labelling "after" ("after 1909");
- 2 or 3 phone labels under 12 px.

(Corrected the same day: the first version of this note called the doors fixed before I had measured the band.)
