# v2 BPE tokenizers (frozen 2026-11-24, before the pilot; v2 prereg section 3.1)

One tokenizer per experiment, each trained only on that experiment's own v2 train split, with the v1.4.2 recipe
(vocab 16384, mix abc=0.5,text=0.5, modern-token canary first, inputs checked against the manifest).

- Data: data/build/v2, build run 10 (data commit 45a0dd3e4b3967a4f5713a8738f5b0a44d280e5e, merged into main),
  manifest.json sha256 9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b.
- main1909: tokenizer.json sha256 645c3738bcbb955df39462e76f04c512764fd7f57cb3873129c4f74b0963fc8c
  (inputs train.jsonl f581c534... 20314 records, text_train.jsonl 05606ca7... 862477 records).
- calib1890: tokenizer.json sha256 d1c0d8bf085bf5ec7ac822d7737c9c91a3b6354f7dfe442bf5343c432533482f
  (inputs calib1890/train.jsonl 7995031f... 15778 records, calib1890/text_train.jsonl f8a9ae00... 730822 records).
- Built by `bash model/scripts/v2_tokenizers.sh <manifest sha256>` (sandbox off; it runs
  `TOKENIZER_ONLY=1 THREADS=8 model/scripts/build_data.sh` once per experiment, one systemd scope at a time, and checks
  the manifest and each input's sha256 and bytes before and after). The canary's clean markers are keyed on sha256
  (b7eda32), so every input was scanned fresh in this build. Log: build-log.txt. Checksums: SHA256SUMS.
- Paths in tokenizer.meta.json and build-log.txt are repo-relative (data/build/v2/..., runs/...), rewritten on
  2026-11-25 from the build's absolute checkout paths; tokenizer.json files unchanged. Leakage audit: LEAKAGE_AUDIT.md.
- Supersedes the run-9 tokenizers of 7828960 (manifest 77d81434; kept in history for the record).
