# Row audit: `mia` relations, 2026-11-22 (reworked prompt: who is in the role, turned in code)

60 rows read against their source, of 230 in the table (seed 2, drawn evenly across `relation`). Read by: Claude.

**50 of 60 right (83.3%; 95% interval 72 to 91%).**

The sample is spread evenly across classes, so this is not the share of the whole table that is right: a class that is rare in the table weighs as much here as a common one. The per-class rows are the ones to read.

| relation | in table | read | right |
|---|---:|---:|---:|
| ally | 33 | 6 | 6 |
| creation | 8 | 6 | 5 |
| creator | 5 | 5 | 3 |
| enemy | 10 | 6 | 6 |
| family | 25 | 6 | 4 |
| friend | 58 | 6 | 6 |
| mentor | 10 | 5 | 5 |
| romantic | 10 | 5 | 3 |
| student | 11 | 5 | 5 |
| subordinate | 38 | 5 | 3 |
| superior | 22 | 5 | 4 |

## Rows found wrong (10)

- **14.** character: Ozen; relation: creator; other: Riko; section: History / Seeker Camp Arc; quote: when Ozen placed her corpse into the box, she came back to life
  - source: 
  - why: not a creation: Ozen put the stillborn Riko in the box and she revived; nothing says Ozen made her
- **21.** character: Belaf; relation: subordinate; other: Ganja; section: History / Ganja Arc; quote: He served as one of Ganja's Sages
  - source: 
  - why: Ganja is a group, and a Sage is one of its leaders
- **25.** character: Belaf; relation: creator; other: Nanachi; section: Nanachi; quote: Nanachi inherited his will and is able to call upon his instincts.
  - source: 
  - why: not a creation: Nanachi inherited Belaf's will
- **35.** character: Vueko; relation: creation; other: Irumyuui; section: History / Iruburu Arc; quote: This leads Faputa to assume that Vueko was Irumyuui's haku
  - source: 
  - why: 'haku' is what someone holds most precious, not something they made
- **41.** character: Riko; relation: romantic; other: Reg; section: History / Poison and Soul Liberation Arc; quote: the scar is a testament to Reg's devotion to her
  - source: 
  - why: devotion shown by a scar is not stated as romance
- **43.** character: Neyozel; relation: subordinate; other: Remayo; section: History / Curse Fleet Arc; quote: Remayo, an Umbra Hand charged with observing him and apprehending Srajo
  - source: 
  - why: Remayo is charged with observing Neyozel; that is not command over him
- **44.** character: Lyza; relation: superior; other: Ozen; section: History / Unheard Bell Flashback Arc; quote: Lyza was tasked with leading a squad of Black Whistles, along with Ozen, to recover it
  - source: 
  - why: Lyza led a squad along with Ozen; the quote does not put Ozen under her
- **49.** character: Faputa; relation: family; other: Vueko; section: History / Iruburu Arc; quote: she wants to learn more about the mother she never got to know
  - source: 
  - why: wrong person: the mother Faputa never knew is Irumyuui; Vueko is who she says it to
- **52.** character: Doni; relation: romantic; other: Riko; section: Riko; quote: Doni has been with Riko
  - source: 
  - why: Doni is Riko's pet; 'has been with Riko' is not romance
- **59.** character: Vueko; relation: family; other: Faputa; section: History / Iruburu Arc; quote: Faputa tells Vueko that she wants to learn more about the mother she never got to know.
  - source: 
  - why: wrong person: same sentence as row 49 from the other page
