/* MT_I18N (i18n/1): the strings a page's script shows, by key, in the page's language (owner, 2026-11-28: every
   published page in English and Spanish). Shared by the studio pages and the studio modules a course page installs;
   the first script to load defines it, the others reuse it.
   - add(tables, lang): tables is {en: {key: text}, es: {...}}; a page's build writes the one language it is in and
     names it, a bundle (the modules) carries both and lets the page decide;
   - the page's language: window.MT_LANG if set, else <html lang> ("es" or "es-*" is Spanish, anything else English),
     else the language add() was last told;
   - t(key, {name: value}): the text with its {name} placeholders filled; a key with no text in the page's language
     falls back to English and is logged (console.error), so a check can find it;
   - tn(key, count, {name: value}): key.one or key.other by the language's plural rule for count;
   - num(n): a number written the page's way (5,134 in English, 5.134 in Spanish). */
(function () {
  'use strict';
  if (window.MT_I18N) return;
  const tables = { en: {}, es: {} }, missing = new Set();
  let told = null;
  const lang = () => {
    const l = String(window.MT_LANG || document.documentElement.getAttribute('lang') || told || 'en').toLowerCase();
    return l === 'xx' ? 'xx' : l.startsWith('es') ? 'es' : 'en';
  };
  const add = (t, l) => { for (const [k, v] of Object.entries(t || {})) tables[k] = Object.assign(tables[k] || {}, v); if (l) told = l; };
  const t = (key, vals) => {
    const L = lang(), own = tables[L] || {};
    let s = own[key];
    if (s == null) {
      if (!missing.has(L + ':' + key)) { missing.add(L + ':' + key); console.error('i18n: no ' + L + ' text for ' + key); }
      s = tables.en[key];
      if (s == null) s = key;
    }
    return vals ? s.replace(/\{(\w+)\}/g, (m, n) => (vals[n] != null ? String(vals[n]) : m)) : s;
  };
  // tn(key, count, vals): key.one or key.other by the page language's plural rule for count (Intl.PluralRules: in
  // English and Spanish only 1 is 'one'); vals as for t(), with {n} the count unless given
  const tn = (key, count, vals) => {
    const L = lang() === 'es' ? 'es' : 'en', c = Number(count);
    const one = typeof Intl !== 'undefined' && Intl.PluralRules ? new Intl.PluralRules(L).select(c) === 'one' : c === 1;
    return t(key + (one ? '.one' : '.other'), Object.assign({ n: count }, vals || {}));
  };
  const num = (n, opts) => n == null ? '—' : Number(n).toLocaleString(lang() === 'es' ? 'es-ES' : 'en-US', opts);
  window.MT_I18N = { add, t, tn, num, lang, missing };
})();

MT_I18N.add({"en":{"modules.ab.label":"Two versions","modules.ab.switch_aria":"{variable}: now {now}. Press for {other}","modules.aid.show_answer":"Show the answer","modules.demo.era":"Era","modules.demo.era_aria":"Era","modules.demo.era_n":"Era {era}","modules.demo.kicker":"studio modules · demo","modules.demo.kit_aria":"The visual-aid kit","modules.demo.kit_kicker":"the visual-aid kit · driven by the guides above","modules.demo.lede":"Every listening-guide/1 spec of the course chapter, run by the studio's module as the course lane wrote it. Data: the course lane's; component: the studio's (SPEC.md).","modules.demo.no_era":"No era","modules.demo.page_title":"ListeningGuide · studio modules demo","modules.demo.theme":"Theme","modules.drum.agogo_high":"Agogô (high)","modules.drum.agogo_low":"Agogô (low)","modules.drum.bass_drum":"Bass drum","modules.drum.bell_tree":"Bell tree","modules.drum.bongo_high":"Bongo (high)","modules.drum.bongo_low":"Bongo (low)","modules.drum.cabasa":"Cabasa","modules.drum.castanets":"Castanets","modules.drum.chinese_cymbal":"Chinese cymbal","modules.drum.claves":"Claves","modules.drum.closed_hi_hat":"Closed hi-hat","modules.drum.conga_low":"Conga (low)","modules.drum.conga_muted":"Conga (muted)","modules.drum.conga_open":"Conga (open)","modules.drum.cowbell":"Cowbell","modules.drum.crash":"Crash","modules.drum.crash_cymbal":"Crash cymbal","modules.drum.cuica_muted":"Cuíca (muted)","modules.drum.cuica_open":"Cuíca (open)","modules.drum.floor_tom":"Floor tom","modules.drum.guiro_long":"Güiro (long)","modules.drum.guiro_short":"Güiro (short)","modules.drum.hand_clap":"Hand clap","modules.drum.high_q":"High Q","modules.drum.high_tom":"High tom","modules.drum.jingle_bell":"Jingle bell","modules.drum.low_tom":"Low tom","modules.drum.maracas":"Maracas","modules.drum.metronome_bell":"Metronome bell","modules.drum.metronome_click":"Metronome click","modules.drum.open_hi_hat":"Open hi-hat","modules.drum.pedal_hi_hat":"Pedal hi-hat","modules.drum.percussion":"Percussion","modules.drum.ride":"Ride","modules.drum.ride_bell":"Ride bell","modules.drum.ride_cymbal":"Ride cymbal","modules.drum.scratch_pull":"Scratch (pull)","modules.drum.scratch_push":"Scratch (push)","modules.drum.shaker":"Shaker","modules.drum.side_stick":"Side stick","modules.drum.slap":"Slap","modules.drum.snare":"Snare","modules.drum.splash":"Splash","modules.drum.square_click":"Square click","modules.drum.sticks":"Sticks","modules.drum.surdo_muted":"Surdo (muted)","modules.drum.surdo_open":"Surdo (open)","modules.drum.tambourine":"Tambourine","modules.drum.timbale_high":"Timbale (high)","modules.drum.timbale_low":"Timbale (low)","modules.drum.tom":"Tom","modules.drum.tom_high_mid":"Tom (high-mid)","modules.drum.triangle":"Triangle","modules.drum.triangle_open":"Triangle (open)","modules.drum.vibraslap":"Vibraslap","modules.drum.whistle_long":"Whistle (long)","modules.drum.whistle_short":"Whistle (short)","modules.drum.wood_block":"Wood block","modules.drum.wood_block_low":"Wood block (low)","modules.ens.label":"The band","modules.ens.solo_aria":"{name}: solo","modules.ens.stage_aria":"The players","modules.family.brass":"brass","modules.family.keyboard":"keyboard","modules.family.percussion":"percussion","modules.family.plucked":"plucked","modules.family.strings":"strings","modules.family.voice":"voice","modules.family.woodwind":"woodwind","modules.form.again":"again","modules.form.block_again_aria":"{label}, {from} to {to}; again: the {form} first heard at {first}","modules.form.block_aria":"{label}, {from} to {to}","modules.form.ending":"ending","modules.form.intro":"Intro","modules.form.label":"The form","modules.form.link":"link","modules.form.row_aria":"The form, section by section","modules.form.section_n":"Section {n}","modules.guide.aria":"Listening guide: {title}","modules.guide.degrees":"Degrees","modules.guide.degrees_help":"Degrees: numbers each tune note by its step in the key; 1 is the home note.","modules.guide.form.sections":"Sections","modules.guide.form.strains":"Strains","modules.guide.form_key":"Same letter, same tune.","modules.guide.form_key_dot":"A dot is a link or an ending.","modules.guide.formbar_aria":"Jump to a section","modules.guide.legend.ensemble":"One line per voice or instrument, top to bottom.","modules.guide.legend.how":"Time runs left to right; higher on the page is higher in pitch. The lit notes are the ones sounding now.","modules.guide.legend.lead":"You don’t need to read this.","modules.guide.legend.piano":"Top staff: right hand, usually the tune. Bottom staff: left hand.","modules.guide.legend.read_lead":"Read along.","modules.guide.legend.read_how":"The lit notes are the ones sounding now: follow them along the staff, turn on Note names to see each note’s name, and tap a note to hear it.","modules.guide.legend.read_how_notap":"The lit notes are the ones sounding now: follow them along the staff.","modules.guide.legend.read_how_notap_names":"The lit notes are the ones sounding now: follow them along the staff, and turn on Note names to see each note’s name.","modules.guide.legend.read_how_nonames":"The lit notes are the ones sounding now: follow them along the staff, and tap a note to hear it.","modules.guide.load.loaded":"Loaded: a note now jumps to its moment.","modules.guide.load.plays_from":"Still loading, so it plays from {time}. Choose a note again once it has loaded.","modules.guide.load.plays_on_from":"Still loading, so it plays on from {time}. Choose a note again once it has loaded.","modules.guide.load.start_only":"This copy plays only from the start: its host does not let a player jump within the file.","modules.guide.load.whole":"Loading the whole recording to start at {time}: this copy cannot jump until it has loaded.","modules.guide.more":"More below ↓","modules.guide.more_n":"{n} more below ↓","modules.guide.notes_h":"Listening notes","modules.guide.now_idle":"Press Play, or drag the staff to move through the recording","modules.guide.overlays_aria":"Listening overlays","modules.guide.score_aria":"Score, following the recording","modules.guide.score_failed":"The score could not be loaded.","modules.guide.score_loading":"Loading the score…","modules.guide.section":"Section","modules.guide.seg_aria":"{label}, at {time}","modules.guide.show":"Show","modules.guide.tap_toggle":"Tap when you hear it","modules.guide.whole_recording":"The recording","modules.hs.hear":"Hear it","modules.hs.hear_span":"Hear it ({from}–{to})","modules.hs.label":"An annotated image","modules.hs.stop":"Stop","modules.ie.aria":"Instruments","modules.ie.chips_aria":"Instruments in the band demo","modules.ie.chords":"The chords, bar by bar","modules.ie.chords_loop":"The chords, bar by bar (it loops)","modules.ie.credit_full":"Full credit","modules.ie.credit_short":"Shorter","modules.ie.demo":"Demo","modules.ie.kb_cue":"{from} to {to} · scroll sideways for every key","modules.ie.key_aria":"{name} {note}","modules.ie.loading":"Loading…","modules.ie.more":"More","modules.ie.pads_aria":"{name}: play a sound","modules.ie.play_band":"Play the band","modules.ie.play_note":"Play a note","modules.ie.play_sound":"Play a sound","modules.ie.presets":"Presets","modules.ie.presets_aria":"Presets","modules.ie.record":"Hear it on record","modules.ie.record_stop":"Stop the record","modules.ie.stop":"Stop","modules.ie.who":"Who plays","modules.kit.event_composed":"{title} composed","modules.kit.event_recorded":"{title} recorded","modules.kit.form_title":"Form · {title}","modules.kit.spot_title":"Spot it · {title}","modules.kit.strip_title":"Strip · {title}","modules.kit.timeline_title":"The guides in time","modules.lf.illustrative":"Illustrative sample","modules.lf.label":"A live figure","modules.lf.page_title":"Live figure","modules.lf.prev_aria":"Previous step","modules.lf.sources_aria":"Sources","modules.lf.step_n":"Step {n}","modules.lf.step_next_aria":"Step {n} of {total}: next step","modules.lf.step_of":"Step {n} of {total}","modules.lf.try":"Press a step to run it; hover or tap a part to see what it is.","modules.note.a":"A","modules.note.a_flat":"A♭","modules.note.b":"B","modules.note.b_flat":"B♭","modules.note.c":"C","modules.note.c_sharp":"C♯","modules.note.d":"D","modules.note.e":"E","modules.note.e_flat":"E♭","modules.note.f":"F","modules.note.f_sharp":"F♯","modules.note.g":"G","modules.quiz.keep_listening":"Keep listening. When it ends, or when you are ready, show the answers.","modules.quiz.legend_accents":"the accents","modules.quiz.n":"Quiz {n}","modules.quiz.pick_aria":"Which quiz","modules.quiz.prompt":"Tap on each note that lands between the beats.","modules.quiz.start_hint":"Press Play, then tap (or press T) each time you hear it.","modules.ring.play":"Play","modules.ring.stop":"Stop","modules.spot.keep_listening":"Keep listening. The answers show when the passage ends.","modules.spot.label":"Tap when you hear it","modules.spot.legend_targets":"the targets","modules.spot.prompt":"Press Play, then tap each time you hear it.","modules.spot.start_hint":"Press Play (or the pad), then tap, or press T, each time you hear it.","modules.strip.degree":"degree {degree}","modules.strip.label":"Score strip","modules.strip.list_aria":"Every note on this strip","modules.strip.no_score.long":"No score for this record: its sections only","modules.strip.no_score.mid":"No score for this record","modules.strip.no_score.short":"No score","modules.strip.position_aria":"Position in the recording","modules.tap.again":"Start again","modules.tap.label":"Tap","modules.tap.label_count":"{label} · {n}","modules.tap.legend_taps":"your taps","modules.tap.result":"You caught {hits} of {total} (each within {secs} s).","modules.tap.result_extra.one":"You caught {hits} of {total}, with {extra} extra tap (each within {secs} s).","modules.tap.result_extra.other":"You caught {hits} of {total}, with {extra} extra taps (each within {secs} s).","modules.tap.show_answers":"Show the answers","modules.timeline.label":"Timeline","modules.timeline.list_aria":"Every event","modules.xray.big_play":"Play","modules.xray.drawn_default":"The inside is drawn: a generic mechanism of this kind of object, not this machine.","modules.xray.frame_title":"{title}, its inside drawn","modules.xray.frame_title_untitled":"The film, its inside drawn","modules.xray.label":"A machine, seen through","modules.xray.pads_aria":"Hear one event of a kind","modules.xray.page_title":"{title} · seen through","modules.xray.parts_aria":"The parts drawn","modules.xray.play_aria":"Play: {title}","modules.xray.play_aria_untitled":"Play: the film","modules.xray.poster_alt":"{title}, with its inside drawn","modules.xray.poster_alt_untitled":"The machine, with its inside drawn","modules.xray.receipt_unverified":"receipt not verified (development page)","modules.xray.title_default":"X-ray","modules.guide.now_label":"Now","modules.guide.legend_more":"Want to learn? Reading music →","modules.read.names":"Note names","modules.read.speed":"Speed","modules.read.speed_aria":"Playback speed","modules.read.score_tap_aria":"Score. Click or tap a note to hear it; the arrow keys move from note to note, and Enter or Space plays it.","modules.read.step.c":"C","modules.read.step.d":"D","modules.read.step.e":"E","modules.read.step.f":"F","modules.read.step.g":"G","modules.read.step.a":"A","modules.read.step.b":"B","modules.ta.hear":"Hear it","modules.ta.hear_again":"Hear it again","modules.ta.start":"Your turn: tap along","modules.ta.prompt":"Hear the bars once with the notes lit. Then press “Your turn”: one bar of clicks counts you in, and you tap each note as the clicks keep the beat.","modules.ta.counting":"Listen: one bar of clicks, then tap.","modules.ta.go":"Tap each note now.","modules.ta.done":"Your taps are the rings, under the notes they belong to. Hear it again and compare.","modules.ta.none":"No taps this time. Press “Your turn” to try again.","modules.ta.legend_notes":"the notes","sound.mute.narrow_off_aria":"Sound off: volume and mute","sound.mute.narrow_on_aria":"Sound on: volume and mute","sound.mute.off_aria":"Sound off, press to turn on","sound.mute.off_title":"Sound off (M)","sound.mute.on_aria":"Sound on, press to mute","sound.mute.on_title":"Sound on (M)","sound.note.off":"Sound is off","sound.note.turn_on":"Turn on","sound.settings.aria":"Sound settings","sound.sheet.aria":"Sound","sound.sheet.mute":"Mute","sound.sheet.volume":"Volume","sound.volume.aria":"Volume","sound.volume.valuetext":"{pct}%","sound.volume.valuetext_muted":"{pct}%, muted"},"es":{"modules.ab.label":"Dos versiones","modules.ab.switch_aria":"{variable}: ahora {now}. Pulsa para {other}","modules.aid.show_answer":"Ver la respuesta","modules.demo.era":"Época","modules.demo.era_aria":"Época","modules.demo.era_n":"Época {era}","modules.demo.kicker":"módulos del estudio · demo","modules.demo.kit_aria":"El kit de ayudas visuales","modules.demo.kit_kicker":"el kit de ayudas visuales · guiado por las guías de arriba","modules.demo.lede":"Cada especificación listening-guide/1 del capítulo del curso, ejecutada por el módulo del estudio tal como la escribió el equipo del curso. Datos: los del curso; componente: el del estudio (SPEC.md).","modules.demo.no_era":"Sin época","modules.demo.page_title":"ListeningGuide · demo de los módulos del estudio","modules.demo.theme":"Tema","modules.drum.agogo_high":"Agogó (agudo)","modules.drum.agogo_low":"Agogó (grave)","modules.drum.bass_drum":"Bombo","modules.drum.bell_tree":"Árbol de campanas","modules.drum.bongo_high":"Bongó (agudo)","modules.drum.bongo_low":"Bongó (grave)","modules.drum.cabasa":"Cabasa","modules.drum.castanets":"Castañuelas","modules.drum.chinese_cymbal":"Platillo chino","modules.drum.claves":"Claves","modules.drum.closed_hi_hat":"Hi-hat cerrado","modules.drum.conga_low":"Conga (grave)","modules.drum.conga_muted":"Conga (apagada)","modules.drum.conga_open":"Conga (abierta)","modules.drum.cowbell":"Cencerro","modules.drum.crash":"Crash","modules.drum.crash_cymbal":"Platillo crash","modules.drum.cuica_muted":"Cuíca (apagada)","modules.drum.cuica_open":"Cuíca (abierta)","modules.drum.floor_tom":"Tom de piso","modules.drum.guiro_long":"Güiro (largo)","modules.drum.guiro_short":"Güiro (corto)","modules.drum.hand_clap":"Palmada","modules.drum.high_q":"High Q","modules.drum.high_tom":"Tom agudo","modules.drum.jingle_bell":"Cascabel","modules.drum.low_tom":"Tom grave","modules.drum.maracas":"Maracas","modules.drum.metronome_bell":"Metrónomo (timbre)","modules.drum.metronome_click":"Metrónomo (clic)","modules.drum.open_hi_hat":"Hi-hat abierto","modules.drum.pedal_hi_hat":"Hi-hat de pedal","modules.drum.percussion":"Percusión","modules.drum.ride":"Ride","modules.drum.ride_bell":"Campana del ride","modules.drum.ride_cymbal":"Platillo ride","modules.drum.scratch_pull":"Scratch (tirar)","modules.drum.scratch_push":"Scratch (empujar)","modules.drum.shaker":"Shaker","modules.drum.side_stick":"Golpe de aro","modules.drum.slap":"Slap","modules.drum.snare":"Redoblante","modules.drum.splash":"Splash","modules.drum.square_click":"Clic cuadrado","modules.drum.sticks":"Baquetas","modules.drum.surdo_muted":"Surdo (apagado)","modules.drum.surdo_open":"Surdo (abierto)","modules.drum.tambourine":"Pandereta","modules.drum.timbale_high":"Timbal (agudo)","modules.drum.timbale_low":"Timbal (grave)","modules.drum.tom":"Tom","modules.drum.tom_high_mid":"Tom (medio agudo)","modules.drum.triangle":"Triángulo","modules.drum.triangle_open":"Triángulo (abierto)","modules.drum.vibraslap":"Vibraslap","modules.drum.whistle_long":"Silbato (largo)","modules.drum.whistle_short":"Silbato (corto)","modules.drum.wood_block":"Bloque de madera","modules.drum.wood_block_low":"Bloque (grave)","modules.ens.label":"La banda","modules.ens.solo_aria":"{name}: solo","modules.ens.stage_aria":"Los músicos","modules.family.brass":"Metales","modules.family.keyboard":"Teclado","modules.family.percussion":"Percusión","modules.family.plucked":"Cuerda pulsada","modules.family.strings":"Cuerdas","modules.family.voice":"Voz","modules.family.woodwind":"Maderas","modules.form.again":"bis","modules.form.block_again_aria":"{label}, de {from} a {to}; bis: la {form} que se oyó primero en {first}","modules.form.block_aria":"{label}, de {from} a {to}","modules.form.ending":"final","modules.form.intro":"Intro","modules.form.label":"La forma","modules.form.link":"enlace","modules.form.row_aria":"La forma, sección por sección","modules.form.section_n":"Sección {n}","modules.guide.aria":"Guía de escucha: {title}","modules.guide.degrees":"Grados","modules.guide.degrees_help":"Grados: numera cada nota de la melodía según su grado en la tonalidad; el 1 es la nota de casa.","modules.guide.form.sections":"Secciones","modules.guide.form.strains":"Secciones","modules.guide.form_key":"Misma letra, misma melodía.","modules.guide.form_key_dot":"Un punto es un enlace o un final.","modules.guide.formbar_aria":"Ir a una sección","modules.guide.legend.ensemble":"Una línea por voz o instrumento, de arriba abajo.","modules.guide.legend.how":"El tiempo corre de izquierda a derecha; más arriba en la página es más agudo. Las notas iluminadas son las que suenan ahora.","modules.guide.legend.lead":"No necesitas saber leer esto.","modules.guide.legend.piano":"Pentagrama de arriba: mano derecha, por lo general la melodía. Pentagrama de abajo: mano izquierda.","modules.guide.legend.read_lead":"Lee mientras suena.","modules.guide.legend.read_how":"Las notas iluminadas son las que suenan ahora: síguelas por el pentagrama, activa Nombres de notas para ver el nombre de cada nota y toca una nota para oírla.","modules.guide.legend.read_how_notap":"Las notas iluminadas son las que suenan ahora: síguelas por el pentagrama.","modules.guide.legend.read_how_notap_names":"Las notas iluminadas son las que suenan ahora: síguelas por el pentagrama y activa Nombres de notas para ver el nombre de cada nota.","modules.guide.legend.read_how_nonames":"Las notas iluminadas son las que suenan ahora: síguelas por el pentagrama y toca una nota para oírla.","modules.guide.load.loaded":"Cargada: ahora una nota salta a su momento.","modules.guide.load.plays_from":"Todavía está cargando, así que suena desde {time}. Vuelve a elegir una nota cuando haya cargado.","modules.guide.load.plays_on_from":"Todavía está cargando, así que sigue sonando desde {time}. Vuelve a elegir una nota cuando haya cargado.","modules.guide.load.start_only":"Esta copia solo suena desde el principio: su servidor no deja que un reproductor salte dentro del archivo.","modules.guide.load.whole":"Cargando la grabación entera para empezar en {time}: esta copia no puede saltar hasta que haya cargado.","modules.guide.more":"Más abajo ↓","modules.guide.more_n":"{n} más abajo ↓","modules.guide.notes_h":"Notas de escucha","modules.guide.now_idle":"Pulsa Escuchar, o arrastra el pentagrama para moverte por la grabación","modules.guide.overlays_aria":"Capas de escucha","modules.guide.score_aria":"Partitura que sigue la grabación","modules.guide.score_failed":"No se pudo cargar la partitura.","modules.guide.score_loading":"Cargando la partitura…","modules.guide.section":"Sección","modules.guide.seg_aria":"{label}, en {time}","modules.guide.show":"Mostrar","modules.guide.tap_toggle":"Marca cuando lo oigas","modules.guide.whole_recording":"La grabación","modules.hs.hear":"Escúchalo","modules.hs.hear_span":"Escúchalo ({from}–{to})","modules.hs.label":"Una imagen comentada","modules.hs.stop":"Detener","modules.ie.aria":"Instrumentos","modules.ie.chips_aria":"Instrumentos de la demo de la banda","modules.ie.chords":"Los acordes, compás a compás","modules.ie.chords_loop":"Los acordes, compás a compás (se repite)","modules.ie.credit_full":"Crédito total","modules.ie.credit_short":"Más corto","modules.ie.demo":"Demo","modules.ie.kb_cue":"{from} a {to} · desliza a los lados para ver todas las teclas","modules.ie.key_aria":"{name} {note}","modules.ie.loading":"Cargando…","modules.ie.more":"Más","modules.ie.pads_aria":"{name}: toca un sonido","modules.ie.play_band":"Toca la banda","modules.ie.play_note":"Toca una nota","modules.ie.play_sound":"Toca un sonido","modules.ie.presets":"Ajustes","modules.ie.presets_aria":"Ajustes predefinidos","modules.ie.record":"Escúchalo en disco","modules.ie.record_stop":"Detener el disco","modules.ie.stop":"Detener","modules.ie.who":"Quién toca","modules.kit.event_composed":"{title}, compuesta","modules.kit.event_recorded":"{title}, grabada","modules.kit.form_title":"Forma · {title}","modules.kit.spot_title":"Encuéntralo · {title}","modules.kit.strip_title":"Franja · {title}","modules.kit.timeline_title":"Las guías en el tiempo","modules.lf.illustrative":"Muestra ilustrativa","modules.lf.label":"Una figura viva","modules.lf.page_title":"Figura viva","modules.lf.prev_aria":"Paso anterior","modules.lf.sources_aria":"Fuentes","modules.lf.step_n":"Paso {n}","modules.lf.step_next_aria":"Paso {n} de {total}: paso siguiente","modules.lf.step_of":"Paso {n} de {total}","modules.lf.try":"Pulsa un paso para ejecutarlo; pasa el cursor o toca una parte para ver qué es.","modules.note.a":"La","modules.note.a_flat":"La♭","modules.note.b":"Si","modules.note.b_flat":"Si♭","modules.note.c":"Do","modules.note.c_sharp":"Do♯","modules.note.d":"Re","modules.note.e":"Mi","modules.note.e_flat":"Mi♭","modules.note.f":"Fa","modules.note.f_sharp":"Fa♯","modules.note.g":"Sol","modules.quiz.keep_listening":"Sigue escuchando. Cuando termine, o cuando estés listo, muestra las respuestas.","modules.quiz.legend_accents":"los acentos","modules.quiz.n":"Prueba {n}","modules.quiz.pick_aria":"Qué prueba","modules.quiz.prompt":"Marca cada nota que cae entre los pulsos.","modules.quiz.start_hint":"Pulsa Escuchar y luego marca (o pulsa T) cada vez que lo oigas.","modules.ring.play":"Escuchar","modules.ring.stop":"Detener","modules.spot.keep_listening":"Sigue escuchando. Las respuestas aparecen cuando termina el pasaje.","modules.spot.label":"Marca cuando lo oigas","modules.spot.legend_targets":"los objetivos","modules.spot.prompt":"Pulsa Escuchar y luego marca cada vez que lo oigas.","modules.spot.start_hint":"Pulsa Escuchar (o el botón grande) y luego marca, o pulsa T, cada vez que lo oigas.","modules.strip.degree":"grado {degree}","modules.strip.label":"Franja de partitura","modules.strip.list_aria":"Todas las notas de esta franja","modules.strip.no_score.long":"Este disco no tiene partitura: solo sus secciones","modules.strip.no_score.mid":"Este disco no tiene partitura","modules.strip.no_score.short":"Sin partitura","modules.strip.position_aria":"Posición en la grabación","modules.tap.again":"Otra vez","modules.tap.label":"Marca","modules.tap.label_count":"{label} · {n}","modules.tap.legend_taps":"tus marcas","modules.tap.result":"Acertaste {hits} de {total} (cada una a menos de {secs} s).","modules.tap.result_extra.one":"Acertaste {hits} de {total}, con {extra} marca de más (cada una a menos de {secs} s).","modules.tap.result_extra.other":"Acertaste {hits} de {total}, con {extra} marcas de más (cada una a menos de {secs} s).","modules.tap.show_answers":"Ver las respuestas","modules.timeline.label":"Cronología","modules.timeline.list_aria":"Todos los acontecimientos","modules.xray.big_play":"Escuchar","modules.xray.drawn_default":"El interior está dibujado: un mecanismo genérico de este tipo de objeto, no de esta máquina.","modules.xray.frame_title":"{title}, con su interior dibujado","modules.xray.frame_title_untitled":"La película, con su interior dibujado","modules.xray.label":"Una máquina, vista por dentro","modules.xray.pads_aria":"Escucha un suceso de cada tipo","modules.xray.page_title":"{title} · vista por dentro","modules.xray.parts_aria":"Las partes dibujadas","modules.xray.play_aria":"Reproducir: {title}","modules.xray.play_aria_untitled":"Reproducir: la película","modules.xray.poster_alt":"{title}, con su interior dibujado","modules.xray.poster_alt_untitled":"La máquina, con su interior dibujado","modules.xray.receipt_unverified":"recibo no verificado (página de desarrollo)","modules.xray.title_default":"Rayos X","modules.guide.now_label":"Ahora","modules.guide.legend_more":"¿Quieres aprender? Leer música →","modules.read.names":"Nombres de notas","modules.read.speed":"Velocidad","modules.read.speed_aria":"Velocidad de reproducción","modules.read.score_tap_aria":"Partitura. Haz clic o toca una nota para oírla; las teclas de flecha pasan de una nota a otra, y Enter o la barra espaciadora la hacen sonar.","modules.read.step.c":"do","modules.read.step.d":"re","modules.read.step.e":"mi","modules.read.step.f":"fa","modules.read.step.g":"sol","modules.read.step.a":"la","modules.read.step.b":"si","modules.ta.hear":"Escúchalo","modules.ta.hear_again":"Escúchalo otra vez","modules.ta.start":"Tu turno: a marcar","modules.ta.prompt":"Escucha los compases una vez, con las notas iluminadas. Luego pulsa “Tu turno”: un compás de clics te da la entrada y marcas cada nota mientras los clics llevan el pulso.","modules.ta.counting":"Escucha: un compás de clics y luego marca.","modules.ta.go":"Marca cada nota ahora.","modules.ta.done":"Tus marcas son los anillos, debajo de las notas a las que corresponden. Escúchalo otra vez y compara.","modules.ta.none":"Esta vez no hubo marcas. Pulsa “Tu turno” para intentarlo de nuevo.","modules.ta.legend_notes":"las notas","sound.mute.narrow_off_aria":"Sonido apagado: volumen y silencio","sound.mute.narrow_on_aria":"Sonido encendido: volumen y silencio","sound.mute.off_aria":"Sonido apagado, pulsa para encenderlo","sound.mute.off_title":"Sonido apagado (M)","sound.mute.on_aria":"Sonido encendido, pulsa para silenciar","sound.mute.on_title":"Sonido encendido (M)","sound.note.off":"Sonido apagado","sound.note.turn_on":"Encender","sound.settings.aria":"Ajustes de sonido","sound.sheet.aria":"Sonido","sound.sheet.mute":"Silenciar","sound.sheet.volume":"Volumen","sound.volume.aria":"Volumen","sound.volume.valuetext":"{pct} %","sound.volume.valuetext_muted":"{pct} %, silenciado"}});
/* MTSound (sound/2): the page's one sound bus (director's sound rules, 2026-11-24; the control: design spec 3.4,
   section 11). Shared by every player, demo and aid on a page (studio pages and studio modules alike; the first
   script to load defines it, the others reuse it):
   - level(): the volume (first play 0.7 of full, then the visitor's choice, kept in localStorage) times mute;
   - mute with the control or the M key, kept for the tab's session only (sessionStorage): a mute from an earlier
     visit never silences a later one (design QA X6, 2026-11-25); a player started while muted makes the control say
     so ("Sound is off", with a button to turn it on); muted while the tab is hidden, restored on return only if sound
     was on;
     volume and mute changes ramp over 120 ms;
   - claim(player | stopFn): one sound at a time: starting a player fades the others out;
   - media (<audio>): play(au, {onsetMs, fadeIn}), pause(au), jumped(au): 0.5 s fade in on every start and jump (or
     opts.fadeIn seconds), 0.15 s fade out on pause and stop; duck(au, k) scales one element (crossfades, solos);
     playClip(src, t0, t1, opts), opts.fadeIn too: a clip that starts on a note's own onset (a tapped note) passes a
     short one, so its attack is heard at full level (studio sound gate on course pub-cc81a3e, 2026-12-02: with 0.5 s
     a tapped plate note sounded 3.5-11.6 dB below the same note in Play);
   - Web Audio sources (decoded buffers, synths): context() is the page's AudioContext and output() a GainNode at the
     bus level, behind a peak-only safety limiter; fadeIn(gain) and fadeOut(gain) give the same fades on any gain;
   - control({narrow, labels}): the sound control for the shared chrome (a glyph, a slider that opens beside it, a sheet
     on the phone); narrow: the media query at which it is one 44 px button opening the sheet (default '(max-width:380px)';
     the home bar passes '(max-width:519px)'); labels: a host's own words by key (as in SOUND_TEXT below). Its words come
     from the page's catalogue (MT_I18N) when there is one, else from SOUND_TEXT in the page's <html lang> (en, es).
   - ask(button, {slot, anchor}): a Play pressed while muted shows "Sound is off · Turn on" beside it (or in a host's slot,
     or over its anchor's corner) and plays only once turned on
     (resolves true; false if left muted); every [data-sm-play] / [data-mt-play] button goes through it on its own.
   - a pause on its way always lands (a second pause or another owner's claim never puts it off); a press (pointerdown,
     keydown, click) wakes the page's AudioContext in the capture phase, before any host's handler (Safari's rule).
   Sound never starts here: players start on a user gesture. */
(function () {
'use strict';
if (window.MTSound) return;
// the control's words: from the page's catalogue (web/i18n.js and the page's table, on studio and course pages), else
// from the two tables below (a page that copies sound.js alone, e.g. the home page: <html lang> "es…" picks Spanish),
// and a host's own labels win over both (control({labels: {'mute.on_aria': ...}}), keys as below). The tables are the
// catalogue's sound.* texts (src/studio/i18n/<lang>/sound.json; tests/test_sound_labels.py keeps them equal).
const SOUND_TEXT = { en: {"mute.narrow_off_aria":"Sound off: volume and mute","mute.narrow_on_aria":"Sound on: volume and mute","mute.off_aria":"Sound off, press to turn on","mute.off_title":"Sound off (M)","mute.on_aria":"Sound on, press to mute","mute.on_title":"Sound on (M)","note.off":"Sound is off","note.turn_on":"Turn on","settings.aria":"Sound settings","sheet.aria":"Sound","sheet.mute":"Mute","sheet.volume":"Volume","volume.aria":"Volume","volume.valuetext":"{pct}%","volume.valuetext_muted":"{pct}%, muted"},
  es: {"mute.narrow_off_aria":"Sonido apagado: volumen y silencio","mute.narrow_on_aria":"Sonido encendido: volumen y silencio","mute.off_aria":"Sonido apagado, pulsa para encenderlo","mute.off_title":"Sonido apagado (M)","mute.on_aria":"Sonido encendido, pulsa para silenciar","mute.on_title":"Sonido encendido (M)","note.off":"Sonido apagado","note.turn_on":"Encender","settings.aria":"Ajustes de sonido","sheet.aria":"Sonido","sheet.mute":"Silenciar","sheet.volume":"Volumen","volume.aria":"Volumen","volume.valuetext":"{pct} %","volume.valuetext_muted":"{pct} %, silenciado"} };
const T = (k, v, labels) => {
  const short = k.replace(/^sound\./, '');
  let s = labels && labels[short] != null ? String(labels[short]) : null;
  if (s == null && window.MT_I18N) return MT_I18N.t(k, v);
  if (s == null) { const l = String(window.MT_LANG || document.documentElement.getAttribute('lang') || 'en').toLowerCase(); s = (SOUND_TEXT[l.startsWith('es') ? 'es' : 'en'] || SOUND_TEXT.en)[short]; }
  if (s == null) s = SOUND_TEXT.en[short] || k;
  return v ? s.replace(/\{(\w+)\}/g, (m, n) => (v[n] != null ? String(v[n]) : m)) : s;
};
const KV = 'mt-volume', KM = 'mt-muted';
const store = k => { try { return k === KM ? sessionStorage : localStorage; } catch (e) { return null; } };  // mute: this session only
const read = (k, d) => { try { const v = store(k).getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
const save = (k, v) => { try { store(k).setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } };
try { localStorage.removeItem(KM); } catch (e) { /* private mode */ }  // a mute an earlier version kept across visits
let vol = Math.min(1, Math.max(0, +read(KV, 0.7))), muted = !!read(KM, false), hidden = document.hidden;
if (!isFinite(vol)) vol = 0.7;
const subs = new Set(), players = new Set(), controls = new Set();
// an owner: {fadeOut()} or a plain stop function (wrapped once, so the same function is the same owner)
const own = p => (typeof p === 'function' ? (p._mtP || (p._mtP = { fadeOut: p })) : p);
const level = () => (muted || hidden ? 0 : vol);
const notify = () => { for (const f of subs) { try { f(level()); } catch (e) { /* a gone player */ } } for (const c of controls) c._sync(); };
const FADE_IN = 0.5, FADE_OUT = 0.15, SWITCH = 0.12;
const S = {
  version: 'sound/2', FADE_IN, FADE_OUT, SWITCH,
  level, get volume() { return vol; }, get muted() { return muted; },
  setVolume(v) { v = +v; if (!isFinite(v)) return; vol = Math.min(1, Math.max(0, v)); if (vol > 0 && muted) muted = false; save(KV, vol); save(KM, muted); notify(); },
  setMuted(m) { muted = !!m; save(KM, muted); notify(); },
  toggle() { S.setMuted(!muted); },
  on(f) { subs.add(f); return () => subs.delete(f); },
  // one sound at a time: a player registers {fadeOut()} (or a plain stop function) and claims the bus when it starts
  claim(p) {
    p = own(p);
    if (muted) for (const c of controls) c._nudge();  // a player started while muted: the control says so
    for (const o of players) if (o !== p) { try { o.fadeOut(); } catch (e) { /* gone */ } }
    players.add(p); return p;
  },
  release(p) { players.delete(own(p)); },
};

// ---- the page's AudioContext and the bus output for Web Audio sources
const AC = window.AudioContext || window.webkitAudioContext;
let mctx = null, outG = null;
S.context = () => { if (!mctx && AC) mctx = new AC(); return mctx; };
S.output = () => {
  if (outG) return outG;
  const c = S.context(); if (!c) return null;
  const lim = c.createDynamicsCompressor();  // a peak-only safety limiter: it never acts at the calibrated level
  lim.threshold.value = -1; lim.knee.value = 0; lim.ratio.value = 20; lim.attack.value = 0.003; lim.release.value = 0.1;
  outG = c.createGain(); outG.gain.value = level(); outG.connect(lim); lim.connect(c.destination);
  subs.add(l => { const t = c.currentTime; outG.gain.cancelScheduledValues(t); outG.gain.setValueAtTime(outG.gain.value, t); outG.gain.linearRampToValueAtTime(l, t + SWITCH); });
  return outG;
};
const paramRamp = (p, from, to, secs) => {
  const c = S.context(), t = c.currentTime; p.cancelScheduledValues(t);
  p.setValueAtTime(Math.max(0.0001, from == null ? p.value : from), t); p.linearRampToValueAtTime(Math.max(0.0001, to), t + secs);
};
// any GainNode (between a source and output()): fadeIn from silence to 1 (0.5 s; with onsetMs/startMs, until 0.5 s
// past the onset), fadeOut to silence (0.15 s; resolves when done, so the caller can stop its source)
S.fadeIn = (g, opts = {}) => {
  const c = S.context(); if (c.state === 'suspended') c.resume();
  const extra = opts.onsetMs != null && (opts.startMs || 0) < opts.onsetMs ? (opts.onsetMs - (opts.startMs || 0)) / 1000 : 0;
  paramRamp(g.gain, 0, opts.to == null ? 1 : opts.to, FADE_IN + extra);
};
S.fadeOut = (g, opts = {}) => new Promise(res => { paramRamp(g.gain, null, 0, opts.secs || FADE_OUT); setTimeout(res, (opts.secs || FADE_OUT) * 1000 + 20); });

// ---- media (an <audio> or Audio): fade in on every start and jump, fade out on pause and stop, at the bus level
// times the element's duck (1 unless a crossfade or solo turned it down). Through a Web Audio gain on a served page
// (iOS ignores media volume); the element's volume on a page from disk.
const live = new Set();
const lv = au => level() * (au._mtDuck == null ? 1 : au._mtDuck);
function node(au) {
  if (au._mtTried) return au._mtGain || null;
  au._mtTried = true;
  if (location.protocol === 'file:' || !AC) return null;
  try { const c = S.context(), src = c.createMediaElementSource(au), g = c.createGain(); src.connect(g); g.connect(c.destination); au._mtGain = g; return g; } catch (e) { return null; }
}
function ramp(au, from, to, secs) {
  const g = node(au);
  if (g) { if (mctx.state === 'suspended') mctx.resume(); paramRamp(g.gain, from, to, secs); return; }
  cancelAnimationFrame(au._mtRaf); const v0 = from == null ? au.volume : from, t0 = performance.now();
  const step = () => { const k = Math.min(1, (performance.now() - t0) / (secs * 1000)); au.volume = Math.min(1, Math.max(0, v0 + (to - v0) * k)); if (k < 1) au._mtRaf = requestAnimationFrame(step); };
  step();
}
// fade in from silence; with onsetMs (the record's first musical onset, after any surface noise) the fade lasts until
// FADE_IN past it, so a band entering after hiss does not burst in
// secs: the fade's length (default FADE_IN; at least 5 ms, so a fade of 0 still ramps)
function fadeIn(au, onsetMs, secs) {
  const t = (au.currentTime || 0) * 1000, extra = onsetMs != null && t < onsetMs ? (onsetMs - t) / 1000 : 0;
  const f = typeof secs === 'number' && secs >= 0 ? Math.max(0.005, secs) : FADE_IN;
  ramp(au, 0, lv(au), f + extra);
}
// opts.owner: the host's own stop object or function, so the host never claims a second time for the same sound
// (a second claim with another owner would fade out the sound just started)
S.play = (au, opts = {}) => {  // claim the bus (others fade out), then start with a fade
  clearTimeout(au._mtPause); au._mtPause = 0;
  if (opts.owner) au._mtOwner = own(opts.owner);
  if (!au._mtOwner) au._mtOwner = { fadeOut: () => S.pause(au) };
  S.claim(au._mtOwner); live.add(au);
  fadeIn(au, opts.onsetMs, opts.fadeIn);
  return au.play();
};
// a pause on its way lands: a second pause (or a claim by another owner) while it fades does not put it off (owner
// report 2026-11-30: a host that claimed the bus on every frame held a guide at gain 0 with its clock running, and
// Stop never landed); only a play cancels it
S.pause = au => {
  live.delete(au);
  if (au.paused || au._mtPause) return;
  ramp(au, null, 0, FADE_OUT); au._mtPause = setTimeout(() => { au._mtPause = 0; au.pause(); }, FADE_OUT * 1000 + 20);
};
S.jumped = (au, opts = {}) => { if (!au.paused) fadeIn(au, opts.onsetMs, opts.fadeIn); };  // after a seek or cue jump while playing
S.duck = (au, k, secs = SWITCH) => { au._mtDuck = Math.min(1, Math.max(0, +k)); if (!au.paused) ramp(au, null, lv(au), secs); };
// a span of a recording, through the bus: fades in at t0 (0.5 s, or opts.fadeIn s), fades out so it is silent at t1, then stops.
// Returns {audio, stop(), done}; opts.onProgress(ms) while it plays, opts.onEnd() once it has stopped.
const clips = new Map();
S.playClip = (src, t0 = 0, t1 = null, opts = {}) => {
  // a small pool of elements per recording: a second clip from the same record takes an idle element, so the one
  // sounding still gets its 0.15 s fade out (course lane, sound-check S4)
  let pool = clips.get(src);
  if (!pool) { pool = []; clips.set(src, pool); if (clips.size > 12) clips.delete(clips.keys().next().value); }
  let au = pool.find(a => a.paused);
  if (!au) { au = new Audio(); au.preload = 'auto'; au.src = src; pool.push(au); if (pool.length > 3) { const k = pool.findIndex(a => a.paused && a !== au); if (k >= 0) pool.splice(k, 1); } }
  for (const ps of clips.values()) for (const a of ps) if (a !== au && !a.paused) S.pause(a);
  au._mtOwner = null;
  let raf = 0, over = false, resolve; const done = new Promise(r => { resolve = r; });
  const finish = () => { if (over) return; over = true; cancelAnimationFrame(raf); au.removeEventListener('pause', onPause); resolve(); opts.onEnd && opts.onEnd(); };
  const onPause = () => finish();
  const tick = () => {
    const ms = au.currentTime * 1000; opts.onProgress && opts.onProgress(ms);
    if (t1 != null && ms >= t1 - FADE_OUT * 1000) { S.pause(au); return; }
    if (!au.paused) raf = requestAnimationFrame(tick);
  };
  au._mtOwner = opts.owner ? own(opts.owner) : { fadeOut: () => S.pause(au) };  // this call's owner
  const go = () => { au.currentTime = Math.max(0, t0) / 1000; au.addEventListener('pause', onPause); S.play(au, { onsetMs: opts.onsetMs, fadeIn: opts.fadeIn }).then(() => { raf = requestAnimationFrame(tick); }).catch(finish); };
  if (au.readyState >= 1) go(); else au.addEventListener('loadedmetadata', go, { once: true });
  return { audio: au, done, owner: au._mtOwner, stop: () => { if (!au.paused) S.pause(au); else finish(); } };
};
subs.add(() => { for (const au of live) if (!au.paused) ramp(au, null, lv(au), SWITCH); });  // volume, mute, tab hidden
// a press wakes the page's context (Safari resumes a suspended AudioContext only inside the press itself, not after an
// await or a promise; desktop Chrome made it before any press suspended too): in the capture phase, before any host's
// handler, so every Play (guides, the band, tap-along, practice, a host's own) finds it running
const wake = () => { if (mctx && mctx.state === 'suspended') { try { mctx.resume(); } catch (e) { /* closed */ } } };
for (const k of ['pointerdown', 'keydown', 'click', 'touchend']) document.addEventListener(k, wake, true);
document.addEventListener('visibilitychange', () => { hidden = document.hidden; notify(); });
document.addEventListener('keydown', e => {
  if ((e.key === 'm' || e.key === 'M') && !e.metaKey && !e.ctrlKey && !e.altKey && !(e.target.closest && e.target.closest('input,textarea,select,[contenteditable]'))) { e.preventDefault(); S.toggle(); }
});

// ---- the control (design spec 3.4, section 11): a 20 px speaker glyph (three staff hairlines and a rounded bell) in
// the bar's ink; a 96 px hairline slider opens to its left on hover or focus. Muted: one diagonal hairline, no sound
// lines, the track at 40%. Phone: one 44 px button (a tap mutes); a long press or the chevron opens a sheet under the
// bar with a 44 px slider and a Mute switch, closed by an outside tap or Escape. At 380 px and under (the course's
// header at 320, design's gate 2026-11-28: the doors and the 70 px control ran 51 px past the screen) the chevron goes
// and the one 44 px button opens the sheet (its Mute switch mutes); the M key mutes at every width.
const NARROW_DEFAULT = '(max-width:380px)';  // a host may set its own: control({narrow: '(max-width:519px)'}) (home bar, design 53516e2)
const GLYPH = '<svg viewBox="0 0 20 20" width="20" height="20" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round">'
  + '<path d="M2 8.3h3.6M2 10h3.6M2 11.7h3.6"/><path d="M5.6 7.6 10.2 4.6q.9-.5.9.5v9.8q0 1-.9.5L5.6 12.4z"/>'
  + '<path class="on" d="M13.6 7.4q1.5 2.6 0 5.2"/><path class="on" d="M15.9 5.6q2.6 4.4 0 8.8"/><path class="off" d="M3.2 16.8 16.8 3.2"/></svg>';
const CSS = `.mt-sound{position:relative;display:inline-flex;align-items:center;gap:6px;color:inherit;--mt-track:currentColor}
.mt-sound *{box-sizing:border-box}
.mt-sound-mute{display:inline-grid;place-items:center;width:32px;height:32px;padding:0;border:0;border-radius:50%;background:none;color:inherit;cursor:pointer}
.mt-sound-mute svg .off{display:none}.mt-sound.is-muted .mt-sound-mute svg .off{display:inline}.mt-sound.is-muted .mt-sound-mute svg .on{display:none}
.mt-sound-vol{-webkit-appearance:none;appearance:none;width:0;opacity:0;height:20px;margin:0;background:none;color:inherit;cursor:pointer;transition:width .12s ease-out,opacity .12s ease-out}
.mt-sound:hover .mt-sound-vol,.mt-sound:focus-within .mt-sound-vol{width:96px;opacity:1}
.mt-sound-vol::-webkit-slider-runnable-track{height:1px;background:currentColor}
.mt-sound-vol::-moz-range-track{height:1px;background:currentColor}
.mt-sound-vol::-webkit-slider-thumb{-webkit-appearance:none;width:10px;height:10px;margin-top:-4.5px;border-radius:50%;border:1px solid currentColor;background:transparent}
.mt-sound-vol::-moz-range-thumb{width:10px;height:10px;border-radius:50%;border:1px solid currentColor;background:transparent}
.mt-sound.is-muted .mt-sound-vol::-webkit-slider-runnable-track{opacity:.4}.mt-sound.is-muted .mt-sound-vol::-moz-range-track{opacity:.4}
.mt-sound-chev{display:none;width:20px;height:44px;padding:0;border:0;background:none;color:inherit;cursor:pointer}
.mt-sound-chev svg{display:block;margin:auto}
.mt-sound-sheet{position:absolute;top:calc(100% + 10px);right:0;z-index:60;width:min(300px,calc(100vw - 16px));padding:12px 14px;display:flex;flex-direction:column;gap:6px;
  background:var(--paper,var(--bg,#FAF7F0));color:var(--ink,#1B1A17);box-shadow:var(--shadow-sheet,0 12px 32px -12px rgba(0,0,0,.35));border:1px solid var(--line,rgba(0,0,0,.12));font:400 .84rem var(--mono,ui-monospace,monospace)}
.mt-sound-sheet[hidden]{display:none}
.mt-sound .mt-sound-sheet input.mt-sound-vol{display:block;width:100%;opacity:1;height:44px;min-height:44px}
.mt-sound-sw{display:flex;align-items:center;justify-content:space-between;min-height:44px;padding:0;border:0;background:none;color:inherit;font:inherit;cursor:pointer}
.mt-sound-sw i{position:relative;width:36px;height:18px;border:1px solid currentColor;border-radius:9px}
.mt-sound-sw i::after{content:"";position:absolute;top:3px;left:3px;width:10px;height:10px;border-radius:50%;background:currentColor;transition:transform .12s}
.mt-sound-sw[aria-checked="true"] i::after{transform:translateX(18px)}
.mt-sound :focus-visible{outline:2px solid var(--focus,currentColor);outline-offset:2px}
.mt-sound-note{position:absolute;top:calc(100% + 8px);right:0;z-index:61;display:flex;align-items:center;gap:10px;white-space:nowrap;padding:6px 6px 6px 12px;
  background:var(--paper,var(--bg,#FAF7F0));color:var(--ink,#1B1A17);border:1px solid var(--line,rgba(0,0,0,.12));box-shadow:var(--shadow-sheet,0 12px 32px -12px rgba(0,0,0,.35));font:400 .84rem var(--mono,ui-monospace,monospace)}
.mt-sound-note[hidden]{display:none}
.mt-sound-ask{position:absolute;z-index:1000;display:flex;align-items:center;gap:10px;white-space:nowrap;padding:6px 6px 6px 12px;
  background:var(--paper,var(--bg,#FAF7F0));color:var(--ink,#1B1A17);border:1px solid var(--line,rgba(0,0,0,.12));box-shadow:var(--shadow-sheet,0 12px 32px -12px rgba(0,0,0,.35));font:400 .84rem var(--mono,ui-monospace,monospace)}
.mt-sound-ask button{min-height:32px;padding:0 10px;border:1px solid currentColor;border-radius:16px;background:none;color:inherit;font:inherit;cursor:pointer}
@media (pointer:coarse){.mt-sound-ask button{min-height:44px}}
.mt-sound-ask.mt-sound-ask-in{position:static;display:inline-flex;margin:8px 0;scroll-margin:8px;max-width:100%;white-space:normal;box-shadow:none}
.mt-sound-note button{min-height:32px;padding:0 10px;border:1px solid currentColor;border-radius:16px;background:none;color:inherit;font:inherit;cursor:pointer}
@media (pointer:coarse){.mt-sound-note button{min-height:44px}}
@media (max-width:760px),(pointer:coarse){.mt-sound-mute{width:44px;height:44px}.mt-sound>.mt-sound-vol{display:none}.mt-sound-chev{display:block}}
.mt-sound.mt-sound-narrow{gap:0}.mt-sound.mt-sound-narrow .mt-sound-mute{width:44px;height:44px}.mt-sound.mt-sound-narrow>.mt-sound-vol{display:none}.mt-sound.mt-sound-narrow .mt-sound-chev{display:none}
@media (prefers-reduced-motion:reduce){.mt-sound *{transition:none!important}}`;
function style() {
  if (document.getElementById('mt-sound-css')) return;
  const st = document.createElement('style'); st.id = 'mt-sound-css'; st.textContent = CSS; (document.head || document.documentElement).append(st);
}
S.control = (opts = {}) => {
  style();
  const labels = opts.labels || null, TL = (k, v) => T(k, v, labels);
  const NARROW = typeof matchMedia === 'function' ? matchMedia(opts.narrow || NARROW_DEFAULT) : null;  // one 44 px button at this width and under
  const el = (tag, cls, attrs) => { const e = document.createElement(tag); if (cls) e.className = cls; for (const [k, v] of Object.entries(attrs || {})) e.setAttribute(k, v); return e; };
  const wrap = el('div', 'mt-sound');
  const rng = () => { const r = el('input', 'mt-sound-vol', { type: 'range', min: '0', max: '1', step: '0.05', 'aria-label': TL('sound.volume.aria') }); r.addEventListener('input', () => S.setVolume(r.value)); return r; };
  const r1 = rng(), btn = el('button', 'mt-sound-mute', { type: 'button' }); btn.innerHTML = GLYPH;
  const chev = el('button', 'mt-sound-chev', { type: 'button', 'aria-label': TL('sound.settings.aria'), 'aria-expanded': 'false' });
  chev.innerHTML = '<svg viewBox="0 0 10 6" width="10" height="6" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.1"><path d="M1 1l4 4 4-4"/></svg>';
  const sheet = el('div', 'mt-sound-sheet', { role: 'dialog', 'aria-label': TL('sound.sheet.aria') }); sheet.hidden = true;
  const r2 = rng(), sw = el('button', 'mt-sound-sw', { type: 'button', role: 'switch' });
  const swl = el('span'); swl.textContent = TL('sound.sheet.mute'); sw.append(swl, el('i', null, { 'aria-hidden': 'true' }));
  sw.addEventListener('click', () => S.toggle());
  const lab = el('span'); lab.textContent = TL('sound.sheet.volume');
  sheet.append(lab, r2, sw);
  const narrow = () => !!(NARROW && NARROW.matches);  // one button: a tap opens the sheet
  const mark = () => wrap.classList.toggle('mt-sound-narrow', narrow());  // the narrow layout follows the same query
  const open = on => { sheet.hidden = !on; chev.setAttribute('aria-expanded', String(on)); if (narrow()) btn.setAttribute('aria-expanded', String(on)); if (on) r2.focus(); };
  let pressT = 0, longDone = false;
  btn.addEventListener('pointerdown', e => { if (e.pointerType === 'mouse') return; longDone = false; clearTimeout(pressT); pressT = setTimeout(() => { longDone = true; open(true); }, 500); });
  for (const k of ['pointerup', 'pointercancel', 'pointerleave']) btn.addEventListener(k, () => clearTimeout(pressT));
  btn.addEventListener('contextmenu', e => { if (longDone) e.preventDefault(); });
  btn.addEventListener('click', e => { if (longDone) { longDone = false; e.preventDefault(); return; } if (narrow()) open(sheet.hidden); else S.toggle(); });
  chev.addEventListener('click', () => open(sheet.hidden));
  document.addEventListener('pointerdown', e => { if (!sheet.hidden && !wrap.contains(e.target)) open(false); });
  wrap.addEventListener('keydown', e => { if (e.key === 'Escape' && !sheet.hidden) { e.stopPropagation(); open(false); (narrow() ? btn : chev).focus(); } });
  const note = el('div', 'mt-sound-note', { role: 'status' }); note.hidden = true;
  const noteTxt = el('span'); noteTxt.textContent = TL('sound.note.off');
  const noteBtn = el('button', null, { type: 'button' }); noteBtn.textContent = TL('sound.note.turn_on');
  noteBtn.addEventListener('click', () => { S.setMuted(false); note.hidden = true; });
  note.append(noteTxt, noteBtn);
  let noteT = 0;
  wrap._nudge = () => { note.hidden = false; clearTimeout(noteT); noteT = setTimeout(() => { note.hidden = true; }, 6000); };
  wrap._sync = () => {
    if (!muted) note.hidden = true;
    wrap.classList.toggle('is-muted', muted);
    if (narrow()) { btn.setAttribute('aria-label', muted ? TL('sound.mute.narrow_off_aria') : TL('sound.mute.narrow_on_aria')); btn.setAttribute('aria-haspopup', 'dialog'); btn.setAttribute('aria-expanded', String(!sheet.hidden)); }
    else { btn.setAttribute('aria-label', muted ? TL('sound.mute.off_aria') : TL('sound.mute.on_aria')); btn.removeAttribute('aria-haspopup'); btn.removeAttribute('aria-expanded'); }
    btn.title = muted ? TL('sound.mute.off_title') : TL('sound.mute.on_title');
    const pct = Math.round(vol * 100), vt = muted ? TL('sound.volume.valuetext_muted', { pct }) : TL('sound.volume.valuetext', { pct });
    for (const r of [r1, r2]) { r.value = String(vol); r.setAttribute('aria-valuetext', vt); }
    sw.setAttribute('aria-checked', String(muted));
  };
  if (NARROW) { const re = () => { mark(); if (!narrow() && !sheet.hidden) open(false); wrap._sync(); }; NARROW.addEventListener ? NARROW.addEventListener('change', re) : NARROW.addListener(re); }
  wrap.append(r1, btn, chev, sheet, note); mark(); wrap._sync(); controls.add(wrap);
  return wrap;
};
// ---- ask (director via the course, 2026-11-29; the owner: the sound state "gets lost"): a Play pressed while the visitor
// has muted the site never plays silently. Beside the button that was pressed, "Sound is off" with "Turn on": turning on
// unmutes and the press goes through; Escape, a click elsewhere or 8 s leave it muted and nothing plays.
// S.ask(button) -> Promise<bool>: true at once when sound is on, else when the visitor turns it on (a host's own Play:
// `if (await MTSound.ask(btn)) play()`). The studio's players need no call: a press on a [data-sm-play] or [data-mt-play]
// button that is not already playing (aria-pressed is not "true") goes through ask() first.
// Where the box goes (design's practice gate 2026-12-03, P2-7: under the first answer it covered the answers), for a host
// whose button sits among other controls; focus returns to the button either way. Without either, under the button.
// - opts.slot (an element): the box is put inside it, in the page's flow (it floats over nothing, so it covers nothing;
//   what follows the slot moves down while it shows, so a host puts the slot where nothing under a finger moves);
// - opts.anchor (an element): over the page, inside that element's box at its top-right corner 8 px in, kept inside
//   the window (for an anchor whose corner holds nothing the reader needs).
let askEl = null, askDone = null;
const askClose = ok => { if (!askEl) return; const el = askEl, done = askDone; askEl = askDone = null; el.remove(); done && done(ok); };
S.ask = (button, opts = {}) => {
  if (!muted) return Promise.resolve(true);
  askClose(false);
  style();
  const labels = opts.labels || null, TL = (k, v) => T(k, v, labels);
  const box = document.createElement('div'); box.className = 'mt-sound-ask'; box.setAttribute('role', 'alertdialog'); box.setAttribute('aria-live', 'assertive');
  const t = document.createElement('span'); t.textContent = TL('sound.note.off'); t.id = 'mt-sound-ask-t' + Math.floor(Math.random() * 1e6); box.setAttribute('aria-labelledby', t.id);
  const b = document.createElement('button'); b.type = 'button'; b.textContent = TL('sound.note.turn_on');
  box.append(t, b);
  return new Promise(res => {
    askEl = box; askDone = res;
    b.addEventListener('click', e => { e.stopPropagation(); S.setMuted(false); askClose(true); if (button && button.focus) button.focus({ preventScroll: true }); });
    box.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); askClose(false); if (button && button.focus) button.focus({ preventScroll: true }); } });
    const slot = opts.slot && opts.slot.append ? opts.slot : null;
    if (slot) { box.classList.add('mt-sound-ask-in'); slot.append(box); } else document.body.append(box);
    const anchor = opts.anchor && opts.anchor.getBoundingClientRect ? opts.anchor : null;
    const place = () => {  // under the button (above it when there is no room), inside the window
      if (!box.isConnected || slot) return;
      if (anchor) {  // inside the anchor, top-right, 8 px in; the window wins where the two disagree
        const a = anchor.getBoundingClientRect(), aw = box.offsetWidth, ah = box.offsetHeight;
        box.style.left = `${Math.round(scrollX + Math.max(8, Math.min(a.right - 8 - aw, innerWidth - aw - 8)))}px`;
        box.style.top = `${Math.round(scrollY + Math.max(8, Math.min(a.top + 8, innerHeight - ah - 8)))}px`;
        return;
      }
      const r = button && button.getBoundingClientRect ? button.getBoundingClientRect() : { left: innerWidth / 2, right: innerWidth / 2, top: innerHeight / 2, bottom: innerHeight / 2 };
      const w = box.offsetWidth, hgt = box.offsetHeight, below = r.bottom + 8 + hgt <= innerHeight;
      box.style.left = `${Math.round(scrollX + Math.min(Math.max(8, (r.left + r.right) / 2 - w / 2), innerWidth - w - 8))}px`;
      box.style.top = `${Math.round(scrollY + (below ? r.bottom + 8 : r.top - 8 - hgt))}px`;
    };
    // in a slot, after the host's own changes of the same press have laid out: brought into view with the least scroll
    // when the flow put it outside the window (a 320 x 640 phone)
    const reveal = () => { if (!slot || askEl !== box) return; const r = box.getBoundingClientRect();
      if (r.top < 8 || r.bottom > innerHeight - 8) box.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); };
    place(); requestAnimationFrame(() => { place(); reveal(); });
    b.focus({ preventScroll: true });
    const off = e => { if (askEl === box && !box.contains(e.target)) askClose(false); };
    setTimeout(() => document.addEventListener('pointerdown', off, { capture: true }), 0);
    const T8 = setTimeout(() => { if (askEl === box) askClose(false); }, 8000);
    const unmuted = () => { if (askEl === box && !muted) askClose(true); };  // turned on another way (the bar, the M key)
    subs.add(unmuted);
    const stop = () => { document.removeEventListener('pointerdown', off, { capture: true }); clearTimeout(T8); subs.delete(unmuted); };
    const was = askDone; askDone = ok => { stop(); was(ok); };
  });
};
document.addEventListener('click', e => {
  const btn = e.target && e.target.closest && e.target.closest('[data-sm-play],[data-mt-play]');
  if (!btn || !muted || btn._mtAsk || btn.getAttribute('aria-pressed') === 'true' || btn.disabled) return;
  e.preventDefault(); e.stopImmediatePropagation();
  S.ask(btn).then(ok => { if (ok) { btn._mtAsk = true; try { btn.click(); } finally { btn._mtAsk = false; } } });
}, true);
window.MTSound = S;
})();

/* studio-modules.js: shared listening components (studio lane). Data in, interface out: see SPEC.md.
   Classic script (works on a page opened from disk as well as served): window.StudioModules = { ListeningGuide, ... }.
   Every colour, font and size comes from tokens.css + modules.css. */
(function () {
'use strict';
const T = (k, v) => MT_I18N.t(k, v);  // the modules' own words (web/i18n.js and the table come first in the bundle); read as each part is built, never at parse

// ---------- helpers
function h(tag, attrs, ...kids) {
  const e = document.createElement(tag);
  if (attrs) for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === 'class') e.className = v; else if (k === 'html') e.innerHTML = v;
    else if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? '' : v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) e.append(k.nodeType ? k : document.createTextNode(String(k)));
  return e;
}
const put = (el, ...kids) => el.replaceChildren(...kids.flat().filter(k => k != null && k !== false));  // replaceChildren, skipping empty parts
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const fmt = ms => { ms = Math.max(0, ms || 0); const s = Math.floor(ms / 1000); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
// the tap games' result (the guide's quiz and SpotIt): "You caught 3 of 5, with 1 extra tap (each within 0.4 s)."
const tapResult = (hits, total, extra, tol) => { const v = { hits, total, extra, secs: MT_I18N.num(+(tol / 1000).toFixed(2)) };
  return !extra ? T('modules.tap.result', v) : extra > 1 ? T('modules.tap.result_extra.other', v) : T('modules.tap.result_extra.one', v); };
const css = (el, v) => getComputedStyle(el).getPropertyValue(v).trim();
// a section's form letter as shown: "Intro" for i; for an unlettered x, its role's word (course review A2, director
// 2026-11-28: the "·" blocks said nothing): "ending" when it is the last section, else "link", unless the section says
// form_role; a section never tagged (or dot=true, where the word cannot fit) keeps the dot
const formLabel = (f, a, dot) => f === 'i' ? T('modules.form.intro') : f === 'x' ? (!dot && a && a._role ? T(`modules.form.${a._role}`) : '·') : f;
const tagRoles = secs => { secs.forEach((a, k) => { if (a.form === 'x') a._role = a.form_role === 'link' || a.form_role === 'ending' ? a.form_role : (k === secs.length - 1 ? 'ending' : 'link'); }); return secs; };
function bsearch(arr, t, key) { let lo = 0, hi = arr.length; while (lo < hi) { const m = (lo + hi) >> 1; if (key(arr[m]) <= t) lo = m + 1; else hi = m; } return lo - 1; }
function loadScript(src) { return new Promise((res, rej) => { const s = document.createElement('script'); s.src = src; s.onload = res; s.onerror = () => rej(new Error('could not load ' + src)); document.head.append(s); }); }

// a score given inline, as a URL, or as the course's script wrapper (window.__score[url] = "<svg...")
async function loadSvg(svg) {
  if (!svg) return null;
  if (/^\s*<svg/.test(svg)) return svg;
  if (/\.svg\.js$/.test(svg)) {  // the wrapper itself: load it, no fetch (no 404 when only the wrapper ships)
    const key = svg.slice(0, -3), got = () => (window.__score || {})[key];
    if (!got()) { try { await loadScript(svg); } catch (e) { return null; } }
    return got() || null;
  }
  const reg = () => (window.__score || {})[svg];
  if (reg()) return reg();
  if (location.protocol !== 'file:') {
    try { const r = await fetch(svg); if (r.ok) return await r.text(); } catch (e) { /* fall back to the wrapper */ }
  }
  try { await loadScript(svg + '.js'); } catch (e) { return null; }
  return reg() || null;
}

// ---------- sound: the page's one bus (sound.js, bundled before this file): volume, mute, fades, one sound at a time
const SND = window.MTSound;
const playFaded = (au, opts) => SND.play(au, opts), pauseFaded = au => SND.pause(au), fadeIn = (au, onsetMs) => SND.jumped(au, { onsetMs });
// QA C30 (course sheet, 2026-11-25): a host that does not serve byte ranges leaves a recording's seekable span at
// [0, 0], so every seek snapped back to 0:00 and the current-moment card stayed on the first moment. A seek the media
// cannot serve reloads the recording once as one whole file (a blob URL, seekable everywhere); the asked-for time
// waits meanwhile, so the card and the playhead show it at once.
const canSeek = (au, s) => { const r = au.seekable; for (let i = 0; i < r.length; i++) if (s >= r.start(i) - 0.05 && s <= r.end(i) + 0.05) return true; return false; };
// QA C30b (course, chapter 7's Vltava, 2026-11-26): the whole file can take a while (13.5 s for 9 MB from a plain
// http.server), and a reader may press play meanwhile: the sound then starts where the media is (0:00), so the asked
// time gives way to the sound's (the card follows what is heard, never the click), and the file, when it lands, keeps
// the sound's place and play state of that moment (_smResume; an owner that seeks to its pending time marks it taken).
function wholeFile(au, onFail) {
  if (au._smWhole) return;
  const src = au.currentSrc || au.src;
  if (!src || src.startsWith('blob:')) { onFail(); return; }
  au._smWhole = fetch(src).then(r => { if (!r.ok) throw new Error(String(r.status)); return r.blob(); }).then(bl => {
    const r = au._smResume = { at: au.currentTime || 0, was: !au.paused, taken: false };
    au.addEventListener('loadedmetadata', () => { au._smResume = null; if (!r.taken && r.at > 0) au.currentTime = r.at; if (r.was) au.play().catch(() => {}); }, { once: true });
    au.src = URL.createObjectURL(bl); au.load();
  }).catch(() => { au._smWhole = null; onFail(); });
}
const reloading = au => !!au._smWhole && !String(au.src).startsWith('blob:');  // the whole file is on its way
const takeResume = au => { if (au._smResume) au._smResume.taken = true; };

const SVGNS = 'http://www.w3.org/2000/svg';
const sv = (tag, attrs) => { const e = document.createElementNS(SVGNS, tag); for (const [k, v] of Object.entries(attrs || {})) if (v != null) e.setAttribute(k, v); return e; };
// the play ring: an unlabelled glyph (a small sound wave) in a 40 px circle, with the word beside it
const RING = '<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="20" r="19.5"/><path class="sw" d="M13 18.5v3"/><path class="sw" d="M16.5 14v12"/><path class="sw" d="M20 11v18"/><path class="sw" d="M23.5 15.5v9"/><path class="sw" d="M27 18v4"/></svg>';
// scale degrees of a pitch over a tonic (pitch classes), as a reader names them in a major or minor key
const DEG_MAJOR = ['1', '♯1', '2', '♭3', '3', '4', '♯4', '5', '♭6', '6', '♭7', '7'];
const DEG_MINOR = ['1', '♭2', '2', '3', '♯3', '4', '♯4', '5', '6', '♮6', '7', '♮7'];
const PC = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
const pcOf = name => { const m = /^([A-Ga-g])([#♯b♭]*)/.exec(String(name || '')); if (!m) return null; let p = PC[m[1].toUpperCase()]; for (const c of m[2]) p += c === '#' || c === '♯' ? 1 : -1; return ((p % 12) + 12) % 12; };
// a MIDI pitch as a diatonic step (C4 = 0, D4 = 1, ...): where a note head sits on the staff
const STEP = [0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6];
const stepOf = m => Math.floor(m / 12 - 5) * 7 + STEP[((m % 12) + 12) % 12];
const WINDOW_MS = 9000, HEAD_AT = 0.32;  // the strip shows 9 s, with the playhead a third of the way in
const GRAND_SEP = 3;  // steps: a grand staff's staves stand this much further apart each (CR10: 5 spaces between them)
// course QA (design's hunt of course 15493d1, ch 4 at 390 px: the Nachtmusik's repeated notes merged into one smear):
// a notehead stands at least NOTE_PX from the next one near its pitch (a third or less, where heads can touch). Where
// 9 s across the strip would put them closer, the strip spreads that passage out and moves faster through it, as a
// printed score gives a run of short notes more room; elsewhere it shows 9 s as before.
const NOTE_PX = 11, MAP_BIN = 50, MAP_EASE = 0.88;
// the strip's time map for a strip W px wide: x(ms) in px along the whole piece and its inverse, ms(px). Each bin of
// MAP_BIN ms moves at W / WINDOW_MS px per ms, or faster where two close heads (a third or less apart, at different
// onsets) need NOTE_PX between them; the faster rate eases off over a few bins, so the music never jerks.
function stripMap(d, W) {
  if (d._map && d._map.W === W) return d._map;
  let need = d._need;
  if (!need) {
    const N = d.notes || [], st = N.map(n => spellStep(n, d));
    let end = 0; for (const n of N) end = Math.max(end, n[2]);
    need = new Float64Array(N.length ? Math.ceil(end / MAP_BIN) + 2 : 0);
    for (let i = 0; i < N.length; i++) for (let j = i + 1; j < N.length; j++) {
      const g = N[j][1] - N[i][1]; if (g > 1500) break;
      if (g <= 0 || Math.abs(st[j] - st[i]) > 2) continue;
      const r = NOTE_PX / g, a = Math.max(0, Math.floor(N[i][1] / MAP_BIN)), b = Math.min(need.length - 1, Math.floor(N[j][1] / MAP_BIN));
      for (let k = a; k <= b; k++) if (need[k] < r) need[k] = r;
      break;  // the nearest close note in time decides
    }
    for (let k = 1; k < need.length; k++) need[k] = Math.max(need[k], need[k - 1] * MAP_EASE);
    for (let k = need.length - 2; k >= 0; k--) need[k] = Math.max(need[k], need[k + 1] * MAP_EASE);
    d._need = need;
  }
  const base = W / WINDOW_MS, n = need.length, cum = new Float64Array(n + 1), rate = k => Math.max(base, need[k]);
  for (let k = 0; k < n; k++) cum[k + 1] = cum[k] + rate(k) * MAP_BIN;
  const x = ms => { if (ms <= 0 || !n) return ms * base; const k = Math.floor(ms / MAP_BIN); return k >= n ? cum[n] + (ms - n * MAP_BIN) * base : cum[k] + (ms - k * MAP_BIN) * rate(k); };
  const ms = px => {
    if (px <= 0 || !n) return px / base; if (px >= cum[n]) return n * MAP_BIN + (px - cum[n]) / base;
    let lo = 0, hi = n; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (cum[m] <= px) lo = m; else hi = m; }
    return lo * MAP_BIN + (px - cum[lo]) / rate(lo);
  };
  return (d._map = { W, x, ms });
}

// ---------- ListeningGuide (listening-guide/1): the player of the design spec 3, section 3 (ring, staff strip with a
// light playhead, form bar, overlays) plus the listening notes and the score excerpt
class ListeningGuide {
  constructor(el, spec) {
    if (!spec || !String(spec.schema || '').startsWith('listening-guide/1')) throw new Error(`ListeningGuide: expected schema listening-guide/1, got ${spec && spec.schema}`);
    this.el = el; this.spec = spec; this.subs = { time: new Set(), annotation: new Set(), play: new Set(), pause: new Set(), ended: new Set() };
    this.dur = (spec.audio && spec.audio.duration_ms) || 0;
    const ann = (spec.annotations || []).slice().sort((a, b) => a.t_ms - b.t_ms);
    this.sections = tagRoles(ann.filter(a => a.kind === 'section'));
    this.moments = ann.filter(a => (a.kind || 'moment') !== 'section');
    this.cur = { sec: -1, mom: -1 };
    const sc = spec.score || {};
    this.strip = { notes: (sc.notes || []).slice().sort((a, b) => a[1] - b[1]), measures: (sc.measures || []).slice().sort((a, b) => a[2] - b[2]), clef: sc.clef || spec.clef, staves: sc.staves || spec.staves, key: sc.key || spec.key, keyList: sc.keys };
    this.keys = (sc.keys || []).map(k => [k[0], pcOf(k[1]), String(k[2] || 'major').startsWith('min') ? DEG_MINOR : DEG_MAJOR]).filter(k => k[1] != null).sort((a, b) => a[0] - b[0]);
    this.ovl = { degrees: false };
    this.read = spec.reading || {};  // Reading music (reading lane spec, 2026-11-29): names, tap ('record' | 'render'), slow
    this.rate = 1;
    this._build();
    this._raf = 0; this._loop = this._loop.bind(this);
    this.audio.addEventListener('play', () => {
      if (this._pending != null && reloading(this.audio)) { this._pending = null; this._asked = null; this._say(T('modules.guide.load.plays_from', { time: fmt((this.audio.currentTime || 0) * 1000) }), true); }  // QA C30b
      ListeningGuide._only(this); this._setPlaying(true); this._raf = requestAnimationFrame(this._loop); emit(this.subs, 'play'); });
    this.audio.addEventListener('pause', () => { this._setPlaying(false); this._tick(); emit(this.subs, 'pause'); });
    this.audio.addEventListener('ended', () => { this._setPlaying(false); this._tick(); if (this.quiz && this.quiz.taps.length) this._reveal(); emit(this.subs, 'ended'); });
    this.audio.addEventListener('seeked', () => this._tick());
    this.audio.addEventListener('loadedmetadata', () => {
      if (!this.dur && this.audio.duration) { this.dur = this.audio.duration * 1000; this._drawTimeline(); }
      if (String(this.audio.src).startsWith('blob:') && this.loadEl && !this.loadEl.hidden) this._say(this._dropped ? T('modules.guide.load.loaded') : '', false, 6000);
      if (this._pending != null) {
        const p = this._pending;
        if (p > 0 && !canSeek(this.audio, p / 1000)) { this._unservable(p); return; }  // QA C30
        this._pending = null; takeResume(this.audio); this.audio.currentTime = p / 1000; this._tick();
      }
    });
    ListeningGuide._all.add(this);
    announceClock(spec.id, this);  // a clock for the kit's aids (by this id)
    // ready: resolves once the score is drawn (or at once without one), for a highlight asked for before it is
    this.ready = spec.score && spec.score.svg ? this._initScore(spec.score).catch(() => {}) : Promise.resolve();
    this._tick();
  }
  static _only(g) { for (const o of ListeningGuide._all) if (o !== g) o.pause(); }

  // ---- public API
  on(kind, f) { this.subs[kind] && this.subs[kind].add(f); return () => this.subs[kind].delete(f); }
  get onsetMs() { const a = this.spec.audio || {}; return a.onset_ms ?? a.first_onset_ms; }  // the first musical onset after the disc-surface lead-in
  play() { return playFaded(this.audio, { onsetMs: this.onsetMs }).catch(() => {}); }
  pause() { pauseFaded(this.audio); }
  toggle() { this._clip = null; this.audio.paused ? this.play() : this.pause(); }
  seek(ms) {
    this._asked = Math.max(0, ms);  // the time asked for decides the current moment until playback moves on (QA C30): before the clamp, since a last moment can sit a few ms past the recording's end
    ms = clamp(ms, 0, this.dur || 1e9);
    if (this.audio.readyState < 1) { this._pending = ms; this.audio.preload = 'auto'; this.audio.load(); this._tick(); return; }  // applied on loadedmetadata
    if (ms > 0 && !canSeek(this.audio, ms / 1000)) { this._unservable(ms); return; }  // QA C30
    this._pending = null; this.audio.currentTime = ms / 1000; fadeIn(this.audio, this.onsetMs); this._tick();
  }
  // QA C30/C30b: a time the media cannot serve yet. Paused, the guide holds it (card and playhead there) while the whole
  // file loads, and says so; playing, the sound goes on where it is and the card follows it. A host that refuses the
  // whole file too leaves a copy that plays only from the start, said in words (director: degrade cleanly).
  _unservable(ms) {
    if (!this.audio.paused) { this._pending = null; this._asked = null; this._say(T('modules.guide.load.plays_on_from', { time: fmt((this.audio.currentTime || 0) * 1000) }), true); }
    else { this._pending = ms; this._say(T('modules.guide.load.whole', { time: fmt(ms) })); }
    wholeFile(this.audio, () => { this._pending = null; this._asked = null; this._say(T('modules.guide.load.start_only')); this._tick(); });
    this._tick();
  }
  _say(text, dropped = false, clearMs = 0) {
    if (!this.loadEl) return;
    this._dropped = dropped || (this._dropped && !!text); clearTimeout(this._sayT);
    this.loadEl.textContent = text; this.loadEl.hidden = !text;
    if (text && clearMs) this._sayT = setTimeout(() => { this.loadEl.hidden = true; this.loadEl.textContent = ''; this._dropped = false; }, clearMs);
  }
  get time() { return this._pending != null ? this._pending : (this.audio.currentTime || 0) * 1000; }
  get duration() { return this.dur; }
  get playing() { return !this.audio.paused; }
  destroy() { this.audio.pause(); cancelAnimationFrame(this._raf); ListeningGuide._all.delete(this); this.el.replaceChildren(); }

  // ---- DOM
  _build() {
    const S = this.spec;
    this.audio = h('audio', { preload: 'metadata', src: (S.audio || {}).src });
    this.btn = h('button', { class: 'sm-lg-ring', type: 'button', 'data-sm-play': '', 'aria-pressed': 'false', onclick: () => this.toggle(), html: RING + '<span class="sm-lg-ring-l"></span>' });
    this.btn.lastChild.textContent = T('modules.ring.play');
    this.timeEl = h('span', { class: 'sm-lg-time' });
    this.loadEl = h('p', { class: 'sm-lg-load', 'aria-live': 'polite', hidden: true });  // QA C30b: why a jump waits, or cannot happen
    const meta = [S.performer, S.recorded].filter(Boolean).join(', ');
    const work = [S.composer, S.composed].filter(Boolean).join(', ');
    // the staff strip: an SVG redrawn as the recording plays; drag or click to move through it
    this.staff = sv('svg', { class: 'sm-lg-staff', 'aria-hidden': 'true', preserveAspectRatio: 'none' });
    this.stripEl = h('div', { class: 'sm-lg-strip', 'data-era': S.era != null ? String(S.era) : null, role: 'slider', tabindex: '0', 'aria-label': T('modules.strip.position_aria'), 'aria-valuemin': '0' }, this.staff, h('i', { class: 'sm-lg-light', 'aria-hidden': 'true' }));
    this.formBar = h('nav', { class: 'sm-lg-formbar', 'aria-label': T('modules.guide.formbar_aria') });
    this.formHead = h('i', { class: 'sm-lg-fhead', 'aria-hidden': 'true' });
    // overlays: Degrees (needs score.keys and synced notes), Chords (off until its numerals are derived), Tap (quiz)
    const quizBox = this._quizUI();
    const ovs = [];
    // course review A3 (director 2026-11-28): what Degrees means shows before it is used, as the toggle's tooltip (hover
    // or keyboard focus; data-tip, modules.css), and as the line under the toggles while it is on; the tap toggle says
    // what to tap (the current quiz's label, "Tap each new strain"), the generic words only for a quiz with no label
    const degId = `sm-lg-deg-${++ListeningGuide._n}`;
    this.degNote = h('p', { class: 'sm-lg-ovl-note', id: degId, hidden: true }, T('modules.guide.degrees_help'));
    if (this.keys.length && this.strip.notes.length) ovs.push(this.degBtn = h('button', { type: 'button', class: 'sm-lg-tip', 'aria-pressed': 'false', 'aria-describedby': degId, 'data-tip': T('modules.guide.degrees_help'),
      onclick: () => { this.ovl.degrees = !this.ovl.degrees; this.degBtn.setAttribute('aria-pressed', String(this.ovl.degrees)); this.degBtn.classList.remove('sm-lg-tip'); this.degNote.hidden = !this.ovl.degrees; this._drawStrip(); } }, T('modules.guide.degrees')));
    if (quizBox) ovs.push(this.tapToggle = h('button', { type: 'button', class: 'sm-lg-taptog', 'aria-pressed': 'false', onclick: () => { const on = this.qBox.hidden; this.qBox.hidden = !on; this.tapToggle.setAttribute('aria-pressed', String(on)); } }, this.quiz.label || T('modules.guide.tap_toggle')));
    if (quizBox) quizBox.hidden = true;
    // Reading music `slow`: 1x, 3/4x, 1/2x through playbackRate with the pitch kept; the light follows currentTime
    if (this.read.slow) { this.rateBtns = [1, 0.75, 0.5].map(r => h('button', { type: 'button', 'aria-pressed': String(r === 1), 'data-rate': String(r), onclick: () => this.setRate(r) }, `${MT_I18N.num(r)}\u00d7`));  // 0.75×, 0,75× in Spanish: the ¾ and ½ glyphs drew about 7 px tall (design)
      ovs.push(h('span', { class: 'sm-lg-speed', role: 'group', 'aria-label': T('modules.read.speed_aria') }, h('span', { class: 'sm-lg-speed-l' }, T('modules.read.speed')), ...this.rateBtns)); }
    this.nowSec = h('div', { class: 'sm-lg-now-sec' });
    this.nowText = h('div', { class: 'sm-lg-now-text', 'aria-live': 'polite' });
    this.list = h('ol', { class: 'sm-lg-list' });
    // QA K4: the notes list is a scroll box; while more lies below it fades at its foot and says how many more
    { const L = this.list, more = h('span', { class: 'sm-lg-more', hidden: true, 'aria-hidden': 'true' }); this.listMore = more;
      const cue = () => { const rest = L.scrollHeight - L.clientHeight - L.scrollTop; const on = L.scrollHeight > L.clientHeight + 4 && rest > 4; L.classList.toggle('sm-more', on);
        if (on) { const br = L.getBoundingClientRect(), n = [...L.children].filter(li => li.getBoundingClientRect().top >= br.bottom - 8).length; more.textContent = n ? T('modules.guide.more_n', { n }) : T('modules.guide.more'); } more.hidden = !on; };
      L.addEventListener('scroll', cue, { passive: true }); new ResizeObserver(cue).observe(L); new MutationObserver(cue).observe(L, { childList: true }); }
    this.root = h('section', { class: 'sm-lg', 'aria-label': T('modules.guide.aria', { title: S.title || '' }) },
      S.lede_html ? h('p', { class: 'sm-lg-lede', html: S.lede_html }) : null,
      h('div', { class: 'sm-lg-head' }, this.btn,
        h('p', { class: 'sm-lg-what' }, h('b', { class: 'sm-lg-title' }, S.title || ''), (work || meta) ? h('span', { class: 'sm-lg-meta' }, [work, meta].filter(Boolean).join('\u00a0· ')) : null),
        this.timeEl),
      this.loadEl,
      this.stripEl,
      ovs.length ? h('div', { class: 'sm-lg-ovl', role: 'group', 'aria-label': T('modules.guide.overlays_aria') }, ...ovs.flatMap((b, i) => i ? [h('span', { 'aria-hidden': 'true' }, '·'), b] : [b])) : null,
      ovs.length ? this.degNote : null,
      quizBox,
      this._tapAlongUI(),
      // course review A2 (director 2026-11-28): "Sections" unless the track says form_label: "strains" (the course sets it
      // on marches, rags and danzones; any other form_label string shows as it is), and a key under the bar
      // fewer than two sections: no Sections row at all (design, course pair 0fbce50: lessons 1 and 4 drew a lone hairline
      // with about 90 px of empty paper under it)
      h('div', { class: 'sm-lg-formrow', hidden: this.sections.length < 2 ? true : null }, h('span', { class: 'sm-lg-fl' }, !S.form_label ? T('modules.guide.form.sections') : S.form_label === 'strains' ? T('modules.guide.form.strains') : S.form_label),
        h('div', { class: 'sm-lg-formwrap' }, this.formBar, this.formHead),
        this.sections.some(a => a.form && a.form !== 'i' && a.form !== 'x') || this.sections.some(a => a.form === 'x') ? (this.formKey = h('p', { class: 'sm-lg-fkey' },
          this.sections.some(a => a.form && a.form !== 'i' && a.form !== 'x') ? h('span', null, T('modules.guide.form_key')) : null,
          this.formKeyDot = h('span', { hidden: true }, T('modules.guide.form_key_dot')))) : null),
      h('div', { class: 'sm-lg-now' }, this.nowSec, this.nowText),
      h('div', { class: 'sm-lg-body' + (S.score && S.score.svg ? ' has-score' : '') },
        S.score && S.score.svg ? (this.scoreWrap = h('figure', { class: 'sm-lg-score' },
          this.scoreBox = h('div', { class: 'sm-lg-scorebox', tabindex: '0', 'aria-label': T('modules.guide.score_aria') }, h('div', { class: 'sm-lg-msg' }, T('modules.guide.score_loading'))),
          this.read.names ? h('div', { class: 'sm-lg-readbar' }, this.namesBtn = h('button', { type: 'button', 'aria-pressed': 'false', onclick: () => this.setNames(!this.namesOn) }, T('modules.read.names'))) : null,
          this._legend(), S.score.label_html ? h('figcaption', { html: S.score.label_html }) : null)) : null,
        h('div', { class: 'sm-lg-notes' }, h('div', { class: 'sm-lg-notes-h' }, T('modules.guide.notes_h')), this.list, this.listMore)),
      S.credit_html ? h('p', { class: 'sm-lg-credit', html: S.credit_html }) : null,
      this.audio);
    this.el.replaceChildren(this.root);
    // list: sections and moments in time order; a section and a moment that start together (within 0.5 s) share one row
    const MERGE_MS = 500, used = new Set(), rows = [];
    for (const a of this.sections) {
      const m = this.moments.find(x => !used.has(x) && Math.abs(x.t_ms - a.t_ms) <= MERGE_MS);
      if (m) used.add(m);
      rows.push({ t: m ? Math.max(a.t_ms, m.t_ms) : a.t_ms, sec: a, mom: m || null });  // a shared row seeks to the later start, so both its section and its moment are current (QA C30: it sought the section's start, before the moment it is labelled with, and the card showed the moment before)
    }
    for (const m of this.moments) if (!used.has(m)) rows.push({ t: m.t_ms, sec: null, mom: m });
    rows.sort((x, y) => x.t - y.t || (!!y.sec - !!x.sec));
    // a moment with ask_html asks first: its answer (html) stays hidden until the playhead has passed it, or "Show"
    this.shown = new Set();
    this.asks = this.moments.filter(m => m.ask_html);
    this.listItems = rows.map(({ t, sec, mom }) => {
      const show = mom || sec, form = sec && sec.form, ask = mom && mom.ask_html;
      const body = [h('b', null, show.label || '')];
      let ansEl = null, showBtn = null;
      if (ask) {
        ansEl = h('span', { class: 'sm-lg-ans', html: mom.html || '', hidden: true });
        showBtn = h('span', { class: 'sm-lg-show', role: 'button', tabindex: '0', onclick: ev => { ev.stopPropagation(); this._showAnswer(mom); },
          onkeydown: ev => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); ev.stopPropagation(); this._showAnswer(mom); } } }, T('modules.guide.show'));
        body.push(h('span', { class: 'sm-lg-ask', html: ask }), ansEl, showBtn);
      } else if (mom ? mom.html : sec.html) body.push(h('span', { html: mom ? mom.html : sec.html }));
      const li = h('li', { class: sec ? 'is-sec' : 'is-mom', 'data-form': form || null },
        h('button', { type: 'button', class: 'sm-lg-li', onclick: () => { this.seek(t); } },
          h('span', { class: 'sm-lg-ts' }, fmt(t)),
          sec ? (form ? h('span', { class: 'sm-lg-chip', title: sec.label || '' }, formLabel(form, sec)) : h('span')) : null,
          h('span', { class: 'sm-lg-li-body' }, ...body)));
      li._as = [sec, mom].filter(Boolean); li._ask = ask ? { mom, ansEl, showBtn } : null; return li;
    });
    this.list.append(...this.listItems);
    // the strip: drag to scrub (the music moves under the light), click to jump
    let drag = null;
    this.stripEl.addEventListener('pointerdown', ev => { drag = { x: ev.clientX, t: this.time, moved: false }; this.stripEl.setPointerCapture(ev.pointerId); });
    this.stripEl.addEventListener('pointermove', ev => { if (!drag) return; const dx = ev.clientX - drag.x; if (Math.abs(dx) > 3) drag.moved = true; if (drag.moved) { const M = this._map(); this.seek(M.ms(M.x(drag.t) - dx)); } });
    this.stripEl.addEventListener('pointerup', ev => {
      if (drag && !drag.moved) { const r = this.stripEl.getBoundingClientRect(), M = this._map(); this.seek(M.ms(M.x(this.time) + ev.clientX - r.left - r.width * HEAD_AT)); }
      drag = null;
    });
    this.root.addEventListener('keydown', ev => {
      if (ev.target.closest('input,textarea,select,a')) return;
      if (ev.key === ' ' && ev.target.tagName !== 'BUTTON') { ev.preventDefault(); this.toggle(); }
      else if (ev.key === 'ArrowRight') { ev.preventDefault(); this.seek(this.time + 5000); }
      else if (ev.key === 'ArrowLeft') { ev.preventDefault(); this.seek(this.time - 5000); }
      else if ((ev.key === 't' || ev.key === 'T') && this.quiz) { ev.preventDefault(); this._tap(); }
      else if ((ev.key === 't' || ev.key === 'T') && this.ta) { ev.preventDefault(); this._taTap(); }
    });
    new ResizeObserver(() => this._drawStrip()).observe(this.stripEl);
    this._drawTimeline();
  }
  // course review A1 (director 2026-11-28): under every synced score, before its credit, two quiet lines for a reader
  // who cannot read music: how to look at it, then (from the track's score_kind, or score.kind) what its staves are
  // spec.legend "read" (director 2026-11-29, a Monday MUST-FIX: the Reading music lessons said "You don't need to read
  // this"): the reading track's own lines, how to read along with the light, and no link back to the track it is in
  _legend() {
    const S = this.spec, kind = S.score_kind || (S.score || {}).kind, two = kind === 'piano' || kind === 'ensemble' ? T(`modules.guide.legend.${kind}`) : '';
    const read = S.legend === 'read', R = this.read || {};
    // a reading legend promises only the controls this guide has (director 2026-11-29: lesson 6's pedal clips have no
    // tap): Note names and tap, one, or neither, each a whole sentence of its own
    const how = !read ? 'modules.guide.legend.how' : R.tap ? (R.names ? 'modules.guide.legend.read_how' : 'modules.guide.legend.read_how_nonames')
      : (R.names ? 'modules.guide.legend.read_how_notap_names' : 'modules.guide.legend.read_how_notap');
    return h('div', { class: 'sm-lg-legend', 'data-kind': two ? kind : null, 'data-legend': read ? 'read' : null },
      h('p', null, h('b', null, T(read ? 'modules.guide.legend.read_lead' : 'modules.guide.legend.lead')), ' ', T(how)), two ? h('p', null, two) : null,
      // Reading music `legendMore`: a last line, a link to the reading track (the course passes the href per chapter)
      !read && S.legend_more && S.legend_more.href ? h('p', { class: 'sm-lg-legend-more' }, h('a', { href: S.legend_more.href }, S.legend_more.label || T('modules.guide.legend_more'))) : null);
  }
  _showAnswer(mom) {  // reveal a moment's answer, in the list and in the current-moment panel
    if (this.shown.has(mom)) return;
    this.shown.add(mom);
    for (const li of this.listItems) if (li._ask && li._ask.mom === mom) { li._ask.ansEl.hidden = false; li._ask.ansEl.classList.add('sm-lg-in'); li._ask.showBtn.remove(); }
    this.cur = { sec: -2, mom: -2 }; this._tick();
  }
  _setPlaying(on) { this.root.classList.toggle('playing', on); this.btn.setAttribute('aria-pressed', String(on)); this.btn.querySelector('.sm-lg-ring-l').textContent = on ? T('modules.ring.stop') : T('modules.ring.play'); }
  _data() { return this._sd || (this._sd = { notes: this.strip.notes, measures: this.strip.measures, clef: this.strip.clef, staves: this.strip.staves, key: this.strip.key, keyList: this.strip.keyList, letters: this.letters, sections: this.sections, moments: this.moments, keys: this.keys }); }
  _map() { return stripMap(this._data(), this.stripEl.clientWidth || 600); }
  _drawTimeline() {  // the form bar: every section in proportion, its letter, a click to jump; one plain rule without sections
    const D = this.dur || 1, secs = this.sections.length ? this.sections : [{ t_ms: 0, end_ms: D, label: this.spec.title || T('modules.guide.whole_recording') }];
    this.formBar.replaceChildren(...secs.map((a, k) => {
      const end = a.end_ms ?? (secs[k + 1] ? secs[k + 1].t_ms : D);
      const seg = h('a', { href: '#', class: 'sm-lg-seg', 'data-form': a.form || null, title: `${a.label || ''}\u00a0· ${fmt(a.t_ms)}`, 'aria-label': T('modules.guide.seg_aria', { label: a.label || T('modules.guide.section'), time: fmt(a.t_ms) }),
        style: `width:${Math.max(0.4, (end - a.t_ms) / D * 100)}%`, onclick: ev => { ev.preventDefault(); this.seek(a.t_ms); } },
        a.form && (end - a.t_ms) / D > 0.025 ? formLabel(a.form, a) : '');
      seg._a = a; return seg;
    }));
    this.segs = this.sections.length ? [...this.formBar.children] : [];
    this._fitSegs();
    if (!this._segRO) { this._segRO = new ResizeObserver(() => this._fitSegs()); this._segRO.observe(this.formBar); }
    this.stripEl.setAttribute('aria-valuemax', String(Math.round(D / 1000)));
    this._drawStrip();
  }
  // an unlettered block's word ("link", "ending") that its segment cannot hold whole shows the dot, and the key under the
  // bar then says what a dot is (A2)
  _fitSegs() {
    let dot = false;
    for (const seg of this.segs || []) {
      const a = seg._a; if (a.form !== 'x' || !seg.textContent) continue;
      seg.textContent = formLabel('x', a); const pad = parseFloat(getComputedStyle(seg).paddingLeft) || 0;
      if (seg.scrollWidth > seg.clientWidth + 0.5 || seg.clientWidth - pad < 1) { seg.textContent = '·'; dot = true; }
    }
    if (this.formKeyDot) this.formKeyDot.hidden = !dot;
  }
  // the staff strip (paintStaff, shared with the kit's Strip)
  _drawStrip() {
    const W = this.stripEl.clientWidth || 0, H = this.stripEl.clientHeight || 96;
    if (!W) return;
    const t = this.time;
    const d = this._data();
    if (d.notes && d.notes.length) this.stripEl.classList.toggle('grand', staffLayout(d).clef === 'grand');  // a grand staff takes a taller strip
    d.dur = this.dur; d.degrees = this.ovl.degrees; d.targets = this.quiz && this.quiz.shown ? this.quiz.targets : null;
    paintStaff(this.staff, W, H, t, d);
    this.stripEl.style.setProperty('--head', `${HEAD_AT * 100}%`);
    this._stripAt = t;
  }

  // ---- quiz: "tap when you hear it" (optional spec.quiz: one object or a list); the result is a strip of the stretch
  // the targets span: the real accents as strokes (solid when caught), the taps as rings
  _quizUI() {
    const Q = this.spec.quiz, list = Array.isArray(Q) ? Q : Q ? [Q] : [];
    this.quizzes = list.filter(q => q && Array.isArray(q.targets) && q.targets.length)
      .map(q => ({ ...q, tolerance_ms: q.tolerance_ms || 400, taps: [], shown: false }));
    if (!this.quizzes.length) return null;
    this.quiz = this.quizzes[0];
    this.qPrompt = h('div', { class: 'sm-lg-q-prompt' });
    this.qResult = h('div', { class: 'sm-lg-q-result', 'aria-live': 'polite' });
    this.qTap = h('button', { type: 'button', class: 'sm-lg-q-tap', onclick: () => this._tap() });
    this.qSvg = sv('svg', { class: 'sm-lg-q-svg', 'aria-hidden': 'true', preserveAspectRatio: 'none' });
    const pick = this.quizzes.length > 1 ? h('div', { class: 'sm-lg-q-pick', role: 'group', 'aria-label': T('modules.quiz.pick_aria') },
      ...this.quizzes.map((q, k) => h('button', { type: 'button', 'aria-pressed': String(!k), onclick: ev => { this.quiz = q; [...ev.target.parentNode.children].forEach(b => b.setAttribute('aria-pressed', String(b === ev.target))); this._quizShow(); } }, q.label || T('modules.quiz.n', { n: k + 1 })))) : null;
    this.qBox = h('div', { class: 'sm-lg-quiz' }, pick, this.qPrompt,
      h('div', { class: 'sm-lg-q-row' }, this.qTap,
        h('button', { type: 'button', class: 'sm-lg-q-btn', onclick: () => this._reveal() }, T('modules.tap.show_answers')),
        h('button', { type: 'button', class: 'sm-lg-q-btn', onclick: () => { this.quiz.taps = []; this.quiz.shown = false; this._quizShow(); this._drawStrip(); } }, T('modules.tap.again'))),
      this.qSvg,
      h('p', { class: 'sm-lg-q-legend' }, h('span', { class: 'a' }, T('modules.quiz.legend_accents')), h('span', { class: 't' }, T('modules.tap.legend_taps'))),
      this.qResult);
    this._quizShow();
    return this.qBox;
  }
  _tap() {
    if (!this.quiz) return;
    if (this.qBox.hidden && this.tapToggle) { this.qBox.hidden = false; this.tapToggle.setAttribute('aria-pressed', 'true'); }
    if (this.audio.paused) { this.play(); return; }
    this.quiz.taps.push(this.time);
    this.qTap.classList.remove('pulse'); void this.qTap.offsetWidth; this.qTap.classList.add('pulse');
    this._quizShow();
  }
  _reveal() { if (this.quiz) { this.quiz.shown = true; this._quizShow(); this._drawStrip(); } }
  _quizShow() {
    const q = this.quiz; if (!q) return;
    if (this.tapToggle) this.tapToggle.textContent = q.label || T('modules.guide.tap_toggle');
    const tol = q.tolerance_ms, a0 = Math.max(0, Math.min(...q.targets) - 2000), a1 = Math.max(...q.targets) + 2000, W = 640, Hh = 54;
    const X = ms => (ms - a0) / (a1 - a0) * W;
    this.qPrompt.innerHTML = q.prompt_html || T('modules.quiz.prompt');
    this.qTap.textContent = q.taps.length ? T('modules.tap.label_count', { label: q.label || T('modules.tap.label'), n: q.taps.length }) : (q.label || T('modules.tap.label'));
    this.qSvg.setAttribute('viewBox', `0 0 ${W} ${Hh}`);
    const kids = [sv('line', { class: 'ln', x1: 0, x2: W, y1: Hh / 2, y2: Hh / 2 })];
    let hits = 0;
    if (q.shown) {
      const used = new Set();
      for (const t of q.targets) {
        const k = q.taps.findIndex((x, i) => !used.has(i) && Math.abs(x - t) <= tol);
        const hit = k >= 0; if (hit) { used.add(k); hits++; }
        kids.push(sv('line', { class: 'acc' + (hit ? ' hit' : ' miss'), x1: X(t), x2: X(t), y1: 10, y2: Hh - 10 }));
      }
      const extra = q.taps.length - used.size;
      this.qResult.textContent = tapResult(hits, q.targets.length, extra, tol);
    } else {
      this.qResult.textContent = q.taps.length ? T('modules.quiz.keep_listening') : T('modules.quiz.start_hint');
    }
    for (const t of q.taps) if (t >= a0 && t <= a1) kids.push(sv('circle', { class: 'tap', cx: X(t), cy: Hh / 2, r: 4 }));
    this.qSvg.replaceChildren(...kids);
    this.root && this.root.classList.toggle('quiz-shown', !!q.shown);
  }

  // ---- Reading music `tapAlong` (spec.quiz {kind: "tap_along", staff, bars: [A, B], beats?, clicks?: "onsets", label?, prompt_html?}):
  // hear the bars once with the notes lit, then tap each note over a soft click of the beat at the recording's own
  // tempo (one bar counts in); the taps are drawn as rings under the notes' onsets. Nothing is scored or coloured.
  _tapAlongUI() {
    const Q = this.spec.quiz, q = (Array.isArray(Q) ? Q : Q ? [Q] : []).find(x => x && x.kind === 'tap_along' && Array.isArray(x.bars));
    if (!q) return null;
    this.ta = { q, taps: [], state: 'idle' };
    const hear = () => this._taHear();
    this.taHear = h('button', { type: 'button', class: 'sm-lg-q-btn', onclick: hear }, T('modules.ta.hear'));
    this.taGo = h('button', { type: 'button', class: 'sm-lg-q-btn', onclick: () => this._taStart() }, T('modules.ta.start'));
    this.taTapBtn = h('button', { type: 'button', class: 'sm-lg-q-tap', disabled: true, onclick: () => this._taTap() }, T('modules.tap.label'));
    this.taSvg = sv('svg', { class: 'sm-lg-q-svg sm-lg-ta-svg', 'aria-hidden': 'true', preserveAspectRatio: 'none' });
    this.taSay = h('p', { class: 'sm-lg-q-result', 'aria-live': 'polite' });
    this.taLegend = h('p', { class: 'sm-lg-q-legend', hidden: true }, h('span', { class: 'a' }, T('modules.ta.legend_notes')), h('span', { class: 't' }, T('modules.tap.legend_taps')));
    const box = h('div', { class: 'sm-lg-quiz sm-lg-ta', role: 'group', 'aria-label': q.label || T('modules.ta.start') },
      h('div', { class: 'sm-lg-q-prompt', html: q.prompt_html || T('modules.ta.prompt') }),
      h('div', { class: 'sm-lg-q-row' }, this.taHear, this.taGo, this.taTapBtn),
      this.taSvg, this.taLegend, this.taSay);
    return box;
  }
  _taRange() {
    const q = this.ta && this.ta.q, sc = this.spec.score || {}; if (!q) return null;
    const rows = (sc.measures || []).slice().sort((a, b) => a[2] - b[2]);
    const i0 = rows.findIndex(r => String(r[1]) === String(q.bars[0])); if (i0 < 0) return null;
    let i1 = rows.findIndex((r, k) => k >= i0 && String(r[1]) === String(q.bars[1])); if (i1 < 0) i1 = i0;
    const notes = (sc.notes || []).slice().sort((a, b) => a[1] - b[1]);
    const end = rows[i1 + 1] ? rows[i1 + 1][2] : Math.max(...notes.map(n => n[2]));
    const bars = rows.slice(i0, i1 + 1).map((r, k, a) => ({ on: r[2], len: (a[k + 1] ? a[k + 1][2] : end) - r[2] }));
    const st = q.staff || 1, on = [];
    // a tied continuation is not struck: not a target (the engraving's ties name the note they end on, data-endid)
    const tiedTo = new Set(this.scoreBox ? [...this.scoreBox.querySelectorAll('g.tie[data-endid]')].map(t => t.getAttribute('data-endid').replace(/^#/, '')) : []);
    for (const n of notes) if (n[4] === st && !tiedTo.has(n[0]) && n[1] >= bars[0].on - 20 && n[1] < end - 20 && !(on.length && n[1] - on[on.length - 1] < 30)) on.push(n[1]);
    let beats = q.beats;
    if (!beats && this.scoreBox) {  // the time signature's upper number, read from the engraving's first meterSig (SMuFL digits E080-E089)
      const ms = this.scoreBox.querySelector('g.meterSig'), us = ms ? [...ms.querySelectorAll('use')] : [];
      const ys = us.map(u => +((/translate\([^,]+,\s*([-\d.]+)/.exec(u.getAttribute('transform') || '') || [])[1])), top = Math.min(...ys);
      const d = us.filter((u, k) => ys[k] === top).map(u => parseInt(((u.getAttribute('href') || u.getAttribute('xlink:href') || '').match(/E08([0-9])/) || [])[1], 10)).filter(isFinite);
      if (d.length) beats = +d.join('');
    }
    return { a: bars[0].on, end, bars, onsets: on, beats: beats || 4 };
  }
  _taHear() {
    const R = this._taRange(); if (!R) return;
    if (this.ta.state === 'counting' || this.ta.state === 'tapping') return;
    this.userUntil = 0; this.seek(R.a); this._clip = R.end; playFaded(this.audio, {}).catch(() => {});
  }
  _taStart() {
    const R = this._taRange(); if (!R || this.ta.state === 'counting' || this.ta.state === 'tapping') return;
    this.pause(); this._clip = null;
    const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    const ac = this._ac || (this._ac = new AC()); ac.resume && ac.resume();
    const rate = this.rate || 1, b0 = R.bars[0], lead = 0.25;
    // score ms of each click: one bar counting in, then every bar of the range. Even beats by default; with
    // quiz.clicks "onsets" each click falls on that staff's own notes as the recording plays them (the reading lane,
    // 2026-11-29: Gurevich's lopsided waltz bars), the count-in bar being the first bar's pattern a bar early
    let clicks, down;
    if (this.ta.q.clicks === 'onsets' && R.onsets.length) {
      const first = R.onsets.filter(t => t < b0.on + b0.len - 20);
      clicks = [...first.map(t => t - b0.len), ...R.onsets];
      const starts = [b0.on - b0.len, ...R.bars.map(b => b.on)];
      down = t => starts.some(s => Math.abs(t - s) < 60);
    } else {
      clicks = [];
      for (let j = 0; j < R.beats; j++) clicks.push(b0.on - b0.len + j * b0.len / R.beats);
      for (const b of R.bars) for (let j = 0; j < R.beats; j++) clicks.push(b.on + j * b.len / R.beats);
      down = t => [b0.on - b0.len, ...R.bars.map(b => b.on)].some(s => Math.abs(t - s) < 1);
    }
    this.ta.clicks = clicks;
    const base = b0.on - b0.len, at0 = ac.currentTime + lead;
    clicks.forEach((t, k) => {
      const w = at0 + (t - base) / rate / 1000, o = ac.createOscillator(), g = ac.createGain();
      o.frequency.value = down(t) ? 1320 : 880; g.gain.setValueAtTime(0.0001, w); g.gain.exponentialRampToValueAtTime(0.18, w + 0.004); g.gain.exponentialRampToValueAtTime(0.0001, w + 0.06);
      o.connect(g).connect(ac.destination); o.start(w); o.stop(w + 0.08);
    });
    const t0 = performance.now() + lead * 1000;
    Object.assign(this.ta, { taps: [], state: 'counting', base, rate, t0, R });
    this.taTapBtn.disabled = false; this.taTapBtn.focus({ preventScroll: true });
    this.taSay.textContent = T('modules.ta.counting'); this.taLegend.hidden = true; this.taSvg.replaceChildren();
    clearTimeout(this._taT1); clearTimeout(this._taT2);
    this._taT1 = setTimeout(() => { if (this.ta.state === 'counting') { this.ta.state = 'tapping'; this.taSay.textContent = T('modules.ta.go'); } }, lead * 1000 + b0.len / rate - 150);
    this._taT2 = setTimeout(() => this._taDone(), lead * 1000 + (R.end - base) / rate + 900);
  }
  _taTap() {
    const A = this.ta; if (!A || (A.state !== 'counting' && A.state !== 'tapping')) return;
    A.taps.push(A.base + (performance.now() - A.t0) * A.rate);
    const b = this.taTapBtn; b.classList.remove('pulse'); void b.offsetWidth; b.classList.add('pulse');
  }
  _taDone() {
    const A = this.ta; if (!A || !A.R) return;
    A.state = 'done'; this.taTapBtn.disabled = true;
    const R = A.R, W = 640, H = 64, a0 = R.a - 150, a1 = R.end + 150, X = ms => (ms - a0) / (a1 - a0) * W;
    this.taSvg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    const kids = [sv('line', { class: 'ln', x1: 0, x2: W, y1: 30, y2: 30 })];
    for (const b of R.bars) kids.push(sv('line', { class: 'bar', x1: X(b.on), x2: X(b.on), y1: 4, y2: 56 }));
    for (const t of R.onsets) kids.push(sv('line', { class: 'acc', x1: X(t), x2: X(t), y1: 12, y2: 30 }));
    for (const t of A.taps) if (t >= a0 && t <= a1) kids.push(sv('circle', { class: 'tap', cx: X(t), cy: 44, r: 4 }));
    this.taSvg.replaceChildren(...kids);
    this.taLegend.hidden = false;
    this.taSay.textContent = A.taps.length ? T('modules.ta.done') : T('modules.ta.none');
    this.taHear.textContent = T('modules.ta.hear_again');
  }

  // ---- Reading music (reading lane spec, 2026-11-29): rate, note names, tap a note, highlight a symbol type
  setRate(r) {
    this.rate = r; const a = this.audio;
    a.defaultPlaybackRate = r; a.playbackRate = r; a.preservesPitch = true; a.mozPreservesPitch = true; a.webkitPreservesPitch = true;
    for (const b of this.rateBtns || []) b.setAttribute('aria-pressed', String(+b.dataset.rate === r));
  }
  setNames(on, remember = true) {
    this.namesOn = !!on;
    if (this.namesBtn) this.namesBtn.setAttribute('aria-pressed', String(this.namesOn));
    if (remember) try { localStorage.setItem('sm-note-names', this.namesOn ? '1' : '0'); } catch (e) { /* storage off */ }
    this._drawNames();
    if (this._fitBox) requestAnimationFrame(() => this._fitBox());  // the box measured again with (or without) the names
  }
  // a note's name from the engraving's spelling (data-pname, the source's letter) and the sounding pitch (the sync's midi,
  // else the drawn or implied accidental), so a D-sharp never shows as E-flat
  _noteName(g) {
    // an engraving older than data-pname: the letter the page reads from the clefs (svgLetters, CZ2)
    const pn = String(g.dataset.pname || '').toLowerCase(); let L = pn.length === 1 ? 'cdefgab'.indexOf(pn) : -1;
    if (L < 0 && this.letters && Number.isInteger(this.letters.get(g.dataset.id))) L = this.letters.get(g.dataset.id);
    if (L < 0 || L > 6) return null;
    let alt = null; const n = this._byId && this._byId.get(g.dataset.id);
    if (n) { const a = ((n[3] - [0, 2, 4, 5, 7, 9, 11][L]) % 12 + 18) % 12 - 6; if (a >= -2 && a <= 2) alt = a; }
    if (alt == null) { const ac = g.querySelector(':scope > g.accid[data-accid], :scope > g.accid[data-accid\\.ges]'), v = ac && (ac.getAttribute('data-accid') || ac.getAttribute('data-accid.ges'));
      alt = { s: 1, f: -1, ss: 2, x: 2, ff: -2, n: 0 }[v] || 0; }
    // a double sharp is 𝄪 and a double flat 𝄫, as printed (course review M-R6; the token stacks' "MT Accidentals" draws them)
    return T(`modules.read.step.${'cdefgab'[L]}`) + (alt === 2 ? '\u{1D12A}' : alt === -2 ? '\u{1D12B}' : alt > 0 ? '\u266f' : alt < 0 ? '\u266d' : '');
  }
  // Names in a row per staff, each under (or, for the top staff of a grand staff, over) its note's x, outside the music
  // (design QA on the first draft, 2026-11-29: a name under each head fell on the next heads and beams of a dense bar);
  // a chord's names stack, highest note nearest the staff above it and lowest nearest below. At least 10.5 px on screen;
  // on a narrow box the score widens until a staff space is 7 px (the box scrolls sideways and follows the bar).
  _drawNames() {
    const box = this.scoreBox, outer = box && box.querySelector(':scope > svg'), inner = outer && outer.querySelector('svg.definition-scale');
    if (!inner) return;
    for (const t of inner.querySelectorAll('g.sm-lg-nn')) t.remove();
    if (this._nnVB) { outer.setAttribute('viewBox', this._nnVB.o); inner.setAttribute('viewBox', this._nnVB.i); this._nnVB = null; }
    for (const g of inner.querySelectorAll('g.system')) if (g.__nnDy) { g.removeAttribute('transform'); g.__nnDy = 0; }
    const st0 = inner.querySelector('g.staff'), lines = [...(st0 || inner).querySelectorAll(':scope > path')].map(p => +((/M\s*[-\d.]+\s+([-\d.]+)/.exec(p.getAttribute('d') || '') || [])[1])).filter(isFinite).sort((a, b) => a - b);
    const sp = lines.length >= 5 ? (lines[4] - lines[0]) / 4 : 180;
    const scale = () => { const M = (inner.querySelector('g.note[data-id]') || inner).getScreenCTM(); return M ? Math.hypot(M.a, M.b) : 0; };
    if (!this.namesOn) { if (this._namesWide) { outer.style.minWidth = ''; this._namesWide = false; this._namesPx = this._nnW1 = null; this._fitBox && this._fitBox(); } return; }
    if (!this._byId) this._byId = new Map(((this.spec.score || {}).notes || []).map(n => [n[0], n]));
    let k = scale(); if (!k) return;
    if (!this._namesWide && box.clientWidth < 520 && sp * k < 7) {  // a phone: widen the score to a readable size, once
      outer.style.minWidth = `${Math.ceil(outer.getBoundingClientRect().width * 7 / (sp * k))}px`; this._namesWide = true;
      k = scale(); this._fitBox && requestAnimationFrame(() => this._fitBox());
    }
    // the names' size and the width they widen from are taken once, when the names come on: every later draw (the box's
    // fit calls it again) keeps them, so the score never widens twice (design, course 083ad74: the Spanish waltz's names
    // grew with each widening and the score with them, 3.4 times as wide and as tall, one staff to the window)
    if (this._namesPx == null) { this._namesPx = clamp(sp * k * 1.05, 10.5, 14); this._nnW1 = outer.getBoundingClientRect().width; }
    const px = this._namesPx, F = px / k, gap = F * 0.55, lh = F * 1.25;  // a chord stack: a flat or sharp sign rises above the letter
    for (const sys of inner.querySelectorAll('g.system')) {
      const ms = [...sys.querySelectorAll(':scope > g.measure')];
      const nSt = Math.max(0, ...ms.map(m => [...m.children].filter(e => e.classList.contains('staff')).length));
      const rows = [], segs = sys.__segs = [];  // each staff's extent bar by bar (where a name may go between the staves)
      for (let s = 0; s < nSt; s++) {
        segs[s] = [];
        let top = Infinity, bot = -Infinity; const heads = [];
        for (const m of ms) {
          const st = [...m.children].filter(e => e.classList.contains('staff'))[s]; if (!st) continue;
          try { const bb = st.getBBox(); if (bb.height) { top = Math.min(top, bb.y); bot = Math.max(bot, bb.y + bb.height); segs[s].push({ x0: bb.x, x1: bb.x + bb.width, top: bb.y, bot: bb.y + bb.height }); } } catch (e) { /* not drawn */ }
          for (const nt of st.querySelectorAll('g.note[data-id]')) {
            const head = nt.querySelector(':scope > g.notehead'); if (!head || nt.closest('g.graceGrp') || nt.querySelector(':scope > g.notehead use[transform*="scale(0.5"]')) continue;
            let bb; try { bb = head.getBBox(); } catch (e) { continue; }
            if (!bb.width) continue;
            const name = this._noteName(nt); if (!name) continue;
            heads.push({ x: bb.x + bb.width / 2, y: bb.y + bb.height / 2, w: bb.width, name, id: nt.dataset.id });
          }
        }
        if (!heads.length || !isFinite(top)) continue;
        const above = s === 0 && nSt > 1;
        heads.sort((a, b) => a.x - b.x || a.y - b.y);
        const cols = [];  // heads at one x (a chord, or two voices together) share a column
        for (const q of heads) { const c = cols[cols.length - 1]; if (c && Math.abs(c[0].x - q.x) < q.w * 1.2) c.push(q); else cols.push([q]); }  // a chord, two voices together, a second's two heads
        for (const c of cols) {
          c.sort((a, b) => a.y - b.y);  // high to low
          const x = c.reduce((m, q) => m + q.x, 0) / c.length;
          const col = {};
          c.forEach((q, j) => rows.push({ x, y: above ? top - gap - (c.length - 1 - j) * lh : bot + gap + F * 0.8 + j * lh, name: q.name, id: q.id, up: above, col }));
        }
      }
      if (!rows.length) continue;
      // a name that would sit on a tempo word, a pedal mark, a dynamic, a fermata or a hairpin steps away from the staff
      // until it is clear (design QA on the waltz, 2026-11-29: names fell on "Tempo giusto." and on "Ped.")
      const marks = [...sys.querySelectorAll('g.pedal, g.dir, g.tempo, g.dynam, g.fermata, g.hairpin')].map(e => { try { return e.getBBox(); } catch (x) { return null; } }).filter(b => b && b.width);
      const hit = sys.__hit = (r, y) => { const hw = r.name.length * F * 0.34; return marks.some(b => r.x - hw < b.x + b.width && b.x < r.x + hw && y - F * 0.85 < b.y + b.height && b.y < y + F * 0.2); };
      for (const col of new Set(rows.map(r => r.col))) {  // a chord's names move together, so they stay one stack
        const mine = rows.filter(r => r.col === col);
        for (let k = 0; k < 6 && mine.some(r => hit(r, r.y)); k++) for (const r of mine) r.y += (r.up ? -1 : 1) * F * 1.05;
      }
      const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'); g.setAttribute('class', 'sm-lg-nn'); g.setAttribute('aria-hidden', 'true');
      for (const r of rows) {
        const t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
        t.setAttribute('x', String(r.x)); t.setAttribute('y', String(r.y)); t.setAttribute('font-size', String(F)); t.setAttribute('text-anchor', 'middle');
        t.setAttribute('stroke-width', String(F * 0.28)); t.setAttribute('data-n', r.id); t.textContent = r.name; t.__col = r.col; t.__up = r.up; g.append(t);
      }
      sys.append(g);
    }
    this._namesOne = false;
    // names wider than the space between their notes: widen the score by what the tightest pair needs, and draw again
    let need = 1;
    for (const g of inner.querySelectorAll('g.sm-lg-nn')) {  // any two names at overlapping heights (a stepped column too)
      const w = [...g.children].map(t => ({ x: +t.getAttribute('x'), y: +t.getAttribute('y'), w: t.getComputedTextLength() })).sort((a, b) => a.x - b.x);
      for (let i = 0; i < w.length; i++) for (let j = i + 1; j < w.length && w[j].x - w[i].x < F * 6; j++) {
        const dx = w[j].x - w[i].x;
        if (dx > 0 && Math.abs(w[j].y - w[i].y) < F * 0.95) need = Math.max(need, (w[i].w / 2 + w[j].w / 2 + F * 0.3) / dx);
      }
    }
    // the score widens by what the tightest pair needs, but never past 2.2 times its width before the names (a first draft
    // blew the waltz's two bars up to the whole box), and never so far that a system with its names is taller than the
    // box can be: a reader sees both staves and their names together (design, course 083ad74)
    const cur = outer.getBoundingClientRect().width;
    if (need > 1.001 && !this._namesPass) {
      const cap = this._boxCap || parseFloat(getComputedStyle(box).maxHeight) || 440, padB = (parseFloat(getComputedStyle(box).paddingBottom) || 0) + (parseFloat(getComputedStyle(box).paddingTop) || 0);
      const sysH = Math.max(1, ...[...inner.querySelectorAll('g.system')].map(g => g.getBoundingClientRect().height));
      const fit = (cap - padB - 16) / sysH;  // how much taller the tallest system may grow (the names stepped after it, a little more)
      const to = Math.min(cur * need, this._nnW1 * 2.2, cur * Math.max(1, fit));
      if (to > cur * 1.001) {  // one pass: the names keep their size while the score widens, so the factor is exact
        this._namesPass = 1;
        outer.style.minWidth = `${Math.ceil(to) + 1}px`; this._namesWide = true;
        this._drawNames(); this._fitBox && requestAnimationFrame(() => this._fitBox());
        this._namesPass = 0; return;
      }
    }
    // names still too close where the widening stopped short: the later column steps one line further from the staff, as
    // often as it takes to clear its neighbour (at most three lines)
    const box2 = t => ({ x: +t.getAttribute('x'), y: +t.getAttribute('y'), w: t.getComputedTextLength() });
    const across = (a, b) => Math.abs(a.x - b.x) < a.w / 2 + b.w / 2 + F * 0.15;
    for (const g of inner.querySelectorAll('g.sm-lg-nn')) {
      const cols = new Map();
      for (const t of g.children) { const c = t.__col; if (!cols.has(c)) cols.set(c, []); cols.get(c).push(t); }
      const placed = [];
      for (const ts of [...cols.values()].sort((a, b) => +a[0].getAttribute('x') - +b[0].getAttribute('x'))) {
        const up = ts[0].__up;
        for (let n = 0; n < 3; n++) {
          if (!ts.map(box2).some(a => placed.some(b => across(a, b) && Math.abs(a.y - b.y) < F * 1.05))) break;
          for (const t of ts) t.setAttribute('y', String(+t.getAttribute('y') + (up ? -1 : 1) * lh));
        }
        placed.push(...ts.map(box2)); if (placed.length > 80) placed.splice(0, placed.length - 80);
      }
    }
    // a system whose names above meet the names under the system before moves down until they clear: the gap between
    // systems does not widen with the score (the Spanish waltz at 390: la# under one system on la over the next)
    let shift = 0;
    { let prev = null;
      for (const sys of inner.querySelectorAll('g.system')) {
        const g = sys.querySelector(':scope > g.sm-lg-nn'), mine = g ? [...g.children].map(box2) : [];
        if (prev && mine.length) {
          let need = 0;
          for (const b of mine) for (const a of prev) if (across(a, b) && a.y + F * 1.05 > b.y && a.y < b.y + F * 4) need = Math.max(need, a.y + F * 1.05 - b.y);
          shift += need;
        }
        if (shift) { sys.setAttribute('transform', `translate(0 ${shift})`); sys.__nnDy = shift; }
        if (mine.length) prev = mine;
      }
    }
    // names above the first system or under the last reach past the engraving's own box: the box grows to hold them
    // (the waltz's first stack, stepped over "Tempo giusto.", was cut off at the top)
    { const iv = (inner.getAttribute('viewBox') || '').split(/[\s,]+/).map(Number), ov = (outer.getAttribute('viewBox') || '').split(/[\s,]+/).map(Number);
      let y0 = Infinity, y1 = -Infinity;
      for (const g of inner.querySelectorAll('g.sm-lg-nn')) { try { const bb = g.getBBox(), d = g.parentNode.__nnDy || 0; y0 = Math.min(y0, bb.y + d); y1 = Math.max(y1, bb.y + bb.height + d); } catch (e) { /* not drawn */ } }
      const pm = inner.querySelector('g.page-margin'), dy = pm ? +((/translate\(\s*[-\d.]+[ ,]+([-\d.]+)/.exec(pm.getAttribute('transform') || '') || [])[1] || 0) : 0;
      if (iv.length === 4 && ov.length === 4 && isFinite(y0)) {
        const top = Math.max(0, iv[1] - (y0 + dy) + F * 0.3), bot = Math.max(shift, (y1 + dy) - (iv[1] + iv[3]) + F * 0.3);
        if (top > 0 || bot > 0) {
          this._nnVB = { o: outer.getAttribute('viewBox'), i: inner.getAttribute('viewBox') };
          inner.setAttribute('viewBox', `${iv[0]} ${iv[1] - top} ${iv[2]} ${iv[3] + top + bot}`);
          outer.setAttribute('viewBox', `${ov[0]} ${ov[1]} ${ov[2]} ${ov[3] * (iv[3] + top + bot) / iv[3]}`);
        }
      } }
    this._namesPass = 0;
  }
  // `tap`: a note plays alone, from its start to its end (at least 0.35 s), on the guide's own audio (the recording, or
  // the render where the guide's audio is the render); a soft ring on its head. The score is focusable: arrows step
  // through the notes in time order, Enter or Space plays the one under the cursor
  _tapNote(k) {
    const n = this.notes[k]; if (!n) return;
    this._cursor = k; this._ring(n[0], 'sm-lg-tapring', true);
    this.userUntil = performance.now() + 2500;
    this.seek(n[1]); this._clip = n[1] + Math.max(350, n[2] - n[1]);
    playFaded(this.audio, {}).catch(() => {});
  }
  _ring(id, cls, fade) {
    const g = this.noteEls.get(id), head = g && g.querySelector(':scope > g.notehead'); if (!head) return;
    const sys = g.closest('g.system') || g.ownerSVGElement;
    for (const r of this.scoreBox.querySelectorAll(`circle.${cls}`)) r.remove();
    let bb; try { bb = head.getBBox(); } catch (e) { return; }
    const r = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
    r.setAttribute('class', cls); r.setAttribute('cx', String(bb.x + bb.width / 2)); r.setAttribute('cy', String(bb.y + bb.height / 2)); r.setAttribute('r', String(Math.max(bb.width, bb.height) * 0.95));
    sys.append(r);
    if (fade) setTimeout(() => r.remove(), 900);
    return r;
  }
  _tapKeys() {
    const box = this.scoreBox;
    box.setAttribute('aria-label', T('modules.read.score_tap_aria')); box.setAttribute('data-tap', this.read.tap);
    this._live = h('p', { class: 'sm-lg-sr', 'aria-live': 'polite' }); box.after(this._live);
    box.addEventListener('keydown', ev => {
      if (!this.notes || !this.notes.length) return;
      if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') {
        ev.preventDefault(); ev.stopPropagation();
        const k = this._cursor == null ? (ev.key === 'ArrowRight' ? 0 : this.notes.length - 1) : clamp(this._cursor + (ev.key === 'ArrowRight' ? 1 : -1), 0, this.notes.length - 1);
        this._cursor = k; const id = this.notes[k][0], r = this._ring(id, 'sm-lg-cursor', false);
        const g = this.noteEls.get(id); this._live.textContent = g ? `${this._noteName(g) || ''}${Math.floor(this.notes[k][3] / 12) - 1}` : '';
        if (r) { this.userUntil = performance.now() + 4000; const br = box.getBoundingClientRect(), rr = r.getBoundingClientRect();
          if (rr.top < br.top || rr.bottom > br.bottom || rr.left < br.left || rr.right > br.right) box.scrollBy({ top: rr.top - br.top - br.height / 3, left: rr.left < br.left || rr.right > br.right ? rr.left - br.left - br.width / 3 : 0, behavior: 'auto' }); }
      } else if ((ev.key === 'Enter' || ev.key === ' ') && this._cursor != null) { ev.preventDefault(); ev.stopPropagation(); this._tapNote(this._cursor); }
    });
    box.addEventListener('blur', () => { for (const r of box.querySelectorAll('circle.sm-lg-cursor')) r.remove(); });
  }
  // `highlight`: every symbol of one type lit on the engraving for 4 s, or until asked again. Types: clef, timesig,
  // keysig, accidental, rest, tie, fermata, dynamic, hairpin, slur, artic, pedal, tempo, repeat, staff:N, bars:A-B.
  // Returns how many were lit (0 when the engraving has none of that type)
  highlight(type, ms = 4000, opts = {}) {
    const box = this.scoreBox, inner = box && box.querySelector('svg.definition-scale');
    const again = this._hl && this._hl.type === type && !opts.reveal;
    this._clearHl();
    if (!inner || again) return 0;
    const els = hlTargets(inner, type, this.measures || (this.spec.score || {}).measures || []);
    // the frame stands clear of its sign: at least 3/4 of a staff space and 4 px on screen (course review M-R7,
    // 2026-11-29: 40 units were ~1 px at the course's scale, and a lone sharp inside its frame read as a black slot)
    const ssOf = el => { const st = el.closest('g.staff'); const ys = st ? [...st.querySelectorAll(':scope > path')].map(q => +((/M\s*[-\d.]+\s+([-\d.]+)/.exec(q.getAttribute('d') || '') || [])[1])).filter(isFinite).sort((a, b) => a - b) : [];
      const d = ys.slice(1).map((y, i) => y - ys[i]).filter(x => x > 0); return d.length ? Math.min(...d) : 180; };
    const padOf = el => { let k = 1; try { const m = el.getScreenCTM(); k = m ? Math.hypot(m.a, m.b) || 1 : 1; } catch (e) {} return Math.max(40, 0.75 * ssOf(el), 4 / k); };
    for (const el of els) {
      let bb; try { bb = el.getBBox(); } catch (e) { continue; }
      if (!bb.width && !bb.height) continue;
      const pad = padOf(el), r = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
      r.setAttribute('class', 'sm-lg-hlbox'); r.setAttribute('rx', '30');
      r.setAttribute('x', String(bb.x - pad)); r.setAttribute('y', String(bb.y - pad)); r.setAttribute('width', String(bb.width + 2 * pad)); r.setAttribute('height', String(bb.height + 2 * pad));
      const host = el.closest('g.system') || el.parentNode; host.insertBefore(r, host.firstChild); el.classList.add('sm-hl');  // behind everything the system draws, staff lines included
    }
    if (type === 'keysig' && !els.length) {  // no key signature (C major, A minor): light the place it would stand, clef to time signature
      const m1 = inner.querySelector('g.measure');
      for (const st of m1 ? [...m1.children].filter(e => e.classList.contains('staff')) : []) {
        const cl = st.querySelector('g.clef'), ms = st.querySelector('g.meterSig'); if (!cl || !ms) continue;
        let a, b; try { a = cl.getBBox(); b = ms.getBBox(); } catch (e) { continue; }
        const ys = [...st.querySelectorAll(':scope > path')].map(q => +((/M\s*[-\d.]+\s+([-\d.]+)/.exec(q.getAttribute('d') || '') || [])[1])).filter(isFinite);
        if (ys.length < 2 || b.x - (a.x + a.width) < 20) continue;
        const r = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
        r.setAttribute('class', 'sm-lg-hlbox sm-lg-hlempty'); r.setAttribute('rx', '30');
        r.setAttribute('x', String(a.x + a.width + 10)); r.setAttribute('width', String(b.x - a.x - a.width - 20));
        r.setAttribute('y', String(Math.min(...ys) - 40)); r.setAttribute('height', String(Math.max(...ys) - Math.min(...ys) + 80));
        const host = st.closest('g.system') || st.parentNode; host.insertBefore(r, host.firstChild); st.classList.add('sm-hl'); els.push(st);
      }
    }
    const lit = els.filter(e => e.classList.contains('sm-hl'));
    this._hl = { type, els: lit, t: ms ? setTimeout(() => this._clearHl(), ms) : 0 };
    for (const b of document.querySelectorAll('[data-sm-highlight]')) if (b.getAttribute('data-sm-highlight') === `${this.spec.id} ${type}`) b.setAttribute('aria-pressed', 'true');
    if (lit.length) {  // the first lit symbol into view, unless one already is
      this.userUntil = performance.now() + (ms || 4000);
      for (const g of box.querySelectorAll('g.system.sm-out')) g.classList.remove('sm-out');
      const br = box.getBoundingClientRect(), whole = e => { const r = e.getBoundingClientRect(); return r.top >= br.top && r.bottom <= br.bottom && r.left >= br.left && r.right <= br.right; };
      // the box first, at once ('instant': its CSS scroll is smooth, and the page's scroll below must read where the sign
      // has settled), then, when revealing, the page
      const target = opts.reveal ? lit[0] : lit.find(whole) ? null : lit[0];
      if (target && !whole(target)) { const r = target.getBoundingClientRect(); box.scrollBy({ top: r.top - br.top - 24, left: r.left < br.left || r.right > br.right ? r.left - br.left - 24 : 0, behavior: 'instant' }); }
      // reveal (a lesson's "Show it on the score"): the page scrolls so the first lit sign sits in the upper third of the
      // window, unless it is already in view (course review 2026-11-29: 16 of 18 presses left no score on screen)
      if (opts.reveal) {
        const bring = settle => {
          const b2 = box.getBoundingClientRect(), r0 = target.getBoundingClientRect();
          if (!(r0.top >= b2.top && r0.bottom <= b2.bottom && r0.left >= b2.left && r0.right <= b2.right)) box.scrollBy({ top: r0.top - b2.top - 24, left: r0.left < b2.left || r0.right > b2.right ? r0.left - b2.left - 24 : 0, behavior: 'instant' });
          const r = target.getBoundingClientRect(), H = innerHeight, dy = r.top - H * 0.33;
          // a long jump goes at once (a smooth one was cut short while a freshly opened guide laid out), and so does the
          // settling pass
          if (r.top < 8 || r.bottom > H - 8) window.scrollBy({ top: dy, behavior: settle || matchMedia('(prefers-reduced-motion: reduce)').matches || Math.abs(dy) > H ? 'instant' : 'smooth' });
        };
        requestAnimationFrame(() => bring(false));
        setTimeout(() => { if (this._hl && this._hl.els.includes(target)) bring(true); }, 450);  // after the box's own fit (a fresh guide's height settles ~120 ms later)
      }
    }
    return lit.length;
  }
  _clearHl() {
    if (!this._hl) return;
    clearTimeout(this._hl.t);
    for (const e of this._hl.els) e.classList.remove('sm-hl');
    if (this.scoreBox) for (const r of this.scoreBox.querySelectorAll('rect.sm-lg-hlbox')) r.remove();
    for (const b of document.querySelectorAll('[data-sm-highlight][aria-pressed="true"]')) if (b.getAttribute('data-sm-highlight').startsWith(`${this.spec.id} `)) b.setAttribute('aria-pressed', 'false');
    this._hl = null;
  }

  // ---- score sync
  async _initScore(sc) {
    const svg = await loadSvg(sc.svg);
    if (!svg) { this.scoreBox.replaceChildren(h('div', { class: 'sm-lg-msg' }, T('modules.guide.score_failed'))); return; }
    this.scoreBox.innerHTML = svg;
    const els = new Map(); for (const g of this.scoreBox.querySelectorAll('g.note[data-id]')) els.set(g.dataset.id, g);
    const meas = new Map(); for (const g of this.scoreBox.querySelectorAll('g.measure[data-id]')) meas.set(g.dataset.id, g);
    this.notes = (sc.notes || []).filter(n => els.has(n[0])).sort((a, b) => a[1] - b[1]);
    this.maxNote = this.notes.reduce((m, n) => Math.max(m, n[2] - n[1]), 0);
    this.measures = (sc.measures || []).slice().sort((a, b) => a[2] - b[2]);
    this.noteEls = els; this.measEls = meas; this.lit = new Set(); this.mIdx = -1; this.sys = null; this.userUntil = 0;
    this.letters = svgLetters(this.scoreBox); if (this._sd) { this._sd.letters = this.letters; this._sd._lay = null; this._sd._need = this._sd._map = null; } this._stripAt = null;  // spell the strip from the engraving (CZ2)
    this.win = sc.window_ms || [0, this.dur];
    const stop = () => { this.userUntil = performance.now() + 3000; };
    this.scoreBox.addEventListener('wheel', stop, { passive: true }); this.scoreBox.addEventListener('touchmove', stop, { passive: true });
    this.scoreBox.addEventListener('click', ev => { const g = ev.target.closest('g.note[data-id]'); if (!g) return; const k = this.notes.findIndex(x => x[0] === g.dataset.id); if (k < 0) return; if (this.read.tap) this._tapNote(k); else this.seek(this.notes[k][1]); });
    if (this.read.tap) this._tapKeys();
    if (this.read.names) { let on = false; try { on = localStorage.getItem('sm-note-names') === '1'; } catch (e) { /* storage off */ } if (on) this.setNames(true, false); }
    this.band = document.createElementNS('http://www.w3.org/2000/svg', 'rect'); this.band.setAttribute('class', 'sm-lg-mband'); this.band.setAttribute('rx', 60);
    // QA K2: the box is as tall as the whole systems that fit under its cap, and while it follows the recording a
    // system it cannot show whole is hidden, not cut; the reader's own scrolling shows everything
    const box = this.scoreBox;
    // a system's extent as the engraving draws it: its box cut to the svg's own (the play band reaches 120 units above
    // a bar's top staff, past the drawing's top edge on system 1; with names on, the waltz's systems fit the box and that
    // phantom overhang hid every one: design, course e533f63, an empty score window)
    this._sysRects = () => { const br = box.getBoundingClientRect(), sv = box.querySelector(':scope > svg'), ob = sv ? sv.getBoundingClientRect() : null;
      return [...box.querySelectorAll('g.system')].map(g => { const r = g.getBoundingClientRect(), t = ob ? Math.max(r.top, ob.top) : r.top, b = ob ? Math.min(r.bottom, ob.bottom) : r.bottom;
        return { g, top: t - br.top + box.scrollTop, bot: b - br.top + box.scrollTop }; }).filter(s => s.bot > s.top); };
    this._hidePartial = () => {
      const st = box.scrollTop, H = box.clientHeight, user = performance.now() < this.userUntil;
      for (const s of this._sys || []) { const tall = s.bot - s.top > H - 8; s.g.classList.toggle('sm-out', !user && (tall ? (s.bot < st || s.top > st + H) : (s.top < st - 2 || s.bot > st + H + 2))); }
    };
    this._fitBox = () => {
      for (const g of box.querySelectorAll('g.system.sm-out')) g.classList.remove('sm-out');
      box.style.height = ''; box.style.maxHeight = '';
      this._nameStaves();
      if (this.namesOn) this._drawNames();  // the names first: they move systems and grow the drawing that is measured next
      const cap = parseFloat(getComputedStyle(box).maxHeight) || 440, padB = parseFloat(getComputedStyle(box).paddingBottom) || 0;
      this._boxCap = cap; this._sys = this._sysRects();
      const fits = this._sys.filter(s => s.bot + padB + 4 <= cap);
      // and at least as tall as its tallest system, under the cap: a later system taller than the first ones is not cut
      // (names on, a phone's Für Elise: 222 px systems in a 199 px box, the bass staff's names out of sight)
      const tallest = Math.max(0, ...this._sys.map(s => s.bot - s.top)) + (parseFloat(getComputedStyle(box).paddingTop) || 0) + padB + 4;
      if (fits.length) { box.style.maxHeight = 'none'; box.style.height = `${Math.ceil(Math.min(cap, Math.max(fits[fits.length - 1].bot + padB + 4, tallest)))}px`; }
      this._sys = this._sysRects(); this._hidePartial();
      this._stemWeight();
    };
    // Stems keep the engraving's own weight at the score's drawn scale, never under one device pixel (design QA,
    // course 59c5994: CZ4's flat 1.6 px was about 3.5 times the engraving's weight in the phone's score); a sounding
    // note's stem is heavier by the engraving's own ratio for a lit note (22 to 18)
    this._stemWeight = () => {
      const st = box.querySelector('g.stem path'); if (!st) return;
      const m = st.getScreenCTM(); if (!m) return;
      const k = Math.hypot(m.a, m.b), u = parseFloat(st.getAttribute('stroke-width')) || 18, dev = 1 / (window.devicePixelRatio || 1);
      box.style.setProperty('--sm-stem', `${Math.max(u * k, dev).toFixed(3)}px`);
      box.style.setProperty('--sm-stem-on', `${Math.max(u * k * 22 / 18, dev).toFixed(3)}px`);
    };
    requestAnimationFrame(this._fitBox);
    new ResizeObserver(() => { clearTimeout(this._fitT); this._fitT = setTimeout(this._fitBox, 120); }).observe(box);
    box.addEventListener('scroll', () => { clearTimeout(this._hideT); this._hideT = setTimeout(this._hidePartial, 160); }, { passive: true });
    for (const k of ['wheel', 'touchmove', 'keydown']) box.addEventListener(k, () => { this.userUntil = performance.now() + 3000; for (const g of box.querySelectorAll('g.system.sm-out')) g.classList.remove('sm-out'); }, { passive: true });
    this._tick();
  }
  // course review A15 (director 2026-11-28): an ensemble score names its staves on every system, not only the first.
  // The engraving prints its part labels on system 1 (Verovio), so a later system showed four unnamed staves, one in a
  // viola clef. From the first system without labels on, each staff gets its name in a gutter the score's viewBox
  // gains on the left; the names are the course's score.staves [{name, short}] (in the page's language) or else the
  // engraving's own first-system labels, short ones where the box is under 520 px, set at about 11 px whatever the
  // score's scale. They sit in the system's own group, so they scroll with it and hide with it (K2). A system whose
  // staff count is not the names' count gets none. Not for piano scores (the legend's second line says it).
  _nameStaves() {
    const box = this.scoreBox, outer = box.querySelector(':scope > svg'), inner = outer && outer.querySelector('svg.definition-scale');
    if (!inner) return;
    const S = this.spec, sc = S.score || {}, kind = S.score_kind || sc.kind;
    const sys = [...inner.querySelectorAll('g.system')];
    const staffYs = g => { const m = g.querySelector(':scope > g.measure'); if (!m) return null;
      return [...m.querySelectorAll(':scope > g.staff')].map(st => { const ys = [], xs = [];
        for (const p of st.querySelectorAll(':scope > path')) { const q = /^M\s*([-\d.]+)\s+([-\d.]+)\s+L\s*([-\d.]+)\s+([-\d.]+)\s*$/.exec(p.getAttribute('d') || ''); if (q && q[2] === q[4]) { ys.push(+q[2]); xs.push(+q[1]); } }
        return ys.length >= 2 ? { y: (Math.min(...ys) + Math.max(...ys)) / 2, x: Math.min(...xs) } : null; }); };
    let names = Array.isArray(sc.staves) && sc.staves.length ? sc.staves.map(x => typeof x === 'string' ? { name: x } : (x || {})) : null;
    const own = sys[0] ? [...sys[0].querySelectorAll(':scope > g.label text')].sort((a, b) => (+a.getAttribute('y') || 0) - (+b.getAttribute('y') || 0)) : [];
    if (!names) names = own.map(t => ({ name: t.textContent.trim() })).filter(x => x.name);
    else if (!this._relabelled && own.length === names.length) {  // the engraving's own labels on system 1 in the page's language too
      this._relabelled = true; own.forEach((t, j) => { const leaf = [...t.querySelectorAll('tspan')].pop() || t; if (names[j].name) leaf.textContent = names[j].name; });
    }
    if (!this._vb) this._vb = { o: outer.getAttribute('viewBox'), i: inner.getAttribute('viewBox') };
    for (const t of inner.querySelectorAll('text.sm-lg-sname')) t.remove();
    if (sys[0]) for (const gl of sys[0].querySelectorAll(':scope > g.label')) gl.style.display = '';
    outer.setAttribute('viewBox', this._vb.o); inner.setAttribute('viewBox', this._vb.i);
    if (kind === 'piano' || !names || !names.length || (names.length < 2 && !sc.staves)) return;  // one staff is named only when the course names it (Faune's flute)
    // the engraving labels system 1 otherwise than the course names its staves (Corelli's Follia: one "Violin" for the
    // brace over violin and continuo): its labels give way to the course's names, staff by staff, as on every later system
    // (hidden only once names are set: at a width with no room for names system 1 keeps them)
    const swap = !!(sc.staves && own.length && own.length !== names.length && sys[0]);
    const todo = sys.filter(g => !g.querySelector(':scope > g.label') || (swap && g === sys[0])).map(g => ({ g, st: staffYs(g) })).filter(s => s.st && s.st.length === names.length && s.st.every(Boolean));
    if (!todo.length) return;
    const ov = this._vb.o.split(/[\s,]+/).map(Number), iv = this._vb.i.split(/[\s,]+/).map(Number);
    const short = box.clientWidth < 520, label = n => (short && n.short) || n.name || '';
    const W = outer.getBoundingClientRect().width || box.clientWidth; if (!W) return;
    // the gutter G (inner units) and the font F: F * s = PX on screen, s = W / (ov[2] * (iv[2] + G) / iv[2]) * ov[2] / iv[2] = W / (iv[2] + G)
    const PX = short ? 10 : 11, PAD = 0.9;  // the gap between a name and its staff, in ems
    const probe = document.createElementNS('http://www.w3.org/2000/svg', 'text'); probe.setAttribute('class', 'sm-lg-sname'); probe.setAttribute('font-size', '100'); inner.append(probe);
    let em = 0; for (const n of names) { probe.textContent = label(n); em = Math.max(em, probe.getComputedTextLength() / 100); } probe.remove();
    if (!em) return;
    const x0 = Math.min(...todo.flatMap(s => s.st.map(v => v.x)));
    // F = PX (iv2 + G) / W and G = F (em + PAD) - (x0 + page margin, the room the staff already has): solve for G
    const pm = inner.querySelector('g.page-margin'), room = x0 + (pm ? +((/translate\(\s*([-\d.]+)/.exec(pm.getAttribute('transform') || '') || [])[1] || 0) : 0);
    if (PX * (em + PAD) / W >= 0.45) return;  // no room for names at this width
    if (swap) for (const gl of sys[0].querySelectorAll(':scope > g.label')) gl.style.display = 'none';
    const made = [];
    for (const s of todo) s.st.forEach((v, j) => {
      const t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
      t.setAttribute('class', 'sm-lg-sname'); t.setAttribute('text-anchor', 'end'); t.textContent = label(names[j]); s.g.append(t); made.push([t, v]);
    });
    // the gutter from the names' width in ems; then measured again at the size they are drawn, which at about 10 px on
    // screen lays out wider than the 100-unit probe (course review S-R9, 2026-11-29: K. 525 at 390, 3.6 em drawn against
    // 2.8 measured, and "Violin 1" lost its first letters past the box's left edge)
    for (let pass = 0; pass < 3; pass++) {
      const k = PX * (em + PAD) / W; if (k >= 0.45) { for (const [t] of made) t.remove(); outer.setAttribute('viewBox', this._vb.o); inner.setAttribute('viewBox', this._vb.i); if (swap) for (const gl of sys[0].querySelectorAll(':scope > g.label')) gl.style.display = ''; return; }
      const G = Math.max(0, (k * iv[2] - room) / (1 - k)), F = PX * (iv[2] + G) / W;
      inner.setAttribute('viewBox', `${iv[0] - G} ${iv[1]} ${iv[2] + G} ${iv[3]}`);
      outer.setAttribute('viewBox', `${ov[0]} ${ov[1]} ${ov[2] * (iv[2] + G) / iv[2]} ${ov[3]}`);
      for (const [t, v] of made) { t.setAttribute('x', String(v.x - F * PAD)); t.setAttribute('y', String(v.y + F * 0.35)); t.setAttribute('font-size', String(F)); }
      const drawn = Math.max(...made.map(([t]) => t.getComputedTextLength() / F));
      if (!(drawn > em * 1.01)) break;
      em = drawn * 1.02;
    }
  }
  _syncScore(t) {
    if (!this.notes) return;
    const out = t < this.win[0] || t > this.win[1];
    this.scoreWrap.classList.toggle('outside', out);
    const want = new Set();
    if (!out) {
      const i = bsearch(this.notes, t, n => n[1]);
      for (let j = i; j >= 0 && this.notes[j][1] >= t - this.maxNote; j--) { const n = this.notes[j]; if (n[2] > t) want.add(n[0]); }
    }
    for (const id of this.lit) if (!want.has(id)) this.noteEls.get(id).classList.remove('on');
    for (const id of want) if (!this.lit.has(id)) this.noteEls.get(id).classList.add('on');
    this.lit = want;
    const mi = out ? -1 : bsearch(this.measures, t, m => m[2]);
    if (mi !== this.mIdx) { this.mIdx = mi; this._placeBand(mi >= 0 ? this.measEls.get(this.measures[mi][0]) : null); }
  }
  _placeBand(m) {
    if (this.band.parentNode) this.band.remove();
    if (!m) return;
    let bb; try { bb = m.getBBox(); } catch (e) { return; }
    const st = m.querySelectorAll(':scope > g.staff'); let y0 = bb.y, y1 = bb.y + bb.height;
    if (st.length) { try { y0 = st[0].getBBox().y; const b = st[st.length - 1].getBBox(); y1 = b.y + b.height; } catch (e) { /* keep the measure box */ } }
    this.band.setAttribute('x', bb.x - 40); this.band.setAttribute('width', bb.width + 80); this.band.setAttribute('y', y0 - 120); this.band.setAttribute('height', y1 - y0 + 240);
    m.insertBefore(this.band, m.firstChild);
    if (performance.now() < this.userUntil) return;
    // narrow screens: the score is wider than its box, so follow the bar sideways too
    const bx = this.scoreBox.getBoundingClientRect(), mr = m.getBoundingClientRect();
    if (this.scoreBox.scrollWidth > this.scoreBox.clientWidth + 4 && (mr.left < bx.left + 8 || mr.right > bx.right - 8))
      this.scoreBox.scrollTo({ left: this.scoreBox.scrollLeft + mr.left - bx.left - 24, behavior: 'auto' });
    const sys = m.closest('g.system') || m;
    if (sys === this.sys) return;
    this.sys = sys;
    if (this.namesOn && this._namesOne) this._drawNames();
    const br = this.scoreBox.getBoundingClientRect(), sr = sys.getBoundingClientRect();
    if (sr.top < br.top + 8 || sr.bottom > br.bottom - 16 || sr.top > br.top + br.height * 0.5)
      { for (const g of this.scoreBox.querySelectorAll('g.system.sm-out')) g.classList.remove('sm-out');
        this.scoreBox.scrollTo({ top: this.scoreBox.scrollTop + sr.top - br.top - (parseFloat(getComputedStyle(this.scoreBox).paddingTop) || 0), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }
  }

  _followList(li) {  // keep the current note visible inside the list (never scrolls the page)
    const L = this.list;
    if (!li || L.scrollHeight <= L.clientHeight + 4) return;
    const top = li.getBoundingClientRect().top - L.getBoundingClientRect().top + L.scrollTop, bottom = top + li.offsetHeight;  // QA C16: offsetTop was already relative to the list
    if (top < L.scrollTop + 8 || bottom > L.scrollTop + L.clientHeight - 8)
      L.scrollTo({ top: Math.max(0, top - 48), behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }

  // ---- the clock
  _loop() { this._tick(); if (!this.audio.paused) this._raf = requestAnimationFrame(this._loop); }
  _tick() {
    const t = this.time, D = this.dur || 1;
    if (this._clip != null && !this.audio.paused && t >= this._clip) { this._clip = null; this.pause(); }
    this.formHead.style.left = `${clamp(t / D, 0, 1) * 100}%`;
    this.timeEl.textContent = `${fmt(t)} / ${fmt(D)}`;
    this.stripEl.setAttribute('aria-valuenow', String(Math.round(t / 1000)));
    this.stripEl.setAttribute('aria-valuetext', fmt(t));
    if (this._stripAt == null || Math.abs(this._map().x(t) - this._map().x(this._stripAt)) >= 0.5) this._drawStrip();
    for (const m of this.asks) if (t > m.t_ms + 50 && !this.shown.has(m)) this._showAnswer(m);  // the playhead has passed it
    // QA C30: a seek lands up to a codec frame early (113.737 s for a moment at 113.740; an mp3 frame is 26 ms), and the
    // lookup then showed the moment before. Near the time last asked for, the asked time decides; else 15 ms of slack.
    const asked = this._asked != null && Math.abs(t - this._asked) < 80 ? this._asked : null;
    if (this._asked != null && asked == null) this._asked = null;
    const tq = asked != null ? Math.max(t, asked) + 1 : t + 15;
    const si = bsearch(this.sections, tq, a => a.t_ms), sec = si >= 0 && (this.sections[si].end_ms == null || tq < this.sections[si].end_ms) ? si : -1;
    const mi = bsearch(this.moments, tq, a => a.t_ms);
    if (sec !== this.cur.sec || mi !== this.cur.mom) {
      this.cur = { sec, mom: mi };
      (this.segs || []).forEach((s, k) => { if (k === sec) s.setAttribute('aria-current', 'true'); else s.removeAttribute('aria-current'); });
      const S = sec >= 0 ? this.sections[sec] : null, Mo = mi >= 0 ? this.moments[mi] : null;
      put(this.nowSec, ...(S ? [h('span', { class: 'sm-lg-now-l' }, T('modules.guide.now_label')), S.form ? h('span', { class: 'sm-lg-chip' }, formLabel(S.form, S)) : null, h('b', null, S.label || '')] : [h('b', null, T('modules.guide.now_idle'))]));  // "Now" before the section: the box is where the playhead is, not a one-entry key to the form row (design on the course's 9d0ddd3, 2026-11-29)
      if (Mo && Mo.ask_html && !this.shown.has(Mo)) {  // the question first, the answer on "Show" or once passed
        this.nowText.replaceChildren(h('span', { class: 'sm-lg-ts' }, fmt(Mo.t_ms)), ' ', h('b', null, Mo.label || ''), ' ', h('span', { class: 'sm-lg-ask', html: Mo.ask_html }), ' ',
          h('button', { type: 'button', class: 'sm-lg-show', onclick: () => this._showAnswer(Mo) }, T('modules.guide.show')));
      } else this.nowText.innerHTML = Mo ? `<span class="sm-lg-ts">${fmt(Mo.t_ms)}</span> <b>${Mo.label || ''}</b> ${Mo.ask_html ? `<span class="sm-lg-ask">${Mo.ask_html}</span> ` : ''}${Mo.html || ''}` : (S && S.html ? S.html : '');
      // one current item: the section's or the moment's, whichever began last (design QA, course 59c5994 ch 2: a long
      // section's item stayed lit beside the later moment's)
      const cur = S && Mo ? (Mo.t_ms >= S.t_ms ? Mo : S) : (Mo || S), curLi = cur ? this.listItems.find(li => li._as.includes(cur)) : null;
      const inLi = S && cur !== S ? this.listItems.find(li => li._as.includes(S) && li !== curLi) : null;  // the section around it: a quieter mark
      for (const li of this.listItems) { const on = li === curLi; li.classList.toggle('on', on); li.classList.toggle('in', li === inLi); if (on) li.setAttribute('aria-current', 'true'); else li.removeAttribute('aria-current'); }
      this._followList(curLi);
      const a = Mo || S; if (a) for (const f of this.subs.annotation) f(a);
    }
    this._syncScore(t);
    for (const f of this.subs.time) f(t);
  }
}
ListeningGuide._all = new Set();
ListeningGuide._n = 0;

// ---------- the staff strip at a moment t (shared by the guide and the kit's Strip). d: {notes, measures, sections,
// moments, dur, keys, degrees, targets}; d.centre is cached on d. Five lines, the bars and the notes of the window
// around now: played notes in full ink, the ones under the light lifted, the ones to come faint. Without synced notes:
// the sections and listening moments on the lines (no waveform, no invented notes).
// QA CZ2 (director 2026-11-25): the strip draws real clefs, so a note's staff position is its pitch. The treble or bass
// clef by the piece's median when its range (2nd to 98th percentile) fits that staff with up to three ledger lines,
// else a grand staff (treble over bass five spaces apart, a brace, middle C on a ledger below the treble); a spec may set score.clef
// ("treble" | "bass" | "grand") or score.staves (2 = grand). Clef outlines: the Leipzig music font, Copyright (c)
// 2014, Etienne Darbellay, Jean-Francois Marti and Laurent Pugin, with Reserved Font Name "Leipzig"; created by
// Etienne Darbellay, Jean-Francois Marti, Laurent Pugin, and Klaus Rettinghaus. SIL Open Font License 1.1; the full
// notice and licence are in studio-modules/OFL-Leipzig.txt. 250 units a staff space, origin on the clef's own line
// (G4, F3).
const CLEF_G = 'M441 -245c-23 -4 -48 -6 -76 -6c-59 0 -102 7 -130 20c-88 42 -150 93 -187 154c-26 44 -43 103 -48 176c0 6 -1 13 -1 19c0 54 15 111 45 170c29 57 65 106 110 148s96 85 153 127c-3 16 -8 46 -13 92c-4 43 -5 73 -5 89c0 117 16 172 69 257c34 54 64 82 89 82 c21 0 43 -30 69 -92s39 -115 41 -159v-15c0 -109 -21 -162 -67 -241c-13 -20 -63 -90 -98 -118c-13 -9 -25 -19 -37 -29l31 -181c8 1 18 2 28 2c58 0 102 -12 133 -35c59 -43 92 -104 98 -184c1 -7 1 -15 1 -22c0 -123 -87 -209 -181 -248c8 -57 17 -110 25 -162 c5 -31 6 -58 6 -80c0 -30 -5 -53 -14 -70c-35 -64 -88 -99 -158 -103c-5 0 -11 -1 -16 -1c-37 0 -72 10 -108 27c-50 24 -77 59 -80 105v11c0 29 7 55 20 76c18 28 45 42 79 44h6c49 0 93 -42 97 -87v-9c0 -51 -34 -86 -105 -106c17 -24 51 -36 102 -36c62 0 116 43 140 85 c9 16 13 41 13 74c0 20 -1 42 -5 67c-8 53 -18 106 -26 159zM461 939c-95 0 -135 -175 -135 -286c0 -24 2 -48 5 -71c50 39 92 82 127 128c40 53 60 100 60 140v8c-4 53 -22 81 -55 81h-2zM406 119l54 -326c73 25 110 78 110 161c0 7 0 15 -1 23c-7 95 -57 142 -151 142h-12 zM382 117c-72 -2 -128 -47 -128 -120v-7c2 -46 43 -99 75 -115c-3 -2 -7 -5 -10 -10c-70 33 -116 88 -123 172v11c0 68 44 126 88 159c23 17 49 29 78 36l-29 170c-21 -13 -52 -37 -92 -73c-50 -44 -86 -84 -109 -119c-45 -69 -67 -130 -67 -182v-13c5 -68 35 -127 93 -176 s125 -73 203 -73c25 0 50 3 75 9c-19 111 -36 221 -54 331z';
const CLEF_F = 'M582 -120c0 32 26 58 58 58s58 -26 58 -58s-26 -58 -58 -58s-58 26 -58 58zM582 120c0 32 26 58 58 58s58 -26 58 -58s-26 -58 -58 -58s-58 26 -58 58zM158 96c51 0 73 -14 88 -49l16 -39c0 -17 -2 -30 -7 -40c-3 -11 -10 -21 -19 -31c-17 -18 -49 -43 -84 -43 c-55 0 -77 13 -112 44c-24 21 -35 55 -35 100c0 46 14 81 32 112c30 52 71 79 137 93l36 6l26 2c154 0 235 -68 274 -182c11 -32 18 -68 18 -107c0 -103 -26 -182 -68 -250c-89 -145 -234 -230 -412 -288l-30 -5c-9 0 -14 3 -14 8c3 10 5 11 10 16c35 15 70 30 96 44l78 43 c96 57 162 136 197 258c9 33 17 60 22 100c3 22 5 35 6 39c-7 69 -16 115 -23 140s-4 22 -16 40c-8 12 -19 23 -31 34c-24 21 -62 44 -118 44c-48 0 -84 -8 -113 -28c-28 -19 -42 -44 -42 -73v-16c2 -5 3 -9 4 -11c24 22 52 39 84 39z';
// Spelling (director 2026-11-25: the fugue's A-flat 4 was drawn on the G line, as a G-sharp). A note takes its letter
// from the engraving beside the strip when there is one (svgLetters: each notehead's line or space under its staff's
// clef), else from the key: the spec's score.key / keys, else the key signature whose major scale holds most of the
// notes' time; flats in a flat key, sharps in a sharp key, the relative minor's raised leading tone as a sharp. The
// octave comes from the MIDI pitch.
const NAT = [0, 2, 4, 5, 7, 9, 11];
// Reading music `highlight`: the engraving's elements of one symbol type (Verovio's SVG classes)
const TEMPO_WORDS = /\b(tempo|a tempo|rit|ritard|rall|accel|allegr|andant|adagi|largo|lento|presto|vivace|moderato|giusto|mosso|rubato|stretto|calando|smorz|morendo|grave|maestoso)/i;
function hlTargets(svg, type, measures) {
  const q = sel => [...svg.querySelectorAll(sel)];
  const one = { clef: 'g.clef', timesig: 'g.meterSig', keysig: 'g.keySig', accidental: 'g.accid[data-accid]', rest: 'g.rest, g.mRest, g.multiRest', tie: 'g.tie', fermata: 'g.fermata',
    dynamic: 'g.dynam', hairpin: 'g.hairpin', slur: 'g.slur', artic: 'g.artic', pedal: 'g.pedal' }[type];
  if (one) return q(one).filter(e => !e.parentNode.closest('g.sm-hl') && (type !== 'keysig' || e.querySelector('g.keyAccid, use')));
  if (type === 'tempo') return [...q('g.tempo'), ...q('g.dir').filter(e => TEMPO_WORDS.test(e.textContent || ''))];
  if (type === 'repeat') return q('g.barLine[data-form^="rpt"], g.ending, g.repeatMark');
  let m = /^staff:(\d+)$/.exec(type);
  if (m) { const n = +m[1] - 1; return q('g.measure').map(ms => [...ms.children].filter(e => e.classList.contains('staff'))[n]).filter(Boolean); }
  m = /^bars:(\d+)-(\d+)$/.exec(type);
  if (m) { const a = +m[1], b = +m[2], ids = new Set(measures.filter(r => +r[1] >= a && +r[1] <= b).map(r => r[0]));
    return q('g.measure[data-id]').filter(e => ids.has(e.dataset.id)); }
  return [];
}
// a button anywhere on the page with data-sm-highlight="TRACK TYPE" lights that track's symbols (the course's
// {{visual highlight TRACK TYPE | label}} token)
// "Show it on the score" for any guide on the page, mounted or not: the guide whose spec.id is ID lights TYPE and brings
// it into view. A guide not mounted (a lesson's other record tab) is asked for: an "sm-highlight-request" event
// ({id, type}, bubbling from the button; a host that opens the tab calls preventDefault), else a click on the host's
// [data-sm-guide-tab="ID"]; then it waits for that guide and its score (course review, 2026-11-29: presses aimed at
// another tab did nothing). Resolves to the number lit.
async function showHighlight(id, type, from) {
  let g = [...ListeningGuide._all].find(x => x.spec.id === id);
  if (!g) {
    const ev = new CustomEvent('sm-highlight-request', { bubbles: true, cancelable: true, detail: { id, type } });
    (from || document).dispatchEvent(ev);
    if (!ev.defaultPrevented) { const tab = document.querySelector(`[data-sm-guide-tab="${CSS.escape(id)}"]`); if (tab) tab.click(); }
    for (let k = 0; k < 100 && !g; k++) { await new Promise(r => setTimeout(r, 50)); g = [...ListeningGuide._all].find(x => x.spec.id === id); }
  }
  if (!g) return 0;
  await g.ready;
  await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));  // the box laid out (its height set)
  return g.highlight(type, 4000, { reveal: true });
}
document.addEventListener('click', ev => {
  const b = ev.target.closest && ev.target.closest('[data-sm-highlight]'); if (!b) return;
  const [id, type] = b.getAttribute('data-sm-highlight').trim().split(/\s+/);
  ev.preventDefault();
  showHighlight(id, type, b);
});
function svgLetters(root) {
  // Each staff's clef is followed through the piece (design QA, course 59c5994: Maple Leaf's left hand moves to the
  // treble clef in strain B, and Verovio writes that change as a clef inside the staff's layer, often at the end of
  // the measure before; reading only the clef at a staff's start put every note after a change a third off). Within a
  // measure, the clefs (the staff's own and any in its layers) and the noteheads go by x; the clef in force carries
  // into the next measure of the same staff, and a system's opening clef restates it.
  const map = new Map(), clefOf = new Map();  // staff index -> { L: the clef's letter, at: its line, in steps below the top line }
  // An engraving made since the studio writes the source's spelling on each note (data-pname, data-oct) is spelled from
  // that: map.steps holds each note's exact step (C4 = 0). The clefs are read only for older engravings without it.
  map.steps = new Map();
  for (const nt of root.querySelectorAll('g.note[data-id][data-pname][data-oct]')) {
    // the sounding octave: under an 8va line the note is written an octave down (data-oct), sounding at data-oct.ges
    const L = 'cdefgab'.indexOf(String(nt.dataset.pname).toLowerCase()), oc = parseInt(nt.getAttribute('data-oct.ges') || nt.dataset.oct, 10);
    if (L >= 0 && isFinite(oc)) { map.steps.set(nt.dataset.id, (oc - 4) * 7 + L); map.set(nt.dataset.id, L); }
  }
  const tr = el => { const m = /translate\(\s*([-\d.]+)[ ,]+([-\d.]+)/.exec((el && el.getAttribute('transform')) || ''); return m ? [+m[1], +m[2]] : null; };
  const clefLetter = u => {  // SMuFL: G clefs E050-E05B and the G clef change E07A, C clefs E05C-E061 and E07B, F clefs E062-E06A and E07C
    const c = parseInt(((u.getAttribute('href') || u.getAttribute('xlink:href') || '').match(/E0([5-7][0-9A-F])/) || [])[1] || '', 16);
    return (c >= 0x50 && c <= 0x5B) || c === 0x7A ? 4 : (c >= 0x5C && c <= 0x61) || c === 0x7B ? 0 : (c >= 0x62 && c <= 0x6A) || c === 0x7C ? 3 : null;
  };
  for (const meas of root.querySelectorAll('g.measure')) {
    [...meas.children].filter(e => e.classList.contains('staff')).forEach((st, i) => {
      const ys = [...st.children].filter(e => e.tagName.toLowerCase() === 'path').map(p => +((/M\s*[-\d.]+\s+([-\d.]+)/.exec(p.getAttribute('d') || '') || [])[1])).filter(v => isFinite(v)).sort((x, y) => x - y);
      if (ys.length < 5) return;
      const Y0 = ys[0], half = (ys[4] - ys[0]) / 8, ev = [];
      for (const u of st.querySelectorAll('g.clef use')) { const xy = tr(u), L = clefLetter(u); if (xy && L != null) ev.push({ x: xy[0], clef: { L, at: Math.round((xy[1] - Y0) / half) } }); }
      for (const nt of st.querySelectorAll('g.note[data-id]')) { if (map.steps.has(nt.dataset.id)) continue; const xy = tr(nt.querySelector('g.notehead use')); if (xy) ev.push({ x: xy[0], id: nt.dataset.id, y: xy[1] }); }
      ev.sort((a, b) => a.x - b.x || (a.clef ? -1 : 0) - (b.clef ? -1 : 0));  // a clef at a note's x comes first
      let c = clefOf.get(i);
      for (const e of ev) {
        if (e.clef) { c = e.clef; continue; }
        if (!c) continue;
        map.set(e.id, (((c.L + c.at - Math.round((e.y - Y0) / half)) % 7) + 7) % 7);  // the top line's letter is L + at
      }
      if (c) clefOf.set(i, c);
    });
  }
  return map;
}
function keySig(d) {  // the number of sharps (> 0) or flats (< 0)
  if (d._sig != null) return d._sig;
  const SIG = { C: 0, G: 1, D: 2, A: 3, E: 4, B: 5, 'F#': 6, 'C#': 7, F: -1, Bb: -2, Eb: -3, Ab: -4, Db: -5, Gb: -6, Cb: -7 };
  const k = d.key || (d.keyList && d.keyList[0]);
  if (k) {
    const name = String(Array.isArray(k) ? k[1] : (k.tonic || k)).replace('♭', 'b').replace('♯', '#'), minor = /min/i.test(Array.isArray(k) ? k[2] : (k.mode || ''));
    const tonicName = name.charAt(0).toUpperCase() + name.slice(1);
    const rel = minor ? Object.keys(SIG).find(x => (pcOf(x) - 3 + 12) % 12 === (pcOf(tonicName) ?? 99) && Math.abs(SIG[x]) <= 6) : tonicName;  // a minor key: its relative major (three semitones up)
    if (rel != null && SIG[rel] != null) return (d._sig = SIG[rel]);
  }
  const w = new Array(12).fill(0); for (const n of d.notes || []) w[((n[3] % 12) + 12) % 12] += Math.max(1, n[2] - n[1]);
  let best = 0, bs = -1;
  for (let s = -6; s <= 6; s++) { const tp = ((7 * s) % 12 + 12) % 12, sc = NAT.reduce((a, iv) => a + w[(tp + iv) % 12], 0) - Math.abs(s) * 1e-6; if (sc > bs) { bs = sc; best = s; } }
  return (d._sig = best);
}
function spellStep(n, d) {
  const m = n[3], s0 = stepOf(m);
  const fit = L => [s0, s0 + 1, s0 - 1].find(c => ((c % 7) + 7) % 7 === L);
  const natMidi = s => (Math.floor(s / 7) + 5) * 12 + NAT[((s % 7) + 7) % 7];
  if (d.letters && d.letters.steps && d.letters.steps.has(n[0])) {  // the source's own spelling
    // its octave from the pitch where they part by octaves (an engraving made before data-oct.ges: a note under an 8va
    // line carried its written octave, and the strip drew Mountain King's B5 as B4; design's kit CZ2 on 3a05248)
    const st = d.letters.steps.get(n[0]); return st + 7 * Math.round((m - natMidi(st)) / 12);
  }
  // the engraving's letter, if spelling the pitch on it takes at most one accidental (a misread letter a third off needs
  // two or three and falls back to the key's spelling)
  if (d.letters && d.letters.has(n[0])) { const c = fit(d.letters.get(n[0])); if (c != null && Math.abs(m - natMidi(c)) <= 1) return c; }
  const s = keySig(d), tp = ((7 * s) % 12 + 12) % 12, tl = s >= 0 ? (4 * s) % 7 : (3 * -s) % 7, pc = ((m % 12) + 12) % 12;
  const deg = NAT.findIndex(iv => (tp + iv) % 12 === pc);
  if (deg >= 0) return fit((tl + deg) % 7) ?? s0;
  if (pc === (tp + 8) % 12) return fit((tl + 4) % 7) ?? s0;  // the relative minor's leading tone: a raised fifth degree
  const flat = s < 0 || (s === 0 && (pc === 3 || pc === 10));
  const nb = NAT.findIndex(iv => (tp + iv) % 12 === (flat ? (pc + 1) % 12 : (pc + 11) % 12));
  return nb >= 0 ? fit((tl + nb) % 7) ?? s0 : s0;
}
function staffLayout(d) {
  if (d._lay) return d._lay;
  const ps = (d.notes || []).map(n => spellStep(n, d)).sort((a, b) => a - b), q = f => ps.length ? ps[Math.min(ps.length - 1, Math.floor(ps.length * f))] : 6;
  const lo = q(0.02), hi = q(0.98), med = q(0.5), R = { treble: [-4, 16], bass: [-16, 4] };
  let clef = d.clef === 'treble' || d.clef === 'bass' || d.clef === 'grand' ? d.clef : d.staves === 2 ? 'grand' : null;
  if (!clef) { const pref = med >= 0 ? 'treble' : 'bass', other = pref === 'treble' ? 'bass' : 'treble'; clef = lo >= R[pref][0] && hi <= R[pref][1] ? pref : lo >= R[other][0] && hi <= R[other][1] ? other : 'grand'; }
  const lines = clef === 'treble' ? [2, 4, 6, 8, 10] : clef === 'bass' ? [-10, -8, -6, -4, -2] : [-10, -8, -6, -4, -2, 2, 4, 6, 8, 10];
  return (d._lay = { clef, lines, top: lines[lines.length - 1], bot: lines[0], min: ps[0] ?? 0, max: ps[ps.length - 1] ?? 0 });
}
function paintStaff(G, W, H, t, d) {
  const M = stripMap(d, W), Tx = M.x(t), X = ms => M.x(ms) - Tx + W * HEAD_AT, t0 = M.ms(Tx - W * HEAD_AT), t1 = M.ms(Tx + W * (1 - HEAD_AT));
  G.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const N = d.notes || [];
  const L = N.length ? staffLayout(d) : null;
  // the staff: with notes, the clef's lines, the gap sized so the piece's whole range fits (3.5 to 8 px a space).
  // A grand staff's two staves stand GRAND_SEP steps further apart each (CR10, design's QA of course 3ab79d7: two
  // spaces apart they read as one ten-line staff): five spaces between the treble's bottom line and the bass's top
  // line, a staff and a half, as in print. Steps (C4 = 0) are drawn at vs(step): middle C and up on the treble staff
  // (middle C on its ledger below it), B3 and down on the bass staff.
  const cw = L && L.clef === 'grand' ? 30 : 24, E = L && L.clef === 'grand' ? GRAND_SEP : 0, vs = s => s >= 0 ? s + E : s - E;
  let gap = Math.max(5, Math.min(8, H / 13)), mid = H / 2 + 4, midStep = 6;
  if (L) {
    midStep = L.clef === 'grand' ? 0 : L.lines[2];
    const vtop = Math.max(vs(L.max), vs(L.top) + 2), vbot = Math.min(vs(L.min), vs(L.bot) - 2);  // steps, with a space of room either side
    gap = clamp((H - 16) / ((vtop - vbot) / 2 + 1), 3.5, 8);
    mid = (H - 8) / 2 + 4 + ((vtop + vbot) / 2 - midStep) * gap / 2;
  }
  const yS = s => mid - (vs(s) - midStep) * gap / 2, top = L ? yS(L.top) : mid - 2 * gap;
  // the lead-in before measure 1 (CR10: drawn with full lines and no barline, it read as an empty bar 1) is a faded
  // stub: the clef keeps the strip's left edge (design, course 28c0bef: a clef moved to the music's start sat under the
  // playhead's glow at rest, with a third of the strip empty before it), the staff lines are faint (class "lead", no
  // steps) up to the first measure (or the first note, if a pickup comes before it) and full from there; measure 1
  // begins without a barline of its own, as in print.
  const m1 = N.length && d.measures && d.measures.length ? d.measures[0][2] : null, n1 = N.length ? N[0][1] : null;
  const pickup = n1 != null && m1 != null && n1 < m1 - 30, begin = n1 == null ? null : m1 == null || pickup ? n1 : m1;
  const xs = begin == null ? 0 : clamp(X(begin) - (pickup || m1 == null ? 4 : 0), cw, W);  // where the full staff begins
  const kids = [];
  if (L) {
    for (const s of L.lines) {
      if (xs > cw + 1) kids.push(sv('line', { class: 'lead', x1: 0, x2: xs, y1: yS(s), y2: yS(s) }));
      if (xs < W) kids.push(sv('line', { class: 'ln', x1: xs, x2: W, y1: yS(s), y2: yS(s), 'data-step': s }));
    }
  } else for (let k = 0; k < 5; k++) kids.push(sv('line', { class: 'ln', x1: 0, x2: W, y1: top + k * gap, y2: top + k * gap }));
  if (N.length) {
    const sysTop = yS(L.top), sysBot = yS(L.bot);
    (d.measures || []).forEach((m, i) => {
      if (m[2] < t0 || m[2] > t1 || (i === 0 && !pickup)) return;  // measure 1 begins at the clef, as in print
      kids.push(sv('line', { class: 'bar', x1: X(m[2]), x2: X(m[2]), y1: sysTop, y2: sysBot }));
    });
    const yN = n => clamp(yS(spellStep(n, d)), 4, H - 4), yOf = m => clamp(yS(stepOf(m)), 4, H - 4);
    const ledgers = (x, s) => {  // ledger lines from the note's staff to the note, at every line position between (QA CZ2)
      const [tp, bt] = L.clef === 'grand' ? (s >= 0 ? [10, 2] : [-2, -10]) : [L.top, L.bot], at = [];
      if (s >= tp + 2) for (let e = tp + 2; e <= s; e += 2) at.push(e);
      else if (s <= bt - 2) for (let e = bt - 2; e >= s; e -= 2) at.push(e);
      for (const e of at) kids.push(sv('line', { class: 'ledger', x1: x - 1.5, x2: x + 8, y1: yS(e), y2: yS(e) }));
    };
    const lo = bsearch(N, t0 - 4000, n => n[1]) + 1;
    let mel = null;  // the melody note under the light: the highest one sounding now
    for (let i = Math.max(0, lo); i < N.length && N[i][1] <= t1; i++) {
      const n = N[i]; if (n[2] < t0) continue;
      const on = n[1] <= t && n[2] > t, done = n[2] <= t, x = X(n[1]), y = yN(n);
      if (on && (!mel || n[3] > mel[3])) mel = n;
      const w = Math.max(4, X(n[2]) - X(n[1])), st = on ? ' on' : done ? ' done' : '';
      kids.push(sv('rect', { class: 'dur' + st, x, y: y - 1, width: w, height: 2, rx: 1 }));
      ledgers(x, spellStep(n, d));
      kids.push(sv('ellipse', { class: 'nh' + st, cx: x + 3.3, cy: y, rx: 3.4, ry: 2.4, transform: `rotate(-20 ${x + 3.3} ${y})`, 'data-m': n[3], 'data-id': n[0] }));
    }
    {
      const k = gap / 250, back = sv('rect', { class: 'clefback', x: 0, y: 0, width: cw, height: H });
      const g = sv('g', { class: 'clefs', 'data-clef': L.clef });
      g.append(back);
      if (L.clef !== 'bass') g.append(sv('path', { class: 'clef', d: CLEF_G, transform: `translate(${cw - 20} ${yS(4)}) scale(${k} ${-k})`, 'data-clef': 'G' }));
      if (L.clef !== 'treble') g.append(sv('path', { class: 'clef', d: CLEF_F, transform: `translate(${cw - 20} ${yS(-4)}) scale(${k} ${-k})`, 'data-clef': 'F' }));
      if (L.clef === 'grand') {  // the system line and a brace before it
        const y0 = yS(L.top), y1 = yS(L.bot), ym = (y0 + y1) / 2;
        g.append(sv('line', { class: 'sysl', x1: 8, x2: 8, y1: y0, y2: y1 }));
        g.append(sv('path', { class: 'brace', d: `M7 ${y0} C1 ${y0 + (ym - y0) * 0.25} 6 ${ym - (ym - y0) * 0.2} 1 ${ym} C6 ${ym + (y1 - ym) * 0.2} 1 ${y1 - (y1 - ym) * 0.25} 7 ${y1}` }));
      }
      kids.push(g);
    }
    if (d.degrees && mel && d.keys && d.keys.length) {  // the scale degree of the melody note under the light, in the key the guide gives
      const k = d.keys[Math.max(0, bsearch(d.keys, mel[1], a => a[0]))];
      const dg = k[2][(((mel[3] - k[1]) % 12) + 12) % 12];
      const tx = sv('text', { class: 'deg', x: clamp(X(mel[1]) + 3.3, 40, W - 40), y: Math.max(16, yN(mel) - 12), 'text-anchor': 'middle' }); tx.textContent = T('modules.strip.degree', { degree: dg }); kids.push(tx);
    }
  } else {
    const D = d.dur || 1, S = d.sections || [];
    S.forEach((a, k) => {
      const end = a.end_ms ?? (S[k + 1] ? S[k + 1].t_ms : D);
      if (end < t0 || a.t_ms > t1) return;
      const on = a.t_ms <= t && t < end;
      kids.push(sv('rect', { class: 'sec' + (on ? ' on' : ''), x: X(a.t_ms), y: top, width: Math.max(1, X(end) - X(a.t_ms)), height: 4 * gap }));
      kids.push(sv('line', { class: 'bar', x1: X(a.t_ms), x2: X(a.t_ms), y1: top - 6, y2: top + 4 * gap + 6 }));
      if (a.form || a.label) {  // the label fits its own segment (in full, else the form letter, else none; QA K1, C14)
        // and never sits under the fixed playhead (QA C21): the segment's part left of the light, else right of it
        const cw = 7.9, hx = W * HEAD_AT, s0 = Math.max(X(a.t_ms), 0) + 6, s1 = Math.min(X(end), W) - 6;
        const parts = [[s0, Math.min(s1, hx - 16)], [Math.max(s0, hx + 16), s1]].filter(([u, v]) => v > u);
        const full = a.form ? `${formLabel(a.form, a)}${a.label ? `\u00a0· ${a.label}` : ''}` : a.label, short = a.form ? formLabel(a.form, a) : '';
        let put = null;
        for (const txt of [full, short, a.form === 'x' ? '·' : '']) { if (!txt || put) continue; const pt = parts.find(([u, v]) => txt.length * cw <= v - u); if (pt) put = [txt, pt[0]]; }
        if (put) { const tx = sv('text', { class: 'slab', x: put[1], y: top - 8 }); tx.textContent = put[0]; kids.push(tx); }
      }
    });
    for (const m of d.moments || []) { if (m.t_ms < t0 || m.t_ms > t1) continue; kids.push(sv('line', { class: 'tick' + (m.t_ms <= t ? ' done' : ''), x1: X(m.t_ms), x2: X(m.t_ms), y1: top + gap, y2: top + 3 * gap })); }
    // a record with no score to sync: say so on the strip, not an empty staff (QA C14)
    const sx = W * HEAD_AT + 16, NS = [T('modules.strip.no_score.long'), T('modules.strip.no_score.mid'), T('modules.strip.no_score.short')], sTxt = NS.find(s => s.length * 7.3 <= W - sx - 8) || NS[2];  // right of the light, never under it
    const say = sv('text', { class: 'snone', x: sx, y: top + 4 * gap + 18 }); say.textContent = sTxt; kids.push(say);
  }
  if (d.targets) for (const tg of d.targets) if (tg >= t0 && tg <= t1) kids.push(sv('line', { class: 'acc', x1: X(tg), x2: X(tg), y1: top - 4, y2: top + 4 * gap + 4 }));
  G.replaceChildren(...kids);
}

// ---------- the visual-aid kit (design spec 3.4, section 10; interface in SPEC.md, "The visual-aid kit")
// A clock is anything with: time (ms), duration, playing, on('time' | 'play' | 'pause' | 'ended', f), play(), pause(),
// toggle(), seek(ms). A ListeningGuide is one, an ABToggle is one, and clockFor(<audio>) makes one. Aids take
// {clock} in their options (or "clock" in their spec): the clock object, or the id of a guide (or of a clockFor
// clock) on the same page, which may be created later.
const CLOCKS = new Map(), CLOCK_WAIT = new Map();
function announceClock(id, c) {
  if (id == null) return; const k = String(id); CLOCKS.set(k, c);
  const w = CLOCK_WAIT.get(k); if (w) { CLOCK_WAIT.delete(k); for (const f of w) f(c); }
}
function withClock(c, f) {
  if (c == null) return;
  if (typeof c === 'object') { f(c); return; }
  const k = String(c); if (CLOCKS.has(k)) { f(CLOCKS.get(k)); return; }
  if (!CLOCK_WAIT.has(k)) CLOCK_WAIT.set(k, []); CLOCK_WAIT.get(k).push(f);
}
const RM = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
const EVENTS = () => ({ time: new Set(), play: new Set(), pause: new Set(), ended: new Set() });
const emit = (subs, k, v) => { for (const f of subs[k] || []) { try { f(v); } catch (e) { console.error(e); } } };
const byT = (a, b) => a.t_ms - b.t_ms;

class Clock {  // an <audio> as a clock, with the bus's fades and one sound at a time
  constructor(au, opts = {}) {
    this.audio = au; this.opts = opts; this.subs = EVENTS(); this._pending = null;
    if (opts.owner) au._mtOwner = typeof opts.owner === 'function' ? { fadeOut: opts.owner } : opts.owner;  // the host's stop, used by the bus
    let raf = 0; const loop = () => { emit(this.subs, 'time', this.time); if (!au.paused) raf = requestAnimationFrame(loop); };
    au.addEventListener('play', () => { if (this._pending != null && reloading(au)) this._pending = null; emit(this.subs, 'play'); cancelAnimationFrame(raf); raf = requestAnimationFrame(loop); });  // QA C30b: the sound's time, not the click's
    au.addEventListener('pause', () => { emit(this.subs, 'pause'); emit(this.subs, 'time', this.time); });
    au.addEventListener('ended', () => emit(this.subs, 'ended'));
    au.addEventListener('seeked', () => emit(this.subs, 'time', this.time));
    au.addEventListener('loadedmetadata', () => {
      if (this._pending != null) {
        if (this._pending > 0 && !canSeek(au, this._pending / 1000)) { if (!au.paused) this._pending = null; wholeFile(au, () => { this._pending = null; emit(this.subs, 'time', this.time); }); emit(this.subs, 'time', this.time); return; }  // QA C30
        takeResume(au); au.currentTime = this._pending / 1000; this._pending = null;
      }
      emit(this.subs, 'time', this.time);
    });
    if (opts.id != null) announceClock(opts.id, this);
  }
  on(k, f) { this.subs[k] && this.subs[k].add(f); return () => this.subs[k] && this.subs[k].delete(f); }
  get time() { return this._pending != null ? this._pending : (this.audio.currentTime || 0) * 1000; }
  get duration() { return (isFinite(this.audio.duration) ? this.audio.duration * 1000 : 0) || this.opts.duration_ms || 0; }
  get playing() { return !this.audio.paused; }
  get owner() { return this.audio._mtOwner || null; }  // what the bus fades out when another sound starts (set on first play)
  play() { return SND.play(this.audio, { onsetMs: this.opts.onsetMs }).catch(() => {}); }
  pause() { SND.pause(this.audio); }
  toggle() { this.playing ? this.pause() : this.play(); }
  seek(ms) {
    ms = Math.max(0, ms);
    if (this.audio.readyState < 1) { this._pending = ms; this.audio.preload = 'auto'; emit(this.subs, 'time', ms); return; }
    if (ms > 0 && !canSeek(this.audio, ms / 1000)) { this._pending = this.audio.paused ? ms : null; emit(this.subs, 'time', this.time); wholeFile(this.audio, () => { this._pending = null; emit(this.subs, 'time', this.time); }); return; }  // QA C30, C30b: playing, the sound's time
    this.audio.currentTime = ms / 1000; SND.jumped(this.audio, { onsetMs: this.opts.onsetMs }); emit(this.subs, 'time', this.time);
  }
}
const clockFor = (au, opts) => au._smClock || (au._smClock = new Clock(au, opts));

// the common frame of every aid: the listening target above (spec.target_html), the answer after playback
// (spec.answer_html: shown when the clock ends, when the aid's own span has passed, or on "Show the answer"),
// data-state idle | playing | paused | ended, space for play and pause, the arrows to step
class Aid {
  constructor(el, spec, opts, kind, schema, label) {
    spec = spec || {}; opts = opts || {};
    if (spec.schema && !String(spec.schema).startsWith(schema)) throw new Error(`${label}: expected schema ${schema}, got ${spec.schema}`);
    this.el = el; this.spec = spec; this.opts = opts; this.kind = kind; this.clock = null; this._un = []; this._ended = false;
    this.root = h('section', { class: `sm-aid sm-${kind}`, 'data-era': spec.era != null ? String(spec.era) : null, 'data-state': 'idle', 'aria-label': spec.title || label });
  }
  _frame(...body) {
    const S = this.spec;
    if (S.answer_html) {
      this.answer = h('p', { class: 'sm-aid-answer', hidden: true, html: S.answer_html });
      this.showAns = h('button', { type: 'button', class: 'sm-aid-show', onclick: () => this._reveal() }, T('modules.aid.show_answer'));
    }
    put(this.root,
      S.title ? h('h4', { class: 'sm-aid-title' }, S.title) : null,
      S.target_html || this.showAns ? h('p', { class: 'sm-aid-target' }, S.target_html ? h('span', { html: S.target_html }) : null, this.showAns ? ' ' : null, this.showAns || null) : null,
      ...body, this.answer || null,
      S.credit_html ? h('p', { class: 'sm-aid-credit', html: S.credit_html }) : null);
    this.el.replaceChildren(this.root);
    this.root.addEventListener('keydown', ev => {
      if (ev.target.closest('input,textarea,select,a')) return;
      if (ev.key === ' ' && ev.target.tagName !== 'BUTTON' && this.clock) { ev.preventDefault(); this.clock.toggle(); }
      else if ((ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') && this._step) { ev.preventDefault(); this._step(ev.key === 'ArrowRight' ? 1 : -1); }
      else if (this._key) this._key(ev);
    });
  }
  _attach(c) {
    withClock(c === undefined ? (this.opts.clock ?? this.spec.clock) : c, clk => {
      this.clock = clk;
      this._un.push(clk.on('time', t => { this._at(t); if (this.revealAt != null && t >= this.revealAt && clk.playing) this._reveal(); }),
        clk.on('play', () => { this._ended = false; this._state(); }), clk.on('pause', () => this._state()),
        clk.on('ended', () => { this._ended = true; this._reveal(); this._state(); this._onEnded && this._onEnded(); }));
      this._at(clk.time); this._state();
    });
  }
  _state() {
    const c = this.clock, p = !!(c && c.playing);
    this.root.dataset.state = p ? 'playing' : this._ended ? 'ended' : c && c.time > 0 ? 'paused' : 'idle';
  }
  _reveal() {
    if (!this.answer || !this.answer.hidden) return;
    this.answer.hidden = false; this.answer.classList.add('sm-kit-in'); if (this.showAns) this.showAns.remove();
  }
  get t() { return this.clock ? this.clock.time : 0; }
  destroy() { for (const f of this._un) f(); this._un = []; this.el.replaceChildren(); }
}

// drag to scrub (the music moves under the light), tap to jump: the guide's strip gesture, for the kit's strips
function scrubbable(el, getT, seek, getMap) {  // getMap: the strip's time map (stripMap)
  let drag = null;
  el.addEventListener('pointerdown', ev => { drag = { x: ev.clientX, t: getT(), moved: false }; el.setPointerCapture(ev.pointerId); });
  el.addEventListener('pointermove', ev => { if (!drag) return; const dx = ev.clientX - drag.x; if (Math.abs(dx) > 3) drag.moved = true; if (drag.moved) { const M = getMap(); seek(M.ms(M.x(drag.t) - dx)); } });
  el.addEventListener('pointerup', ev => {
    if (drag && !drag.moved) { const r = el.getBoundingClientRect(), M = getMap(); seek(M.ms(M.x(getT()) + ev.clientX - r.left - r.width * HEAD_AT)); }
    drag = null;
  });
  el.addEventListener('pointercancel', () => { drag = null; });
}

// ---- Strip (strip/1): the score, or the sections and moments, lighting as it plays under a fixed light; one
// annotation live at a time; ended (and under reduced motion) every annotation listed as a seek link
class Strip extends Aid {
  constructor(el, spec = {}, opts = {}) {
    super(el, spec, opts, 'strip', 'strip/1', T('modules.strip.label'));
    const ann = (spec.annotations || []).slice().sort(byT), sc = spec.score || {};
    this.d = {
      notes: (spec.notes || sc.notes || []).slice().sort((a, b) => a[1] - b[1]), measures: (spec.measures || sc.measures || []).slice().sort((a, b) => a[2] - b[2]),
      sections: tagRoles((spec.sections || ann.filter(a => a.kind === 'section')).slice().sort(byT)), moments: (spec.moments || ann.filter(a => (a.kind || 'moment') !== 'section')).slice().sort(byT),
      dur: spec.duration_ms || (spec.audio || {}).duration_ms || 0,
    };
    this.staff = sv('svg', { class: 'sm-kit-staff', 'aria-hidden': 'true', preserveAspectRatio: 'none' });
    this.box = h('div', { class: 'sm-kit-strip', role: 'slider', tabindex: '0', 'aria-label': T('modules.strip.position_aria'), 'aria-valuemin': '0' }, this.staff, h('i', { class: 'sm-kit-light', 'aria-hidden': 'true' }));
    this.live = h('p', { class: 'sm-strip-live', 'aria-live': 'polite' });
    const all = [...this.d.sections, ...this.d.moments].sort(byT);
    this.list = h('ol', { class: 'sm-strip-list', 'aria-label': T('modules.strip.list_aria') }, ...all.map(a => h('li', null,
      h('button', { type: 'button', onclick: () => this.clock && this.clock.seek(a.t_ms) }, h('span', { class: 'sm-kit-ts' }, fmt(a.t_ms)), ' ', h('b', null, a.form ? `${formLabel(a.form, a)}\u00a0· ${a.label || ''}` : (a.label || '')), a.html ? h('span', { html: ' ' + a.html }) : null))));
    this._frame(this.box, this.live, all.length ? this.list : null);
    scrubbable(this.box, () => this.t, ms => this.clock && this.clock.seek(clamp(ms, 0, this._dur() || 1e9)), () => stripMap(this.d, this.box.clientWidth || 600));
    this._step = dir => {
      const L = this.d.moments.length ? this.d.moments : this.d.sections; if (!L.length || !this.clock) return;
      const t = this.t, i = bsearch(L, t + (dir > 0 ? 1 : -600), a => a.t_ms);
      const n = L[clamp(i + (dir > 0 ? 1 : 0), 0, L.length - 1)]; this.clock.seek(n.t_ms);
    };
    new ResizeObserver(() => this._draw(true)).observe(this.box);
    this.cur = -2;
    this._attach();
    if (!this.clock) this._at(0);
  }
  _dur() { return (this.clock && this.clock.duration) || this.d.dur; }
  _draw(force) {
    const W = this.box.clientWidth || 0, H = this.box.clientHeight || 96, t = this.t;
    if (!W || (!force && this._drawnAt != null && Math.abs(stripMap(this.d, W).x(t) - stripMap(this.d, W).x(this._drawnAt)) < 0.5)) return;
    if (this.d.notes && this.d.notes.length) this.box.classList.toggle('grand', staffLayout(this.d).clef === 'grand');
    paintStaff(this.staff, W, H, t, this.d); this._drawnAt = t;
  }
  _at(t) {
    this._draw();
    this.box.setAttribute('aria-valuenow', String(Math.round(t / 1000))); this.box.setAttribute('aria-valuetext', fmt(t));
    const M = this.d.moments, i = bsearch(M, t, a => a.t_ms);
    if (i !== this.cur) {
      this.cur = i; const a = i >= 0 ? M[i] : null;
      put(this.live, ...(a ? [h('span', { class: 'sm-kit-ts' }, fmt(a.t_ms)), ' ', h('b', null, a.label || ''), a.html ? h('span', { html: ' ' + a.html }) : null] : []));
      this.live.classList.remove('sm-kit-in'); void this.live.offsetWidth; if (a) this.live.classList.add('sm-kit-in');
    }
  }
}

// ---- FormBlocks (form-blocks/1): the form as blocks that fill as the music passes; a repeat is marked "again", with
// a thin link to its first time, drawn when the repeat starts
class FormBlocks extends Aid {
  constructor(el, spec = {}, opts = {}) {
    super(el, spec, opts, 'form', 'form-blocks/1', T('modules.form.label'));
    const src = (spec.sections || (spec.annotations || []).filter(a => a.kind === 'section')).slice().sort(byT), D = spec.duration_ms || 0;
    this.secs = src.map((a, k) => ({ ...a, end: a.end_ms ?? (src[k + 1] ? src[k + 1].t_ms : (D || a.t_ms + 10000)) }));
    tagRoles(this.secs);
    const first = new Map(), steps = new Map();
    this.secs.forEach((s, k) => {
      const f = s.form || s.label || String(k); if (!steps.has(f)) steps.set(f, steps.size); s.step = steps.get(f) % 4;  // ink lightness steps, never hues
      if (s.form && s.form !== 'x' && s.form !== 'i') { if (first.has(s.form)) s.again = first.get(s.form); else first.set(s.form, k); }
    });
    const secOf = s => Math.max(1, Math.round((s.end - s.t_ms) / 1000));
    this.row = h('div', { class: 'sm-form-row', role: 'group', 'aria-label': spec.title || T('modules.form.row_aria') });
    this.links = sv('svg', { class: 'sm-form-links', 'aria-hidden': 'true' });
    this.blocks = this.secs.map((s, k) => {
      const lab = s.form ? formLabel(s.form, s, true) : String(k + 1), lab2 = s.label || (s._role ? T(`modules.form.${s._role}`) : ''), a = s.again != null ? this.secs[s.again] : null;
      return h('button', { type: 'button', class: `sm-form-b k${s.step}`, style: `flex-grow:${secOf(s)};min-width:${Math.max(44, Math.ceil(lab.length * 13.5 + 18))}px`, title: lab2 || null,
        'aria-label': a ? T('modules.form.block_again_aria', { label: lab2 || T('modules.form.section_n', { n: lab }), from: fmt(s.t_ms), to: fmt(s.end), form: formLabel(a.form), first: fmt(a.t_ms) })
          : T('modules.form.block_aria', { label: lab2 || T('modules.form.section_n', { n: lab }), from: fmt(s.t_ms), to: fmt(s.end) }),
        onclick: () => this.clock && this.clock.seek(s.t_ms) },
      h('span', { class: 'sm-form-fill', 'aria-hidden': 'true' }), h('span', { class: 'sm-form-l', 'aria-hidden': 'true' }, lab),
      lab2 ? h('span', { class: 'sm-form-lab', 'aria-hidden': 'true' }, lab2) : null, a ? h('span', { class: 'sm-form-again', 'aria-hidden': 'true' }, T('modules.form.again')) : null);
    });
    this.row.append(...this.blocks);
    this.wrap = h('div', { class: 'sm-form-wrap' }, this.links, this.row);
    // QA K3: a small label that would be cut is not shown (the block's title and aria-label keep it whole)
    // CH9-A (design, course ch 9 gate, faae907): in a block near its 44 px minimum the italic "again" at the top right sat
    // on the big letter (Amapa's strains at 1440). Where the tag is not whole inside its block or comes within 2 px of the
    // letter, it moves to the block's foot in the small label's place (.low; the label stays in the title and aria-label).
    const fitLabs = () => { for (const b of this.blocks) {
      const g = b.querySelector('.sm-form-again');
      if (g) {
        b.classList.remove('low');
        const ink = e => { const r = document.createRange(); r.selectNodeContents(e); return r.getBoundingClientRect(); };  // the text's own box
        const br = b.getBoundingClientRect(), gr = ink(g), lr = ink(b.querySelector('.sm-form-l'));
        const inside = gr.left >= br.left && gr.right <= br.right && gr.top >= br.top && gr.bottom <= br.bottom;
        const clear = gr.left >= lr.right + 2 || gr.right <= lr.left - 2 || gr.top >= lr.bottom + 2 || gr.bottom <= lr.top - 2;
        if (br.width && (!inside || !clear)) b.classList.add('low');
      }
      const l = b.querySelector('.sm-form-lab'); if (!l) continue; l.style.visibility = ''; if (l.scrollWidth > l.clientWidth + 1) l.style.visibility = 'hidden';
    } };
    // design's gate on e0bf586 (course 022400b, Cubanita at 1440): a wrapped row's blocks shared each line's spare width,
    // so the lines were at two scales ("A again" 179 px on line 2, about 60 on line 1). Where the blocks wrap, each is as
    // wide as its seconds at the one-line scale (its label's minimum where that is more), lines left ragged; one line
    // fills the row as before; under 560 px the container's four-a-line grid holds.
    const scale = () => {
      const W = this.row.clientWidth, n = this.blocks.length; if (!W || !n) return;
      this.blocks.forEach((b, k) => { b.style.flexBasis = ''; b.style.flexShrink = ''; b.style.flexGrow = String(secOf(this.secs[k])); });
      if (getComputedStyle(this.blocks[0]).flexBasis !== '0px') return;  // the narrow grid (container query)
      const t0 = this.blocks[0].offsetTop; if (this.blocks.every(b => b.offsetTop === t0)) return;
      const s = (W - 4 * (n - 1)) / this.secs.reduce((a, x) => a + secOf(x), 0);
      this.blocks.forEach((b, k) => { b.style.flexGrow = '0'; b.style.flexShrink = '0'; b.style.flexBasis = `${Math.floor(secOf(this.secs[k]) * s)}px`; });
    };
    const lay = () => { scale(); fitLabs(); };
    new ResizeObserver(lay).observe(this.row); if (document.fonts) document.fonts.ready.then(lay);
    this._frame(this.wrap);
    this._step = dir => { if (!this.clock || !this.secs.length) return; const i = bsearch(this.secs, this.t + (dir > 0 ? 1 : -1500), s => s.t_ms); this.clock.seek(this.secs[clamp(i + (dir > 0 ? 1 : 0), 0, this.secs.length - 1)].t_ms); };
    new ResizeObserver(() => this._drawLinks()).observe(this.row);
    this._linked = ''; this._attach(); if (!this.clock) this._at(0);
  }
  _at(t) {
    const want = [];
    this.blocks.forEach((b, k) => {
      const s = this.secs[k], f = t >= s.end ? 1 : t <= s.t_ms ? 0 : (t - s.t_ms) / (s.end - s.t_ms);
      if (b._f !== f) { b._f = f; b.style.setProperty('--fill', String(+f.toFixed(4))); }
      const on = t >= s.t_ms && t < s.end; b.classList.toggle('on', on); b.classList.toggle('done', t >= s.end);
      if (on) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
      if (s.again != null && t >= s.t_ms) want.push(k);
    });
    // design (course 5142932 sheet): the arcs of interleaved repeats (A B A B) crossed and merged; one arc at a time, from
    // the repeat most recently reached back to its first time
    want.splice(0, Math.max(0, want.length - 1));
    const key = want.join();
    if (key !== this._linked) { const added = want.filter(k => !this._linked.split(',').includes(String(k))); this._linked = key; this._drawLinks(added); }
  }
  _drawLinks(added = []) {  // a thin arc from a repeat to its first time, when both sit on one row (blocks wrap on the phone)
    const R = this.wrap.getBoundingClientRect(); if (!R.width) return;
    this.links.setAttribute('viewBox', `0 0 ${R.width} ${R.height}`);
    const kids = [];
    for (const k of this._linked.split(',').filter(Boolean).map(Number)) {
      const a = this.blocks[this.secs[k].again], b = this.blocks[k];
      if (a.offsetTop !== b.offsetTop) continue;
      const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect(), x1 = ra.left + ra.width / 2 - R.left, x2 = rb.left + rb.width / 2 - R.left, y = ra.top - R.top - 2;
      const lift = Math.min(22, 8 + (x2 - x1) / 30);
      kids.push(sv('path', { class: 'lk' + (added.includes(k) && !RM() ? ' new' : ''), d: `M${x1.toFixed(1)} ${y.toFixed(1)} C${x1.toFixed(1)} ${(y - lift).toFixed(1)} ${x2.toFixed(1)} ${(y - lift).toFixed(1)} ${x2.toFixed(1)} ${y.toFixed(1)}`, pathLength: '1' }));
    }
    this.links.replaceChildren(...kids);
  }
}

// ---- Timeline (timeline/1): where we are in time (and place) as the chapter's events go by. With a clock and events'
// t_ms the light follows the recording; otherwise it follows the page's scroll. One label shows at a time.
class Timeline extends Aid {
  constructor(el, spec = {}, opts = {}) {
    super(el, spec, opts, 'tl', 'timeline/1', T('modules.timeline.label'));
    this.ev = (spec.events || []).map((e, i) => ({ ...e, year: +e.year, i })).filter(e => isFinite(e.year)).sort((a, b) => a.year - b.year || (a.t_ms ?? 0) - (b.t_ms ?? 0));
    const ys = this.ev.map(e => e.year), span = spec.span || (ys.length ? [Math.min(...ys), Math.max(...ys)] : [1900, 1910]);
    this.y0 = Math.floor(+span[0]); this.y1 = Math.max(this.y0 + 1, Math.ceil(+span[1]));
    this.timed = this.ev.filter(e => e.t_ms != null).sort(byT);
    this.axis = sv('svg', { class: 'sm-tl-axis', 'aria-hidden': 'true', preserveAspectRatio: 'none' });
    this.light = h('i', { class: 'sm-tl-light', 'aria-hidden': 'true' });
    this.btns = this.ev.map(e => h('button', { type: 'button', class: 'sm-tl-e', 'aria-label': `${e.year}: ${e.label || ''}${e.place ? `, ${e.place}` : ''}`, onclick: () => this._pick(e, true) }, h('i', { 'aria-hidden': 'true' })));
    this.track = h('div', { class: 'sm-tl-track' }, this.axis, ...this.btns, this.light);
    this.scroller = h('div', { class: 'sm-tl-scroll', tabindex: '-1' }, this.track);
    this.note = h('div', { class: 'sm-tl-note', 'aria-live': 'polite' });
    this.list = h('ol', { class: 'sm-tl-list', 'aria-label': T('modules.timeline.list_aria') }, ...this.ev.map(e => h('li', null, h('span', { class: 'sm-kit-ts' }, String(e.year)), ' ', h('b', null, e.label || ''), e.place ? `\u00a0· ${e.place}` : '')));
    this._frame(this.scroller, this.note, this.list);
    this.cur = null; this._userAt = 0; this._manual = null;
    this.scroller.addEventListener('scroll', () => { if (!this._panning) this._userAt = performance.now(); }, { passive: true });
    this._step = dir => { const k = this.cur ? this.ev.indexOf(this.cur) : -1; const n = this.ev[clamp(k + dir, 0, this.ev.length - 1)]; if (n) { this._pick(n, true); this.btns[this.ev.indexOf(n)].focus(); } };
    new ResizeObserver(() => this._layout()).observe(this.scroller);
    this._layout();
    if (this.timed.length && (opts.clock ?? spec.clock) != null) this._attach();
    else {  // tied to the page's scroll: the year under the light follows the aid's passage through the viewport
      this._scrollY = window.scrollY;
      const on = () => { if (this._manual && Math.abs(window.scrollY - this._scrollY) < 80) return; this._manual = null; this._fromScroll(); };
      let q = 0; const f = () => { cancelAnimationFrame(q); q = requestAnimationFrame(on); };
      window.addEventListener('scroll', f, { passive: true }); this._un.push(() => window.removeEventListener('scroll', f));
      this._fromScroll();
    }
  }
  _x(year) { return (year - this.y0) / (this.y1 - this.y0); }
  _layout() {  // the track is at least 76 px per event (it scrolls inside itself on the phone); events too close stack in rows
    const W0 = this.scroller.clientWidth || 600, W = Math.max(W0, this.ev.length * 76), PAD = 28, axisY = 34;
    this.track.style.width = `${W}px`; this.W = W; this.PAD = PAD;
    const X = y => PAD + this._x(y) * (W - 2 * PAD), rows = [];
    let maxRow = 0;
    this.ev.forEach((e, k) => {
      const x = X(e.year); let r = 0; while (r < 3 && rows[r] != null && x - rows[r] < 46) r++; if (r === 3) r = 0;
      rows[r] = x; maxRow = Math.max(maxRow, r);
      const b = this.btns[k]; b.style.left = `${x - 22}px`; b.style.top = `${axisY - 22 + r * 46}px`; b.style.setProperty('--stem', `${r * 46}px`); b.classList.toggle('stacked', r > 0);
    });
    const H = axisY + maxRow * 46 + 30; this.track.style.height = `${H}px`;
    this.axis.setAttribute('viewBox', `0 0 ${W} ${H}`); this.axis.style.height = `${H}px`;
    const span = this.y1 - this.y0, every = span > 120 ? 25 : span > 60 ? 10 : span > 24 ? 5 : span > 8 ? 2 : 1;
    const kids = [sv('line', { class: 'ax', x1: PAD, x2: W - PAD, y1: axisY, y2: axisY })];
    for (let y = Math.ceil(this.y0 / every) * every; y <= this.y1; y += every) {
      const x = X(y); kids.push(sv('line', { class: 'tk', x1: x, x2: x, y1: axisY - 4, y2: axisY + 4 }));
      const tx = sv('text', { class: 'yr', x, y: axisY - 12, 'text-anchor': 'middle' }); tx.textContent = String(y); kids.push(tx);
    }
    this.axis.replaceChildren(...kids);
    this._place(this._year ?? this.y0);
  }
  _place(year) {  // the light at a year; the track pans (inside itself) to keep it in view unless the reader scrolled it
    this._year = year; const x = this.PAD + clamp(this._x(year), 0, 1) * (this.W - 2 * this.PAD);
    this.light.style.left = `${x}px`;
    const S = this.scroller;
    if (S.scrollWidth > S.clientWidth + 2 && performance.now() - this._userAt > 3000) {
      const want = clamp(x - S.clientWidth * 0.33, 0, S.scrollWidth - S.clientWidth);
      if (Math.abs(S.scrollLeft - want) > 1) { this._panning = true; S.scrollLeft = want; requestAnimationFrame(() => { this._panning = false; }); }
    }
  }
  _set(e) {
    if (e === this.cur) return;
    this.cur = e; const k = e ? this.ev.indexOf(e) : -1;
    this.btns.forEach((b, j) => { b.classList.toggle('on', j === k); b.classList.toggle('seen', k >= 0 && j < k); if (j === k) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
    put(this.note, ...(e ? [h('span', { class: 'sm-tl-year' }, String(e.year)), h('b', null, e.label || ''), e.place ? h('span', { class: 'sm-tl-place' }, e.place) : null, e.html ? h('span', { class: 'sm-tl-html', html: e.html }) : null] : [h('span', { class: 'sm-tl-hint' }, this.ev.length ? `${this.y0}–${this.y1}` : '')]));
    this.note.classList.remove('sm-kit-in'); void this.note.offsetWidth; if (e) this.note.classList.add('sm-kit-in');
  }
  _pick(e, user) {
    if (user && this.clock && e.t_ms != null) { this.clock.seek(e.t_ms); return; }
    if (user) { this._manual = e; this._scrollY = window.scrollY; }
    this._set(e); this._place(e.year);
  }
  _fromScroll() {
    const r = this.root.getBoundingClientRect(), vh = innerHeight || 800;
    const p = clamp((vh * 0.8 - r.top) / (r.height + vh * 0.6), 0, 1), year = this.y0 + p * (this.y1 - this.y0);
    let e = null; for (const x of this.ev) if (x.year <= year + 1e-9) e = x;
    this._set(e); this._place(year);
  }
  _at(t) {
    const TL = this.timed, i = bsearch(TL, t, e => e.t_ms);
    if (i < 0) { this._set(null); this._place(TL.length ? Math.min(this.y0, TL[0].year) : this.y0); return; }
    const e = TL[i], n = TL[i + 1];
    this._set(e);
    this._place(n && n.t_ms > e.t_ms ? e.year + (n.year - e.year) * clamp((t - e.t_ms) / (n.t_ms - e.t_ms), 0, 1) : e.year);
  }
}

// ---- ABToggle (ab-toggle/1): one variable, two versions, one control, at the same moment and at matched loudness.
// Both versions run together (sync "time") and the control crossfades in 120 ms; with "restart" the other starts
// from the top. It is a clock (the version sounding), so other aids can follow it.
class ABToggle extends Aid {
  constructor(el, spec = {}, opts = {}) {
    super(el, spec, opts, 'ab', 'ab-toggle/1', T('modules.ab.label'));
    const A = spec.a || {}, B = spec.b || {};
    this.sync = spec.sync === 'restart' ? 'restart' : 'time'; this.which = 0; this.subs = EVENTS();
    this.owner = { fadeOut: () => this.pause() };
    this.sides = [A, B].map((x, k) => {
      const au = h('audio', { preload: 'metadata', src: x.src || x.audio }); au._mtOwner = this.owner; au._mtDuck = k ? 0 : 1;
      au.addEventListener('play', () => { if (au === this.audio) { this._loop(); emit(this.subs, 'play'); this._ui(); } });
      au.addEventListener('pause', () => { if (au === this.audio) { emit(this.subs, 'pause'); emit(this.subs, 'time', this.time); this._ui(); } });
      au.addEventListener('ended', () => { if (au === this.audio) { emit(this.subs, 'ended'); this._ui(); } });
      au.addEventListener('seeked', () => { if (au === this.audio) emit(this.subs, 'time', this.time); });
      au.addEventListener('loadedmetadata', () => this._ui());
      return { label: x.label || (k ? 'B' : 'A'), credit_html: x.credit_html, au };
    });
    this.variable = spec.variable || `${this.sides[0].label} / ${this.sides[1].label}`;
    this.btn = h('button', { class: 'sm-lg-ring sm-ab-ring', type: 'button', 'data-sm-play': '', 'aria-pressed': 'false', onclick: () => this.toggle(), html: RING + '<span class="sm-lg-ring-l"></span>' });
    this.btn.lastChild.textContent = T('modules.ring.play');
    this.timeEl = h('span', { class: 'sm-kit-ts sm-ab-time' });
    this.sw = h('button', { type: 'button', class: 'sm-ab-sw', role: 'switch', 'aria-checked': 'false', onclick: () => this.flip() },
      h('span', { class: 'sm-ab-var' }, this.variable),
      h('span', { class: 'sm-ab-two' }, h('span', { class: 'sm-ab-a' }, this.sides[0].label), h('span', { class: 'sm-ab-knob', 'aria-hidden': 'true' }, h('i')), h('span', { class: 'sm-ab-b' }, this.sides[1].label)));
    const credits = this.sides.filter(s => s.credit_html).map(s => h('p', { class: 'sm-aid-credit', html: `<b>${s.label}.</b> ${s.credit_html}` }));
    this._frame(h('div', { class: 'sm-ab-head' }, this.btn, this.timeEl), this.sw, ...credits, ...this.sides.map(s => s.au));
    this._key = ev => { if (ev.key === 'a' || ev.key === 'A' || ev.key === 'b' || ev.key === 'B') { const want = /b/i.test(ev.key) ? 1 : 0; if (want !== this.which) this.flip(); ev.preventDefault(); } };
    this._step = () => this.flip();
    this.clock = this; this._un.push(this.on('time', () => this._ui()), this.on('play', () => this._state()), this.on('pause', () => this._state()), this.on('ended', () => { this._ended = true; this._reveal(); this._state(); }));
    if (spec.id != null) announceClock(spec.id, this);
    this._ui();
  }
  get audio() { return this.sides[this.which].au; }
  get other() { return this.sides[1 - this.which].au; }
  get time() { return (this.audio.currentTime || 0) * 1000; }
  get duration() { const d = this.audio.duration; return isFinite(d) ? d * 1000 : 0; }
  get playing() { return !this.audio.paused; }
  on(k, f) { this.subs[k] && this.subs[k].add(f); return () => this.subs[k] && this.subs[k].delete(f); }
  _loop() { cancelAnimationFrame(this._raf); const f = () => { emit(this.subs, 'time', this.time); if (!this.audio.paused) this._raf = requestAnimationFrame(f); }; this._raf = requestAnimationFrame(f); }
  play() {
    const cur = this.audio, oth = this.other; cur._mtDuck = 1; oth._mtDuck = 0;
    if (this.sync === 'time') { if (Math.abs((oth.currentTime || 0) - (cur.currentTime || 0)) > 0.05) oth.currentTime = cur.currentTime; SND.play(oth).catch(() => {}); }
    return SND.play(cur).catch(() => {});
  }
  pause() { for (const s of this.sides) SND.pause(s.au); }
  toggle() { this.playing ? this.pause() : this.play(); }
  seek(ms) {
    const s = Math.max(0, ms) / 1000;
    for (const x of this.sync === 'time' ? this.sides : [this.sides[this.which]]) { try { x.au.currentTime = s; } catch (e) { /* not loaded */ } }
    SND.jumped(this.audio); emit(this.subs, 'time', this.time);
  }
  flip() {
    const out = this.audio, wasPlaying = !out.paused; this.which = 1 - this.which; const inn = this.audio;
    if (!wasPlaying) { inn._mtDuck = 1; out._mtDuck = 0; if (this.sync === 'time') { try { inn.currentTime = out.currentTime; } catch (e) { /* not loaded */ } } this._ui(); emit(this.subs, 'time', this.time); return; }
    if (this.sync === 'restart') inn.currentTime = 0;
    else if (Math.abs((inn.currentTime || 0) - (out.currentTime || 0)) > 0.05) inn.currentTime = out.currentTime;
    if (inn.paused) { inn._mtDuck = 0; SND.play(inn).catch(() => {}); }
    SND.duck(inn, 1, 0.12); SND.duck(out, 0, 0.12);  // the 120 ms crossfade (design spec 3.4, section 11)
    if (this.sync === 'restart') setTimeout(() => { if (out !== this.audio) SND.pause(out); }, 140);
    this._loop(); this._ui(); emit(this.subs, 'play');
  }
  _ui() {
    const p = this.playing, s = this.sides[this.which], o = this.sides[1 - this.which];
    this.btn.setAttribute('aria-pressed', String(p)); this.btn.querySelector('.sm-lg-ring-l').textContent = p ? T('modules.ring.stop') : T('modules.ring.play'); this.root.classList.toggle('playing', p);
    this.sw.setAttribute('aria-checked', String(this.which === 1)); this.sw.dataset.which = this.which ? 'b' : 'a';
    this.sw.setAttribute('aria-label', T('modules.ab.switch_aria', { variable: this.variable, now: s.label, other: o.label }));
    this.timeEl.textContent = `${fmt(this.time)}${this.duration ? ` / ${fmt(this.duration)}` : ''}`;
  }
}

// ---- Ensemble (ensemble/1): the band laid out; each player lights while their part sounds. With stems, a tap solos a
// player (their stem alone, on the clock's time); without, a tap shows the player's note.
class Ensemble extends Aid {
  constructor(el, spec = {}, opts = {}) {
    super(el, spec, opts, 'ens', 'ensemble/1', T('modules.ens.label'));
    const P = spec.players || [];
    this.players = P.map((p, k) => ({ ...p, k, step: k % 4, x: p.x ?? (P.length > 1 ? 0.12 + 0.76 * k / (P.length - 1) : 0.5), y: p.y ?? 0.5 }));
    this.byId = new Map(this.players.map(p => [p.id, p]));
    this.parts = (spec.parts || []).filter(p => this.byId.has(p[2])).slice().sort((a, b) => a[0] - b[0]);
    this.maxPart = this.parts.reduce((m, p) => Math.max(m, p[1] - p[0]), 0);
    this.stems = spec.stems || {}; this.soloed = null; this.stemEls = new Map();
    this.btns = this.players.map(p => {
      const initials = (p.short || p.label || p.id || '').split(/\s+/).map(w => w[0]).join('').slice(0, 2);
      const b = h('button', { type: 'button', class: `sm-ens-p k${p.step}`, style: `--x:${p.x};--y:${p.y}`, 'aria-pressed': this.stems[p.id] ? 'false' : null,
        'aria-label': this.stems[p.id] ? T('modules.ens.solo_aria', { name: p.label || p.id }) : (p.label || p.id), onclick: () => this._tap(p) },
      h('span', { class: 'sm-ens-ring', 'aria-hidden': 'true' }, p.img ? h('img', { src: p.img, alt: '' }) : h('span', null, initials)),
      h('span', { class: 'sm-ens-name' }, p.label || p.id));
      b._p = p; return b;
    });
    this.stage = h('div', { class: 'sm-ens-stage', role: 'group', 'aria-label': spec.title || T('modules.ens.stage_aria') }, ...this.btns);
    this.roll = sv('svg', { class: 'sm-ens-roll', 'aria-hidden': 'true', preserveAspectRatio: 'none' });
    this.rollBox = h('div', { class: 'sm-ens-rollbox', 'aria-hidden': 'true' }, this.roll, h('i', { class: 'sm-kit-light' }));
    this.note = h('p', { class: 'sm-ens-note', 'aria-live': 'polite' });
    this._frame(this.stage, this.parts.length ? this.rollBox : null, this.note);
    this._step = dir => { const f = document.activeElement, k = this.btns.indexOf(f); this.btns[clamp(k + dir, 0, this.btns.length - 1)].focus(); };
    new ResizeObserver(() => this._drawRoll(true)).observe(this.rollBox);
    this._attach(); if (!this.clock) this._at(0);
  }
  _sounding(t) {
    const on = new Set(), P = this.parts, i = bsearch(P, t, p => p[0]);
    for (let j = i; j >= 0 && P[j][0] >= t - this.maxPart; j--) if (P[j][1] > t) on.add(P[j][2]);
    return on;
  }
  _at(t) {
    const on = this._sounding(t);
    for (const b of this.btns) b.classList.toggle('on', on.has(b._p.id));
    this._drawRoll();
    if (this.soloed) this._syncStem();
  }
  _drawRoll(force) {
    const W = this.rollBox.clientWidth || 0; if (!W || !this.parts.length) return;
    const t = this.t; if (!force && this._rollAt != null && Math.abs(t - this._rollAt) * W / WINDOW_MS < 0.5) return;
    const row = 12, H = this.players.length * row + 8, px = W / WINDOW_MS, t0 = t - WINDOW_MS * HEAD_AT, t1 = t0 + WINDOW_MS;
    this.roll.setAttribute('viewBox', `0 0 ${W} ${H}`); this.roll.style.height = `${H}px`; this.rollBox.style.height = `${H}px`;
    const kids = [], P = this.parts, lo = Math.max(0, bsearch(P, t0 - this.maxPart, p => p[0]));
    for (const p of this.players) kids.push(sv('line', { class: 'rl', x1: 0, x2: W, y1: 4 + p.k * row + row / 2, y2: 4 + p.k * row + row / 2 }));
    for (let i = lo; i < P.length && P[i][0] <= t1; i++) {
      const [a, b, id] = P[i]; if (b < t0) continue; const p = this.byId.get(id), on = a <= t && b > t;
      kids.push(sv('rect', { class: `pt k${p.step}${on ? ' on' : a < t ? ' done' : ''}`, x: (a - t0) * px, y: 4 + p.k * row + 2, width: Math.max(2, (b - a) * px), height: row - 4, rx: 1.5 }));
    }
    this.roll.replaceChildren(...kids); this._rollAt = t;
  }
  _tap(p) {
    if (this.stems[p.id] && this.clock && this.clock.audio) { this._solo(this.soloed === p.id ? null : p.id); return; }
    put(this.note, h('b', null, p.label || p.id), p.note_html ? h('span', { html: ' ' + p.note_html }) : null);
    this.note.classList.remove('sm-kit-in'); void this.note.offsetWidth; this.note.classList.add('sm-kit-in');
  }
  _stem(id) {
    if (!this.stemEls.has(id)) { const au = h('audio', { preload: 'auto', src: this.stems[id] }); au._mtDuck = 0; this.root.append(au); this.stemEls.set(id, au); }
    return this.stemEls.get(id);
  }
  _solo(id) {  // the full mix ducks to silence and the player's stem comes up, in 120 ms; a second tap restores the mix
    const main = this.clock.audio, prev = this.soloed; this.soloed = id;
    if (prev) { const s = this._stem(prev); SND.duck(s, 0, 0.12); setTimeout(() => { if (this.soloed !== prev) s.pause(); }, 140); }
    for (const b of this.btns) { const me = b._p.id === id; b.classList.toggle('solo', me); if (this.stems[b._p.id]) b.setAttribute('aria-pressed', String(me)); }
    this.root.classList.toggle('soloing', !!id);
    SND.duck(main, id ? 0 : 1, 0.12);
    if (id) this._syncStem();
  }
  _syncStem() {
    const s = this._stem(this.soloed), c = this.clock, want = c.time / 1000;
    if (!c.playing) { if (!s.paused) s.pause(); return; }
    s._mtOwner = c.audio._mtOwner;
    if (s.paused) { try { s.currentTime = want; } catch (e) { return; } SND.play(s).catch(() => {}); SND.duck(s, 1, 0.12); }
    else if (Math.abs(s.currentTime - want) > 0.08) s.currentTime = want;
  }
}

// ---- SpotIt (spot-it/1): "tap when you hear it", a micro-game scored against real targets (onsets from a synced
// score or hand timings): each tap leaves a mark; after the clip, the targets, a count and the answers
class SpotIt extends Aid {
  constructor(el, spec = {}, opts = {}) {
    super(el, spec, opts, 'spot', 'spot-it/1', T('modules.spot.label'));
    this.targets = (spec.targets || []).filter(x => isFinite(x)).slice().sort((a, b) => a - b);
    this.tol = spec.tolerance_ms || 400; this.taps = []; this.shown = false;
    const TG = this.targets; this.span = spec.span_ms || (TG.length ? [Math.max(0, TG[0] - 2000), TG[TG.length - 1] + 2000] : [0, 10000]);
    this.pad = h('button', { type: 'button', class: 'sm-spot-pad', onclick: () => this.tap() }, h('span', { class: 'sm-spot-pad-l' }, spec.label || T('modules.tap.label')), this.count = h('span', { class: 'sm-spot-n' }));
    this.svg = sv('svg', { class: 'sm-spot-svg', 'aria-hidden': 'true', preserveAspectRatio: 'none' });
    this.res = h('p', { class: 'sm-spot-res', 'aria-live': 'polite' });
    this.showBtn = h('button', { type: 'button', class: 'sm-aid-show', onclick: () => this.reveal() }, T('modules.tap.show_answers'));
    this._frame(h('p', { class: 'sm-spot-prompt', html: spec.prompt_html || T('modules.spot.prompt') }), this.pad, this.svg,
      h('p', { class: 'sm-lg-q-legend sm-spot-legend' }, h('span', { class: 'a' }, T('modules.spot.legend_targets')), h('span', { class: 't' }, T('modules.tap.legend_taps'))),
      h('div', { class: 'sm-spot-row' }, this.res, this.showBtn, h('button', { type: 'button', class: 'sm-aid-show', onclick: () => this.reset() }, T('modules.tap.again'))));
    this._key = ev => { if (ev.key === 't' || ev.key === 'T') { ev.preventDefault(); this.tap(); } };
    this._onEnded = () => { if (this.taps.length) this.reveal(); };
    new ResizeObserver(() => this._draw()).observe(this.svg);
    this._attach(); this._draw();
  }
  tap() {
    if (!this.clock) return;
    if (!this.clock.playing) { if (this.shown) this.reset(); if (this.clock.time < this.span[0] - 500 || this.clock.time > this.span[1]) this.clock.seek(this.span[0]); this.clock.play(); return; }
    if (this.shown) return;
    this.taps.push(this.clock.time);
    this.pad.classList.remove('pulse'); void this.pad.offsetWidth; if (!RM()) this.pad.classList.add('pulse');
    this._draw();
  }
  reveal() { if (this.shown) return; this.shown = true; this._reveal(); this.root.dataset.phase = 'result'; this._draw(); }
  reset() { this.taps = []; this.shown = false; delete this.root.dataset.phase; this._draw(); }
  _at(t) {
    if (this.clock && this.clock.playing && !this.shown) { if (t >= this.span[1]) this.reveal(); else this.root.dataset.phase = 'listening'; }
    this._draw();
  }
  _draw() {
    const W = this.svg.clientWidth || 640, Hh = 54, [a0, a1] = this.span, X = ms => (ms - a0) / (a1 - a0) * W;
    this.svg.setAttribute('viewBox', `0 0 ${W} ${Hh}`);
    const kids = [sv('line', { class: 'ln', x1: 0, x2: W, y1: Hh / 2, y2: Hh / 2 })];
    let hits = 0;
    if (this.shown) {
      const used = new Set();
      for (const t of this.targets) {
        const k = this.taps.findIndex((x, i) => !used.has(i) && Math.abs(x - t) <= this.tol);
        const hit = k >= 0; if (hit) { used.add(k); hits++; }
        kids.push(sv('line', { class: 'acc' + (hit ? ' hit' : ' miss'), x1: X(t), x2: X(t), y1: 10, y2: Hh - 10 }));
      }
      const extra = this.taps.length - used.size;
      this.res.textContent = tapResult(hits, this.targets.length, extra, this.tol);
    } else this.res.textContent = this.taps.length ? T('modules.spot.keep_listening') : T('modules.spot.start_hint');
    for (const t of this.taps) if (t >= a0 && t <= a1) kids.push(sv('circle', { class: 'tap', cx: X(t), cy: Hh / 2, r: 4 }));
    const t = this.t; if (this.clock && t >= a0 && t <= a1) kids.push(sv('line', { class: 'now', x1: X(t), x2: X(t), y1: 4, y2: Hh - 4 }));
    this.svg.replaceChildren(...kids);
    this.count.textContent = this.taps.length ? String(this.taps.length) : '';
    this.showBtn.hidden = this.shown;
  }
}

// ---- Hotspots (hotspots/1): "look here" on a period image: numbered hairline rings that open one note at a time (or
// play a clip); with a clock, a spot opens at its time. Under reduced motion every note is listed under the image.
class Hotspots extends Aid {
  constructor(el, spec = {}, opts = {}) {
    super(el, spec, opts, 'hs', 'hotspots/1', T('modules.hs.label'));
    const im = typeof spec.image === 'string' ? { src: spec.image, alt: spec.alt } : (spec.image || {});
    const fr = v => (+v > 1 ? +v / 100 : +v);
    this.spots = (spec.spots || []).map((s, k) => ({ ...s, k, x: clamp(fr(s.x), 0, 1), y: clamp(fr(s.y), 0, 1) }));
    this.rings = this.spots.map(s => h('button', { type: 'button', class: 'sm-hs-ring', style: `left:${(s.x * 100).toFixed(2)}%;top:${(s.y * 100).toFixed(2)}%`, 'aria-expanded': 'false', 'aria-label': `${s.k + 1}: ${s.label || ''}`, onclick: () => this.open(this.cur === s.k ? null : s.k) }, String(s.k + 1)));
    this.note = h('div', { class: 'sm-hs-note', hidden: true, role: 'note', 'aria-live': 'polite' });
    this.fig = h('figure', { class: 'sm-hs-fig' }, h('div', { class: 'sm-hs-img' }, h('img', { src: im.src, alt: im.alt || spec.alt || '', loading: 'lazy' }), ...this.rings), this.note,
      im.credit_html ? h('figcaption', { class: 'sm-aid-credit', html: im.credit_html }) : null);
    this.list = h('ol', { class: 'sm-hs-list' }, ...this.spots.map(s => h('li', null, h('b', null, s.label || ''), s.text_html ? h('span', { html: ' ' + s.text_html }) : null)));
    this._frame(this.fig, this.list);
    this.cur = null; this.timed = this.spots.filter(s => s.t_ms != null).sort(byT);
    this._step = dir => { const k = this.cur == null ? (dir > 0 ? 0 : this.spots.length - 1) : clamp(this.cur + dir, 0, this.spots.length - 1); this.open(k); this.rings[k] && this.rings[k].focus(); };
    this._key = ev => { if (ev.key === 'Escape' && this.cur != null) { ev.preventDefault(); this.open(null); } };
    this._lastTimed = -2;
    this._attach();
  }
  open(k) {
    this.cur = k; this.rings.forEach((r, j) => { r.setAttribute('aria-expanded', String(j === k)); r.classList.toggle('on', j === k); });
    if (this._clip) { this._clip.stop(); this._clip = null; }
    if (k == null) { this.note.hidden = true; return; }
    const s = this.spots[k], right = s.x > 0.58;
    const clip = s.clip ? (typeof s.clip === 'string' ? { src: s.clip } : s.clip) : null;
    let btn = null;
    if (clip && clip.src) {
      const lab = clip.t0_ms != null ? T('modules.hs.hear_span', { from: fmt(clip.t0_ms), to: fmt(clip.t1_ms) }) : T('modules.hs.hear');
      // a Play like the players' (data-sm-play, aria-pressed): pressed while muted it asks first (MTSound.ask)
      btn = h('button', { type: 'button', class: 'sm-aid-play', 'data-sm-play': '', 'aria-pressed': 'false', onclick: () => {
        if (this._clip) { this._clip.stop(); this._clip = null; btn.textContent = lab; btn.setAttribute('aria-pressed', 'false'); return; }
        btn.textContent = T('modules.hs.stop'); btn.setAttribute('aria-pressed', 'true');
        this._clip = SND.playClip(clip.src, clip.t0_ms || 0, clip.t1_ms ?? null, { onEnd: () => { this._clip = null; btn.textContent = lab; btn.setAttribute('aria-pressed', 'false'); } });
      } }, lab);
    }
    put(this.note, h('span', { class: 'sm-hs-n' }, String(k + 1)), h('b', null, s.label || ''), s.text_html ? h('span', { html: ' ' + s.text_html }) : null, btn);
    this.note.style.setProperty('--x', String(s.x)); this.note.style.setProperty('--y', String(Math.min(s.y, 0.72)));
    this.note.classList.toggle('left', right);
    this.note.hidden = false; this.note.classList.remove('sm-kit-in'); void this.note.offsetWidth; this.note.classList.add('sm-kit-in');
  }
  _at(t) {
    if (!this.timed.length || !this.clock || (!this.clock.playing && t <= 0)) return;
    const i = bsearch(this.timed, t, s => s.t_ms);
    if (i !== this._lastTimed) { this._lastTimed = i; this.open(i >= 0 ? this.timed[i].k : null); }
  }
}

// ---- XRay (xray/1; design spec 3.5, section 12): a filmed machine with its inside drawn on its own events, in a
// frame page made by `studio xray-frame` (showtime's drawing on the clip's clock, the bridge). Nothing loads before
// the press but the poster; it is a clock (the film's time), so a section 10 aid can follow it.
class XRay extends Aid {
  constructor(el, spec = {}, opts = {}) {
    super(el, spec, opts, 'xr', 'xray/1', T('modules.xray.label'));
    this.subs = EVENTS(); this._t = 0; this._stamp = 0; this._playing = false; this.frame = null; this._ended = false;
    this.W = spec.width || 1920; this.H = spec.height || 1080; this.dur = spec.duration_ms || 0;
    this.ev = (spec.events || []).map(e => (Array.isArray(e) ? { t: e[0], kind: e[1] || 'event', band: e[2] || '' } : e)).sort((a, b) => a.t - b.t);
    // the pads: one per kind of event (or band), when there is more than one; spec.pads [{key, value, label}] names them
    const kinds = k => [...new Set(this.ev.map(e => e[k]).filter(Boolean))];
    let key = 'kind', vals = kinds('kind'); if (vals.length < 2) { key = 'band'; vals = kinds('band'); }
    this.pads = spec.pads || (vals.length > 1 ? vals.map(v => ({ key, value: v, label: v })) : []);
    this.owner = { fadeOut: () => this.pause() };
    const P = spec.poster || {};
    this.big = h('button', { type: 'button', class: 'sm-xr-big', 'aria-label': spec.title ? T('modules.xray.play_aria', { title: spec.title }) : T('modules.xray.play_aria_untitled'), onclick: () => this.play(), html: RING + '<span></span>' });
    this.big.lastChild.textContent = T('modules.xray.big_play');
    this.stage = h('div', { class: 'sm-xr-stage', style: `aspect-ratio:${this.W}/${this.H}` },
      P.src ? h('img', { class: 'sm-xr-poster', src: P.src, alt: P.alt || '', loading: 'lazy' }) : h('div', { class: 'sm-xr-plate', 'aria-hidden': 'true' }), this.big);
    this.btn = h('button', { class: 'sm-lg-ring sm-xr-ring', type: 'button', 'data-sm-play': '', 'aria-pressed': 'false', onclick: () => this.toggle(), html: RING + '<span class="sm-lg-ring-l"></span>' });
    this.btn.lastChild.textContent = T('modules.ring.play');
    this.timeEl = h('span', { class: 'sm-kit-ts' });
    // the film draws its own events strip (on its canvas): no second strip here (design spec 3.5, section 12.4a)
    this.padRow = this.pads.length ? h('div', { class: 'sm-xr-pads', role: 'group', 'aria-label': T('modules.xray.pads_aria') },
      ...this.pads.map(p => h('button', { type: 'button', class: 'sm-xr-pad', onclick: () => this.pad(p) }, p.label))) : null;
    if (this.pads.length) this.root.dataset.pads = '';
    const parts = spec.parts || [];
    this.parts = parts.length ? h('ol', { class: 'sm-xr-parts', 'aria-label': T('modules.xray.parts_aria') }, ...parts.map(p => h('li', null,
      p.t_ms != null ? h('button', { type: 'button', onclick: () => this.seek(p.t_ms) }, h('b', null, p.label || ''), p.text_html ? h('span', { html: ' ' + p.text_html }) : null)
        : [h('b', null, p.label || ''), p.text_html ? h('span', { html: ' ' + p.text_html }) : null]))) : null;
    this._frame(this.stage, h('div', { class: 'sm-xr-bar' }, this.btn, this.timeEl), this.padRow,
      h('p', { class: 'sm-xr-receipt' }, spec.receipt || ''), h('p', { class: 'sm-xr-drawn' }, spec.drawn || ''), this.parts);  // the credit: the frame's credit_html
    this.clock = this; this.root.dataset.state = 'poster';
    this._step = dir => { if (!this.ev.length) return; const i = bsearch(this.ev, this.time + (dir > 0 ? 1 : -400), e => e.t); this.seek(this.ev[clamp(i + (dir > 0 ? 1 : 0), 0, this.ev.length - 1)].t); };
    this._msg = e => { if (!this.frame || e.source !== this.frame.contentWindow) return; const m = e.data; if (m && m.type === 'mt-xray') this._on(m); };
    window.addEventListener('message', this._msg); this._un.push(() => window.removeEventListener('message', this._msg));
    this._un.push(SND.on(() => this._send({ cmd: 'level', volume: SND.volume, muted: SND.muted })));
    if (spec.id != null) announceClock(spec.id, this);
    this._draw();
  }
  get time() { return this._t + (this._playing ? performance.now() - this._stamp : 0); }
  get duration() { return this.dur; }
  get playing() { return this._playing; }
  on(k, f) { this.subs[k] && this.subs[k].add(f); return () => this.subs[k] && this.subs[k].delete(f); }
  _send(m) { if (this.frame && this._ready) this.frame.contentWindow.postMessage({ type: 'mt-xray', ...m }, '*'); }
  _load() {  // the frame page, only now (spec 12.5: nothing before the press)
    if (this._loading) return this._loading;
    this.frame = h('iframe', { class: 'sm-xr-frame', src: this.spec.frame, title: this.spec.title ? T('modules.xray.frame_title', { title: this.spec.title }) : T('modules.xray.frame_title_untitled'), allow: 'autoplay' });
    this._loading = new Promise(res => { this._onReady = res; });
    this.stage.append(this.frame); this.root.dataset.loaded = '';
    return this._loading;
  }
  _on(m) {
    if (m.ev === 'ready') { this._ready = true; if (m.duration_ms) this.dur = m.duration_ms; this._send({ cmd: 'level', volume: SND.volume, muted: SND.muted }); this._onReady(); return; }
    if (m.ev === 'error') { console.error('[sm-xray] ' + m.message); return; }
    if (m.ev === 'ended') { this._set(false, m.t); this._ended = true; this._reveal(); this.root.dataset.state = 'ended'; emit(this.subs, 'ended'); return; }
    if (m.ev === 'state') this._set(m.playing, m.t);
  }
  _set(p, t) {
    const was = this._playing; this._t = t; this._stamp = performance.now(); this._playing = !!p;
    if (p && !was) { this._ended = false; emit(this.subs, 'play'); this._loop(); }
    if (!p && was) emit(this.subs, 'pause');
    this.root.dataset.state = p ? 'playing' : this._ended ? 'ended' : 'paused';
    this.root.classList.toggle('playing', !!p); this.btn.setAttribute('aria-pressed', String(!!p)); this.btn.querySelector('.sm-lg-ring-l').textContent = p ? T('modules.ring.stop') : T('modules.ring.play');
    emit(this.subs, 'time', this.time); this._draw();
  }
  _loop() { cancelAnimationFrame(this._raf); const f = () => { if (!this._playing) return; emit(this.subs, 'time', this.time); this._draw(); this._raf = requestAnimationFrame(f); }; this._raf = requestAnimationFrame(f); }
  play() { SND.claim(this.owner); clearTimeout(this._padT); return this._load().then(() => this._send({ cmd: 'play' })); }
  pause() { clearTimeout(this._padT); this._send({ cmd: 'pause' }); }
  toggle() { this._playing ? this.pause() : this.play(); }
  seek(ms) { ms = clamp(ms, 0, this.duration || 1e9); this._t = ms; this._stamp = performance.now(); this._load().then(() => this._send({ cmd: 'seek', t: ms })); emit(this.subs, 'time', ms); this._draw(); }
  pad(p) {  // the next event of this kind: a moment before it, played through, then held
    const now = this.time, same = this.ev.filter(e => e[p.key] === p.value); if (!same.length) return;
    const e = same.find(x => x.t > now + 60) || same[0];
    this.seek(Math.max(0, e.t - 450)); this.play();
    clearTimeout(this._padT); this._padT = setTimeout(() => this.pause(), 1250);
  }
  _draw() { const t = this.time; this.timeEl.textContent = `${fmt(t)} / ${fmt(this.duration || 0)}`; this.btn.setAttribute('aria-valuetext', fmt(t)); }
}

// ---- LiveFig (livefig/1; design spec 3.5, section 12): a showtime live figure in a frame page made by `studio
// livefig-frame` (the house style, the idle tour off), loaded as it nears the viewport; "what to try" above it, a
// 44 px "Step 1 of N ›" control, and its sources (or "Illustrative sample") under it
class LiveFig extends Aid {
  constructor(el, spec = {}, opts = {}) {
    super(el, spec, opts, 'lf', 'livefig/1', T('modules.lf.label'));
    this.step = 0; this.n = 0; this.labels = [];
    this.box = h('div', { class: 'sm-lf-box', style: `min-height:${spec.min_height || 420}px` }, h('div', { class: 'sm-lf-plate', 'aria-hidden': 'true' }));
    this.prev = h('button', { type: 'button', class: 'sm-lf-prev', 'aria-label': T('modules.lf.prev_aria'), onclick: () => this.go(this.step - 1) }, '‹');
    this.next = h('button', { type: 'button', class: 'sm-lf-next', onclick: () => this.go(this.step + 1) });
    this.lab = h('span', { class: 'sm-lf-lab', 'aria-live': 'polite' });
    this.ctl = h('div', { class: 'sm-lf-ctl', hidden: true }, this.prev, this.next, this.lab);
    const src = spec.sources || [];
    this._frame(h('p', { class: 'sm-lf-try', html: spec.try_html || T('modules.lf.try') }), this.ctl, this.box,
      src.length ? h('ol', { class: 'sm-lf-src', 'aria-label': T('modules.lf.sources_aria') }, ...src.map(s => h('li', { html: s }))) : h('p', { class: 'sm-lf-src sm-lf-ill' }, T('modules.lf.illustrative')));
    this._step = dir => this.go(this.step + dir);
    this._msg = e => {
      if (!this.frame || e.source !== this.frame.contentWindow) return;
      const m = e.data; if (!m) return;
      if (m.type === 'showtime-xray:size' && m.height) { this.box.style.minHeight = '0'; this.frame.style.height = `${Math.ceil(m.height)}px`; }
      if (m.type === 'mt-livefig') { this.n = m.steps || 0; this.labels = m.labels || []; this.step = m.step || 0; this._ui(); }
    };
    window.addEventListener('message', this._msg); this._un.push(() => window.removeEventListener('message', this._msg));
    // nothing loads before the figure nears the viewport (spec 12.5)
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver(es => { if (es.some(x => x.isIntersecting)) { io.disconnect(); this.load(); } }, { rootMargin: '400px 0px' });
      io.observe(this.box); this._un.push(() => io.disconnect());
    } else this.load();
  }
  load() {
    if (this.frame) return;
    this.frame = h('iframe', { class: 'sm-lf-frame', src: this.spec.frame, title: this.spec.title || T('modules.lf.label'), loading: 'eager' });
    this.box.append(this.frame); this.root.dataset.loaded = '';
  }
  go(i) { if (!this.n || !this.frame) return; i = clamp(i, 0, this.n - 1); this.frame.contentWindow.postMessage({ type: 'mt-livefig', cmd: 'step', i }, '*'); }
  _ui() {
    this.ctl.hidden = !this.n;
    this.next.textContent = T('modules.lf.step_of', { n: this.step + 1, total: this.n }) + (this.step < this.n - 1 ? ' ›' : '');
    this.next.disabled = this.step >= this.n - 1; this.prev.disabled = this.step <= 0;
    this.next.setAttribute('aria-label', this.step < this.n - 1 ? T('modules.lf.step_next_aria', { n: this.step + 1, total: this.n }) : T('modules.lf.step_of', { n: this.n, total: this.n }));
    this.lab.textContent = this.labels[this.step] || '';
    this.root.dataset.state = this.step > 0 ? 'step' : 'rest';
  }
}

// ---------- the sampler: per-key samples made by `studio instrument-samples` (script files with data-URL MP3s)
const Sampler = {
  ctx: null, out: null, buf: new Map(), wait: new Map(), voices: new Set(),
  init() {
    if (this.ctx) return this.ctx;
    // the page's context and the bus output (at the bus level, behind its peak-only safety limiter); the calibration
    // is per note (calib[program].master)
    this.ctx = SND.context(); this.out = SND.output();
    return this.ctx;
  },
  async load(pattern, prog, key, format) {
    const k = `${prog}/${key}`;
    if (this.buf.has(k)) return this.buf.get(k);
    if (this.wait.has(k)) return this.wait.get(k);
    const p = (async () => {
      if (format === 'mp3') {  // real files (public builds): fetched on demand, cached by the browser
        const url = pattern.replace('{program}', prog).replace('{midi}', key).replace(/\.js$/, '.mp3');
        try { const r = await fetch(url); if (!r.ok) return null; const b = await this.init().decodeAudioData(await r.arrayBuffer()); this.buf.set(k, b); return b; } catch (e) { return null; }
      }
      const reg = () => (window.__studioSamples || {})[k];
      if (!reg()) { try { await loadScript(pattern.replace('{program}', prog).replace('{midi}', key)); } catch (e) { return null; } }
      const url = reg(); if (!url) return null;
      const bin = Uint8Array.from(atob(url.split(',')[1]), c => c.charCodeAt(0)).buffer;
      const b = await this.init().decodeAudioData(bin); this.buf.set(k, b); return b;
    })();
    this.wait.set(k, p); return p;
  },
  start(b, when, end, gain) {
    const c = this.ctx, s = c.createBufferSource(), g = c.createGain();
    s.buffer = b; s.connect(g); g.connect(this.out);
    g.gain.setValueAtTime(gain, when); g.gain.setTargetAtTime(0, Math.max(when + 0.03, end), 0.08);
    s.start(when); s.stop(Math.max(when + 0.1, end) + 0.6);
    this.voices.add(s); s.onended = () => this.voices.delete(s);
  },
  stopAll() { for (const s of this.voices) { try { s.stop(); } catch (e) { /* already stopped */ } } this.voices.clear(); },
};

const ENSEMBLE_NOTE_GAIN = 0.42;  // the band demo's per-note gain (before its program's master and the ensemble trim)
// every General MIDI percussion key (GM 35-81, GM2 27-34 and 82-87), so a pad never reads "Key N" (design, course ch 9
// gate: the guiro's pads, 73 and 74, read "Key 73" / "Key 74")
// each key's name in the catalogue (modules.drum.<name>; English in i18n/en/modules.json)
const DRUM_NAMES = { 27: 'high_q', 28: 'slap', 29: 'scratch_push', 30: 'scratch_pull', 31: 'sticks', 32: 'square_click', 33: 'metronome_click', 34: 'metronome_bell',
  35: 'bass_drum', 36: 'bass_drum', 37: 'side_stick', 38: 'snare', 39: 'hand_clap', 40: 'snare', 41: 'low_tom', 42: 'closed_hi_hat', 43: 'floor_tom',
  44: 'pedal_hi_hat', 45: 'tom', 46: 'open_hi_hat', 47: 'tom', 48: 'tom_high_mid', 49: 'crash_cymbal', 50: 'high_tom', 51: 'ride_cymbal',
  52: 'chinese_cymbal', 53: 'ride_bell', 54: 'tambourine', 55: 'splash', 56: 'cowbell', 57: 'crash', 58: 'vibraslap', 59: 'ride', 60: 'bongo_high',
  61: 'bongo_low', 62: 'conga_muted', 63: 'conga_open', 64: 'conga_low', 65: 'timbale_high', 66: 'timbale_low', 67: 'agogo_high', 68: 'agogo_low',
  69: 'cabasa', 70: 'maracas', 71: 'whistle_short', 72: 'whistle_long', 73: 'guiro_short', 74: 'guiro_long', 75: 'claves', 76: 'wood_block',
  77: 'wood_block_low', 78: 'cuica_muted', 79: 'cuica_open', 80: 'triangle', 81: 'triangle_open', 82: 'shaker', 83: 'jingle_bell', 84: 'bell_tree',
  85: 'castanets', 86: 'surdo_muted', 87: 'surdo_open' };
const drumName = m => T(`modules.drum.${DRUM_NAMES[m] || 'percussion'}`);
const BLACK = new Set([1, 3, 6, 8, 10]);
// a key's name: its pitch class in the page's language (C or Do) and its octave (C4 is middle C)
const pcName = pc => [T('modules.note.c'), T('modules.note.c_sharp'), T('modules.note.d'), T('modules.note.e_flat'), T('modules.note.e'), T('modules.note.f'),
  T('modules.note.f_sharp'), T('modules.note.g'), T('modules.note.a_flat'), T('modules.note.a'), T('modules.note.b_flat'), T('modules.note.b')][pc];
const noteName = m => `${pcName(m % 12)}${Math.floor(m / 12) - 1}`;

// ---------- InstrumentExplorer (instrument-explorer/1)
class InstrumentExplorer {
  constructor(el, spec, opts = {}) {  // opts.title: false hides the spec's title (when the host page has its own)
    this.opts = opts;
    if (!spec || !String(spec.schema || '').startsWith('instrument-explorer/1')) throw new Error(`InstrumentExplorer: expected schema instrument-explorer/1, got ${spec && spec.schema}`);
    this.el = el; this.spec = spec; this.pattern = spec.samples || 'samples/{program}/{midi}.js';
    this.ins = spec.instruments || []; this.byId = new Map(this.ins.map(i => [i.id, i]));
    this.index = null; this.playing = null; this.subs = new Set();
    this.indexReady = loadScript(this.pattern.replace(/\{program\}\/\{midi\}\.(js|mp3)$/, 'index.js')).then(() => { this.index = window.__studioSampleIndex || null; }).catch(() => {});
    this._build();
    InstrumentExplorer._all.add(this);
  }
  destroy() { this.stop(); InstrumentExplorer._all.delete(this); this.el.replaceChildren(); }
  stop() {
    if (this.playing) { this.playing.cancel(); this.playing = null; }
    Sampler.stopAll();
    for (const a of this.el.querySelectorAll('audio')) pauseFaded(a);
    this.el.querySelectorAll('.sm-ie-busy').forEach(b => { b.classList.remove('sm-ie-busy'); if (b.hasAttribute('aria-pressed')) b.setAttribute('aria-pressed', 'false'); if (b._label) b.textContent = b._label; });
    this.root.querySelectorAll('.sm-ie-chord.on').forEach(c => c.classList.remove('on'));
  }
  _keyFor(prog, key) {  // nearest rendered key (the sampler only has the instrument's range)
    const ks = this.index && this.index.programs && this.index.programs[prog];
    if (!ks || !ks.length) return key;
    let best = ks[0]; for (const k of ks) if (Math.abs(k - key) < Math.abs(best - key)) best = k; return best;
  }
  async _play(notes, { loop = 0, button = null, onTick = null, gain = 0.5 } = {}) {
    for (const g of InstrumentExplorer._all) g.stop();
    SND.claim(this._snd || (this._snd = { fadeOut: () => this.stop() }));  // one sound at a time across the page
    if (window.StudioModules && window.StudioModules.ListeningGuide) for (const g of ListeningGuide._all) g.pause();
    // course review A19's rule for every play control (director 2026-11-28): the button shows its state at once, before
    // the samples load, and a second press stops it even while they load (it was marked only after two awaits, and
    // this.playing was set only once loaded, so a press during "Loading…" started a second copy)
    let cancelled = false, timer = 0, raf = 0;
    this.playing = { cancel: () => { cancelled = true; clearInterval(timer); cancelAnimationFrame(raf); }, button };
    if (button) { button._label = button._label || button.textContent; button.textContent = T('modules.ie.loading'); button.classList.add('sm-ie-busy'); button.setAttribute('aria-pressed', 'true'); }
    const ctx = Sampler.init(); await ctx.resume(); await this.indexReady;  // the index names the sample format
    if (cancelled) return;
    const need = [...new Set(notes.map(n => `${n[3]}|${this._keyFor(n[3], n[2])}`))];
    const format = (this.index && this.index.format) || 'js';
    try { await Promise.all(need.map(x => { const [p, k] = x.split('|'); return Sampler.load(this.pattern, p, +k, format); })); } catch (e) { if (!cancelled) this.stop(); return; }
    if (cancelled) return;
    if (button) button.textContent = T('modules.ie.stop');
    const t0 = ctx.currentTime + 0.12, sorted = notes.slice().sort((a, b) => a[0] - b[0]);
    const end = loop || Math.max(...sorted.map(n => n[1]), 0) + 300;
    let rep = 0, i = 0;
    const schedule = () => {
      const horizon = (ctx.currentTime - t0) * 1000 + 1500;
      while (!cancelled) {
        if (i >= sorted.length) { if (!loop) break; rep++; i = 0; }
        const n = sorted[i], on = n[0] + rep * end; if (on > horizon) break;
        const b = Sampler.buf.get(`${n[3]}/${this._keyFor(n[3], n[2])}`);
        const cal = ((this.index && this.index.calib) || {})[n[3]], master = cal && cal.master ? cal.master : 0.5;  // to the loudness target
        if (b) Sampler.start(b, t0 + on / 1000, t0 + (n[1] + rep * end) / 1000, (n[4] || gain) * master);
        i++;
      }
    };
    schedule(); timer = setInterval(schedule, 250);
    const tick = () => { if (cancelled) return; const t = (ctx.currentTime - t0) * 1000; if (onTick) onTick(loop ? ((t % end) + end) % end : t);
      if (!loop && t > end) { this.stop(); return; } raf = requestAnimationFrame(tick); };
    raf = requestAnimationFrame(tick);
  }

  // the ensemble demo's level: samples index ensemble_calib (studio instrument-samples --spec) holds each player's
  // loudness in the demo at unity trim (per-note gain x its program's master); a set of players sums by power, and the
  // trim brings it to the target (true peak capped by the loudest player's). Without it: no trim.
  _ensembleTrim(active) {
    const C = this.index && this.index.ensemble_calib; if (!C || !C.by_id) return 1;
    let pow = 0, tp = -Infinity;
    for (const id of active) { const x = C.by_id[id]; if (!x || x.lufs == null) continue; pow += 10 ** (x.lufs / 10); tp = Math.max(tp, x.true_peak ?? -Infinity); }
    if (!pow) return 1;
    const all = Object.keys(C.by_id).length === active.size && C.full && C.full.gain_db != null;
    const db = all ? C.full.gain_db : Math.min(C.target_lufs - 10 * Math.log10(pow), isFinite(tp) ? C.max_true_peak - tp : Infinity);
    return 10 ** (db / 20);
  }
  _keyboard(lo, hi, cls) {  // a strip of piano keys lo..hi; returns the element and a key->element map
    const wrap = h('div', { class: `sm-ie-kb ${cls || ''}` }), map = new Map();
    for (let m = lo; m <= hi; m++) { const k = h('span', { class: BLACK.has(m % 12) ? 'b' : 'w', 'data-m': m }); map.set(m, k); wrap.append(k); }
    return { el: wrap, map };
  }
  // the keys lo..hi on ONE row of whole keys (QA SX2, director 2026-11-25: one clean row, the whole stated range
  // reachable). A range that starts or ends on a black key gets a dimmed, unplayable white key beside it, so no key is
  // drawn in part. When the row is wider than its card it scrolls sideways, its edges fade where more keys lie, and a
  // line under it says so; it opens on the range's middle.
  _keyboardRows(lo, hi, cls) {
    const row = h('div', { class: `sm-ie-kb ${cls || ''}` }), map = new Map();
    const key = (m, pad) => { const k = h('span', { class: (BLACK.has(m % 12) ? 'b' : 'w') + (pad ? ' pad' : ''), 'data-m': m, 'aria-hidden': pad ? 'true' : null }); if (!pad) map.set(m, k); row.append(k); };
    if (BLACK.has(lo % 12)) key(lo - 1, true);
    for (let m = lo; m <= hi; m++) key(m, false);
    if (BLACK.has(hi % 12)) key(hi + 1, true);
    const ws = row.querySelectorAll('span.w'); if (ws.length) ws[ws.length - 1].classList.add('end');
    const scroller = h('div', { class: 'sm-ie-kbscroll' }, row), cue = h('p', { class: 'sm-ie-kbcue', hidden: true }, T('modules.ie.kb_cue', { from: noteName(lo), to: noteName(hi) }));
    const wrap = h('div', { class: 'sm-ie-rows' }, scroller, cue);
    const sync = () => {
      const over = scroller.scrollWidth > scroller.clientWidth + 2;
      cue.hidden = !over;
      scroller.classList.toggle('more-l', over && scroller.scrollLeft > 2);
      scroller.classList.toggle('more-r', over && scroller.scrollLeft < scroller.scrollWidth - scroller.clientWidth - 2);
    };
    let opened = false;
    new ResizeObserver(() => { if (!opened && scroller.clientWidth) { opened = true; scroller.scrollLeft = (scroller.scrollWidth - scroller.clientWidth) / 2; } sync(); }).observe(scroller);
    scroller.addEventListener('scroll', sync, { passive: true });
    return { el: wrap, map };
  }
  // a long credit is shown in three lines with a "Full credit" toggle, so the cards of a row keep one height (director
  // 2026-11-25, the course's chapter 3: one card's recording credit ran 512 px past its neighbour)
  _clampCredit(el) {
    // The cut is made here, not by CSS line-clamp, whose ellipsis follows whatever character the line ends on (design
    // QA, course ch 12: "1888.…", a full stop and then the ellipsis): the visible copy ends at a word, with any
    // trailing space and punctuation taken off, then one "…"; screen readers get the whole credit.
    el.classList.add('sm-clamp');
    const btn = h('button', { type: 'button', class: 'sm-clamp-btn', hidden: true, 'aria-expanded': 'false' }, T('modules.ie.credit_full'));
    const wrap = h('div', { class: 'sm-clamp-wrap' }, el, btn);
    const full = el.innerHTML, lines = el.classList.contains('sm-clamp2') ? 2 : 3;
    let lastW = -1;
    const show = html => { el.innerHTML = html; };
    const cut = () => {
      show(full); el.classList.add('sm-cut');
      const cs = getComputedStyle(el), lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.35, maxH = lines * lh + 1;
      if (el.scrollHeight <= maxH) { el.classList.remove('sm-cut'); btn.hidden = true; return; }
      btn.hidden = false;
      const text = el.textContent, words = []; for (let k = 1; k < text.length; k++) if (/\s/.test(text[k]) && !/\s/.test(text[k - 1])) words.push(k);
      const vis = h('span', { class: 'sm-cut-v', 'aria-hidden': 'true' }), sr = h('span', { class: 'sm-sr', html: full });
      const build = k => {  // the credit's markup up to character k, trailing space and punctuation off, then "…"
        const box = h('span', { html: full }), walk = document.createTreeWalker(box, NodeFilter.SHOW_TEXT); let n, seen = 0, last = null;
        while ((n = walk.nextNode())) { if (seen + n.data.length >= k) { const r = document.createRange(); r.setStart(n, k - seen); r.setEndAfter(box.lastChild); r.deleteContents(); last = n; break; } seen += n.data.length; }
        for (let tn = last; tn; ) { tn.data = tn.data.replace(/[\s.,;:·–—-]+$/u, ''); if (tn.data) break; const w2 = document.createTreeWalker(box, NodeFilter.SHOW_TEXT); let prev = null, x; while ((x = w2.nextNode()) && x !== tn) prev = x; tn = prev; }
        box.append('…'); return box.innerHTML;
      };
      let lo = 0, hi = words.length - 1, best = null;
      while (lo <= hi) { const mid = (lo + hi) >> 1; vis.innerHTML = build(words[mid]); el.replaceChildren(vis, sr); if (el.scrollHeight <= maxH) { best = vis.innerHTML; lo = mid + 1; } else hi = mid - 1; }
      vis.innerHTML = best != null ? best : build(words[0] || text.length); el.replaceChildren(vis, sr);
    };
    const fit = () => { if (el.classList.contains('open')) return; const w = el.clientWidth; if (w === lastW || !w) return; lastW = w; cut(); };
    btn.addEventListener('click', () => {
      const h0 = el.getBoundingClientRect().height, open = el.classList.toggle('open'); btn.setAttribute('aria-expanded', String(open)); btn.textContent = open ? T('modules.ie.credit_short') : T('modules.ie.credit_full');
      // design's gate on e0bf586 (Flute card, ch 9, 1440): the opened panel left the flow and its card's row shrank
      // 888 -> 847 px; in a card the clamped line's height stays reserved under the panel, which ends just over the button
      const slot = open && wrap.closest('.sm-ie-card') ? h0 : 0;
      if (open) { el.classList.remove('sm-cut'); show(full); } else { lastW = -1; }
      wrap.style.paddingTop = slot ? `${slot}px` : ''; el.style.bottom = slot ? `calc(100% - ${slot}px + 2px)` : '';
      if (!open) fit();
    });
    new ResizeObserver(fit).observe(wrap); if (document.fonts) document.fonts.ready.then(() => { lastW = -1; fit(); });
    return wrap;
  }
  _card(ins) {
    const prog = String(ins.gm_program), drums = prog === 'drums';
    const card = h('article', { class: 'sm-ie-card', id: `sm-ie-${ins.id}` });
    // Every card has the same slots in the same order, an empty one where it has no such part, so the cards of a row line
    // up slot by slot (modules.css: each card a subgrid row of SLOTS; director 2026-11-25, course ch 8: a drum card has
    // pads where its neighbours have a keyboard, and no record credit, which left 264 px blank above its actions; and
    // a one-line picture credit set a card's name 26 px above its neighbours')
    const none = () => h('div', { class: 'sm-ie-none' });
    card.append(ins.image && ins.image.src ? h('figure', { class: 'sm-ie-img' }, h('img', { src: ins.image.src, alt: ins.image.alt || '', loading: 'lazy' }), ins.image.credit ? h('figcaption', null, this._clampCredit(h('span', { class: 'sm-clamp2', html: ins.image.credit }))) : null)
      // CH9-C (design, course ch 9 gate; director: for the whole class): a card with no picture kept an empty slot as tall as
      // its neighbours' pictures (289 px at 1440). Its slot is a title plate now: a size container, so it adds no height of
      // its own (as tall as the row's pictures beside them, nothing alone in a row at 390) and shows the name once there is room.
      : h('figure', { class: 'sm-ie-img sm-ie-plate', 'aria-hidden': 'true' }, h('span', { class: 'sm-ie-plate-name' }, ins.name || ins.id)));
    const body = h('div', { class: 'sm-ie-body' });
    // the eyebrow names the family; the group is the heading over the card's row already (design QA, course f560d80: the
    // Timpani's "percussion · Trumpets and drums" wrapped and put its name 13 px below its neighbours')
    // the family is a code in the course's spec (brass, woodwind, ...): its name in the page's language
    // (modules.family.<code>; a code with no name stays as it is)
    const famCode = ins.family ? String(ins.family) : '', famKey = `modules.family.${famCode.toLowerCase()}`;
    const fam = famCode ? (v => (v === famKey ? famCode : v))(T(famKey)) : '';
    body.append(fam ? h('div', { class: 'sm-ie-fam' }, fam) : none());
    body.append(h('h4', { class: 'sm-ie-name' }, ins.name || ins.id));
    body.append(ins.role_html ? h('p', { class: 'sm-ie-role', html: ins.role_html }) : none());
    // range against the piano's 88 keys
    if (!drums && ins.range) {
      const r = this._keyboard(21, 108, 'sm-ie-range');
      for (let m = ins.range[0]; m <= ins.range[1]; m++) { const k = r.map.get(m); if (k) k.classList.add('in'); }
      body.append(h('div', { class: 'sm-ie-rangebox' }, r.el, h('div', { class: 'sm-ie-range-lab' }, h('span', null, noteName(21)), h('span', null, noteName(108))),
        h('div', { class: 'sm-ie-range-cap' }, ins.range_text || `${noteName(ins.range[0])}–${noteName(ins.range[1])}`)));  // the caption on its own line
    } else body.append(ins.range_text ? h('div', { class: 'sm-ie-range-lab solo' }, ins.range_text) : none());
    body.append(ins.written ? h('div', { class: 'sm-ie-written' }, ins.written) : none());
    // play a note
    const playNote = m => this._play([[0, 1400, m, prog]], { gain: 0.6 });
    if (drums) {
      const used = [...new Set((ins.demo || []).map(n => n[2]))].sort((a, b) => a - b);
      body.append(h('div', { class: 'sm-ie-playbox' }, h('div', { class: 'sm-ie-sub' }, T('modules.ie.play_sound')), h('div', { class: 'sm-ie-pads', role: 'group', 'aria-label': T('modules.ie.pads_aria', { name: ins.name }) }, ...(used.length ? used : [36, 38, 42, 49]).map(m =>
        h('button', { type: 'button', class: 'sm-ie-pad', onclick: () => playNote(m) }, drumName(m))))));
    } else if (ins.range) {
      const lo = ins.range[0], hi = ins.range[1];  // the whole stated range (QA C4), in rows of about two octaves
      const kb = this._keyboardRows(lo, hi, 'sm-ie-play');
      for (const [m, k] of kb.map) { k.setAttribute('role', 'button'); k.setAttribute('tabindex', '0'); k.setAttribute('aria-label', T('modules.ie.key_aria', { name: ins.name, note: noteName(m) })); k.title = noteName(m);
        const go = () => { playNote(m); k.classList.add('hit'); setTimeout(() => k.classList.remove('hit'), 300); };
        k.addEventListener('pointerdown', go); k.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } }); }
      body.append(h('div', { class: 'sm-ie-playbox' }, h('div', { class: 'sm-ie-sub' }, T('modules.ie.play_note')), kb.el));
    } else body.append(none());
    const acts = h('div', { class: 'sm-ie-acts' });
    if ((ins.demo || []).length) {
      const b = h('button', { type: 'button', class: 'sm-ie-btn primary', 'data-sm-play': '', 'aria-pressed': 'false' }, T('modules.ie.demo'));
      // the solo Demo starts on the instrument's own first note (course, 2026-11-30: its notes keep the band score's times,
      // so the flute's Demo was silent for 8 s, the oboe's 10 s, until its part came in); Play the band keeps the score's
      const lead = Math.min(...ins.demo.map(n => n[0]));
      b.onclick = () => { if (this.playing && this.playing.button === b) { this.stop(); return; } this._play(ins.demo.map(n => [n[0] - lead, n[1] - lead, n[2], prog]), { button: b }); };
      acts.append(b);
    }
    if (ins.recording && ins.recording.src) {
      const au = h('audio', { preload: 'none', src: ins.recording.src });
      const b = h('button', { type: 'button', class: 'sm-ie-btn', 'data-sm-play': '', 'aria-pressed': 'false' }, T('modules.ie.record'));
      b.onclick = () => { if (!au.paused) { pauseFaded(au); return; } this.stop(); au.currentTime = 0; playFaded(au).catch(() => {}); };
      au.addEventListener('play', () => { b.textContent = T('modules.ie.record_stop'); b.classList.add('sm-ie-busy'); b.setAttribute('aria-pressed', 'true'); b._label = T('modules.ie.record'); });
      au.addEventListener('pause', () => { b.textContent = T('modules.ie.record'); b.classList.remove('sm-ie-busy'); b.setAttribute('aria-pressed', 'false'); });
      acts.append(b, au);
    }
    body.append(acts);
    body.append(ins.recording && (ins.recording.label || ins.recording.credit_html) ? this._clampCredit(h('div', { class: 'sm-ie-rec sm-clamp2' }, ins.recording.label ? h('b', null, ins.recording.label) : null, ins.recording.credit_html ? h('span', { html: ' ' + ins.recording.credit_html }) : null)) : none());
    body.append(ins.more_html ? h('details', { class: 'sm-ie-more' }, h('summary', null, T('modules.ie.more')), h('div', { html: ins.more_html })) : none());
    body.append(ins.credit_html ? this._clampCredit(h('div', { class: 'sm-ie-credit', html: ins.credit_html })) : none());  // 11 slots with the picture: modules.css .sm-ie-card grid-row span 11
    card.append(body);
    return card;
  }
  _ensemble(E) {
    const ids = [...new Set((E.notes || []).map(n => n[3]))].filter(id => this.byId.has(id));
    let active = new Set(((E.presets || [])[0] || {}).ids || ids);
    const chips = h('div', { class: 'sm-ie-chips', role: 'group', 'aria-label': T('modules.ie.chips_aria') });
    const presets = h('div', { class: 'sm-ie-presets', role: 'group', 'aria-label': T('modules.ie.presets_aria') });
    // course review A4 (director 2026-11-28; TEACHING rule 10, no bare chord symbols in the main layer): a cell names
    // the chord's job (c.job, in the page's language from the course: "home", "away", "leaning home"), big, and its
    // symbol small beneath; a cell with no job shows the symbol alone, as before
    const chords = h('div', { class: 'sm-ie-chords', 'aria-hidden': 'true' }, ...(E.chords || []).map(c => {
      const d = c.job ? h('div', { class: 'sm-ie-chord has-job' }, h('span', { class: 'sm-ie-job' }, c.job), c.label ? h('span', { class: 'sm-ie-sym' }, c.label) : null)
        : h('div', { class: 'sm-ie-chord' }, c.label || ''); d._c = c; return d; }));
    const btn = h('button', { type: 'button', class: 'sm-ie-btn primary big', 'data-sm-play': '', 'aria-pressed': 'false' }, T('modules.ie.play_band'));
    // design (course 5142932 sheet): the Presets row jumped 43 px when the button grew for "Loading…"; it keeps the width
    // of its widest label (and the busy state's 2 px border)
    const pin = () => { if (!btn.isConnected || !btn.offsetWidth || btn.style.minWidth) return; const was = btn.textContent;
      let w = 0; for (const l of [T('modules.ie.play_band'), T('modules.ie.loading'), T('modules.ie.stop')]) { btn.textContent = l; w = Math.max(w, btn.offsetWidth); }
      btn.textContent = was; btn.style.minWidth = `${w + 2}px`; };
    new ResizeObserver(pin).observe(btn); if (document.fonts) document.fonts.ready.then(() => { btn.style.minWidth = ''; pin(); });
    const render = () => {
      chips.replaceChildren(...ids.map(id => h('button', { type: 'button', class: 'sm-ie-chip' + (active.has(id) ? ' on' : ''), 'aria-pressed': String(active.has(id)), onclick: () => { active.has(id) ? active.delete(id) : active.add(id); render(); restart(); } }, this.byId.get(id).name || id)));
      presets.replaceChildren(...(E.presets || []).map(p => h('button', { type: 'button', class: 'sm-ie-btn' + ([...active].sort().join() === [...p.ids].sort().join() ? ' on' : ''), onclick: () => { active = new Set(p.ids); render(); restart(); } }, p.label)));
    };
    const tick = t => { for (const d of chords.children) d.classList.toggle('on', t >= d._c.t_ms && t < d._c.end_ms); };
    const start = () => {
      const trim = this._ensembleTrim(active);  // the band, to the loudness target, for the players chosen
      const notes = (E.notes || []).filter(n => active.has(n[3])).map(n => [n[0], n[1], n[2], String(this.byId.get(n[3]).gm_program), ENSEMBLE_NOTE_GAIN * trim]);
      if (!notes.length) return;
      this._play(notes, { loop: E.loop_ms || 0, button: btn, onTick: tick });
    };
    const restart = () => { if (this.playing && this.playing.button === btn) start(); };
    btn.onclick = () => { if (this.playing && this.playing.button === btn) { this.stop(); return; } start(); };
    render();
    return h('section', { class: 'sm-ie-ens' }, h('div', { class: 'sm-ie-ens-top' }, btn, h('div', null, h('div', { class: 'sm-ie-sub' }, T('modules.ie.presets')), presets)),
      h('div', { class: 'sm-ie-sub' }, T('modules.ie.who')), chips, (E.chords || []).length ? h('div', null, h('div', { class: 'sm-ie-sub' }, E.loop_ms ? T('modules.ie.chords_loop') : T('modules.ie.chords')), chords) : null);
  }
  _build() {
    const S = this.spec, groups = [];
    for (const ins of this.ins) { const g = ins.group || ''; let G = groups.find(x => x.name === g); if (!G) groups.push(G = { name: g, items: [] }); G.items.push(ins); }
    this.root = h('section', { class: 'sm-ie', 'aria-label': S.title || T('modules.ie.aria') },
      S.title && this.opts.title !== false ? h('h3', { class: 'sm-ie-title' }, S.title) : null,
      S.ensemble_demo && (S.ensemble_demo.notes || []).length ? this._ensemble(S.ensemble_demo) : null,
      ...groups.map(G => h('div', { class: 'sm-ie-group' }, G.name ? h('h4', { class: 'sm-ie-group-h' }, G.name) : null, h('div', { class: 'sm-ie-grid' }, ...G.items.map(i => this._card(i))))));
    this.el.replaceChildren(this.root);
  }
}
InstrumentExplorer._all = new Set();

window.StudioModules = Object.assign(window.StudioModules || {}, { _spell: { svgLetters, spellStep }, showHighlight, ListeningGuide, InstrumentExplorer, Strip, FormBlocks, Timeline, ABToggle, Ensemble, SpotIt, Hotspots, XRay, LiveFig, clockFor,
  version: 'modules 2026-11-24 kit/1: listening-guide/1 (+quiz), instrument-explorer/1, strip/1, form-blocks/1, timeline/1, ab-toggle/1, ensemble/1, spot-it/1, hotspots/1, xray/1, livefig/1; course review A1-A4 2026-11-28 (score legend, form key and roles, Degrees tip, chord jobs)' });
})();
