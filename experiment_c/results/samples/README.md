# Experiment C sample pools (model-generated only)

Every sample file (`<sample_id>.abc`, `%unseen` line included) is byte for byte the file that was frozen
and analysed: `check_frozen` passed on each source pool and each copy was compared with its source before
publishing. `samples/index.jsonl` is a copy with this machine's `experiment_c/` path prefix removed, so
checkpoint paths read relative to `experiment_c/`, and without the rows of removed samples (below);
nothing else changes. `<pool>/SHA256SUMS` lists the
sha256 of every published file's bytes (`cd <pool> && sha256sum -c SHA256SUMS`).

The freeze manifests under `results/frozen/` hash something else: per sample, sha256 of
`json.dumps(row, sort_keys=True) + "\n" + text`, where `row` is the sample's original index row and `text` the
file's text. The original row's checkpoint path carried the absolute prefix removed here, so those
per-sample hashes, and `index_sha256`, cannot be recomputed from these files alone; the table below maps
each original index sha256 to the published one (the published index also lacks the removed rows). No corpus-built pool (baselines, nulls, held-out
references) is published. Written by `scripts/publish_samples.py`; `POOLS.json` has one row per pool.

| pool | original index.jsonl sha256 | published index.jsonl sha256 |
|---|---|---|
| c1750-A-s0 | `87451dcf413c1058422cd23b8381d4bfc2c1097dbd9757f4d1c6913a191df872` | `dbc28284bb8add07a9b527db8d165b7b741dfa4f0d5ecc25ff7074737bb43221` |
| c1750-A-s1 | `e0be4f4a4b9f0e1a0b62bc2c55b48d0615ef1b425dd4dc792f854b171966872c` | `552a5394b9747a78cf67b4d5e741ae906f8465b588154dc97e3abe3fa228200b` |
| c1750-A-s2 | `ee0e70eb87adb73685a1527225a897b8dec53e41f62f40c117ccfdd18255cc3e` | `33bdbe217de160d950a21b948d9ffb240fb7ae7dac679ecb85fa5f2fd3078f48` |
| c1750-Csel-s0 | `ec63fcacba1f9fcaf3f41dec656e5ebc1f0664e91b6de77145de74b20199916d` | `431d1f80df1df6af27ea8f604ef1f0bbe99bab4f4bf72e3702108cc6c1d022bc` |
| c1750-Csel-s1 | `05784dd3612429e5f243f59972385299ab2a742b474f3e0e91b3abe32c90d037` | `1b53daccf3cc4026b33d3f817b176132ce4e24ba4e5158cb9bb4280b1c7544f6` |
| c1750-Csel-s2 | `a5c41b8218e854e002dc044ac2ac12a7c7a45cc93953998364a02e5fec876b73` | `77d7b47a3cfcb61af9bb4ae2af36f5e1501b72ee3e1e499c15649fb15d8029a9` |
| c1750-CN-s0 | `c007d88b78b3be9b281f00f957bd314078c5e8b0aa713b99978e91c0edc2b75c` | `2b8e024aeed8f307ac090afe94d66ac067f02d85654ca1d04b04e2c7c7a7fb77` |
| c1750-CN-s1 | `05fe7f1a905bcbf94c017e4ba112669829c6ed29e7e4d2414897888f1dba3543` | `ef73c085f0cd605de3ac2a718cf41b335abe52d609449205268d1c5544d9ab35` |
| c1750-CN-s2 | `fc31218c77d4f51ce8f01220a43eb0dbc491362e370a4aabcd2e0e4c6d410de4` | `2ab9609208acaaf90e285e0c06cd0f052afd84301180e30256ca054a8cd64828` |
| c1750-ckpt10-s0 | `caa0ad2b0b196abc4cc154ec9e85f9d44caea66479ae7e94fed2598512340d39` | `e2ea7291b2be2e52a3239b98d1a24fc04f7335662445062ddd085818167a2f99` |
| c1750-ckpt10-s1 | `257e9a02802ad635446b98928cc15ae70a251b86f9ac26f50b520cab184deb62` | `b53f71b1fe31ec4a244a9d974c8032d575bf68259e21952e197fd6c71b995e4a` |
| c1750-ckpt10-s2 | `906da0c68a10d7e77bbb2116343fa08db332c0fa91bc489afd69585c8643b7f4` | `01ff18bdc5af96f6dc349b9a83b60838f81462ac79bbfe49178c52f86f3dbb66` |
| c1750-ckpt30-s0 | `c0e24e7f046bec0249bef8b80a6360d3108169a42e4d3210263ed52b7c4296d1` | `2bc556f2786856b6c52b180d1fb57e6709229c0f15de911de326e6294ef7539e` |
| c1750-ckpt30-s1 | `06f797e6b9a43c35279c9592802e1007655fb95ad52e7bf970a039cc6641c047` | `f38e6e7495a0e0216479b4230f3dd947becd6f716b3d1d11720e5e6b0e5d92d6` |
| c1750-ckpt30-s2 | `d47054e21a922d9d0dfb7718d8b70596d42845b8abd4699c93989f67835f7d26` | `e86db02638a9d71fb1bc44d54e7482573506651cbb0450a17c90094e65036ced` |

## Removed samples

309 samples are not published (owner's decision, 2026-12-02): 307 that the analysis's copy check
flagged as copying training music (a span of 4 or more bars matching a piece in the training split,
c_train) and 2 that could not be parsed, so they could not be copy-checked. The analysis
already excluded copies and unparseable samples, so no result in the report changes. The frozen manifests in
`results/frozen/` are unchanged: each published pool is its manifest minus the ids listed, with the reason
and the copied span in bars, in `REMOVED.tsv`. Csel and CN are both selections from pool C, so a piece removed
from both is listed twice.

| pool | frozen | removed: copies | removed: unparseable | published | longest removed copy (bars) |
|---|---|---|---|---|---|
| c1750-A-s0 | 2000 | 13 | 0 | 1987 | 6.25 |
| c1750-A-s1 | 2000 | 23 | 0 | 1977 | 6 |
| c1750-A-s2 | 2000 | 22 | 0 | 1978 | 12 |
| c1750-Csel-s0 | 2000 | 31 | 0 | 1969 | 24 |
| c1750-Csel-s1 | 2000 | 9 | 0 | 1991 | 6.875 |
| c1750-Csel-s2 | 2000 | 45 | 0 | 1955 | 8 |
| c1750-CN-s0 | 2000 | 24 | 0 | 1976 | 24 |
| c1750-CN-s1 | 2000 | 9 | 0 | 1991 | 6.875 |
| c1750-CN-s2 | 2000 | 31 | 0 | 1969 | 5.66667 |
| c1750-ckpt10-s0 | 2000 | 0 | 0 | 2000 | - |
| c1750-ckpt10-s1 | 2000 | 0 | 0 | 2000 | - |
| c1750-ckpt10-s2 | 2000 | 2 | 0 | 1998 | 5 |
| c1750-ckpt30-s0 | 2000 | 63 | 0 | 1937 | 7 |
| c1750-ckpt30-s1 | 2000 | 2 | 0 | 1998 | 4 |
| c1750-ckpt30-s2 | 2000 | 33 | 2 | 1965 | 11 |
