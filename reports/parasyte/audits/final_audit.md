# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 169 | 11 | 0 | 93.9% |
| claims (reader) | 120 | 110 | 9 | 1 | 92.4% |
| events | 300 | 275 | 25 | 0 | 91.7% |
| line classes | 300 | 278 | 22 | 0 | 92.7% |
| relations | 2 | 2 | 0 | 0 | 100.0% |
| state changes | 115 | 113 | 2 | 0 | 98.3% |

## Rows not marked right

- `CL7` claims (model), wrong: object missing; he turns the corner — `["Chapter 35", "5d194202897bee3bba2882a340fce2c16e3ef74d8d3641ad41ef18d20f01dad8", "Shinichi Izumi", "does", null]`
- `CL33` claims (model), wrong: Line says her daughter (Shōko Fujii) was killed, not Yumi Kuramori. — `["Sandbox/Kuramori Family", "c0345f96c36c4ac72585e139dd2263f1765a69237e330c751ae42a94c362aad9", "Yumi Kuramori", "are killed by", "Kusano"]`
- `CL49` claims (reader), wrong: Predicate cut: the punch makes him begin to leave; object/complement missing. — `["Chapter 10", "4c2049edc63ca40b9b76ad6437214ea7c3125866ecfc8b579226536bdf6e4bf7", "which", "makes", "Shinichi Izumi"]`
- `CL54` claims (reader), wrong: Line says his hand thinks, not Shinichi. — `["Chapter 1", "6314caf8acdf1fc446310087de43233c252b999b7647332a23bd6439bd4ff160", "Shinichi Izumi", "thinks to itself", null]`
- `CL58` claims (reader), wrong: Subject/object swapped: line says 'it takes Tamura's sacrifice...'; subject should be the situation ('it'), object 'Tamura's sacrifice while mimicking her face' — `["Shinichi Izumi", "29beb3cde626f2e8bac675484e509be0021b33d3ef78d0edc7e76fa9fa391b10", "Tamura's sacrifice while mimicking her face", "takes", "Tamura's sacrifi`
- `CL75` claims (model), wrong: subject should be the young girl, not A — `["The Royal Prince", "60798d4ab2a77417db71624ac824cf12ce97f2904c3b6809d5ea4721322d58c9", "A", "notes", "that the situation reminds her of a prince saving a prin`
- `CL105` claims (model), wrong: Subject should be Katsumata (with Yamagishi), not Hirama — `["Katsumata", "3be0d7c27f7ecef56379db22ff2c1971efc06ae86f0b530da2418fcf051db6a6", "Hirama", "are discussing", "how to deal with the parasites"]`
- `CL120` claims (model), wrong: Line only says the man was shot/killed; it does not say Yamagishi killed him. — `["Yamagishi", "07827509cc836c2864bcb2ddb5ddd179ced50add41e1210fc2b20dd46ed5f390", "Yamagishi", "killing", "a man"]`
- `CL171` claims (model), wrong: Missing object: Uragami reveals that Shinichi has a parasite mixed in him — `["Chapter 64", "c792820b74f49bc9fd9b4b6e9c0d76b16852643798cc1a022ed4df50ee86fc2d", "Uragami", "revealing", null]`
- `CL197` claims (reader), wrong: Subject is the parasite woman (Reiko Tamura), not Nobuko Izumi — `["Chapter 11", "fa52e0694e325ff9ea1b495bbb70789c3ff299706bc33584596fe614b9194e72", "Nobuko Izumi (Parasite)", "decides to switch", "bodies"]`
- `CL202` claims (reader), unsure: Line says only 'her boss' instructed her; passage never names the boss, so Hirokawa is not settled. — `["Nakai", "9954f7303b5f85b33948f8fa71c751026bde7ac4641fc1a419a056aadb312720", "Takeshi Hirokawa", "instructed", "Nakai"]`
- `CL207` claims (reader), wrong: She apologizes to Won-seok, not Kang-woo — `["Episode 6 (Parasyte: The Grey)", "4242d87329777a2c9f3a22a1ee4e0fb44601a35bdbd65afd479120fd2a220633", "Seol Kyung-hee", "apologizes to", "Kang-woo"]`
- `CL209` claims (reader), wrong: Object is the police's own chief, not Takizawa (head of Public Safety) — `["Chapter 24", "e992b00f1e80a1630ba06f26accac8b0747c4f035ca85a84490a4507672d2f80", "the police", "report", "Takizawa's chief"]`
- `CL223` claims (model), wrong: Object cut; should be the clause about them returning and finding the squad slaughtered. — `["Sandbox/Police Force", "cb41367ba8f05ae62baefd2491a030b9e41bec64f51f817fea645d95cb32e7d2", "Katsumata", "is shocked when", null]`
- `CL242` claims (reader), wrong: Subject is only a pointing word; line 1 names them: the military. — `["Chapter 52", "263e3b00c2556b037cc6cf28b8f4c9ae96c2c760c8e52d3de400967bab65aaaa", "They", "begin evacuating", "all the people inside the building"]`
- `CL246` claims (model), wrong: recalls her brother, not Hideo — `["Chapter 22", "de11087a8a1201669e913bb8ddd677caa6337b89fc1646185f828e904f49a4d9", "Yuko Tachikawa", "uneasily recalls", "Hideo Shimada"]`
- `CL265` claims (reader), wrong: line says Abe is caught and killed by him (Miki), not Reiko Tamura — `["Reiko Tamura", "5424d47be6a5493acc088d1951839336728f3cffd9eefff29b84e4660ef67b24", "Abe", "is then caught and killed by", "Reiko Tamura"]`
- `CL267` claims (model), wrong: subject should be the parasite (Jaw), not he — `["Migi", "14e790ab19af8a697084bf1c86774d143e41714aa3a19be70300aad60765dea1", "he", "offers to let Migi migrate over to", "his arm"]`
- `CL280` claims (model), wrong: "They" is a bare pointing word; line 26-27 make it Yamagishi's soldiers who balk. — `["Chapter 54", "511352b7843c16b86ab7f313f192cc601b178ed97d563e9ec674f345fa0dc9d7", "They", "balk", null]`
- `CL288` claims (model), wrong: Missing object: Migi retaliates against B (slices him in three); object should be B. — `["B", "fc3663c45d0d4aa3018aa50c6afe65b6ac16218dc45e92268f52122f3a62e7d7", "Migi", "immediately retailates", null]`
- `CL296` claims (reader), wrong: Subject should be the unnamed woman, not Nobuko Izumi — `["Episode 1", "c750627b4cfe7f4c88badecad50e1e9c763ba1149f75fff502948673df98f5bd", "Nobuko Izumi", "watches in shock", null]`
- `EV15` events, wrong: betrayed is not in the fixed verb list; no listed event is stated — `["Katsumata", "Uragami", "betrayed", "Katsumata", "Uragami turned on him"]`
- `EV19` events, wrong: going to meet is not met; no coming together stated — `["Reiko Tamura", "Shirou Kuramori", "met", "Reiko Tamura", "When he goes to meet her"]`
- `EV23` events, wrong: quote states defeated, not fought — `["Episode 16", "Migi", "fought", "Miki", "Shinichi & Migi manage to defeat Miki"]`
- `EV24` events, wrong: quote states defeated, not fought — `["Episode 16", "Shinichi Izumi", "fought", "Miki", "Shinichi & Migi manage to defeat Miki"]`
- `EV25` events, wrong: outclasses states defeated, not fought — `["Episode 16", "Gotou", "fought", "Shinichi Izumi", "outclasses Shinichi"]`
- `EV30` events, wrong: doer is Reiko's attached portion, not Reiko Tamura — `["Kusano", "Reiko Tamura", "fought", "Kusano", "his body is slashed into three pieces by the body attached portion of Reiko"]`
- `EV58` events, wrong: attack by unnamed group; Kamijou only leader — `["Mitsuo", "Kamijou", "fought", "Mitsuo", "Mitsuo, along with his friends, are attacked by a group of high school students, lead by Kamijou"]`
- `EV67` events, wrong: Sentence states attack methods ineffective, not an attack by Uragami on Gotou — `["Chapter 55", "Uragami", "fought", "Gotou", "When they run into Gotou, their attack methods are left ineffective"]`
- `EV96` events, wrong: interview alone does not state coming together — `["Sandbox/Police Force", "Kubo", "met", "Shirou Kuramori", "the man who initially interviewed Kuramori"]`
- `EV99` events, wrong: must stop is necessity, not stated rescue — `["Chapter 21", "Shinichi Izumi", "saved", "Mitsuo", "he must stop him from killing Mitsuo"]`
- `EV103` events, wrong: goes to meet is intent/travel; no meeting stated — `["Reiko Tamura's child", "Reiko Tamura", "met", "Shinichi Izumi", "When Reiko goes to meet Shinichi"]`
- `EV104` events, wrong: going to chat is not met; no coming together stated — `["Chapter 33", "Shinichi Izumi", "met", "Satomi Murano", "Shinichi is pushed to go chat with Satomi"]`
- `EV112` events, wrong: Quote's sentence states only the attack (slicing in three), no death; next line says B dies with no doer. Should be Migi fought B. — `["B", "Migi", "killed", "B", "slices him in three"]`
- `EV122` events, wrong: interviewing alone is not met; no coming together stated — `["Kubo", "Kubo", "met", "Shirou Kuramori", "Kubo is first seen interviewing Kuramori"]`
- `EV130` events, wrong: no meeting stated; police only bring Shinichi into the room — `["Uragami", "Shinichi Izumi", "met", "Uragami", "the police bring Shinichi into the interrogation room"]`
- `EV151` events, wrong: Quote's sentence only frames a future meeting; the meeting is stated at line 9 ("where Shinichi and Migi have been awaiting her") — `["Southeast University", "Reiko Tamura", "met", "Shinichi Izumi", "Before they meet up"]`
- `EV208` events, wrong: crossing paths without contact is not met — `["Chapter 18", "Shinichi Izumi", "met", "Satomi Murano", "Shinichi and Satomi cross paths"]`
- `EV225` events, wrong: subject should be the parasite in Nobuko's body, not Nobuko — `["Episode 6", "Nobuko Izumi", "fought", "Shinichi Izumi", "Nobuko's possessed body pierced her son through the heart"]`
- `EV263` events, wrong: object should be Hikawa, not Reiko Tamura — `["Chapter 45", "Kusano", "killed", "Reiko Tamura", "He kills her by cutting her into pieces"]`
- `EV268` events, wrong: discover/finding is not met; no contact stated — `["Shirou Kuramori", "Shirou Kuramori", "met", "Migi", "manages to discover Migi"]`
- `EV271` events, wrong: reverse duplicate; only Gotou fought Migi — `["Chapter 41", "Migi", "fought", "Gotou", "Gotou easily catches up and begins to battle with Migi, catching the attention of the driver who assumes he and Shini`
- `EV277` events, wrong: cutting off head/explosion is not stated death; Gotou recovers later; should be fought — `["Chapter 62", "Migi", "killed", "Gotou", "Migi then cuts off Gotou's head as he charges"]`
- `EV283` events, wrong: she denies the killing; no stated death caused by her — `["Chapter 48", "Reiko Tamura", "killed", "Shirou Kuramori", "questioning Reiko about her killing Kuramori"]`
- `EV291` events, wrong: Yuko only defends; no attack by her stated — `["Hideo Shimada's Rampage", "Yuko Tachikawa", "fought", "Hideo Shimada", "defends herself from his attack with a jar of caustic liquid"]`
- `EV298` events, wrong: approach to someone already present; no meeting stated — `["Sandbox/Hirokawa's Organization", "Reiko Tamura", "met", "Kusano", "Reiko's approach and subsequent attack on Kusano"]`
- `MN6` line classes, wrong: about: son Minoru Fujii, named in the line, is missing — `["Sandbox/Fujii Family", "b87e58d4815f518faee4e80eb9de8c35de4023e4b04f2496127a430468eb3497", 1011, 10]`
- `MN9` line classes, wrong: about missing: Shinobu and Hinako — `["Secret Library", "682c374cb7313fd15142073f74a9825d789a384fc87f8bde9735342adfa3d774", 1155, 9]`
- `MN10` line classes, wrong: about missing: Hinako — `["Secret Library", "5b6973755a5e3f1990c74b39510af8b88087094e4d2a860ff23b39113f41cde2", 1155, 18]`
- `MN11` line classes, wrong: about missing: Hinako — `["Secret Library", "5f38229f22a924bf5539399f9378407a54a0b22d6f64d9cfd2fbdf5d89f28766", 1155, 20]`
- `MN14` line classes, wrong: about wrong: line's main subject, Yamazaki's senpai, is named but not listed — `["The Royal Prince", "c9c6bb3738cc8b9ff0ae59fa4dd483083b6cb29a0a3cf52f585ccdac08fc06be", 1231, 52]`
- `MN31` line classes, wrong: about: main subject is the x-ray scanners, not parasites — `["Chapter 52", "27dfe6571e89e5941f32fcbb8ae18d0fa7e4b780e0306357c6ce165c09f701a3", 235, 9]`
- `MN42` line classes, wrong: about missing Kang Won-seok (Kang-woo), the line's main subject — `["Episode 4 (Parasyte: The Grey)", "989b615c4bdbb695da03385c8c2d7cb710feb676051acafbdfad5891035f1146", 453, 63]`
- `MN45` line classes, wrong: about wrong: line names Belly as main subject; about should include Belly — `["First Contact", "da8e7894f7c1e9d29403248b0cd125cbf535b8c1eb40bb5c8986750a075d26fb", 519, 1]`
- `MN62` line classes, wrong: about wrong: Airi is the line's named main subject but is missing from the list; class (trait) is fine. — `["The God of Never Never", "55740b918ef6b97fed38b042bea5c2cf884eb35832c9af72a15f22eaa3f2fa7b", 1227, 0]`
- `MN94` line classes, wrong: about missing main subject: his wife (Nobuko Izumi) — `["Chapter 1", "9158d10dff1711670bc1548ea162c718c8f28296b04201bf285a755f04c2affa", 42, 32]`
- `MN103` line classes, wrong: class: line states a rule/condition, not an event; should be standing state — `["Episode 1 (Parasyte: The Grey)", "50998452fc6382a57b051ceabb10735f14c5beab08b0642dc835d1d16c33550d", 329, 88]`
- `MN113` line classes, wrong: about: Kang Won-seok is the line's main subject but missing — `["Episode 5 (Parasyte: The Grey)", "98cffd417fd98ca46990f8207f49f2fab02df6a7aec95e5873e565eb40fc4def", 470, 21]`
- `MN114` line classes, wrong: about: Kang Won-seok is a main subject but missing — `["Episode 5 (Parasyte: The Grey)", "599911478e2a61b3b1bc28e9422fde229edfc617e4f449b741cb8321898a2520", 470, 30]`
- `MN151` line classes, wrong: about: line's main subject is the parasite who took his mother's body (Reiko Tamura), missing from list — `["Shinichi Izumi", "1530fb742b36451f70d3e33a6d56871786986d6bac3ef31634222d2cb0a06703", 1192, 8]`
- `MN194` line classes, wrong: about: line's subject is the military-looking people arriving; parasites only via 'them' — `["Episode 1 (Parasyte: The Grey)", "7c2992936f2628c11df3c841879db133e124e350a5afe899b9b20a33eb9e568f", 329, 31]`
- `MN211` line classes, wrong: about: West High is not in or meant by line 1 — `["Kazuki Nagai", "f3e5998a4dd88d57cb977600ae4e845bddfebf954f92fb47e061f2c353e6721b", 658, 0]`
- `MN232` line classes, wrong: about wrong: line's subject is Shinichi's parents; Nobuko Izumi missing from list — `["Nobuko Izumi", "2cb92f187dba6e15dc7357ae597703371e996cb5fff4bfe1c903aa773c6e3915", 862, 13]`
- `MN237` line classes, wrong: about wrong: line's parasite is Jaw, not Nobuko; include Jaw (plus Migi, Shinichi) — `["Chapter 12", "73e9c998a2907d08858e42f3b6b4a12b06eb73423ae1e709c71c44b115e1f243", 54, 18]`
- `MN243` line classes, wrong: about: main subject Mangnani (and Cheoli underboss) named in line but omitted — `["Episode 4 (Parasyte: The Grey)", "b90b29a9f3f037622cf32954b2ae4e2760ed61dd111f20beb2780355f4c0dd2f", 453, 28]`
- `MN248` line classes, wrong: about wrong: 'her mother' is Saki's mother, not Nobuko Izumi (Shinichi's mother), who is not in the line — `["Saki", "5aaf09203914bbaa9843125e2964cee41bfa61a5735ca772377a325ac080125a", 982, 0]`
- `MN252` line classes, wrong: about wrong: A is not in or meant by line 15; subjects are the unnamed woman and the male parasite. — `["Chapter 26", "69bd1697ad0da8c874fafd19027e87e437189cbb711d4e5e1a1d962f1db32e5e", 115, 14]`
- `MN300` line classes, wrong: about: main subjects military/Parasite missing — `["Episode 20", "c4eba41a6136929470c440bb73a110319ef480cba036ae5d3c26c6eabf17226a", 413, 0]`
- `ST24` state changes, wrong: The line says the word/term "Parasite" became popular, not that the parasite Jaw became a term. — `["Jaw", "9162f409308feb79e164e47e4d57fd4a0ddd36296ffe876ebdc39028732e2f31", 134, "form", "becomes", "a popular term for the monsters in general"]`
- `ST112` state changes, wrong: Line 2's 'is killed and/or eaten' refers to Shōko (confirmed by line 3), not her father Kazuyuki. — `["Shōko Fujii", "9a4e6e257d7b06644d2db04a1832c3a41cc8260d23bbd8bf79318bdb64c0d1ba", 146, "life", "dies", "dead"]`
