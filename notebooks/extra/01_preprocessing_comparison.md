# How the closest works prepare the same Bach chorales

Material of the notebook 01_filter (section "Against the literature") that no cell or output uses. The report does not carry it.

How the closest works prepare the same Bach chorales, read in their papers and code; a dash where they say nothing.

| Step | DeepBach (Hadjeres et al. 2017) | BachBot (Liang et al. 2017) | BacHMMachine (Zhu et al. 2021) | This notebook |
|---|---|---|---|---|
| Meter | no filter: "Bach chorales only contain simple time signatures" | 4/4 only, read on the first time signature (`iter_standardized_chorales`) | — | 4/4 from start to end; a change of meter takes the file out |
| Instrumental parts | the whole chorale out: "after removing chorales with instrumental parts", and the code keeps only four-part scores (`is_valid`) | the parts named Soprano, Alto, Tenor and Bass stay, the others are removed (`extract_SATB`) | — | the instrumental parts are removed, the 32 chorales stay with their four sung voices |
| Five sung voices (BWV 227.3) | out, with every score that does not have four parts | "Soprano 1" kept as the soprano, "Soprano 2" dropped; the code itself asks "soprano1 or soprano2?" | — | out: reducing it to four would drop a sung line |
| Voice divisions | chorales "containing parts with two simultaneous notes" out | — | — | none in the sung voices of the 352 chorales kept |
| Bars | — | — | — | six chorales whose downbeats leave the four-beat pattern out |
| Grid | sixteenth note; the note sounding at the start of each cell | sixteenth note; music21's `quantize` to the nearest line | quarter note, one step per beat | a quarter of the beat; the note sounding at the end of each cell |
| Copies | — | — | — | identical copies enter once; the files of one piece weighted 1/k in 02_group |
| Key and transposition | no common key: every transposition within the voice ranges is added | to C major or A minor by music21's key finding (Aarden–Essen) | to C major or A minor | expert keys from When in Rome, a fixed rule elsewhere; to the white keys by the nearest shift |

- **Allan and Williams (2004):** separate models for major and minor chorales, one time step per beat.
