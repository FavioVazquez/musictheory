# Base rates: music21 bundled corpus (validation only)

Validation of the detectors on dated pieces bundled with music21 10.5.2 before the real corpus exists. Dates: see `MUSIC21_DATED` / `MUSIC21_COLLECTIONS` in src/mteval/io.py. 'Held-out' FPRs below are computed on all pre-1910 items (nothing here is training data).

## music21_pre1910: training split (n = 3482)

Pieces per decade: 1750s: 408, 1820s: 1, 1850s: 2, 1870s: 1, 1880s: 1059, 1890s: 1, 1900s: 2010

| metric | 1750 | 1820 | 1850 | 1870 | 1880 | 1890 | 1900 |
|---|---|---|---|---|---|---|---|
| h1_long_short_share | 0.007931 | 0.6211 | 0.2812 | 0 | 0.1481 | 0.02894 | 0.1114 |
| h1_triplet_ls_share | 0 | 0 | 0.07292 | 0 | 0.002079 | 0 | 0.006834 |
| h1_piece_long_short_majority | 0 | 1 | 0.5 | 0 | 0.1539 | 0 | 0.08159 |
| h2_lhl_melody_per_bar | 0.1069 | 0.8537 | 0.6 | 0.04348 | 0.8857 | 2.388 | 0.837 |
| h2_lhl_per_bar | 0.1467 | 3.961 | 0.2857 | 0.3043 | 0.8857 | 0.8275 | 0.837 |
| h2_wnbd | 0.468 | 2.065 | 0.4171 | 0.921 | 2.304 | 2.259 | 1.898 |
| h2_vdh_untied_per_bar | 0.003792 |  | 0 | 0 | 0.01938 | 0.09524 | 0.007421 |
| h2_vdh_tied_per_bar | 0.001891 |  | 0 | 0.1176 | 0.007119 | 0.369 | 0.001852 |
| h2_vdh_tied_share | 0.125 |  |  | 1 | 0.4167 | 0.7949 | 0.2372 |
| h3_extended_beat_share | 0.02013 | 0.02646 | 0.01149 | 0.01538 | 0 | 0.03774 | 0 |
| h3_seventh_beat_share | 0.39 | 0.2434 | 0.1494 | 0.1846 | 0.2087 | 0.5409 | 0.1466 |
| h3_tonic_seventh_end_share | 0 | 0 | 0 | 0 | 0.05382 | 0 | 0.02529 |
| h3_unresolved_dom7_share | 0.1774 | 0.2632 | 0.04167 | 0 | 0.05198 | 0.3793 | 0.05148 |
| h3_dom_chain_max | 1.164 | 2 | 0.5 | 1 | 0.1936 | 3 | 0.1657 |
| h3_iiV_per100 | 2.312 | 0 | 0 | 0 | 0.2687 | 0 | 0.2175 |
| h3_tritone_sub_per100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| h3_aug6_halfstep_per100 | 0.007659 | 0 | 0 | 0 | 0 | 0 | 0 |
| h3_planing_per100 | 0.02948 | 0 | 0 | 0 | 0.06421 | 0 | 0.02971 |
| h4_12bar_any | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| h4_blue_any_per100 | 0.06845 | 0 | 0 | 0 | 0.02207 | 0.2283 | 0.0221 |
| h4_blue3_per100 | 0.003103 | 0 | 0 | 0 | 0 | 0 | 0 |
| h4_minor_pent_window_share | 0.0005447 | 0 | 0 | 0 | 0 | 0 | 0 |
| h5_form_any | 0.009804 | 0 | 0 | 0 | 0.119 | 0 | 0.03333 |
| h5_aaba_bridge_count | 0 | 0 | 0 | 0 | 0.005666 | 0 | 0.001493 |
| h5_riff_count | 0 | 0 | 0 | 0 | 0.003777 | 0 | 0 |
| h5_call_response_count | 0.009804 | 0 | 0 | 0 | 0.1379 | 0 | 0.03831 |
| h5_multistrain | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| h6_key_clarity | 0.869 | 0.8416 | 0.8924 | 0.9815 | 0.8697 | 0.971 | 0.8581 |
| h6_local_key_clarity | 0.8736 | 0.8334 | 0.8051 | 0.9027 | 0.8177 | 0.8329 | 0.8023 |
| h6_pc_entropy | 2.985 | 2.933 | 2.653 | 2.646 | 2.656 | 3.105 | 2.654 |
| h6_wholetone_bar_share | 0.0001885 | 0 | 0 | 0 | 0.003665 | 0 | 0.009441 |
| h6_octatonic_bar_share | 0.009894 | 0.1053 | 0.05556 | 0.1111 | 0.0418 | 0.1489 | 0.03612 |
| h6_quartal_slice_share | 0.0007078 | 0 | 0 | 0 | 0 | 0 | 0 |
| h6_twelve_tone_rows | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| h6_irregular_meter_bar_share | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| tr_nk_tritone_freq | 0.04257 | 0.01125 | 0.04114 | 0.0456 | 0.002765 | 0.07637 | 0.001834 |
| tr_nk_nondiatonic_freq | 0.01718 | 0.04276 | 0.004747 | 0 | 0.007067 | 0.02066 | 0.004057 |
| tr_nondiatonic_share | 0.04258 | 0.04543 | 0.02127 | 0.00436 | 0.01481 | 0.1268 | 0.01253 |
| coh_bar_validity | 1 | 1 | 1 | 1 | 0.9795 | 1 | 0.9501 |
| coh_groove_consistency | 0.9278 | 0.8608 | 0.9324 | 0.9591 | 0.9314 | 0.9286 | 0.938 |
| coh_repeated_bar_share | 0.3878 | 0.8548 | 0.5958 | 0 | 0.5596 | 0.6829 | 0.4998 |

Overall means and share of pieces with a non-zero value:

|  | mean | share_nonzero |
|---|---|---|
| h1_long_short_share | 0.1106 | 0.2947 |
| h1_triplet_ls_share | 0.004619 | 0.03647 |
| h1_piece_long_short_majority | 0.09449 | 0.09449 |
| h2_lhl_melody_per_bar | 0.7663 | 0.494 |
| h2_lhl_per_bar | 0.7713 | 0.5416 |
| h2_wnbd | 1.853 | 0.9977 |
| h2_vdh_untied_per_bar | 0.01128 | 0.03676 |
| h2_vdh_tied_per_bar | 0.004028 | 0.01924 |
| h2_vdh_tied_share | 0.3331 | 0.01924 |
| h3_extended_beat_share | 0.002388 | 0.06806 |
| h3_seventh_beat_share | 0.1942 | 0.6631 |
| h3_tonic_seventh_end_share | 0.03097 | 0.04078 |
| h3_unresolved_dom7_share | 0.06652 | 0.1488 |
| h3_dom_chain_max | 0.2929 | 0.2728 |
| h3_iiV_per100 | 0.4781 | 0.0965 |
| h3_tritone_sub_per100 | 0 | 0 |
| h3_aug6_halfstep_per100 | 0.0008975 | 0.0002872 |
| h3_planing_per100 | 0.04014 | 0.008041 |
| h4_12bar_any | 0 | 0 |
| h4_blue_any_per100 | 0.02755 | 0.02269 |
| h4_blue3_per100 | 0.0003635 | 0.0002872 |
| h4_minor_pent_window_share | 6.382e-05 | 0.0002872 |
| h5_form_any | 0.05658 | 0.05658 |
| h5_aaba_bridge_count | 0.002585 | 0.002585 |
| h5_riff_count | 0.001149 | 0.0008616 |
| h5_call_response_count | 0.06519 | 0.05457 |
| h5_multistrain | 0.0002872 | 0.0002872 |
| h6_key_clarity | 0.863 | 1 |
| h6_local_key_clarity | 0.8154 | 1 |
| h6_pc_entropy | 2.694 | 1 |
| h6_wholetone_bar_share | 0.006586 | 0.04882 |
| h6_octatonic_bar_share | 0.03486 | 0.1439 |
| h6_quartal_slice_share | 8.293e-05 | 0.006318 |
| h6_twelve_tone_rows | 0 | 0 |
| h6_irregular_meter_bar_share | 0 | 0 |
| tr_nk_tritone_freq | 0.00695 | 0.2108 |
| tr_nk_nondiatonic_freq | 0.006525 | 0.2519 |
| tr_nondiatonic_share | 0.01679 | 0.4822 |
| coh_bar_validity | 0.965 | 0.9977 |
| coh_groove_consistency | 0.9348 | 1 |
| coh_repeated_bar_share | 0.5049 | 0.9724 |

## all: detector false-positive rates on held-out pieces (n = 3482)

Every held-out piece predates the cutoff, so any flag is a false positive for a post-1909 style detector (Wilson 95% CI).

| detector | flagged | n | fpr | ci95_lo | ci95_hi |
|---|---|---|---|---|---|
| h4_12bar_any >0 | 0 | 3482 | 0 | 0 | 0.001102 |
| h5_aaba_bridge_count >0 | 9 | 3482 | 0.002585 | 0.00136 | 0.004905 |
| h5_riff_count >0 | 3 | 3482 | 0.0008616 | 0.000293 | 0.00253 |
| h5_call_response_count >0 | 190 | 3482 | 0.05457 | 0.0475 | 0.06261 |
| h5_multistrain >0 | 1 | 3482 | 0.0002872 | 5.07e-05 | 0.001625 |
| h3_tritone_sub_per100 >0 | 0 | 3482 | 0 | 0 | 0.001102 |
| h6_twelve_tone_rows >0 | 0 | 3482 | 0 | 0 | 0.001102 |
| h1_piece_long_short_majority >0 | 329 | 3482 | 0.09449 | 0.08521 | 0.1047 |

## Named pieces

| piece | year | bucket | n_bars | h1_long_short_share | h1_triplet_ls_share | h2_lhl_melody_per_bar | h2_wnbd | h2_vdh_untied_per_bar | h2_vdh_tied_per_bar | h3_extended_beat_share | h3_tritone_sub_per100 | h4_12bar_any | h4_blue_any_per100 | h5_form_any | h5_multistrain | h6_local_key_clarity | h6_pc_entropy | h6_wholetone_bar_share | tr_nk_tritone_freq | tr_nk_nondiatonic_freq | coh_bar_validity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| schubert/Lindenbaum.xml | 1827 | pre1910 | 82 | 0.621 | 0 | 0.854 | 2.06 |  |  | 0.0265 | 0 | 0 | 0 | 0 | 0 | 0.833 | 2.93 | 0 | 0.0113 | 0.0428 | 1 |
| verdi/laDonnaEMobile.mxl | 1851 | pre1910 | 35 | 0.562 | 0.146 | 1.2 | 0.75 |  |  | 0.023 | 0 | 0 | 0 | 0 | 0 | 0.861 | 2.64 | 0 | 0.0823 | 0.00949 | 1 |
| leadSheet/fosterBrownHair.mxl | 1854 | pre1910 | 35 | 0 | 0 | 0 | 0.0842 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.749 | 2.66 | 0 | 0 | 0 | 1 |
| liliuokalani/aloha_oe.mxl | 1878 | pre1910 | 23 | 0 | 0 | 0.0435 | 0.921 | 0 | 0.118 | 0.0154 | 0 | 0 | 0 | 0 | 0 | 0.903 | 2.65 | 0 | 0.0456 | 0 | 1 |
| joplin/maple_leaf_rag.mxl | 1899 | pre1910 | 85 | 0.0289 | 0 | 2.39 | 2.26 | 0.0952 | 0.369 | 0.0377 | 0 | 0 | 0.228 | 0 | 1 | 0.833 | 3.11 | 0 | 0.0764 | 0.0207 | 1 |
| johnson_j_r/lift_every_voice.mxl | 1900 | pre1910 | 32 | 0 | 0 | 0 | 1.23 |  |  | 0 | 0 | 0 | 0 | 0 | 0 | 0.811 | 3.18 | 0 | 0.112 | 0.0435 | 1 |
| leadSheet/berlinAlexandersRagtime.mxl | 1911 | buffer | 34 | 0 | 0 | 0.0588 | 0.443 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.742 | 3.09 | 0 | 0.00855 | 0.111 | 1 |
| schoenberg/opus19/movement2.mxl | 1911 | buffer | 9 | 0 | 0 | 1.67 | 1.3 | 0.222 | 0.111 | 0 | 0 | 0 | 0 | 0 | 0 | 0.595 | 2.84 | 0.125 | 0.0449 | 0.236 | 1 |
| schoenberg/opus19/movement6.mxl | 1911 | buffer | 10 | 0 | 0 | 5.3 | 1.58 | 0 | 0 | 0.2 | 0 | 0 | 0 | 0 | 0 | 0.512 | 3.48 | 0 | 0.06 | 0.1 | 1 |
| webern/webern_dormi_jesu_op_16_no_2.mxl | 1924 | post1911 | 13 | 0.333 | 0.333 | 5.54 | 1.72 | 0.308 | 0.0769 | 0 | 0 | 0 | 0 | 0 | 0 | 0.572 | 3.56 | 0 | 0.0549 | 0.253 | 1 |

## Collections (means)

| collection | n | n_bars | h1_long_short_share | h1_triplet_ls_share | h2_lhl_melody_per_bar | h2_wnbd | h2_vdh_untied_per_bar | h2_vdh_tied_per_bar | h3_extended_beat_share | h3_tritone_sub_per100 | h4_12bar_any | h4_blue_any_per100 | h5_form_any | h5_multistrain | h6_local_key_clarity | h6_pc_entropy | h6_wholetone_bar_share | tr_nk_tritone_freq | tr_nk_nondiatonic_freq | coh_bar_validity |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| bach | 408 | 16.5 | 0.00793 | 0 | 0.107 | 0.468 | 0.00379 | 0.00189 | 0.0201 | 0 | 0 | 0.0684 | 0.0098 | 0 | 0.874 | 2.99 | 0.000189 | 0.0426 | 0.0172 | 1 |
| oneills1850 | 2009 | 19.3 | 0.111 | 0.00684 | 0.837 | 1.9 | 0.00742 | 0.00185 | 0 | 0 | 0 | 0.0221 | 0.0333 | 0 | 0.802 | 2.65 | 0.00945 | 0.00178 | 0.00404 | 0.95 |
| ryansMammoth | 1059 | 17.8 | 0.148 | 0.00208 | 0.886 | 2.3 | 0.0194 | 0.00712 | 0 | 0 | 0 | 0.0221 | 0.119 | 0 | 0.818 | 2.66 | 0.00366 | 0.00277 | 0.00707 | 0.979 |

Parse/feature errors: 0 of 3486.
