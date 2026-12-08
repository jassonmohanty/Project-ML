# Santa 2026 dataset — cleaning and analysis

## Data quality
- `sources.csv`: 1,000 rows; 1,000 unique IDs.
- `submission.csv`: 1,000 rows; 1,000 unique IDs.
- Program JSON/structure errors: 0.
- IDs not matched across the two tables: 0.
- Instruction-count vs parsed-program-step mismatches: 0.
- Cleaning performed: trimmed text whitespace, removed duplicate IDs (keeping first), parsed each program as JSON, checked operation names, 4-item instruction structure, integer/non-negative register indices, and joined both tables by ID.
- Limitation: the archive does not include puzzle inputs or target outputs, so arithmetic correctness against each puzzle cannot be independently replayed from these files alone.

## Instruction-count statistics
count    1000.00
mean      124.97
std        60.02
min         2.00
25%        93.00
50%       113.00
75%       167.00
max       265.00

## Program string length (characters)
count    1000.00
mean     1734.59
std       864.80
min        25.00
25%      1275.75
50%      1570.00
75%      2339.25
max      3744.00

## Top source contributors
                                         source  puzzles  share_pct
            alexchilton (Rudolph programs, CC0)      533       53.3
                          goodpjw2008 (DAG-LNS)      256       25.6
                                 b05204047elias       53        5.3
this dataset (graph-search polish / own solver)       47        4.7
                kmmmvs (verified best-of merge)       44        4.4
                                   johntaylorai       13        1.3
                                    vibekaggler       11        1.1
                                       eldlabl0        7        0.7
                                        firefir        7        0.7
                             hillsidecollective        6        0.6

## Operator distribution
operator  count  share_pct
       +  42843      34.28
       -  38809      31.06
       *  40146      32.13
       /   3169       2.54

## Dataset context
README describes 1,000 Santa 2026 arithmetic puzzles. `instructions` is the program instruction count; `source` attributes each selected program to its contributor. The README reports a total score of 124,967.