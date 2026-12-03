# Eval note: reach of the scores_v2._wkey surname bug (build v2 run 9, manifest 77d81434; 2026-11-24)

Metadata only (works.parquet: id, title, composer, split, v2_new); no score content, no detector. Follows from the
post-draw audit (prompt_lists_v2.md item 4): `scores_v2._wkey` takes the composer text before the first comma, so
"Scott Joplin" (key `scott joplin`) never meets "Joplin, Scott" (key `joplin`), and Amendment 5's surname+title link
misses every new work whose composer is written "First Last".

Method: the same title normalisation as `_wkey` (data/src/mtdata/scores_v2.py:458-467 at the run-9 freeze), with the
surname taken as the text before a comma, else the last word after removing dates and brackets. Counted: new works in
train/val/test whose key equals a v1.4.2 work's key in a different split. This is an estimate of what a corrected key
would link, not the data lane's rule; bar-span links are not recomputed.

```
current _wkey: new works whose key matches a v1.4.2 work in another split: 0
surname-normalised: new works whose key matches a v1.4.2 work in another split: 12
   new train <-> v1.4.2 ['test'] | Vom Himmel hoch, da komm' ich her | Johann Sebastian Bach
   new test <-> v1.4.2 ['train'] | Jesu, meine Freude | Johann Sebastian Bach
   new test <-> v1.4.2 ['train'] | Das alte Jahr vergangen ist | Johann Sebastian Bach (1685-1750
   new val <-> v1.4.2 ['train'] | Herr Jesu Christ, dich zu uns wend | Johann Sebastian Bach
   new val <-> v1.4.2 ['train'] | Herr Jesu Christ, dich zu uns wend' | Johann Sebastian Bach
   new train <-> v1.4.2 ['test'] | Nun komm, der Heiden Heiland | Johann Sebastian Bach
   new train <-> v1.4.2 ['val'] | Kyrie, Gott Vater in Ewigkeit | Johann Sebastian Bach
   new train <-> v1.4.2 ['val'] | Kyrie, Gott Vater in Ewigkeit | Johann Sebastian Bach
   new test <-> v1.4.2 ['train'] | Ein' feste Burg ist unser Gott | Johann Sebastian Bach
   new val <-> v1.4.2 ['train'] | Christ lag in Todesbanden | J.S. Bach
   new train <-> v1.4.2 ['val'] | Stephen Foster - Camptown Races | Stephen Foster
   new train <-> v1.4.2 ['test'] | The Entertainer | Scott Joplin
```
