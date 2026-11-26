# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 169 | 10 | 1 | 94.4% |
| claims (reader) | 120 | 113 | 6 | 1 | 95.0% |
| events | 241 | 238 | 1 | 2 | 99.6% |
| line classes | 300 | 281 | 19 | 0 | 93.7% |
| relations | 43 | 41 | 2 | 0 | 95.3% |
| state changes | 39 | 36 | 2 | 1 | 94.7% |

## Rows not marked right

- `CL14` claims (reader), unsure: passage only says 'the NEET'; Kanta Higurashi not named in this passage — `["Episode 9", "11c7ad195894bc00d7fc9502b285229425701a8586cb75408edf7a4aebd95c36", "a flashback", "reveals", "Kanta Higurashi"]`
- `CL26` claims (reader), wrong: line says Shou's right/left hand men turned undead, not Kaito — `["Shou", "46348871d567ee8cb9dbeaf7f2052e4d8dac23e89d614806c54c1094b7b3acbe", "Kaito", "had turned into", "the undead"]`
- `CL39` claims (model), wrong: object should be Kaito (a band let Kaito play with them), not the pointing word 'them' — `["Kaito Tokeshi", "cf9cd05a2d18f595593822ff8602f2c663f1c43b146f4876f7f9b429c8b8fd2c", "a band", "let him play with", "them"]`
- `CL56` claims (model), wrong: turned around: Akira addressing her without -san made Shizuka angry; Shizuka is the one made angry — `["Shizuka Mikazuki", "97fab8a3f5bd5bf31d92cd30ab89472f726d1733bdf56b31d90cee017146a6b6", "Shizuka Mikazuki", "made", "angry"]`
- `CL68` claims (model), wrong: 'They' = the squad (Akira, Shizuka, Kencho, Beatrix), nameable from passage — `["Kenichirou Ryuuzaki", "44071b4694ffe7ed907bc565dadd95bdaa934e1dbf9d8162f6b16e77178e50d4", "They", "climbed a cliff to escape", null]`
- `CL82` claims (model), wrong: 'her boat' is Yui's boat, not Izzy's; should be Yui Yonamine's boat — `["Yui Yonamine", "cc6a61c46bdcadfaf91a33c9443984350eb6bfc6efad76c9aad43048e9c6f7be", "Izzy", "escaped to", "her boat"]`
- `CL84` claims (model), wrong: object includes 'Shizuka could tell Yui was hiding her feelings', which Yui did not say — `["Yui Yonamine", "c83b7b6f423145be6503231525555d02420a2d7117d29a0d9bcbf6f8acec9082", "Yui Yonamine", "said", "that they were childhood friends and nothing more,`
- `CL95` claims (model), wrong: predicate cut: traps to cause other survivors to crash; set by the group Gonzou used — `["Gonzou Kosugi", "91c8265e50514921844923e891154b411411d7e06f34e75324540045633e9a1e", "Gonzou Kosugi", "used to set traps to cause", "other survivors"]`
- `CL135` claims (reader), wrong: subject: it was the forced evacuation (Lambda Chop) that led them to his lab, not the fireworks — `["Shoichiro Edogawa", "dddde8144e72e01b15b46f78e6a33c4d2fca0cbf15d71673d7f85499ba62d602", "fireworks", "lead", "Akira Tendou"]`
- `CL159` claims (reader), wrong: what was revealed is the virus's effect on motor activity, not the virus; subject should be that finding (or 'it') — `["Zombie", "27caa4c7998d25738dc282519465eb0b2d785da09e457491173ebf46ed47e161", "the virus", "was revealed", null]`
- `CL162` claims (model), wrong: object missing: Sugizo asked whether his Grandma was okay — `["Sugizo", "3c7954ccbb735330147f3d8f663a5f65c0a002c6b2a343c151cac8eec9a7b5f0", "Sugizo", "asked", null]`
- `CL167` claims (reader), wrong: 'the group' is nameable here (Akira's group); should name a member, e.g. Akira Tendou — `["Episode 12", "8850d2d5d9357757612ffe19b57eab546a1b5dc2965bba1dbe7cb609f7029535", "the group", "recovers", "Teruo"]`
- `CL178` claims (model), wrong: object 'his group' should be Akira's group — `["Yuudai Tsurumi", "7c09a5fb3e97820265dae299ca57888a12d2d08bb0920b79b3c06656e5361dfc", "Yuudai Tsurumi", "joined", "his group"]`
- `CL210` claims (model), unsure: 'Before Akira rebutts him, Teruo turns' may mean Akira never got to rebut — `["Teruo Tendou", "3d064a5e77a6fe6fa80ff1f36e0bd45f0ae62218cca6c71d5cfc2fe8e48caab5", "Akira Tendou", "rebutts", "Teruo"]`
- `CL215` claims (model), wrong: object (nothing) though line names who was asked: Mikio and Sumire Kousaka — `["Akira Tendou", "b7743a9d3c706d404a5d51a2deca2fe2ce69493700de7abe0e1d2b780be9f46a", "Akira Tendou", "asked them if they needed anything", null]`
- `CL229` claims (model), wrong: object (nothing) though Akira Tendou is plainly the one asked — `["Erika", "68fe26aee0d94055ee8f7017c4629f7c9aa6288ac60cc93d5bb5fcf4287f6fc3", "Erika", "asked his age", null]`
- `CL258` claims (reader), wrong: garbled: she told him to tell her boyfriend what happened to her (Yukari), not what happened to the boyfriend — `["Akira Tendou", "51ef7245ba3eb1a078b7467940a0aecd94a3cd0adc034f3810081fe803912c97", "Yukari", "told him to tell him what happened to", "Yukari's boyfriend"]`
- `CL287` claims (reader), wrong: predicate cut: Akira declares Higurashi's method inferior — `["Episode 10", "6a7be74f94c4aed41cbf95798f1cd5bacc285ac9b12e7534b543e27a51254486", "Akira Tendou", "declares", "Kanta Higurashi's method"]`
- `EV82` events, wrong: killed takes an object; a stated suicide is a self-directed act: should be Kanta Higurashi | killed | Kanta Higurashi, not a null object — `["Kanta Higurashi", "Kanta Higurashi", "killed", "Kanta Higurashi", "commits suicide by letting himself drown in the river"]`
- `EV128` events, unsure: 'Akira approached him, but Higurashi ran away' - approach without stated contact; Higurashi fled before they came together — `["Kanta Higurashi", "Akira Tendou", "met", "Kanta Higurashi", "Akira approached him"]`
- `EV219` events, unsure: Izuna did not act; her blood serum saved Shizuka (Tsuru administered it) - doer of the save unclear — `["Shizuka Mikazuki", "Izuna Tokage", "saved", "Shizuka Mikazuki", "Shizuka is saved thanks to a blood serum from Izuna Tokage"]`
- `MN3` line classes, wrong: about: Nora, the line's named subject, is missing (cover-list names like Lambda Chop are not in the line) — `["List of Chapters and Volumes", "4679eb0fb9314720dbd25878c00f74028df6aba0f30b3bd0fbcdc035ce437e58", -147, 179]`
- `MN17` line classes, wrong: about: Higurashi is named in the line and missing; should list Kanta Higurashi — `["Episode 10", "02857e22c89cc24c34aea08fba30827783732025a816ab11efdb89be102b5ea8", 596, 28]`
- `MN34` line classes, wrong: about: Kosugi (Gonzou Kosugi) is named as the one whose actions scarred Akira and is missing — `["Episode 6", "7da78faf78b8d2f29dff50288bf574aa9bc3cf75c2be7549ed4e9cf9166e39c4", 656, 29]`
- `MN56` line classes, wrong: about: Kenichirou Ryuuzaki is named in the line (Akira and Kenichirou talk him) and missing — `["Lambda Chop", "36369916b41339f862db41aaf62ebb3f0f62c7fb1d57492816608f8f5b15ee4b", 861, 4]`
- `MN85` line classes, wrong: class: story content (fate unknown), not about the work; should be standing state (or event) — `["Mr. Mikazuki", "80df6d6a7d6b1635588f31f03ba24d8d00f08d13e3769ef3c4fa23a9a94757bb", 897, 4]`
- `MN104` line classes, wrong: about: Beatrix (who notices the ship) is a named main subject and is missing — `["Yui Yonamine", "d205dfc5fc6f674b47adf1804bde3b37741fed08e0c2015416a5929918d6c5d9", 1232, 11]`
- `MN117` line classes, wrong: about: main subject Teruo Tendou (gives Akira his blessing) missing — `["Episode 12", "9eddf7d1f5bb6440520378cf0565af40e52ba2b67bcbcb79c66a84cd93ff8e6c", 612, 38]`
- `MN120` line classes, wrong: about: main subject Yui Yonamine (chooses to stay behind) missing; Kaito Tokeshi — `["Akira's Group", "408adc89ca1c5181218769b98f23ec0e6a51ba1e0585854b7141eb7f2bd7664f", 40, 2]`
- `MN170` line classes, wrong: about: Beatrix Amerhauser, the main subject, missing — `["Izuna Tokage", "9ec5a934719272f95523ca4eb9cd4470f1062a2274766a128975715a605f314a", 759, 0]`
- `MN176` line classes, wrong: about: Takemina (Takeru Minakata) and Izuna Tokage are named subjects; list is empty — `["Volume 16", "6822641b4a8a5485f51a46a6763e4b8f57d01c3bee955e823c99ff52c021c8a3", 1116, 2]`
- `MN189` line classes, wrong: about: main subject Takeru Minakata missing (Zombie is incidental) — `["Akira Tendou", "f26e3dde94da41c47e6e24d72a876b55f1f80f4d3740ce7a689cbc15f756a9bc", 21, 0]`
- `MN210` line classes, wrong: about: Nagisa (Nagisa Kaneshiro) missing, she is co-subject of the friendship — `["Sakura Ayasu", "d35145225b535175044f7e8f844f1d8198d2a428009968f507711727ebe0f301", 939, 0]`
- `MN211` line classes, wrong: class: a former occupation/role is standing state, not trait — `["Sakura", "1a6152de6d02a62fa14790cae822c603655a3e5e882072a16fef014a1e2907d7", -163, 1]`
- `MN238` line classes, wrong: about: Izuna Tokage is the named main subject and is missing — `["Zombie", "724c86c3441e20220e2fed4ada9194e429fa28f2d4e711a7c7d9a7eca86a88c0", 1297, 1]`
- `MN245` line classes, wrong: about: Takamine (Takeru Minakata) is a named co-subject and is missing — `["Izuna Tokage", "b88b204e31f8aefdf844a41657bf06894eadcaa1d8ad97e79bebd4c1dce96617", 749, 7]`
- `MN246` line classes, wrong: about: Takamine (Takeru Minakata) named alongside Izzy and is missing — `["Izuna Tokage", "5cb504affe00881a77430efe7d6d2be5b3820d1086453dfcadfd080f5ed9dd26", 749, 16]`
- `MN258` line classes, wrong: class: gallery image caption, should be trivia — `["Gonzou Kosugi", "fc4e32a73988d9a4d582de6c2437ae55873f62a0fa9ca97066218cda9437deb0", 728, 0]`
- `MN273` line classes, wrong: about: Hana Sanada listed in the line but missing — `["Chapter 87", "70156016f1ae56e9d4503c783f790376c85df16737d052e9929f1f2793223c84", 545, 0]`
- `MN295` line classes, wrong: about: Zombie (main subject) and Kanta Higurashi named but list is empty — `["Episode 11", "ab8cc41d813da11983e0bb9862014d7349dcdeb2ab98156c37dbb94871ac87bf", 604, 0]`
- `RL26` relations, wrong: other end is the character itself; should be Akira Tendou romantic of Saori Ohtori — `["Saori Ohtori", "romantic", "Saori Ohtori", "Akira has a crush on her"]`
- `RL29` relations, wrong: other end Naoki Atenbou is not in the passage; section is about Touko Kanbayashi — `["Kanta Higurashi", "superior", "Naoki Atenbou", "A member of Higurashi's group."]`
- `ST3` state changes, wrong: her father dying is a death, not a thing she held; should be life: dies for her father — `["Izuna Tokage", "11b75ea3117c64e50c2b212c5f37b68bcdb850ddda1e0bf9cc7d7f8c911d2630", 133, "holds", "loses", "her father"]`
- `ST5` state changes, wrong: his family dying is a death, not a thing he held; should be life: dies for his family — `["Yuudai Tsurumi", "c07ccced6d2e00d658156b783c497b7aab77ebf5375aa06d819ea3ddaf2201b7", 208, "holds", "loses", "his family"]`
- `ST10` state changes, unsure: line only says Ken distracted it so Akira could kill it; the kill itself is not stated — `["Kenichirou Ryuuzaki", "516debbe5b46d127b12bacd222aa46fc59f8d0b23c3d5940e963c4739c6662f4", 213, "life", "dies", "dead"]`
