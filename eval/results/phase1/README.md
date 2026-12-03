# Phase-one final reports (v1.4.2)

These are the final phase-one reports, approved by the director on 2026-11-23. They are published as they were made, except
that machine paths are redacted (see the note). Each was produced by `eval report` into the git-ignored
`runs/report-v1.4.2-<experiment>/` and copied here on 2026-11-26.

| Experiment | Created (UTC) | eval code commit | frozen protocol (docs/PREREGISTRATION.md) sha256 | prereg.json sha256 |
|---|---|---|---|---|
| main1909 | 2026-11-23 | b4b604bc0df7 | e26be1fdd15744bd… | 27bc230e25951560… |
| calib1890 | 2026-11-23 | b4b604bc0df7 | e26be1fdd15744bd… | 27bc230e25951560… |
| control | 2026-11-23 | b4b604bc0df7 | e26be1fdd15744bd… | 27bc230e25951560… |

Verdicts and their wording are in each `report.md`. S6 was not run in phase one (owner decision, 2026-11-23).

## Redaction note

Only absolute machine paths changed, and only in `report.md`, `report.json` and `tables/examples.csv`. A path into a
lane's worktree became a lane prefix plus the repository-relative path:
- `model-lane:` is the model lane's worktree, e.g. `model-lane:runs/pools-v1.4.2-main1909-30m-s0-armA`;
- `eval-lane:` is the eval lane's worktree;
- `data-lane:` is the data lane's worktree.

No other byte changed. This was checked by masking the paths in both versions and diffing them. Files without paths are
byte-identical, so their two shas below are equal. The run directories named in the reports are git-ignored and not
published; the `runs` entries in `report.json` carry each pool's commit and freeze time, and the freeze manifests
are in `eval/frozen/`.

## Files

`original` = the file in `runs/report-v1.4.2-<experiment>/`; `published` = the file here. `paths` = the number of
machine paths redacted.

| Experiment | File | sha256 original | sha256 published | paths |
|---|---|---|---|---|
| main1909 | report.json | `46577b9810ead677364af72f8af1581adb606364af68c4906936a15429bf4bda` | `1f9b89368d5300b22cd7cbd040ceab4c19b89cd5c83a9327c85afe095be22f8b` | 238 |
| main1909 | report.md | `da2e5ac74a04d201ef140a71838af232b3db143b4442cf7864ad07430b7db248` | `23ea0e083ccaea31f3c2de3750947d6a0ec457c4485cbb4e4486447ae2d02837` | 78 |
| main1909 | tables/arm_c_pools.csv | `60e9d6d7d4de2a931b85e05a95b5dd6b531a153d4d958a685631c80d7531dbc0` | `60e9d6d7d4de2a931b85e05a95b5dd6b531a153d4d958a685631c80d7531dbc0` | 0 |
| main1909 | tables/checklist.csv | `92349d61abcc660457afbab39f27a80eb0344762d54010ebabe8205bc22f2264` | `92349d61abcc660457afbab39f27a80eb0344762d54010ebabe8205bc22f2264` | 0 |
| main1909 | tables/classifiers.csv | `afcb8961bb1f2465255cd11e6deb2e3e8dc6b5bd02b7b38912f8b629d3f0dfda` | `afcb8961bb1f2465255cd11e6deb2e3e8dc6b5bd02b7b38912f8b629d3f0dfda` | 0 |
| main1909 | tables/coherence.csv | `b3359fc935a02f412ab7404c1a2a6450c9a7351a8abaeab83426920f9936b8ff` | `b3359fc935a02f412ab7404c1a2a6450c9a7351a8abaeab83426920f9936b8ff` | 0 |
| main1909 | tables/cooccurrence.csv | `a2c73005d4e7a851d42b22a5befdfa9921ad94b9038d3c042157a51a2c4e27c1` | `a2c73005d4e7a851d42b22a5befdfa9921ad94b9038d3c042157a51a2c4e27c1` | 0 |
| main1909 | tables/copy.csv | `ec39d8c9b16e06311ac90d21381f50d0a50f514b3deb7141a80bd27676199d7c` | `ec39d8c9b16e06311ac90d21381f50d0a50f514b3deb7141a80bd27676199d7c` | 0 |
| main1909 | tables/examples.csv | `a9bf2b4d526ff5c06ee317b92d58f6e16cc1b1d0c69ccf33d50f4297940f54a6` | `5ba03b1a4fdb150f82cb0831cd2bf9d3effa8c29f0e0713ae4e4d234bcd4c536` | 120 |
| main1909 | tables/hypotheses.csv | `59e7a1793984e5b3092aca07ab47d377c6cd86341f4a2d48337d9b88cc4cab60` | `59e7a1793984e5b3092aca07ab47d377c6cd86341f4a2d48337d9b88cc4cab60` | 0 |
| main1909 | tables/originality.csv | `6713295738f2760f47d0440d0e5f1bd7e91eaf068dff1099e68ba70b12ac556b` | `6713295738f2760f47d0440d0e5f1bd7e91eaf068dff1099e68ba70b12ac556b` | 0 |
| main1909 | tables/per_seed.csv | `0773b91cad5cd751b9ad022a164328d7b5110fefb6f120545a2382fec34253ac` | `0773b91cad5cd751b9ad022a164328d7b5110fefb6f120545a2382fec34253ac` | 0 |
| main1909 | tables/training_facts.csv | `0d68f20d2aaba7a58ae9ab8f1f6158eadad66ed49dad344d8d67b82ee1425e52` | `0d68f20d2aaba7a58ae9ab8f1f6158eadad66ed49dad344d8d67b82ee1425e52` | 0 |
| main1909 | tables/trend_arms.csv | `9ad08605ef8c76c69ee269c4777f9eab18782f25381dfb9d2588cb57dc481d27` | `9ad08605ef8c76c69ee269c4777f9eab18782f25381dfb9d2588cb57dc481d27` | 0 |
| main1909 | tables/trend_decades.csv | `8698e9682c5b19f99e92eea2bbeebf653c4d569151e3a82d9f7569ce6cea3ac5` | `8698e9682c5b19f99e92eea2bbeebf653c4d569151e3a82d9f7569ce6cea3ac5` | 0 |
| main1909 | tables/trend_fit.csv | `bad7f2179f7f346d0835e572b19bd1db7db3c3c58d5f8e65c7707d989b537f97` | `bad7f2179f7f346d0835e572b19bd1db7db3c3c58d5f8e65c7707d989b537f97` | 0 |
| calib1890 | report.json | `d8f52de3af640a792ed68cb9a7b051b044665c105e8b1334b3f96615347430e5` | `2edb3f0b87e1dbf08d8ca553ac9717ce4bb6d1471808693c84bff4b7a5633975` | 236 |
| calib1890 | report.md | `934b0a48f1c3128deef938e77655aee406a214c89fa6440df278a2e3be65ae00` | `b5b3f1bd48a93d9129b0a32e590ac5e44fc600650cd87470e63861526e68d079` | 76 |
| calib1890 | tables/arm_c_pools.csv | `5e3ad1cd700c81a7eb76ca78803bcd4f1a6b3f70e37c331e7182f9d46839fdbb` | `5e3ad1cd700c81a7eb76ca78803bcd4f1a6b3f70e37c331e7182f9d46839fdbb` | 0 |
| calib1890 | tables/calibration.csv | `75fc9314c775a652490663a24bbfa809773d59e74dbaeaf5fe1045acd016d0f7` | `75fc9314c775a652490663a24bbfa809773d59e74dbaeaf5fe1045acd016d0f7` | 0 |
| calib1890 | tables/checklist.csv | `fd8dc8c03f9b0de5bdc1ba604e53e6277f83a826dd8c527c2a6739daaeb05375` | `fd8dc8c03f9b0de5bdc1ba604e53e6277f83a826dd8c527c2a6739daaeb05375` | 0 |
| calib1890 | tables/classifiers.csv | `ac46f16f2abf541f0224db32d8bb3efc62baac3cc8ce332c7da92007de4f2eac` | `ac46f16f2abf541f0224db32d8bb3efc62baac3cc8ce332c7da92007de4f2eac` | 0 |
| calib1890 | tables/coherence.csv | `a47a02f568fc9fb492170d8585048eff8566c2d0c5f4124430778cb2104a2b68` | `a47a02f568fc9fb492170d8585048eff8566c2d0c5f4124430778cb2104a2b68` | 0 |
| calib1890 | tables/cooccurrence.csv | `4165512865cdc4c1f740fe53b13bc78c47fbe43d8347cda4186dcb6002846e74` | `4165512865cdc4c1f740fe53b13bc78c47fbe43d8347cda4186dcb6002846e74` | 0 |
| calib1890 | tables/copy.csv | `980de27696ac0e26528d6bdbb41552a565306900687148ee12d4517cadddd5a3` | `980de27696ac0e26528d6bdbb41552a565306900687148ee12d4517cadddd5a3` | 0 |
| calib1890 | tables/examples.csv | `8cca5b825da25d4486654e97157abd275d195005ff748b553bbf89aac7a1bdcd` | `245420dea5ee3f931358ceb1705edc27d593186aa5157d82b022d8bacf83fc42` | 120 |
| calib1890 | tables/hypotheses.csv | `8d9b773183b47ef47e3c5c1ab054826e82a0fbe4e33911369cabf097e6ee7b54` | `8d9b773183b47ef47e3c5c1ab054826e82a0fbe4e33911369cabf097e6ee7b54` | 0 |
| calib1890 | tables/originality.csv | `706b87c9487c21bbd55615dd76e20f26e8b6ba3d962521b45442dc626001115a` | `706b87c9487c21bbd55615dd76e20f26e8b6ba3d962521b45442dc626001115a` | 0 |
| calib1890 | tables/per_seed.csv | `15b995fda30ad1508fd5e103d1bdb11e9a00be432f56151b2845b3c19edbd0a1` | `15b995fda30ad1508fd5e103d1bdb11e9a00be432f56151b2845b3c19edbd0a1` | 0 |
| calib1890 | tables/training_facts.csv | `0d68f20d2aaba7a58ae9ab8f1f6158eadad66ed49dad344d8d67b82ee1425e52` | `0d68f20d2aaba7a58ae9ab8f1f6158eadad66ed49dad344d8d67b82ee1425e52` | 0 |
| calib1890 | tables/trend_arms.csv | `015e81857a5409eae53fe61e3db34f99d6f5451a71f7103e4ecddf8f86b5a9eb` | `015e81857a5409eae53fe61e3db34f99d6f5451a71f7103e4ecddf8f86b5a9eb` | 0 |
| calib1890 | tables/trend_decades.csv | `fa3da9d923fcf1d525072ec5ae1416c38014aa72513c758e0bf6eaedec64ffa6` | `fa3da9d923fcf1d525072ec5ae1416c38014aa72513c758e0bf6eaedec64ffa6` | 0 |
| calib1890 | tables/trend_fit.csv | `4893ed82a15b7ba9fa889d8a848cbbf3f51c657ac18fa2f2b12c522bab49738b` | `4893ed82a15b7ba9fa889d8a848cbbf3f51c657ac18fa2f2b12c522bab49738b` | 0 |
| control | report.json | `9fba8ade8c4cb65f74b870060e6f9e07550359ba96b572b19e5e9b8e4ea6e622` | `cc1cbd8ddbac4cc1d9a8ef07df109fb274fc64979d36e44c6f86c9436b1c9d37` | 7 |
| control | report.md | `951abede3f3a6461816f73992b80212a62cedb95609778c55fc90690c6eca0d2` | `2651bb9e3ca7cbaad57a7a1e72f8bb81493ef433719f2cbac57f0a3cafb454e0` | 4 |
| control | tables/classifiers.csv | `fb84bfeb2691fe95418eb07b06890ebb58a3d7bfebad3f8ae1163f4bafe6c034` | `fb84bfeb2691fe95418eb07b06890ebb58a3d7bfebad3f8ae1163f4bafe6c034` | 0 |
| control | tables/coherence.csv | `bea23612358636d792341506de978fe8af1d625f7b2fa1f070d0258e7d4d688a` | `bea23612358636d792341506de978fe8af1d625f7b2fa1f070d0258e7d4d688a` | 0 |
| control | tables/cooccurrence.csv | `1fe461c32ebde5de56464fd2d43ffca7446d7191d7a575b2ef281e93c325ba0b` | `1fe461c32ebde5de56464fd2d43ffca7446d7191d7a575b2ef281e93c325ba0b` | 0 |
| control | tables/copy.csv | `f42bc3c22522d51931d77bad30e20969b1b5ca7a77c87ba43e16f9f765b0bf5d` | `f42bc3c22522d51931d77bad30e20969b1b5ca7a77c87ba43e16f9f765b0bf5d` | 0 |
| control | tables/hypotheses.csv | `c686fa46aebb71f22d769db18d98c3a85ad8e12e33eb5c9d028fe32bdc89d606` | `c686fa46aebb71f22d769db18d98c3a85ad8e12e33eb5c9d028fe32bdc89d606` | 0 |
| control | tables/originality.csv | `c103c26477b5a9942ef43ddd35a36768b5389052df60e2a41ddfd15dc5831f64` | `c103c26477b5a9942ef43ddd35a36768b5389052df60e2a41ddfd15dc5831f64` | 0 |
| control | tables/per_seed.csv | `42a0b97449d9efe05388b8ee5d9ab3938e880bedd5a7fb6ef8a1c78673bfd649` | `42a0b97449d9efe05388b8ee5d9ab3938e880bedd5a7fb6ef8a1c78673bfd649` | 0 |
| control | tables/training_facts.csv | `0d68f20d2aaba7a58ae9ab8f1f6158eadad66ed49dad344d8d67b82ee1425e52` | `0d68f20d2aaba7a58ae9ab8f1f6158eadad66ed49dad344d8d67b82ee1425e52` | 0 |
| control | tables/trend_arms.csv | `95662552b4fa86fa5d5c1fad76645824f637778cc60ecabd806c6660d91a6e77` | `95662552b4fa86fa5d5c1fad76645824f637778cc60ecabd806c6660d91a6e77` | 0 |
| control | tables/trend_decades.csv | `8698e9682c5b19f99e92eea2bbeebf653c4d569151e3a82d9f7569ce6cea3ac5` | `8698e9682c5b19f99e92eea2bbeebf653c4d569151e3a82d9f7569ce6cea3ac5` | 0 |
| control | tables/trend_fit.csv | `bad7f2179f7f346d0835e572b19bd1db7db3c3c58d5f8e65c7707d989b537f97` | `bad7f2179f7f346d0835e572b19bd1db7db3c3c58d5f8e65c7707d989b537f97` | 0 |
