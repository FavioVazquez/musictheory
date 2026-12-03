%% mt-events.ly -- data lane v2 (Mutopia multi-voice path, option B; NOT YET RUN: needs the owner's yes on the
%% `lilypond` wheel). Writes every musical event LilyPond itself interprets, per Voice, to <output-name>.mtev:
%% spelled pitch, exact duration (log, dots, scale), the exact moment, and the bar number and measure position that
%% LilyPond's own Timing assigns. Nothing is inferred afterwards except MusicXML layout.
%%
%% Used as:  lilypond -dno-print-pages -dinclude-settings=mt-events.ly -o OUT FILE.ly
%% Line format (tab-separated; rationals written p/q):
%%   B   score-id                                                        (a new \score: movement boundary)
%%   S   staff voice bar mpos moment grace  time=p/q  keyalt=step:alter,...  clef=glyph:position
%%                                                                         (on first event and every change)
%%   N   staff voice bar mpos moment grace  octave step alter  log dots scale  len    (note; chord tones repeat)
%%   R   staff voice bar mpos moment grace  log dots scale len                       (rest)
%%   MR  staff voice bar mpos moment grace  len                                       (multi-measure rest)
%%   T   staff voice bar mpos moment grace                                            (tie from the notes just sounded)

\version "2.24.0"

#(define mt-port #f)
#(define (mt-out)
   (if (not mt-port)
       (set! mt-port (open-output-file (string-append (ly:parser-output-name) ".mtev"))))
   mt-port)

#(define (mt-rat n d) (format #f "~a/~a" n d))
#(define (mt-mom m)
   (string-append (mt-rat (ly:moment-main-numerator m) (ly:moment-main-denominator m)) "\t"
                  (mt-rat (ly:moment-grace-numerator m) (ly:moment-grace-denominator m))))
#(define (mt-id ctx) (number->string (object-address ctx)))

#(define (mt-where ctx)
   (let* ((staff (ly:context-find ctx 'Staff))
          (bar (ly:context-property ctx 'currentBarNumber 0))
          (mpos (ly:context-property ctx 'measurePosition (ly:make-moment 0))))
     (string-append (if staff (mt-id staff) "0") "\t" (mt-id ctx) "\t" (number->string bar) "\t"
                    (mt-rat (ly:moment-main-numerator mpos) (ly:moment-main-denominator mpos)) "\t"
                    (mt-mom (ly:context-current-moment ctx)))))

#(define (mt-line ctx tag . fields)
   (let ((port (mt-out)))
     (display (string-append tag "\t" (mt-where ctx)) port)
     (for-each (lambda (f) (display "\t" port) (display f port)) fields)
     (newline port)))

#(define (mt-dur d)
   (let ((s (ly:duration-scale d)) (len (ly:duration-length d)))
     (list (number->string (ly:duration-log d)) (number->string (ly:duration-dot-count d))
           (mt-rat (numerator s) (denominator s))
           (mt-rat (ly:moment-main-numerator len) (ly:moment-main-denominator len)))))

#(define (mt-keyalt ctx)
   (let ((alts (ly:context-property ctx 'keyAlterations '())))
     (string-join
      (map (lambda (a)
             (let ((k (car a)) (v (cdr a)))
               ;; entries are (step . alter) or ((octave . step) . alter) for octave-specific keys
               (format #f "~a:~a" (if (pair? k) (cdr k) k) (mt-rat (numerator v) (denominator v)))))
           alts)
      ",")))

#(define (mt-voice-engraver ctx)
   (let ((last-sig #f))
     (make-engraver
      ((process-music engraver)
       (let* ((ts (ly:context-property ctx 'timeSignatureFraction '(4 . 4)))
              (glyph (ly:context-property ctx 'clefGlyph "clefs.G"))
              (cpos (ly:context-property ctx 'clefPosition -2))
              (sig (string-append "time=" (mt-rat (car ts) (cdr ts)) "\tkeyalt=" (mt-keyalt ctx)
                                  "\tclef=" (if (string? glyph) glyph "clefs.G") ":"
                                  (number->string (if (number? cpos) cpos -2)))))
         (if (not (equal? sig last-sig))
             (begin (set! last-sig sig) (mt-line ctx "S" sig)))))
      (listeners
       ((note-event engraver event)
        (let ((p (ly:event-property event 'pitch)) (a #f))
          (set! a (ly:pitch-alteration p))
          (apply mt-line ctx "N" (number->string (ly:pitch-octave p)) (number->string (ly:pitch-notename p))
                 (mt-rat (numerator a) (denominator a)) (mt-dur (ly:event-property event 'duration)))))
       ((rest-event engraver event)
        (apply mt-line ctx "R" (mt-dur (ly:event-property event 'duration))))
       ((multi-measure-rest-event engraver event)
        (let ((len (ly:duration-length (ly:event-property event 'duration))))
          (mt-line ctx "MR" (mt-rat (ly:moment-main-numerator len) (ly:moment-main-denominator len)))))
       ((tie-event engraver event)
        (mt-line ctx "T"))))))

#(define (mt-score-engraver ctx)
   (make-engraver
    ((initialize engraver)
     (let ((port (mt-out))) (display (string-append "B\t" (mt-id ctx)) port) (newline port)))))

\layout {
  \context { \Score \consists #mt-score-engraver }
  \context { \Voice \consists #mt-voice-engraver }
}
