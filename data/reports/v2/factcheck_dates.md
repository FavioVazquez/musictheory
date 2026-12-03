# Fact-checked dates for the audit B2 / Q4 lists (2026-11-24)

The director ruled on 2026-11-24. Satie's Enfantillages pittoresques (audit B2) and the other Satie works that
Mutopia dates by composition year were fact-checked. So was every new record on the Q4 list of uncredited voicing or
instrument versions, dated by its underlying work. Two fact-checker agents opened the sources; the item list is
`work/v2/factcheck/items.csv`.

Availability year = max(composition, first publication). Under FRAME, a per-work fact-check may only exclude, so only
a later year moves a record. A record found to date after 1909 is excluded outright. One found after 1890 leaves
calib1890. Records that moved are listed in `found_dates.csv`, which `mtdata.scores_v2` applies. CPDL returned
HTTP 403 throughout, and Grove/Oxford are paywalled, so neither was opened.

## Moved (found_dates.csv, 14 records)

| work | records | availability | effect | confidence |
|---|---|---|---|---|
| Satie, Enfantillages pittoresques (composed 1913; Demets 1914) | 3 (Mutopia mvt1-3) | 1914 | excluded from both | high |
| "Sicilienne" attrib. Paradis (spurious, prob. Dushkin; Schott 1924) | 2 (PDMX) | 1924 | excluded from both | high |
| Charpentier, Te Deum H.146 (manuscript; first edition 1950s) | 1 (PDMX, "for sax") | 1957 | excluded from both | medium (after 1909 either way) |
| Paganini, Centone di sonate MS 112 (earliest edition 1955) | 2 (PDMX) | 1955 | excluded from both | medium |
| Satie, Gnossiennes 1, 3 (Le Figaro musical 1893), 2 (Le Coeur 1893) | 3 (Mutopia) | 1893 | calib1890 removed | high |
| Satie, Gymnopedie No.2 (self-published 1895) | 1 (Mutopia) | 1895 | calib1890 removed | high |
| Hark! The Herald Angels Sing (Cummings adaptation, printed 1856) | 1 (PDMX TTBB) | 1856 | year only | medium |
| "Adoramus te Christe" attrib. Palestrina (spurious 4-voice setting, printed 1843) | 1 (PDMX TTBB) | 1843 | year only | medium |

## Checked, not moved (availability not later than the record's year)

The following are all available on or before the record's year and before 1890 unless noted:

- Gymnopedies 1 and 3 (1888).
- Foster, Camptown Races (1850).
- Hatton, Beware of the Wine-Cup (by 1874).
- Gounod, Alma Redemptoris CG 118 (1878).
- Hanby, Up on the House-Top (1864/1866).
- Adam, Cantique de Noel (1847, print by 1852).
- Faure, Apres un reve (1878).
- Paganini, Op.3 No.6 (1819).
- Baermann, Quintet Op.23 with the Adagio (1840).
- Rameau, Avec du vin (1719).
- Monteverdi, Ave Maria SV 213 (1582).
- Vecchi, Imitazione del veneziano (1604).
- Marenzio, Se la vostra partita (1587).
- Bateson, Your shining eyes (1604).
- Liszt, Ave maris stella S.34 (1868/1870).

The following are main1909 only, already dated by first publication:

- LeBoy, I Wish I Had a Girl (1907).
- Debussy, Clair de lune (1905).
- Joplin, The Entertainer (1902).

## Unverified (no later date found, so the records stay; disclosed)

- **Kreutzer, "Studentersang":** the attribution itself is unconfirmed.
- **Wetterling, "Dryckesvisa":** no first edition was found; the composer died in 1870.
- **Reissiger, "Norsk Sjomandssang":** composed in 1868, print date not found. Grieg's EG 163 has the same title.
- **Telemann, "Taenzchen":** not traced to a Telemann collection; the title is probably an editor's.

The remaining Q4 records are early polyphony in a stated voicing (SAB, SSA, TTBB). Their underlying works were dated
by their composers' deaths and were not moved. They stay in as uncredited arrangements of pre-1910 works, a disclosed
limitation (director 2026-11-24).
