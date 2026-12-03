# v2 section 4.2 numbers (Amendment 6 item 9)

Manifest `9d5b5100230df336cbe562db9c35b0764077b37d8acefb06d0176b7dc795bc0b`; frozen numbers `1e0dc169e8626852c3ab8ffa83bd2a71653ce54a2f5cc4782944ccaaa1e97274`; proto_blues ids: 0.

## main1909

Held-out (val + test) binary detectors, Wilson 95% CI:

| detector | pooled | encoded | OMR |
|---|---|---|---|
| `h4_12bar_any >0` | 1 / 2041 (0.05%) [0.0001, 0.0028] | 1 / 2037 (0.05%) [0.0001, 0.0028] | 0 / 4 (0.00%) [0.0000, 0.4899] |
| `h5_aaba_bridge_count >0` | 4 / 2041 (0.20%) [0.0008, 0.0050] | 4 / 2037 (0.20%) [0.0008, 0.0050] | 0 / 4 (0.00%) [0.0000, 0.4899] |
| `h5_riff_count >0` | 25 / 2041 (1.22%) [0.0083, 0.0180] | 25 / 2037 (1.23%) [0.0083, 0.0181] | 0 / 4 (0.00%) [0.0000, 0.4899] |
| `h5_call_response_count >0` | 79 / 2041 (3.87%) [0.0312, 0.0480] | 79 / 2037 (3.88%) [0.0312, 0.0481] | 0 / 4 (0.00%) [0.0000, 0.4899] |
| `h5_multistrain >0` | 18 / 2041 (0.88%) [0.0056, 0.0139] | 18 / 2037 (0.88%) [0.0056, 0.0139] | 0 / 4 (0.00%) [0.0000, 0.4899] |
| `h3_tritone_sub_per100 >0` | 2 / 2041 (0.10%) [0.0003, 0.0036] | 2 / 2037 (0.10%) [0.0003, 0.0036] | 0 / 4 (0.00%) [0.0000, 0.4899] |
| `h6_twelve_tone_rows >0` | 0 / 2041 (0.00%) [0.0000, 0.0019] | 0 / 2037 (0.00%) [0.0000, 0.0019] | 0 / 4 (0.00%) [0.0000, 0.4899] |
| `h1_piece_long_short_majority >0` | 138 / 2041 (6.76%) [0.0575, 0.0793] | 138 / 2037 (6.77%) [0.0576, 0.0795] | 0 / 4 (0.00%) [0.0000, 0.4899] |

12-bar windows in training: 7 / 20314 (0.03%).
H4 with and without proto_blues (0 records): 1 / 2041 and 1 / 2041.

Held-out copy base rate (eval copy check, n = 2041): >= 4 bars 90 (4.4%), >= 8 bars 23 (1.1%), >= 16 bars 9 (0.4%)
Test pieces sharing a non-formulaic 4-bar span with train (n = 1109): all-voice 143 (12.9%; copy-free 966); registered outer-voice bar_spans 0 of 1109.

Coherence floors {'coh_bar_validity': 0.875, 'coh_groove_consistency': 0.8987193362193362}, strict {'coh_bar_validity': 0.9747252747252747, 'coh_groove_consistency': 0.9253472222222222}, voice bounds [1, 18] (val n = 929, OMR excluded 3).

Trend fits (coherent corpus n = 17064):

| metric | n | years | slope/decade | endpoint | endpoint 95% upper |
|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | 8621 | 1600-1909 | 0.001164 | 0.04805 | 0.04894 |
| `tr_nk_nondiatonic_freq` | 8621 | 1600-1909 | 0.0004852 | 0.03153 | 0.03262 |
| `h2_vdh_tied_share` | 70 | 1895-1909 | 0.1471 | 0.6217 | 0.7944 |

## calib1890

Held-out (val + test) binary detectors, Wilson 95% CI:

| detector | pooled | encoded | OMR |
|---|---|---|---|
| `h4_12bar_any >0` | 1 / 1532 (0.07%) [0.0001, 0.0037] | 1 / 1532 (0.07%) [0.0001, 0.0037] | - |
| `h5_aaba_bridge_count >0` | 3 / 1532 (0.20%) [0.0007, 0.0057] | 3 / 1532 (0.20%) [0.0007, 0.0057] | - |
| `h5_riff_count >0` | 24 / 1532 (1.57%) [0.0105, 0.0232] | 24 / 1532 (1.57%) [0.0105, 0.0232] | - |
| `h5_call_response_count >0` | 69 / 1532 (4.50%) [0.0357, 0.0566] | 69 / 1532 (4.50%) [0.0357, 0.0566] | - |
| `h5_multistrain >0` | 9 / 1532 (0.59%) [0.0031, 0.0111] | 9 / 1532 (0.59%) [0.0031, 0.0111] | - |
| `h3_tritone_sub_per100 >0` | 2 / 1532 (0.13%) [0.0004, 0.0047] | 2 / 1532 (0.13%) [0.0004, 0.0047] | - |
| `h6_twelve_tone_rows >0` | 0 / 1532 (0.00%) [0.0000, 0.0025] | 0 / 1532 (0.00%) [0.0000, 0.0025] | - |
| `h1_piece_long_short_majority >0` | 111 / 1532 (7.25%) [0.0605, 0.0865] | 111 / 1532 (7.25%) [0.0605, 0.0865] | - |

12-bar windows in training: 5 / 15778 (0.03%).
H4 with and without proto_blues (0 records): 1 / 1532 and 1 / 1532.

Held-out copy base rate (eval copy check, n = 1532): >= 4 bars 71 (4.6%), >= 8 bars 21 (1.4%), >= 16 bars 8 (0.5%)
Test pieces sharing a non-formulaic 4-bar span with train (n = 853): all-voice 131 (15.4%; copy-free 722); registered outer-voice bar_spans 0 of 853.

Coherence floors {'coh_bar_validity': 0.8664801864801865, 'coh_groove_consistency': 0.8972222222222223}, strict {'coh_bar_validity': 0.9669398907103826, 'coh_groove_consistency': 0.9260311447811448}, voice bounds [1, 19] (val n = 679, OMR excluded 0).

Trend fits (coherent corpus n = 13218):

| metric | n | years | slope/decade | endpoint | endpoint 95% upper |
|---|---|---|---|---|---|
| `tr_nk_tritone_freq` | 8150 | 1600-1890 | 0.001119 | 0.04498 | 0.04583 |
| `tr_nk_nondiatonic_freq` | 8150 | 1600-1890 | 0.0003891 | 0.02881 | 0.02986 |
