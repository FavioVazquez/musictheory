(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("data").textContent);
  var KEY = "listening-study:" + D.rater + ":" + D.build;
  var $ = function (id) { return document.getElementById(id); };
  var now = function () { return new Date().toISOString(); };
  var MIN_LISTEN = 10; // seconds heard (or the whole piece if shorter) before going on

  function fresh() {
    return {
      rater: D.rater, build: D.build, started_at: null, finished_at: null, saved_at: null, complete: false,
      position: 0, about: "", about_at: null,
      items: D.items.map(function (it, i) {
        return { code: it.code, order: i + 1, year: null, text: "", plays: 0, heard_s: 0, ended: false,
                 duration_s: null, first_answer_at: null, last_change_at: null, audio_error: false };
      })
    };
  }
  var S;
  try { S = JSON.parse(localStorage.getItem(KEY) || "null"); } catch (e) { S = null; }
  if (!S || !S.items || S.items.length !== D.items.length) S = fresh();
  function keep() { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* private mode: file save still works */ } }

  if (D.test) $("testbar").hidden = false;
  var audio = $("audio"), lastT = 0, cur = null;

  function show(id) {
    ["intro", "item", "final", "thanks"].forEach(function (s) { $(s).hidden = s !== id; });
    window.scrollTo(0, 0);
  }
  function fmt(t) { t = Math.max(0, Math.floor(t || 0)); return Math.floor(t / 60) + ":" + ("0" + (t % 60)).slice(-2); }
  function heardEnough(it) {
    var need = it.duration_s ? Math.min(MIN_LISTEN, it.duration_s - 0.5) : MIN_LISTEN;
    return it.ended || it.heard_s >= need || it.audio_error;
  }

  function openItem(i) {
    S.position = i; keep();
    cur = S.items[i];
    audio.pause();
    lastT = 0;
    audio.src = D.items[i].src;
    audio.load();
    $("pos").textContent = "Piece " + (i + 1) + " of " + S.items.length;
    $("code").textContent = cur.code;
    $("done").style.width = (100 * i / S.items.length) + "%";
    $("year").value = cur.year == null ? "" : cur.year;
    $("text").value = cur.text || "";
    $("prog").style.width = "0";
    $("time").textContent = "0:00";
    $("play").innerHTML = "&#9654; Play";
    ["yearerr", "listenerr", "audioerr"].forEach(function (x) { $(x).hidden = true; });
    $("audioerr").hidden = !cur.audio_error;
    $("back").disabled = i === 0;
    show("item");
  }

  audio.addEventListener("loadedmetadata", function () { if (cur) { cur.duration_s = Math.round(audio.duration * 10) / 10; keep(); } });
  audio.addEventListener("timeupdate", function () {
    if (!cur) return;
    var t = audio.currentTime, d = audio.duration || 1;
    if (t > lastT && t - lastT < 1.5) cur.heard_s = Math.round((cur.heard_s + (t - lastT)) * 10) / 10;
    lastT = t;
    $("prog").style.width = Math.min(100, 100 * t / d) + "%";
    $("time").textContent = fmt(t) + " / " + fmt(d);
    if (heardEnough(cur)) $("listenerr").hidden = true;
  });
  audio.addEventListener("play", function () { $("play").innerHTML = "&#10074;&#10074; Pause"; });
  audio.addEventListener("pause", function () { $("play").innerHTML = "&#9654; Play"; keep(); });
  audio.addEventListener("ended", function () { if (cur) { cur.ended = true; keep(); } $("play").innerHTML = "&#9654; Play"; lastT = 0; });
  audio.addEventListener("error", function () { if (cur) { cur.audio_error = true; keep(); $("audioerr").hidden = false; } });

  $("play").addEventListener("click", function () {
    if (audio.paused) {
      if (audio.ended || audio.currentTime >= (audio.duration || 1e9) - 0.05) audio.currentTime = 0;
      if (audio.currentTime < 0.05) { cur.plays += 1; lastT = 0; }
      audio.play().catch(function () { cur.audio_error = true; $("audioerr").hidden = false; keep(); });
    } else audio.pause();
  });
  $("again").addEventListener("click", function () {
    audio.currentTime = 0; lastT = 0; cur.plays += 1;
    audio.play().catch(function () { cur.audio_error = true; $("audioerr").hidden = false; keep(); });
  });

  function readYear() {
    var v = $("year").value.trim();
    if (v === "") return null;
    var y = Number(v);
    return (Number.isInteger(y) && y >= 1000 && y <= 2100) ? y : NaN;
  }
  function saveFields() {
    var y = readYear(), t = $("text").value;
    var changed = (y !== cur.year && !(y !== y && cur.year == null)) || t !== cur.text;
    if (y === y) cur.year = y; // NaN stays out
    cur.text = t;
    if (changed) { cur.last_change_at = now(); if (!cur.first_answer_at && (cur.year != null || t.trim())) cur.first_answer_at = cur.last_change_at; }
    keep();
  }
  $("year").addEventListener("input", function () { $("yearerr").hidden = true; saveFields(); });
  $("text").addEventListener("input", saveFields);

  $("next").addEventListener("click", function () {
    saveFields();
    var y = readYear(), ok = true;
    if (!heardEnough(cur)) { $("listenerr").hidden = false; ok = false; }
    if (!cur.audio_error && (y == null || y !== y)) { $("yearerr").hidden = false; ok = false; }
    if (!ok) return;
    audio.pause();
    if (S.position + 1 < S.items.length) openItem(S.position + 1);
    else { S.position = S.items.length; keep(); $("about").value = S.about || ""; show("final"); }
  });
  $("back").addEventListener("click", function () { saveFields(); if (S.position > 0) openItem(S.position - 1); });
  $("back2").addEventListener("click", function () { S.about = $("about").value; keep(); openItem(S.items.length - 1); });
  $("about").addEventListener("input", function () { S.about = $("about").value; S.about_at = now(); keep(); });

  function download() {
    S.saved_at = now(); keep();
    var name = "answers-" + D.rater + ".json";
    var blob = new Blob([JSON.stringify(S, null, 1)], { type: "application/json" });
    var a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
    $("saved").textContent = "Saved " + new Date().toLocaleTimeString() + " as " + name;
    return name;
  }
  $("finish").addEventListener("click", function () {
    S.about = $("about").value; S.about_at = S.about_at || now();
    S.complete = S.items.every(function (it) { return it.year != null || it.audio_error; });
    S.finished_at = S.finished_at || now();
    $("fname").textContent = download();
    show("thanks");
  });
  $("again2").addEventListener("click", download);
  $("savenow").addEventListener("click", function () { if (cur) saveFields(); download(); });

  $("start").addEventListener("click", function () {
    if (!S.started_at) { S.started_at = now(); keep(); }
    if (S.position >= S.items.length) { $("about").value = S.about || ""; show("final"); }
    else openItem(S.position || 0);
  });
  if (S.started_at) $("start").textContent = "Continue where you left off";
  document.addEventListener("keydown", function (e) {
    if ($("item").hidden || e.target.tagName === "TEXTAREA" || e.target.tagName === "INPUT") return;
    if (e.key === " ") { e.preventDefault(); $("play").click(); }
  });
})();
