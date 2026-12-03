# UI strings the build writes (English), for the Spanish version

Draft, 2026-11-28. Companion to `i18n/ui-en.json` (183 keys; by area: bar 3, borrowed 2, card 4, chapter 4, chrome 9, common 5, cover 17, credit 2, credits 10, css 1, deeper 1, demo 5, explorer 3, footer 9, glossary 1, guide 6, heading 4, index 14, listen 1, md 1, meanwhile 7, meta 3, nav 4, notes 2, rail 1, section 14, sources 3, tags 5, time 1, tokens 3, vis 21, works 1, world 14, years 2). Content strings
(chapter.json, text.md, course.json) are in `i18n/en.json` and are not repeated here.

Scope read: `src/course/page.py`, `build.py`, `tokens.py`, `band.py`, `demos.py`, `processed.py`, `src/web/course.js`,
`src/web/course.css`, and the two page templates the build fills (`content/_template/chapter.html`, `index.html`),
which hold most of the chrome. Line numbers are at the worktree state of 2026-11-28 (HEAD 22a8b64 plus uncommitted
edits). `{name}` marks a value the code interpolates; `&nbsp;` in the table is a no-break space (U+00A0) that the JSON
keeps as the character. "Default" means chapter.json may override the text; the default is still shown where it does
not.

| key | text | file:line(s) | kind |
|---|---|---|---|
| `bar.note` | 31 December 1909&nbsp;· This site’s experiment: a computer model that learned music only from before this line. | src/course/page.py:22, src/course/page.py:23, src/course/page.py:32, src/course/page.py:236, src/course/page.py:237, src/course/page.py:239, src/course/page.py:249, src/course/page.py:1079, src/course/page.py:1121 | visible |
| `bar.note_sky` | 31 December 1909&nbsp;· Everything in this chapter came after this line. This site’s experiment stops at it: a computer model that learned music only from before it. | src/course/page.py:26, src/course/page.py:27, src/course/page.py:250 | visible |
| `bar.see_what_it_wrote` | See what it wrote → | src/course/page.py:32, src/course/page.py:250 | visible (link) |
| `borrowed.chapter_ref` | chapter {n} | src/course/build.py:735 | visible (link text in tokens.from_chapter) |
| `borrowed.rendered_rec` | {title}, {composer}, a score played by computer | src/course/build.py:730 | visible |
| `card.caption` | Look at the strip: the whole record, {duration} long. Each mark is one clip from this scene, placed where it falls; press a mark or a line to play it. | src/course/page.py:541, src/course/page.py:542 | visible (figcaption) |
| `card.mark_aria` | {n}: {label}, {start} to {end} | src/course/page.py:532 | aria-label |
| `card.record_kicker` | The record | src/course/page.py:536 | visible |
| `card.strip_aria` | Where this scene's clips fall in the record | src/course/page.py:538 | aria-label |
| `chapter.end_experiment` | This site's bigger experiment, a computer model that learns music only from before 1910, is still running. Its results come later, on the {experiment_link} page. | content/_template/chapter.html:76 | visible ({experiment_link} = chrome.door_experiment as a link) |
| `chapter.label` | Chapter {n} | src/course/page.py:255, src/course/page.py:1104, src/course/page.py:1108 | visible |
| `chapter.label_span` | Chapter {n}&nbsp;· {span} | src/course/page.py:1030, src/course/page.py:1038, src/course/page.py:1042, src/course/page.py:1048, src/course/page.py:1108, src/course/page.py:1109, src/course/page.py:1110 | visible |
| `chapter.label_span_title` | Chapter {n}, {span} | src/course/page.py:997 | title attribute |
| `chrome.brand` | musictheory | content/_template/chapter.html:22, content/_template/index.html:21 | visible (brand name) |
| `chrome.brand_aria` | musictheory, the home page | content/_template/chapter.html:20, content/_template/index.html:19 | aria-label |
| `chrome.door_experiment` | Experiment | content/_template/chapter.html:28, content/_template/chapter.html:76, content/_template/index.html:27, src/course/page.py:1081 | visible (nav, and link text in chapter.end_experiment / index.after_in_experiment) |
| `chrome.door_explore` | Explore | content/_template/chapter.html:27, content/_template/index.html:26 | visible |
| `chrome.door_listen` | Listen | content/_template/chapter.html:26, content/_template/index.html:25 | visible |
| `chrome.doors_aria` | The three parts of the site | content/_template/chapter.html:25, content/_template/index.html:24 | aria-label |
| `chrome.mode_toggle` | Light / Dark | content/_template/chapter.html:96, content/_template/index.html:73 | visible |
| `chrome.rail_aria` | On this page | content/_template/chapter.html:36 | aria-label |
| `chrome.skip_link` | Skip to the content | content/_template/chapter.html:17, content/_template/index.html:16 | visible (on focus) |
| `common.hear_it` | hear it | src/course/page.py:366, src/course/build.py:353 | visible (default clip label: key_works, meanwhile) |
| `common.name_year` | {name}, {year} | src/course/page.py:212, src/course/page.py:367, src/course/page.py:1068, src/web/course.js:255 | visible (joiner) |
| `common.play` | Play | src/course/page.py:216, src/web/course.js:837 | visible (page.py: default cover_hear_label; course.js: an aid's own play button) |
| `common.sep` | &nbsp;·  | src/course/page.py:22, src/course/page.py:212, src/course/page.py:256, src/course/page.py:373, src/course/page.py:388, src/course/page.py:949, src/course/page.py:1030, src/course/page.py:1038, src/course/page.py:1042, src/course/page.py:1048, src/course/page.py:1109, src/course/tokens.py:100, src/web/course.js:157, src/web/course.js:166, src/web/course.js:811, src/course/build.py:733 | visible (joiner; not words) |
| `common.stop` | Stop | src/web/course.js:494, content/_template/index.html:121 | visible (button label while playing) |
| `cover.all_dates` | All {n} dates ↓ | src/course/page.py:226 | visible (button) |
| `cover.begin_story` | Begin the story | src/course/page.py:217, src/course/page.py:221 | visible (default go_label; ' ↓' appended at 217) |
| `cover.count_lessons_one` | {n} short lesson | src/course/page.py:174 | visible |
| `cover.count_lessons_other` | {n} short lessons | src/course/page.py:174 | visible |
| `cover.count_modern_recordings_one` | {n} modern recording | src/course/page.py:183 | visible |
| `cover.count_modern_recordings_other` | {n} modern recordings | src/course/page.py:183 | visible |
| `cover.count_old_recordings_one` | {n} old recording | src/course/page.py:181 | visible |
| `cover.count_old_recordings_other` | {n} old recordings | src/course/page.py:181 | visible |
| `cover.count_rendered_scores_one` | {n} score played by computer | src/course/page.py:185 | visible |
| `cover.count_rendered_scores_other` | {n} scores played by computer | src/course/page.py:185 | visible |
| `cover.fewer_dates` | Fewer ↑ | src/web/course.js:929 | visible (button, toggled) |
| `cover.guide_link` | the listening guide | src/course/page.py:213 | visible (link) |
| `cover.look_at` | Look at {rest} | src/course/page.py:200, src/course/page.py:201 | visible (caption split on the English words ' Look at ') |
| `cover.look_closer` | Look closer | src/course/page.py:201 | visible (<summary>) |
| `cover.music_by_label` | Music by | src/course/page.py:204 | visible |
| `cover.play_track` | Play {title} | src/course/page.py:208 | visible + data-label (default when chapter.json page.play_label is absent; 'The ' lowercased) |
| `cover.rendered_by` | {composer}, a score played by computer | src/course/page.py:212 | visible |
| `credit.image` | Image: {creator}, {licence}. | src/course/build.py:298, src/course/build.py:299 | visible (meanwhile card credit) |
| `credit.sound` | Sound: {creator}, {licence}. | src/course/build.py:326, src/course/build.py:327 | visible (meanwhile card credit) |
| `credits.col_date` | Date | content/_template/chapter.html:69 | visible (th) |
| `credits.col_item` | Item | content/_template/chapter.html:69 | visible (th) |
| `credits.col_licence` | Licence | content/_template/chapter.html:69 | visible (th) |
| `credits.col_made_by` | Made by | content/_template/chapter.html:69 | visible (th) |
| `credits.col_source` | Source | content/_template/chapter.html:69 | visible (th) |
| `credits.phone_by` | By  | src/web/course.css:1075 | visible (CSS content) ::before, phone |
| `credits.phone_date` | Date  | src/web/course.css:1076 | visible (CSS content) ::before, phone |
| `credits.phone_licence` | Licence  | src/web/course.css:1077 | visible (CSS content) ::before, phone |
| `credits.phone_source` | Source  | src/web/course.css:1078 | visible (CSS content) ::before, phone |
| `credits.summary` | Recordings and images | content/_template/chapter.html:67 | visible (<summary>) |
| `css.in_preparation` |  (in preparation) | src/web/course.css:379 | visible (CSS content) ::after (probably dead: nothing sets aria-disabled on .next-ch links) |
| `deeper.intro` | Score reading and harmony, for readers who want them. Open any part. | src/course/page.py:360 | visible |
| `demo.legend_accomp` | the part under the tune | src/web/course.js:63 | visible |
| `demo.legend_loud` | taller bars: louder notes | src/web/course.js:64 | visible |
| `demo.legend_off` | off the beat | src/web/course.js:62 | visible |
| `demo.legend_on` | on the beat | src/web/course.js:66 | visible |
| `demo.legend_struck` | tapering bars: struck, the sound dies away | src/web/course.js:65 | visible |
| `explorer.image_credit` | {title}, {creator}, {date}. {licence}. | src/course/build.py:687 | visible (studio module, via spec JSON) (image credit) |
| `explorer.range` | Range: {range_text}. | src/course/build.py:254 | visible (studio module, via spec JSON) (appended to more_html) |
| `explorer.recording_credit` | {title}. {creator}, {date}. {licence}. | src/course/build.py:691 | visible (studio module, via spec JSON) (recording credit_html) |
| `footer.cutoff_heading` | The cutoff | content/_template/chapter.html:94, content/_template/index.html:71 | visible |
| `footer.cutoff_text_chapter` | Nothing after 31 December 1909 goes into the model. This course reaches past it; the model does not. | content/_template/chapter.html:95 | visible |
| `footer.cutoff_text_index` | Nothing after 31 December 1909 goes into the model. | content/_template/index.html:72 | visible |
| `footer.made_heading` | How it was made | content/_template/chapter.html:90, content/_template/index.html:67 | visible |
| `footer.made_text_chapter` | Written for people, and kept apart from the project's experiments: no course text, recording or image is used to train, prompt or judge a model. Scores engraved with Verovio; sounds from FluidSynth and the MuseScore_General SoundFont. Type: Newsreader, IBM Plex Mono and the era faces (SIL OFL). Papers cut from open-access scans of period objects. | content/_template/chapter.html:91 | visible |
| `footer.made_text_index` | Written for people, and kept apart from the project's experiments: no course text, recording or image is used to train, prompt or judge a model. Type: Newsreader, IBM Plex Mono, EB Garamond, IM Fell English, Bodoni Moda, Abril Fatface, Federant and Bigelow Rules (SIL OFL). | content/_template/index.html:68 | visible |
| `footer.sources_heading` | Sources and licences | content/_template/chapter.html:86, content/_template/index.html:63 | visible |
| `footer.sources_text_chapter` | Recordings and images are in the public domain or under free licences, each credited in the table above. Every fact on the page is checked against its numbered source. | content/_template/chapter.html:87 | visible |
| `footer.sources_text_index` | Openings on the line: Polish music in Humdrum (CC BY 4.0), OpenScore Lieder (CC0), PDMX (CC BY 4.0); engraving glyphs from Verovio's Leipzig font (SIL OFL); sounds from FluidSynth and the MuseScore_General SoundFont. Papers: Bibliothèque Sainte-Geneviève, Rijksmuseum, Washington University in St. Louis, Library of Congress, Biblioteca Nacional de España (public domain). | content/_template/index.html:64 | visible |
| `glossary.summary` | Glossary · {n} terms | content/_template/chapter.html:63, src/course/build.py:390 | visible (<summary>; n via %%N_TERMS%%) |
| `guide.loading` | The listening guide loads as you reach it. | src/web/course.css:287 | visible (CSS content) ::before |
| `guide.quiet_note` | This record plays a little quieter than the others: {why} how far it can be turned up without changing the sound. | src/course/build.py:654, src/course/build.py:655, src/course/build.py:656 | visible (studio module, via spec JSON) (lede_html) |
| `guide.quiet_why_click` | a loud click on the disc limits | src/course/build.py:652 | visible (studio module, via spec JSON) ({why} fragment) |
| `guide.quiet_why_own` | its own loudest moments limit | src/course/build.py:653 | visible (studio module, via spec JSON) ({why} fragment) |
| `guide.score_label_default` | The score, as rendered. | src/course/build.py:191 | visible (studio module, via spec JSON) (score label_html of a rendered track) |
| `guide.tabs_aria` | Records | src/web/course.js:237 | aria-label |
| `heading.close_default` | What your ears can do now | src/course/page.py:404 | visible (h2 default) |
| `heading.deeper_default` | For readers who want more | src/course/page.py:359 | visible (h2 default) |
| `heading.think_default` | One record, thought through | src/course/page.py:402 | visible (h2 default) |
| `heading.turning_default` | Moments that changed the music | src/course/page.py:316 | visible (h2 default) |
| `index.after_1909` | After 1909 | src/course/page.py:1080 | visible |
| `index.after_in_experiment` | in {experiment_link} | src/course/page.py:1081 | visible |
| `index.before_the_line` | Before the line | src/course/page.py:1117 | visible |
| `index.count_instruments` | {n} instruments | src/course/page.py:950 | visible (no singular form in code) |
| `index.count_recordings` | {n} recordings | src/course/page.py:949 | visible (no singular form in code) |
| `index.count_scenes` | {n} scenes | src/course/page.py:949 | visible (no singular form in code) |
| `index.heading` | Listen | content/_template/index.html:34 | visible (h1) |
| `index.hear_opening` | Hear the opening | src/course/page.py:1068, content/_template/index.html:100 | visible (button) |
| `index.lean_in` | Lean in | src/course/page.py:1122, content/_template/index.html:53 | visible |
| `index.lean_item` | {world}, {title}, {year}. | src/course/page.py:1072 | visible |
| `index.lede_default` | A course in hearing music, one stretch of the line at a time. | src/course/page.py:1116 | visible (default; course.json lede overrides) |
| `index.open_chapter` | Open the chapter | src/course/page.py:1034, src/course/page.py:1039, src/course/page.py:1043, src/course/page.py:1050, src/course/page.py:1105 | visible |
| `index.opening_aria` | The opening of {title}, {who}, {year} | src/course/page.py:884, src/course/page.py:886 | aria-label (svg role=img) |
| `index.rail_empty` | The first chapter is on its way. | src/course/page.py:1118 | visible |
| `listen.note_default` | Times in the listening moments were measured from the recordings (beat tracking and the music's own repetitions), not marked by hand. | src/course/page.py:320, src/course/page.py:321 | visible (default listen_note) |
| `md.table_aria` | table | src/course/build.py:869 | aria-label |
| `meanwhile.bridge_tag` | Bridge | src/web/course.js:156 | visible |
| `meanwhile.earlier` | ← Earlier | src/course/page.py:351 | visible |
| `meanwhile.earlier_aria` | Earlier years | src/course/page.py:351 | aria-label |
| `meanwhile.gap_years` | · {n} years · | src/web/course.js:147 | visible |
| `meanwhile.later` | Later → | src/course/page.py:351 | visible |
| `meanwhile.later_aria` | Later years | src/course/page.py:351 | aria-label |
| `meanwhile.timeline_aria` | Timeline {from} to {to} | src/course/page.py:348 | aria-label |
| `meta.chapter_title` | {title}, {kicker} · Listen · musictheory | src/course/page.py:391, content/_template/chapter.html:6 | meta (<title>) |
| `meta.html_lang` | en | content/_template/chapter.html:2, content/_template/index.html:2 | attribute (lang) |
| `meta.index_title` | Listen · musictheory | content/_template/index.html:6 | meta (<title>) |
| `nav.before` | Before | src/course/page.py:395 | visible |
| `nav.chapter_link` | Chapter {n}&nbsp;· {title} | src/course/page.py:388 | visible |
| `nav.chapters_aria` | Chapters | src/course/page.py:395, content/_template/index.html:39 | aria-label |
| `nav.next` | Next | src/course/page.py:395 | visible |
| `notes.count_one` | {n} note | src/course/page.py:586 | visible (phone <summary>) |
| `notes.count_other` | {n} notes | src/course/page.py:586 | visible (phone <summary>) |
| `rail.scenes` | Scenes | src/course/page.py:287 | visible |
| `section.band` | The band | src/course/page.py:278, src/course/page.py:341 | visible (rail; eyebrow) |
| `section.close` | Now you can hear | src/course/page.py:280, src/course/page.py:404 | visible (rail; eyebrow) |
| `section.deeper` | Deeper | src/course/page.py:283, src/course/page.py:359 | visible (rail; eyebrow) |
| `section.how` | How this page works | src/course/page.py:268, src/course/page.py:400 | visible (rail; default how_heading) |
| `section.how_eyebrow` | Start here | src/course/page.py:400 | visible |
| `section.ideas` | Hear the ideas | src/course/page.py:276, src/course/page.py:337 | visible (rail; eyebrow) |
| `section.key_works` | What to hear next | src/course/page.py:285, src/course/page.py:375 | visible (rail; default works_heading) |
| `section.key_works_eyebrow` | Hear next | src/course/page.py:375 | visible |
| `section.listen` | Listening guide | src/course/page.py:274, src/course/page.py:322 | visible (rail; eyebrow) |
| `section.meanwhile` | Meanwhile | src/course/page.py:281, src/course/page.py:349 | visible (rail; eyebrow) |
| `section.sources` | Sources | src/course/page.py:286, content/_template/chapter.html:58 | visible (rail; eyebrow) |
| `section.story` | The story | src/course/page.py:268, src/course/page.py:307 | visible (rail; eyebrow) |
| `section.think` | Listening, out loud | src/course/page.py:270, src/course/page.py:402 | visible (rail; eyebrow) |
| `section.turning` | Turning points | src/course/page.py:272, src/course/page.py:316 | visible (rail; eyebrow) |
| `sources.heading` | Where this comes from | content/_template/chapter.html:58 | visible |
| `sources.intro` | Every fact on this page was checked against the sources below. Every recording and image is in the public domain or under a free licence. | content/_template/chapter.html:58 | visible |
| `sources.summary` | Sources · {n} notes | content/_template/chapter.html:59, src/course/build.py:441 | visible (<summary>; n via %%N_SOURCES%%) |
| `tags.lead` | {Tag}: {label} | src/course/processed.py:48, src/course/build.py:269 | visible (studio module, via spec JSON) (explorer recording label; {Tag} = tag with first letter upper-cased by code) |
| `tags.noise_reduced` | noise-reduced | src/course/processed.py:41, src/course/build.py:269, src/course/build.py:733 | visible |
| `tags.noise_reduced_and_filtered` | noise-reduced and filtered | src/course/processed.py:41, src/course/build.py:269, src/course/build.py:733 | visible |
| `tags.surface_noise_filtered` | surface noise filtered | src/course/processed.py:42, src/course/build.py:269, src/course/build.py:733 | visible |
| `tags.surface_noise_filtered_voice_lifted` | surface noise filtered, voice lifted | src/course/processed.py:42, src/course/build.py:269, src/course/build.py:733 | visible |
| `time.clip_range` | {start}–{end} | src/course/tokens.py:103, src/web/course.js:757 | visible (m:ss times) |
| `tokens.answer_label` | Answer | src/course/tokens.py:191 | visible |
| `tokens.from_chapter` | from {chapter_link}&nbsp;· {rec} | src/course/tokens.py:99, src/course/tokens.py:100, src/web/course.js:166 | visible |
| `tokens.show_answer` | Show the answer | src/course/tokens.py:113, src/web/course.js:826 | visible (button) |
| `vis.entries_aria` | Hear each entry alone | src/web/course.js:754 | aria-label |
| `vis.entry_button` | the {voice}'s {label} | src/web/course.js:757 | visible (button) |
| `vis.form_intro` | intro | src/web/course.js:703 | visible (SVG text) |
| `vis.form_intro_short` | i | src/web/course.js:703 | visible (SVG text) (abbreviation of intro) |
| `vis.legend_accomp` | strong bars: the line to follow; faint bars: the other parts | src/web/course.js:803 | visible |
| `vis.legend_accomp_unpitched` | strong bars: the pattern; faint bars: the steady part under it | src/web/course.js:803 | visible |
| `vis.legend_beat_lines` | the heavier lines are each ONE | src/web/course.js:802 | visible |
| `vis.legend_beats_dot` | each dot is a beat | src/web/course.js:797 | visible |
| `vis.legend_beats_one` | the big dots are the ONE | src/web/course.js:797 | visible |
| `vis.legend_dashed` | dashed: the notes that change | src/web/course.js:806 | visible |
| `vis.legend_dashed_unpitched` | dashed: the strokes that move | src/web/course.js:806 | visible |
| `vis.legend_form` | each block is a section; it fills as the music plays | src/web/course.js:808 | visible |
| `vis.legend_pitch` | higher bars are higher notes | src/web/course.js:801 | visible |
| `vis.legend_unpitched` | each bar is one stroke (no pitch) | src/web/course.js:800 | visible |
| `vis.legend_voices_band` | each band is one voice; higher bars are higher notes | src/web/course.js:809 | visible |
| `vis.legend_voices_bars` | strong bars: the subject; faint bars: the other lines | src/web/course.js:809 | visible |
| `vis.legend_voices_shaded` | shaded: the subject as each voice brings it in | src/web/course.js:809 | visible |
| `vis.legend_wave` | taller means louder | src/web/course.js:810 | visible |
| `vis.play_then_tap` | Play the clip, then tap | src/web/course.js:637 | visible (button) |
| `vis.tap_label` | Tap | src/web/course.js:628 | visible (studio module, via spec JSON) (SpotIt button) |
| `vis.tap_prompt_default` | Tap with the music | src/web/course.js:628 | visible (studio module, via spec JSON) (SpotIt prompt fallback) |
| `works.more_to_look_up` | More works to look up&nbsp;· {n} | src/course/page.py:373 | visible (<summary>) |
| `world.1.name` | Part-books | src/course/page.py:639, src/course/page.py:1072 | visible (lean list) |
| `world.1.note` | The top of four voices, in lozenge heads; each voice had its own book. | src/course/page.py:647, src/course/page.py:1070, src/course/page.py:1072 | visible |
| `world.1.plate` | PART-BOOKS<i>canto</i> | src/course/page.py:641, src/course/page.py:1076 | visible (HTML) |
| `world.2.name` | The copper plate | src/course/page.py:639, src/course/page.py:1072 | visible (lean list) |
| `world.2.note` | Three voices enter lowest first; the top voice comes in last, here. | src/course/page.py:649, src/course/page.py:1070, src/course/page.py:1072 | visible |
| `world.2.plate` | The Copper Plate | src/course/page.py:641, src/course/page.py:1076 | visible |
| `world.3.name` | The neoclassical plate | src/course/page.py:639, src/course/page.py:1072 | visible (lean list; world 3 has no note, so not shown today) |
| `world.3.plate` | The Neoclassical Plate | src/course/page.py:641, src/course/page.py:1076 | visible |
| `world.4.name` | The lithographed cover | src/course/page.py:640, src/course/page.py:1072 | visible (lean list) |
| `world.4.note` | It opens on one seven-note chord, E-flat major, across both hands. | src/course/page.py:652, src/course/page.py:1070, src/course/page.py:1072 | visible |
| `world.4.plate` | The Lithographed Cover | src/course/page.py:642, src/course/page.py:1076 | visible |
| `world.5.name` | The ragtime cover and the roll | src/course/page.py:640, src/course/page.py:1072 | visible (lean list) |
| `world.5.note` | This octave lands a sixteenth after the beat: “between the beats”. | src/course/page.py:654, src/course/page.py:1070, src/course/page.py:1072 | visible |
| `world.5.plate` | The Ragtime Cover and the Roll | src/course/page.py:642, src/course/page.py:1076 | visible |
| `years.range` | {from} to {to} | src/course/page.py:164, src/course/page.py:172, src/course/page.py:389, src/course/page.py:958, src/course/page.py:1030, src/course/page.py:1069, content/_template/index.html:23 | visible |
| `years.range_compact` | {from}–{to} | src/course/page.py:1030 | visible (index card kicker) |

## Hard cases

**Plurals.**
- Cover counts (`page.py:174-185`) pick singular or plural with English `'s'`; Spanish needs whole phrases per form
  ("1 grabación antigua" / "4 grabaciones antiguas": the adjective moves and agrees). Keys are split `_one`/`_other`.
- Index counts (`page.py:949-950`, `index.count_*`) have no singular at all: a chapter with one recording prints
  "1 recordings" in English today.
- `Sources · %%N_SOURCES%% notes` and `Glossary · %%N_TERMS%% terms` (`chapter.html:59, 63`, filled by
  `build.py:390, 441`) and `· {n} years ·` (`course.js:147`) always use the plural. `{n} note(s)` (`page.py:586`) and
  `All {n} dates` (`page.py:226`, only shown for more than five) are fine in practice.

**Strings that the code parses or rewrites in English.**
- The cover caption is split on the literal `" Look at "` (`page.py:200`), then rebuilt as "Look at {rest}" under a
  "Look closer" fold. A Spanish caption ("Observe ...", "Fíjese en ...") will never split, so the fold silently
  disappears; this needs a content field or a per-language marker, not just a translated key. 14 chapter.json files use
  the pattern.
- `"Play " + re.sub(r"^The ", "the ", title)` (`page.py:208`): English article handling. Spanish needs
  "Escuchar {title}" without the lowercase trick (and "El/La" agree by gender). 8 chapters set `play_label` and avoid it.
- Year ranges are built as "{from} to {to}" and later rewritten by string replace: `c["span"].replace("–", " to ")`
  (`page.py:389`) and `spantext(b).replace(" to ", "–")` (`page.py:1030`). Translating `years.range` breaks the second
  replace unless it is changed to build the compact form from the numbers. `index.html:23` hard-codes "1591 to 1909".
- `chapter_refs` (`build.py:367`) links "chapter N"/"Chapters N" in the prose with an English regex; Spanish
  "capítulo 8" will not link. The borrowed-record line uses lowercase "chapter {n}" (`build.py:735`) mid-sentence,
  separately from title-case "Chapter {n}" elsewhere.
- `_figs_into_prose` (`page.py:430-431`) matches capitalised words of an image's alt text against paragraphs, with an
  English stop list ("Portrait", "Photograph", "First", "The", ...). Not visible text, but figure placement will shift
  with Spanish alts.
- `processed.RX` (`processed.py:15-20`) is the Q-PROCTAG check's English regex over credit sentences
  ("surface noise ... filtered"); `scripts/check-proctag.py` will fail on Spanish credits unless it gets Spanish
  patterns.

**Concatenation that will not translate word for word.**
- Quiet note (`build.py:652-656`): the verb is split across the fragment and the frame ("a loud click on the disc
  *limits* how far it can be turned up"). Spanish needs two complete sentences, one per reason, not a `{why}` slot.
- `the {voice}'s {label}` (`course.js:757`): English possessive; Spanish is "{label} de {voice}" (the voice names come
  from chapter.json track `voices.names`, e.g. "soprano").
- Processing tags: lowercase in the borrowed source line (`build.py:733`), first letter upper-cased by code in the
  explorer label (`processed.py:48`). Spanish adjectives agree in gender and number with the noun they qualify
  ("ruido de superficie filtrado", "con reducción de ruido"), so a short participle tag may need rewording to stay
  neutral.
- Credit lines are punctuation templates around SOURCES.csv values: `Image: {creator}, {licence}.`,
  `Sound: {creator}, {licence}.` (`build.py:298, 326`), explorer `{title}, {creator}, {date}. {licence}.` and
  `{title}. {creator}, {date}. {licence}.` (`build.py:687, 691`). The licence names themselves come from SOURCES.csv.
- "This site's bigger experiment ... on the {experiment_link} page" (`chapter.html:76`) and "in {experiment_link}"
  (`page.py:1081`): the link sits inside the sentence; word order differs in Spanish.
- Counts and kickers joined with `&nbsp;· ` (`common.sep`) and `{name}, {year}`; fine in Spanish, but they are
  assembled in code, not in one translatable string.

**English-only dates and numbers.**
- "31 December 1909" in `bar.note`, `bar.note_sky`, and both footers (es: "31 de diciembre de 1909").
- "{from} to {to}" year ranges (es: "de 1590 a 1650" or "1590–1650").
- Times are m:ss (`tokens.py:332`, `page.py:501`, `course.js:753`), language-neutral. No thousands separators are
  printed by the code.

**Text in CSS `content:`** (`src/web/course.css`). Words: "The listening guide loads as you reach it." (287),
" (in preparation)" (379), and the phone credit labels "By ", "Date ", "Licence ", "Source " (1075-1078). These need a
`:lang(es)` override in the CSS or a move to `content: attr(data-label)`. Symbol-only values (`+`, `−`, ` ·`, `▸`,
`▾`) need nothing.

**Outside this file but visible on the same pages.**
- The studio modules (`studio-modules/modules.js`, the `MTSound` sound control) draw their own buttons and labels in
  the listening guide, explorer, FormBlocks, Strip and SpotIt. They are the studio lane's code, not extracted here.
- The explorer's chord row reads `CHORDS` from `content/<slug>/ensemble.py` ("Bb7", ...); `extract-en.py` reads only
  chapter.json, text.md and course.json, so these are in neither file (Spanish chord names differ, e.g. Si♭7).
- The credits table prints title, creator, date and licence from `assets/SOURCES.csv` (`build.py:405-406`); that text
  is in neither file either.
- `<html lang="en">` in both templates (`meta.html_lang`).
- No 404 page and no `<noscript>` text exist in course/ (searched the code, templates and scripts).

**Not included (judged not visible on a page).**
- `band.py` PARTS `label`/`gm` ("Cornet", "Trumpet (GM 57)", ...): only written to `band.json` by `band.main()`, which
  the build does not use.
- `write_derived_rows` titles ("{title} (MP3 excerpt ...)", "musictheory (render)", `OWN_LICENCE`): written to
  SOURCES.csv; the chapter credits table does not list derived rows.
- Work titles and composer names in `WORLD_PIECES` (`page.py:646-654`): names, left as they are.
- `SystemExit` and `print` messages: build output, not page text.
