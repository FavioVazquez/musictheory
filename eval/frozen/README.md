# eval/frozen: freeze manifests

`eval freeze <run>` writes one manifest per generated run: the sha256 of every sample (index row plus ABC), of
`index.jsonl` and of each checkpoint the rows name, plus counts. `eval report` scores a run only when its manifest is
committed and still matches the files (`mteval.freezing.check_frozen`; charter rule 4).

## Path rewrite (2026-11-26, phase one only)

For the public release, 67 phase-one manifests (all `v1.4.2`) had absolute server paths as **checkpoint keys**,
for example `/home/<user>/…/worktrees/<model-lane worktree>/runs/main-v1.4.2-main1909-30m-s0/ckpt/best.pt`.
Each key was rewritten to the repository-relative path `runs/main-v1.4.2-main1909-30m-s0/ckpt/best.pt` (cut at the
first `/runs/`).

- **Changed:** only the one key in `checkpoints` per file, 67 keys in all. The rewrite replaced the key string in place,
  so formatting and key order are unchanged.
- **Unchanged:** every value, including the checkpoint hashes, `samples`, `index_sha256`, `counts`, `created`, `run`
  and `n`. Checked by parsing each file before and after: all fields except the `checkpoints` keys compare equal, and
  the checkpoint hashes are equal in order. The byte-length difference equals exactly the shortened key strings.
  Nothing was re-scored or re-generated.
- **Original bytes:** each original file is in git history, at the commit that added it (`git log --diff-filter=A --
  eval/frozen/<file>`), and its sha256 is in the table below.
- **Verification still works:** `check_frozen` now compares checkpoint keys in the same repository-relative form
  (`mteval.freezing.ckpt_key`), so both old absolute keys and rewritten keys verify against the run on disk.
  Tests are in `eval/tests/test_freeze_paths.py`.
- **New freezes are unchanged:** `eval freeze` still writes keys as the sample rows give them, byte-identical to the
  code before this change (checked on a real run against a565ea2). The reason: arm E verifies v2 freezes with eval
  pinned at the manifest-amendment commit, whose check compares raw keys. `--relative-keys` writes the new form; it
  stays off until the v2 reports are final. v2 manifests with absolute keys get the same rewrite at release time.

**Citations.** I searched main and the data, model and studio lanes' trees for these 67 sha256 values. No frozen
pre-registration, amendment or report cites one. The phase-one reports cite each manifest by the **commit that added
it** and its time (`report.json` `runs.<run>.committed`, e.g. `ca15c7ee4cfa 2026-11-22T12:27:10Z`). That commit still
holds the original bytes, so every citation stays verifiable.

| File | sha256 original | sha256 published |
|---|---|---|
| gen-v1.4.2-calib1890-A-s1.json | `e5cd2b5633e873905f5d26231f060ff4923cc8a7d77d96b5735b74c25de6da08` | `f36b4acaa1a8b795e57d60e4a5b9865c31fd4e25ae15f9e730b833e766e392fa` |
| gen-v1.4.2-calib1890-A-s2.json | `da0dddf1b057639e9d9b0359a034b6f4f75c15a496e07541ae75fee39ba2edff` | `fd414685fcf69adddddb44863905892e52fc4c869a372f823a1e964623872efe` |
| gen-v1.4.2-calib1890-B-s1.json | `e3b8f6512c8c56cb557badff7f2e8576a28c19b693a61ff594f957829f99f32e` | `413340ff26fbf2959740324775101a8fa89bcd63e94d1d563143c5a5aea52b5d` |
| gen-v1.4.2-calib1890-B0-s1.json | `289a85275313651f08efefab4215d590321bbde0c339bb27795389613bee9176` | `6c1e88409268d68bd505dd81061e2b8aa9c25b1277a13033f791861e691afb30` |
| gen-v1.4.2-calib1890-A-s0.json | `673c01da833a7929b1bf18070b9e8af7432fe8146b0c51920c3c2c13a1560024` | `431976dbcc2722816c1996563343bbf4b118a594bb01671c19596d51df97b968` |
| gen-v1.4.2-calib1890-C-s0.json | `162362b27221700f08c6c6136485803a52f855b1ad9b4a9b1d9d47f6587859fa` | `6fb65bc169748e21bf78d376978a62da82d1a88df6b0cef052a86cdd640bc6d8` |
| gen-v1.4.2-calib1890-B0-s2.json | `3c07dfb1f39e206082b262e79f87ba9e5213a985927c192b55c738cb003e4ca8` | `a35b8c333c34b612bc41398b6177023596f095781536b77daac2b8ded47cf8ac` |
| gen-v1.4.2-calib1890-ckpt10-s2.json | `ca7a8975a7943f4c1720f67d41769102cb06d6f60fd4b121ae5b12d05d2201d6` | `a6457fd8381fafcb948207caa282afc7c06ac730da3ae2894a4103d621b739cc` |
| gen-v1.4.2-calib1890-B-s0.json | `b82c8b86d31498a2cf13670578fa36118c5cb6166cb4177fe6cddedd9236b3d3` | `17b5396fde5e94e21ee9560b50aad2a8871884e4cdb0cacccd20a5c2f95dfaa5` |
| gen-v1.4.2-calib1890-ckpt30-s1.json | `3a6e4bf51c8dc05c2b02876dd88ba7e5f538b915837af13f608b70411fd9b582` | `ecf588520e2605d7df2652e63ed23aaa202421a8020cba01b35365350dafd01d` |
| gen-v1.4.2-calib1890-ckpt30C-s0.json | `a12fb18647e4dba58b087f6561b68b6f0c96568f561648dfb2a7c05b0da81976` | `c610599841ba14f8e957083664ffc5a86bb964b04fcf5cf1f85239b57fad9c3e` |
| gen-v1.4.2-calib1890-ckpt30-s2.json | `6424a8253f11cafc224d741b9f69e80339f328e809bb37ca40b54299faf3032a` | `d9f84a50f585e84eba637b141278a9e103c7dadbc8aeee3a99595ef52adf0786` |
| gen-v1.4.2-main1909-A-s2.json | `b9a9e33991623f04de0194f4690ea8ee5cf88047c0e3aac9cf8560d51d51169c` | `f33bdc16ba052b9058e4f917a40a6f56cabff59cdc094e28813234e2abafc316` |
| gen-v1.4.2-main1909-B0-s1.json | `73c5f28f24c1a5f51adf76e806691e283478f972c2d8cbea4ac10aad1f228d6f` | `f74e1d4743a5fc564eb2a6e78f4e403d1642da951e4f4019f4a4cfae57cbeb52` |
| gen-v1.4.2-main1909-C-s0.json | `ead3dcf02484cf619d542b4825611c27f8b56433838d84fdecea32b4e393e4c4` | `042a99abfc24500967bf278cee26cb9fad4be6670034b3f94c62cedcf1104ba5` |
| gen-v1.4.2-calib1890-ckpt10C-s0.json | `737f406867a490d654cf3ca95896f4351e71a92c273123dc7324bd00123cf481` | `8cda77b0f982175146cc118e6ab193019942b20e3bf4e198d878232065d5c982` |
| gen-v1.4.2-main1909-B0-s2.json | `a4b37f77a7f88187ee7f45fcd7905383d9bac58b2e118c520115ffd3fd175a31` | `6896b34279be411868369124addc0feb8e16fec5184c32a4e2aed2f68c653858` |
| gen-v1.4.2-main1909-ckpt30-s1.json | `718ace563724f8301c5815207f12e2a5e2cec22bec2c508b16482b83b2d1753b` | `24e6ca1905ce3c4242634f16fc3ae3f7daac45328d62617625e1a4d68f88234d` |
| gen-v1.4.2-main1909-ckpt10-s2.json | `1242b1b5b4aafaf551ae8b079dd392ad3f4611eede94b86233d5e5781628ef83` | `4d5e95b79ba9f6649d3fc3a274e05bc15c947aec310cd7bf2e6040d6f39efcea` |
| gen-v1.4.2-main1909-ckpt30C-s0.json | `4fd0cecf8dd2ab472efd5a0a073e9199de8b371218935b36015ff74f003bfee6` | `8fe9b07a0e51a5cfc0cc4c62de4fc937fff442129076b12f060cffe1ea17eded` |
| gen-v1.4.2-calib1890-ckpt10-s0.json | `18c719aaa5d4253750cd48d6f091ab5dbc1b1b7f67cf88c6a267533662f52dd9` | `2aa162045c1809dda39a21ff916038d63ce6ecfb2051607bc3ec3fe64a59a856` |
| gen-v1.4.2-main1909-B-s0.json | `9860e98fe5c28c58f5852943359a972a58a68d2e994d64c8d5e8ce7db61b9fa4` | `d78e0da8f5ace82bd301e0d9c00c6fdeb8e2e05665a7d8bf1d6018b36b76349d` |
| gen-v1.4.2-main1909-ckpt30-s2.json | `6d4445c7bc46860900eef2d53cd15e08c9b72e3c3ccddf88c7e735492a623ae2` | `870b84d3e3ec9de90f1db98f8a6bb6a498672380c0e2ec0f4c6b0879900e2018` |
| gen-v1.4.2-main1909-A-s0.json | `2a1b288c31911664f64fc73c56b90d3d6ea27eb0eb82425037c1bdabd846aaf6` | `1be8872393f01c7723725d85832c18aee7bffda165a59ddf40695b3ae20ab6d6` |
| gen-v1.4.2-main1909-ckpt10C-s0.json | `48a3ed713442d0622540c76489f99785293be1df0914f090a69fb83c4993b6be` | `d4a5fe1fad27ae20796efbf35ea2a6de36ac1fed842c2182dea46dc0e9dc3938` |
| gen-v1.4.2-main1909-ckpt10-s0.json | `e7b4500a7498d556ac2f2a47543b65bc3a87e954eacbc1fb79ee9bd042e51883` | `20ee64bd06cf87c029afd8fa2753a3026d3705c4eaa6bb2fbf5e23513628ae07` |
| gen-v1.4.2-calib1890-B-s2.json | `d58dfb08488382fb33369e94bb2e81909e74ed102ec2bae0cdb4549adb52696f` | `1581bea25fcee2b06913ae68feec1d2044f595136d30aa0acf1a92a495c2f50c` |
| gen-v1.4.2-calib1890-ckpt10C-s1.json | `05259d166c128169b32cdd34b4be3fef09155afe98f7c0f15712212771ea59ae` | `95b31a8699c2b3a099e15a90118c6ba5cbf41d2c49c4c68fde3d92c5419409c5` |
| sel-v1.4.2-calib1890-C-s0.json | `58cd94f26f20167f7f909042702336b14054cc02a3e9a6be3f2ba9d274262b40` | `a1229583f403cc255d6f6f408807b5ec6cd361dac89d8d6f9b11249266171ff6` |
| gen-v1.4.2-calib1890-ckpt10C-s2.json | `7d98156cf2d45a3bf54e7090bc4c53787c9740cd084d110dc0e76a676616eb65` | `374f4f19fcff1d90d11485334b8b0ac495101567686f18d611669decb04a96cf` |
| pools-v1.4.2-control-30m-s1-armA.json | `f88eaa7c23a88523bb0e584665296d6c600bc7f20ad3d2171d7733d41d0a01ec` | `95934e1e93d2eaaea1d1fc67f4a2666b7b5bb9d41106091eebef8cc2c0878c9a` |
| gen-v1.4.2-main1909-B-s1.json | `cd103d8987c6b3c8fe1038caab4c8503d9ff6bfcb2b0cc26e6e6b779dc7e31f0` | `47b7ee85091405a49560022448e78b72afaa1ff24595c881032e7407ff66f584` |
| gen-v1.4.2-main1909-B-s2.json | `756b5578a086813a0361569d585e8a300e233ea76a7c8767d8287a6a3d4e3ede` | `edcdc0744f3f19bff8618e0124a524ca563c7941bdb14efc5663b9bc5a6b7596` |
| sel-v1.4.2-calib1890-ckpt10C-s2.json | `53aacf2e5d3f445a867a922b9dcefd8fadd7706ce3fe228bb5520623c8596688` | `eb318bc94d1ef30b0ee960a0d09f72c74a29bed35ed36b58a80114d3ffa64078` |
| sel-v1.4.2-main1909-ckpt30C-s0.json | `c014a0ce23dd67e013e65362870d669d61ebee95d79014b13986e1e9366565e6` | `e99bff1dc15ca3e6315e8fc9b09435d87b98f8df1a494e8fc0d31b07a2c08e30` |
| gen-v1.4.2-main1909-ckpt10C-s2.json | `f0a2f833e2fc4178a309ebd37448901397277fc94ee006b89fd330ab41ad2acc` | `201f7fe99cb7ce6a167efe13744c5de6947a9abc25287f4118b8ff63a2b4b5d3` |
| pools-v1.4.2-control-30m-s2-armA.json | `527ce3b70959a62ec4c87131997c4b64bba18365daf6d422f9ecb43b8954dfe9` | `276e540bf6d694d28ed8d8d695b6aaf5f4281ab17019478c1e32a49be88fbd84` |
| gen-v1.4.2-calib1890-ckpt10-s1.json | `10eb66fd60a565e977c2bd96839db3ad29ddfffd5a440eb1889460c953cc223a` | `ee5022f6d0d5fefbf987f7e5562e98a568517ccd4b4263a95849c8825378d333` |
| sel-v1.4.2-main1909-ckpt10C-s2.json | `42226a6dd34b85914a97c688455ec1e6784ed3112a630e756608ec90bf085225` | `1a54c4411a6a2e022e21dac7e82b212cc7ee8d310c217f5becb5e0c1748c2890` |
| gen-v1.4.2-main1909-ckpt10C-s1.json | `18ba5b27755fca2780af26262573940c986830c49f8dc47bd87fbbcf58acc2ad` | `f7b093ca36ad3d85c0fd4bd92b67523e84353801d255a001c69c837f6d541645` |
| gen-v1.4.2-main1909-A-s1.json | `0ce9a183f28bdbff03745e22a863ae921fe73b0246bc3018601a9fd509889358` | `976870369c7edd629e873013605a3c5be20797ff90a57174fea7f381252cbc7f` |
| sel-v1.4.2-calib1890-ckpt10C-s0.json | `4a7328880c5190d68ca6fa63dd1887b19beb372681725791559908155ed67215` | `eb068e5a06b57c85bd9742e5cc0b0d54e5509f5d4e1c968dc00832316c396dbe` |
| gen-v1.4.2-main1909-ckpt10-s1.json | `015b06317f2054dcf6dd35ff10c62c5c600af0f01037ad68d5305366970ad6df` | `5a0af55d24161279f1b7c7bb23683cdb9379314ce7eced806204d6c8fcda036b` |
| sel-v1.4.2-calib1890-ckpt30C-s0.json | `ffb27d1f57c5190e9732b8213a27fa3579eb46c67c89bb1de1ef131985b74225` | `39308a95369b9f3c0d01974dc2a4ee9647120cb2ca1c36ccfc45ff700948e103` |
| gen-v1.4.2-calib1890-B0-s0.json | `848b709a36ec3250be4d590f54cc62fb300e61fb27a3352292f9bfcf36b1754a` | `1de0658077026bf3b3e86befddad20cdfb1c4bd03a74f441d22ff72844b7ee80` |
| gen-v1.4.2-calib1890-ckpt30-s0.json | `60f35d5f9ac1482802416bcd9bfcac699832bbdb6093ffc0ac44d6aade759228` | `1235d78d4d9ca0a218e3f5507e5bb846dcfa3b6af43e9090d3f8ace36537cb32` |
| gen-v1.4.2-main1909-B0-s0.json | `3db1b6e6b0743745cb32e4c1f5ccdc31348fc5e7ebb9cc9cdf9ed5b082cd8a79` | `53b17dc9b2b8c73b56aac928453eed384947c88a12bf5fa2d610137605524395` |
| gen-v1.4.2-main1909-ckpt30-s0.json | `7c890efe80098fbb514f7407c7f0e2da1e5d978025aa329c50b60591d089cdce` | `561e823d82954d1e868784221efd3cbf6795d17451462a41e6b3c333d8fc1021` |
| gen-v1.4.2-calib1890-C-s1.json | `539a00183d28f8b62bf6a83c133f9645360dd8018eae61a3a9c31966f9ad85fc` | `34a7d10694c392a2ccafbff271b4e2a487ebbd908de90221af74b3633e1ef0d0` |
| sel-v1.4.2-main1909-C-s0.json | `284e511a7e455d05ea656263e5c7170562b76873b8ca69ce8e8db67bd17788b3` | `c1dcd4e10496dcee7559085b0ed7ceb33f98480ddbe45c7da3963a5805e3b84a` |
| gen-v1.4.2-calib1890-C-s2.json | `ee9dad0f6759dc15e7f9a3e8105cec6e2ff607a2d69b165515998d413a253598` | `a3dd2ba4fddcc9b766139ca15e64344a4b8033d115ea4c21d78fcfed516926a8` |
| gen-v1.4.2-calib1890-ckpt30C-s1.json | `546c9f78c2afe5ade3892f09e7c66803c2893c0318633e2f06242795fcea9f23` | `82e2b76ec2866371e8d77c18b5013ebcafe1f3b61bb028ceea7612cacd84fdaa` |
| gen-v1.4.2-calib1890-ckpt30C-s2.json | `aa59a2921371ef382a42f0a65afcd8d7273f9e002789f83d2f14af62fd319daa` | `65789799a3b3c47a4ba882bd6608d9ca88098d1937339c8fa11659394f65cde5` |
| gen-v1.4.2-main1909-C-s1.json | `b49f3dcfd2f6b29918ff81e91b933c4333d326c31730f1768e87b61bd1adad28` | `13119a6e7cb2cc18f619e4d6eb8f7ada283de3bf65f1820c8aa8ad017a89f16f` |
| gen-v1.4.2-main1909-C-s2.json | `68c5d89d9ae207c73c5f410474fc75643a5bb853e121566014b1da35de4a608b` | `c19f715de5bcf32a0038dccaac095b5971c983e6bef909e390aba822ab0b95d1` |
| gen-v1.4.2-main1909-ckpt30C-s1.json | `39f6aca59bdf380f19809343bb8f1b7f362db3734c5b556545489c7452f58b64` | `14f41bbda7d2140c747a080a565441d1c42cb04c8bf590335b71ff05ce919864` |
| gen-v1.4.2-main1909-ckpt30C-s2.json | `91171f013398d881fe9adf931f79225e65126434a24bd566a10406a224338f47` | `d1c00cfeb5b5f3e46e6d2452aa0673b36446fb2fa08ead24433f0789a8bc7d78` |
| sel-v1.4.2-calib1890-ckpt30C-s2.json | `4d5075ef5bc515411cccd9452a912ad12cf77bc93e0bcd373a890ec369637548` | `2ad0f2462dbbbefba0c3172817ecf952e452f9c1f09ee62880f080e95113471f` |
| sel-v1.4.2-main1909-C-s2.json | `fa9c06c85b85cf04797c4659f2c6996db5171dd27ce3d8a9ecc8718b32bb449f` | `ebea6d0d803b45ab27ba125e63655364b5c7c059433a258b4b670d1f2a2f8def` |
| pools-v1.4.2-control-30m-s0-armA.json | `a987ef6f23a51ad2223ff33c920a1dbda316ed1d44b8f642bd493963f1e48973` | `c21ca3781342cb893cd8bf77931a8cf63e07d9931b2130086413154334ab54a2` |
| sel-v1.4.2-calib1890-ckpt30C-s1.json | `6272d7fc1c9c84e434dd91a994f995f8c1a42dc17f8d4957af8ac2adbe13cdc7` | `4056c52a77e38ac2991376ccf23caf474df4227b37700f461fc5e0c6b121da72` |
| sel-v1.4.2-calib1890-ckpt10C-s1.json | `d6cef4b85ee59df32fc44c34586f69597b02bdf3cc08b8e31d8210829d1e11f5` | `d86845b7e3d20c3092f64b6819c1aaaf89ace0243d306c8a6d3015e2927a13c8` |
| sel-v1.4.2-main1909-C-s1.json | `060cf7aff5e7947cf920cf8234a4548232005d412532252a0fa6e7073520a6b1` | `ba77b69af61a9c2a6477079a2e42aa6666ad4f4a119403dd64604303f051b04e` |
| sel-v1.4.2-main1909-ckpt30C-s1.json | `dc96dc2e733aed0bae5b626f3375a6550bd3267a3aaef24e50d952d37c78c317` | `a7a41b85944089460e3510cbe74849f7570926e3a894541fe5979f668024123c` |
| sel-v1.4.2-main1909-ckpt30C-s2.json | `52e3c5ae6e0c8493ec547129ea3b2542aee39901fa5d609fd005309dfc41b204` | `3a08c7071a538ab467a52d999f3699d5d53cadc6188868443eab01f0bb4740a1` |
| sel-v1.4.2-calib1890-C-s2.json | `e8b4ad857f0594646aec82a955a8e422559315cc271c58a81d3a19e0b7a41ecf` | `1c3952485d8b174517ca5b409a0730a1987be400d12d2da375f9086ab3e00f86` |
| sel-v1.4.2-calib1890-C-s1.json | `30039cedecf64956586a5559a0588c431ce7fbd145bae67eeb7fc080d0eb43f1` | `6407b69dd36c4c15b530e5c269b838160eece4d0db0ed1ee81d505d32d88dd29` |

The other 142 manifests in this directory had no machine paths and are unchanged.
