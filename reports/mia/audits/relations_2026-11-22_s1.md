# Row audit: `mia` relations, 2026-11-22 (first run, low effort, before the direction fix)

60 rows read against their source, of 347 in the table (seed 1, drawn evenly across `relation`). Read by: Claude.

**39 of 60 right (65.0%; 95% interval 52 to 76%).**

The sample is spread evenly across classes, so this is not the share of the whole table that is right: a class that is rare in the table weighs as much here as a common one. The per-class rows are the ones to read.

| relation | in table | read | right |
|---|---:|---:|---:|
| ally | 88 | 6 | 6 |
| creation | 8 | 6 | 5 |
| creator | 11 | 6 | 1 |
| enemy | 23 | 5 | 4 |
| family | 19 | 5 | 3 |
| friend | 65 | 5 | 5 |
| mentor | 30 | 5 | 3 |
| rival | 2 | 2 | 2 |
| romantic | 13 | 5 | 4 |
| student | 10 | 5 | 3 |
| subordinate | 32 | 5 | 1 |
| superior | 46 | 5 | 2 |

## Rows found wrong (21)

- **2.** character: Juroimoh; relation: creation; other: Wazukyan; section: Wazukyan; quote: Wazukyan pointed out that Juroimoh named himself as a Sage after his creation.
  - source: 
  - why: Juroimoh was created by Irumyuui (row 49's quote); nothing here makes him Wazukyan's creation
- **3.** character: Faputa; relation: creator; other: Irumyuui; section: History / Ganja Arc; quote: Faputa was the last child birthed by Irumyuui
  - source: 
  - why: direction: Faputa was birthed by Irumyuui, so Faputa is the creation; stored as creator
- **4.** character: Reg; relation: enemy; other: Faputa; era: Iruburu Arc; section: History / Iruburu Arc; quote: he starts panicking because soon Faputa will arrive and the situation will likely turn into a worst-case scenario
  - source: 
  - why: not stated: Reg panicking that Faputa will arrive does not frame them as enemies
- **7.** character: Irumyuui; relation: mentor; other: Vueko; section: Belaf; quote: Irumyuui was so fond of Belaf that she saw him as a parental figure, like she did with Vueko.
  - source: 
  - why: direction and kind: Irumyuui saw Vueko as a parental figure; stored as Irumyuui being Vueko's mentor
- **9.** character: Reg; relation: romantic; other: Faputa; era: Iruburu Arc; section: History / Iruburu Arc; quote: he wants to go on an adventure together with her
  - source: 
  - why: not stated: wanting to go on an adventure with her is not a romantic relationship
- **11.** character: Gallice; relation: subordinate; other: Simred; section: Hablog and Simred; quote: They served as Delve Chief Commander, Delve Vanguard Commander, and Delve Squadron Commander, respectively.
  - source: 
  - why: not stated: three commanders are listed with their titles; nothing says Gallice answers to Simred
- **19.** character: Vueko; relation: mentor; other: Belaf; era: sage of Ganja; section: Belaf; quote: He encouraged her when she doubted herself and would give her advice.
  - source: 
  - why: direction: Belaf encouraged and advised Vueko, so Vueko is the student; stored as mentor
- **22.** character: Prushka; relation: student; other: Poriyon; era: Iruburu Arc; section: History / Iruburu Arc; quote: she is taken to be worked on by a specialist, Poriyon, who can bring out the best of her qualities as a White Whistle.
  - source: 
  - why: not stated: Poriyon works on Prushka (a whistle) as a craftsman; she is not his student
- **23.** character: Tepaste; relation: subordinate; other: Nishagora; section: Nishagora; quote: jokingly notes herself to be a prisoner when Nishagora asks for her opinion on a decision
  - source: 
  - why: not stated: joking that she is a prisoner is not being Nishagora's subordinate
- **24.** character: Reg; relation: superior; other: Nishagora; section: History / The Curse Fleet Arc; quote: activates Nishagora the same way Reg does
  - source: 
  - why: not stated: 'activates Nishagora the same way Reg does' does not make Reg Nishagora's superior
- **27.** character: Prushka; relation: creator; other: Bondrewd; section: Bondrewd; quote: Bondrewd made her into one of his cartridges
  - source: 
  - why: direction: Bondrewd made Prushka into a cartridge; stored as Prushka being Bondrewd's creator
- **34.** character: Lyza; relation: subordinate; other: Ozen; section: History / Unheard Bell Flashback Arc; quote: Lyza was tasked with leading a squad of Black Whistles, along with Ozen, to recover it.
  - source: 
  - why: not stated: Lyza led a squad along with Ozen; the quote does not say she was under Ozen
- **38.** character: Meinya; relation: creator; other: Bondrewd; section: History / Early Life; quote: Meinya is the result of an attempt by Bondrewd to create an artificial Juusou
  - source: 
  - why: direction: Meinya is the result of Bondrewd's attempt, so Meinya is the creation; stored as creator
- **40.** character: Kiyui; relation: family; other: Shiggy; section: Riko, Nat, and Shiggy; quote: the others take care of Kiyui
  - source: 
  - why: not stated: the others taking care of Kiyui does not make Kiyui Shiggy's family
- **44.** character: Mio; relation: student; other: Nat; era: second visit to Orth; section: Nat; quote: acting as a guide to Mio during her second visit to Orth
  - source: 
  - why: not stated: Nat acting as Mio's guide in Orth is not a teacher and student relationship
- **45.** character: Belaf; relation: subordinate; other: Ganja; section: History / Ganja Arc; quote: He served as one of Ganja's Sages
  - source: 
  - why: Ganja is a group, not a character, and a Sage of Ganja is one of its leaders, not a subordinate
- **46.** character: Shiggy; relation: superior; other: Jiruo; section: History / Pre-Orth Arc; quote: the other orphans spot Jiruo, their leader from Belchero Orphanage
  - source: 
  - why: direction: Jiruo is the orphans' leader, so Shiggy is the subordinate; stored as superior
- **49.** character: Juroimoh; relation: creator; other: Irumyuui; section: History / Iruburu Arc; quote: Irumyuui created Juroimoh from the signals she received from Vueko
  - source: 
  - why: direction: Irumyuui created Juroimoh, so Juroimoh is the creation; stored as creator
- **51.** character: Doni; relation: family; other: Lyza; section: History / Orth Arc; quote: Riko was later offered Doni by the Delver's Guild, as she is Lyza's only relative.
  - source: 
  - why: wrong subject: 'she is Lyza's only relative' is Riko; Doni is not Lyza's family
- **57.** character: Gallice; relation: superior; other: Hablog; section: History / Pre-Orth Arc; quote: Hablog as Delve Chief Commander, Simred as Delve Vanguard Commander, and Gallice as Delve Squadron Commander
  - source: 
  - why: direction: Hablog is Chief Commander, so Gallice is the subordinate; stored as superior
- **60.** character: Reg; relation: creator; other: Riko; section: History / Iruburu Arc; quote: he is Reg because Riko gave him that name
  - source: 
  - why: not a creation: Riko gave Reg his name; and the direction is reversed as well
