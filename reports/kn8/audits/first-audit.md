# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 158 | 22 | 0 | 87.8% |
| events | 300 | 293 | 4 | 3 | 98.7% |
| line classes | 300 | 260 | 40 | 0 | 86.7% |
| relations | 59 | 54 | 3 | 2 | 94.7% |
| told later than it happened | 3 | 3 | 0 | 0 | 100.0% |

## Rows not marked right

- `CL8` claims (model), wrong: missing object: what he acknowledges is named (Leno surpassing Iharu) — `["Chapter 16", "44dcde414bc11b85abc3e42c67bbe870fce1ce0858d2a8959abbcc68a4b9c0bd", "Iharu Furuhashi", "acknowledges", null]`
- `CL19` claims (model), wrong: missing object: line names Kikoru Shinomiya as the one he works with — `["Reno Ichikawa/Relationships", "9f23340c4e119ef7240c9206fc4f53d61d7bbbca792fcf97fbef84089e2d7d5f", "Reno Ichikawa", "decided to work together", null]`
- `CL21` claims (model), wrong: missing object: line names 'his late mentor' (Isao Shinomiya) — `["Gen Narumi/Plot", "8c952d01baf9fbc3f4deff9ac6fe8337a52f33de081dedd1d9cb2a70fd9e9ef8", "Gen Narumi", "thinking about", null]`
- `CL34` claims (model), wrong: missing object: started a family with Hikari Shinomiya — `["Shinomiya Family", "bb5b06acdc1224947907b03da7e6e7623fd349522b6369eebbf762951eab1ea6", "Isao Shinomiya", "started a family together", null]`
- `CL66` claims (model), wrong: missing object: 'them both' = Reno Ichikawa and Iharu Furuhashi — `["Sagamihara Neutralization Operation at Daybreak Arc", "13f6929929f1664839df8b0b7473a3955761547ad9a70db9628873e202afdb21", "the Humanoid Kaiju", "injures", nul`
- `CL74` claims (model), wrong: missing object: watched the Vice-Captain (Soshiro Hoshina) show off his technique — `["Kaiju No. 10", "216eec4ff500af9dd038933909d4da1c0829a88e4aa946a1cb6bb27bb833bcb9", "Kaiju No. 10", "watched with surprised", null]`
- `CL81` claims (model), wrong: wrong one: Kaiju No. 8 here is Kafka Hibino, not the anime page — `["Isao Shinomiya/Plot", "6a521c3101c6a4fad47ee03af10c1cfb3a2ae9ac0797067c5ddca19d9c43edf0", "Kaiju No. 8 (anime)", "found", "Kaiju No. 9"]`
- `CL89` claims (model), wrong: missing object: clashes with Soshiro's tactics and schemes — `["Kaiju No. 10", "fb1e47ea29b435c4d30ce7411bacfb3f0f3f4b6bf1ee0017e12dac9bdc209e21", "No. 10's more direct and brutish fighting style", "clashing with", null]`
- `CL92` claims (model), wrong: object missing: the clause 'he has finally caught up to Haruichi's force' — `["Chapter 11", "5e99a40c2e2f45d4360134b1cd19ec2cf59b1a6048aae13c5cc6e66abfc843c6", "Aoi Kaguragi", "announces", null]`
- `CL101` claims (model), wrong: object missing: enters Kafka Hibino's mouth — `["The Man Who Became a Kaiju Arc", "dcbfa03fac5958e9256a3ae04cf877cbb89fc7393a87116863f84f8ae3281584", "a kaiju", "enters", null]`
- `CL111` claims (model), wrong: 'he' is Leno Ichikawa, named in line 30 — `["Episode 4", "14ad7b08b0a6f02186c0b601624bf524cc51f22afab75c13c80fd86c49aca1dc", "he", "fears", "Kafka is going to transform and reveal his identity and get ki`
- `CL114` claims (model), wrong: Kafka Hibino spared everybody by punching the bomb away, not the bomb — `["Soshiro Hoshina/Plot", "b332a9c240afa4f8fc40bfdfb0dfa5e0371ff9d53b922971b7231959dbe42809", "the bomb", "spared", "everybody at the base"]`
- `CL118` claims (model), wrong: line says he fought 'in order to' beat the Honju; not said he beat it — `["Iharu Furuhashi", "2d7ba0ce52771c9847f48159471949fe4bb65716002876d43e1497a38d0ec1c6", "Leno", "beat", "the Honju"]`
- `CL131` claims (model), wrong: 'they' are the examinees incl. Kikoru Shinomiya; name them — `["Kikoru Shinomiya/Plot", "84e8a254ef93fe6ef173ca7b923e0f6b7044c59beccf6d52aa144ed03c7a6da3", "they", "were given", "Defense Force suits"]`
- `CL143` claims (model), wrong: object is the anime page; should be Kaiju No. 8 / Kafka Hibino — `["Kaiju/Known Species & Types", "26d497d376b18c11a6eef662400bc93ba055dcc613a1d8ba947ecb0b97ed233b", "the whole Third Wave", "slow down", "Kaiju No. 8 (anime)"]`
- `CL146` claims (model), wrong: garbled: Kikoru showed gratitude to Kafka Hibino for saving her; object 'her' wrong — `["Kikoru Shinomiya/Relationships", "b766bb442e91b9623618e5e5d9c585ac507b2362cbaa9dc73cc7fbf9c34209f3", "Kikoru Shinomiya", "showed gratitude for saving", "her"]`
- `CL147` claims (model), wrong: object missing: prevented Keiji Itami (from sending reinforcements) — `["Kikoru Shinomiya/Plot", "ab65c794b77ec48db9015a286484af6434ce6b06c43c9cc8096bcb1a4ba04328", "Kikoru Shinomiya", "prevented", null]`
- `CL152` claims (model), wrong: predicate cut: shocked to find out Kafka was Mina's childhood friend — `["Iharu Furuhashi/Relationships", "f7bb893ed0874fb12b0a640dd15d9f5b9f9d7e3bf7b564a2aa44932fafe51946", "Iharu Furuhashi", "was shocked to find out that", "Kafka `
- `CL157` claims (model), wrong: object missing: refused a call from Leno — `["Kafka Hibino/Plot", "7efc3e43ff99ea86f5feef065d8a0daf3fb22e9a249b0d253249651ae350ad51", "Kafka Hibino", "mistakenly refused", null]`
- `CL160` claims (model), wrong: wrong subject: Leno considers Kafka lucky — `["Chapter 9", "f54e822b7a9f71fdbad38acd749c0e1111b46030a42346730dc94243e385f970", "Kikoru Shinomiya", "considers", null]`
- `CL161` claims (model), wrong: wrong subject: Mina Ashiro shocks the two (Kafka, Leno) — `["Chapter 9", "a8f0a826e36e6be7c944e98e93fe7948f813a9686a6bd9374c1af696d5821b27", "Kikoru Shinomiya", "shocks", null]`
- `CL178` claims (model), wrong: subject is the anime page; should be Kafka Hibino / Kaiju No. 8 — `["The Daikaiju of the Meireki Era", "7d9b4cbf396edeffdc482879ca2e43b902bd095e2ed4edff7264d3570db73e4a", "Kaiju No. 8 (anime)", "delivers a devastating barrage o`
- `EV74` events, wrong: passage says Kaiju No. 14 appeared in Tachikawa (the city), not Tachikawa Base; object should be Tachikawa — `["Mina Ashiro/Plot", "Kaiju No. 14", "arrived", "Tachikawa Base", "Kaiju No. 14 appeared in Tachikawa"]`
- `EV116` events, unsure: passage never names the Humanoid Kaiju as Kaiju No. 9; object should be 'the Humanoid Kaiju' unless the alias is declared — `["Chapter 17", "Kafka Hibino", "fought", "Kaiju No. 9", "beheading him with a punch"]`
- `EV192` events, wrong: a kendo sparring match in training is no fight; no row — `["Chapter 1 (B-Side)", "Soshiro Hoshina", "fought", "Aoi Kaguragi", "Soshiro accepts, sparring"]`
- `EV193` events, wrong: a training kendo match (spar) is no fight; no row — `["Chapter 1 (B-Side)", "Soshiro Hoshina", "fought", "Kafka Hibino", "ask Soshiro Hoshina for a match, as he accepts, he wins without a singular sweat"]`
- `EV196` events, wrong: childhood sparring is no fight; no row — `["Soichiro Hoshina", "Soichiro Hoshina", "fought", "Soshiro Hoshina", "mocking of Soshiro when he sparred with him"]`
- `EV212` events, unsure: 'scuffled with Isao' as a teenager reads as training/sparring (outmatched in all forms of combat); passage does not settle a real fight — `["Chapter 87", "Gen Narumi", "fought", "Isao Shinomiya", "he scuffled with Isao"]`
- `EV300` events, unsure: 'saved from the latter' literally says saved from Kikoru; likely means by Kikoru but wording is ambiguous — `["Rin Shinonome", "Kikoru Shinomiya", "saved", "Rin Shinonome", "Rin was twice saved from the latter due to her distraction"]`
- `MN4` line classes, wrong: about: main subject Lacerta Fratris missing — `["Kaiju/Known Species & Types", "3f14e5790d9ac16546ae71c001d2cee93259dc8ccdb372b51b4da561c18de434", 1554, 1]`
- `MN6` line classes, wrong: class: line recounts Kafka becoming a kaiju; event, not trivia — `["Volume 1", "6e4f063947b09fda709ebec7f4fcb22ecef8ff7bf9bd977bcc2c870baf3d37ee", 2151, 5]`
- `MN9` line classes, wrong: class: narrated scene (shows regret, questions his life); event, not trait — `["The Man Who Became a Kaiju Arc", "457e019ce74351e407aa3201669972e315ba3661ffebd4d530291e2366f577d4", 2084, 13]`
- `MN14` line classes, wrong: about: 'Kaiju No. 8 (anime)' is the anime page; should be Kaiju No. 8 / Kafka Hibino — `["Reno Ichikawa/Relationships", "cc048b3a0fdff4d8ee416ceee107e899f207617ed302e65f25628fc1ee54cb89", 1838, 3]`
- `MN18` line classes, wrong: class: narrative step (Kafka objects, has no choice); event, not standing state — `["Chapter 1", "785552bcf81e42a24114a353d03a21393153d9c42652fd39d7b9c7a24dcbb747", 137, 3]`
- `MN29` line classes, wrong: about: main subjects Mixogastero and Phaneroplus missing — `["Kaiju/Known Species & Types", "a83efe2eea7011de99ba804485a17aa10c8605e141d9038f7154525d24f67ab7", 1530, 4]`
- `MN35` line classes, wrong: about: 'Kaiju No. 8 (anime)' is the anime page; should be Kaiju No. 8 (Kafka's form) — `["Gen Narumi/Relationships", "471884a12d147af3c58cfb5681f5aa39ca94609cc6d2138ea26d4961fec7c771", 1037, 1]`
- `MN41` line classes, wrong: about: caption names Platoon Leader Tachibana (Kota Tachibana), missing — `["Defense Force", "0ab2b18fd916191674523be45e2ac48f79b2460f19e1ea6ad9336ad234232f70", 754, 6]`
- `MN52` line classes, wrong: about: caption names Leno (Reno Ichikawa) alongside Kaiju No. 8, missing — `["Volume 2", "f8241b833561a017a689034ea8ee69bbb5b4f4257a46f5247d62b8a1cea20f18", 2187, 1]`
- `MN60` line classes, wrong: about: caption's subject Primigenius missing — `["Kaiju/Known Species & Types", "70e77837dc1df7e4ac07101d9a3ca7dfecd3a5a93ef79ff76bee45549f3f93d4", 1525, 0]`
- `MN61` line classes, wrong: about: caption's subject Primigenius (Yoju) missing — `["Kaiju/Known Species & Types", "461e9d292186f76c9b62200fab5cf038d3129ee9fd11969015a31031fca62ff4", 1525, 2]`
- `MN102` line classes, wrong: about: 'Kaiju No. 8 (anime)' is the anime page, not meant; the kaiju form/inner kaiju of Kafka is meant — `["Kafka Hibino/Plot", "941f7efd58af2f1808808e7efd1d89c5272a8ebb37e1fe849da8a97ac5cde2bd", 1266, 7]`
- `MN116` line classes, wrong: about: 'Kaiju No. 8 (anime)' not meant; Kaiju No. 8 here is Kafka's kaiju form — `["Chapter 9", "73d948cbe6646c5a87cdb4abec132ccec2ff6290b57a813c6d648d690c9be0f0", 687, 4]`
- `MN119` line classes, wrong: about: 'Kaiju No. 8 (anime)' not meant; Kaiju No. 8 = Kafka — `["Kaiju No. 6", "0fb03f9ef550293a0584be5328f17c8de1dbef9ba40ce114b5a9682c9472feb6", 1397, 0]`
- `MN120` line classes, wrong: about: subject is the Humanoid Kaiju (Kaiju No. 9), missing; 'Kaiju No. 8 (anime)' not meant — `["Chapter 19", "0511d640d4bacb284529f2779b129f9b77bab32fa15a1b7ab5bfa5e91bda9740", 323, 2]`
- `MN122` line classes, wrong: about: Reno/Leno Ichikawa, a named main subject, is missing — `["Chapter 6", "3d6fb5641a86b30a4ef4d2eb5f74fbca62df0c56b703ba5016f9176e3f821d3e", 535, 4]`
- `MN134` line classes, wrong: class: quoted line of dialogue in the lead, should be trivia — `["Mina Ashiro", "1167820c2190ea6752c7dfc5dcc16a5d9a98e8f7ec26d299ddb51c671e3751a0", -255, 2]`
- `MN138` line classes, wrong: class: a volume caption ('Color page: ...'), should be trivia; also 'Kaiju No. 8 (anime)' not meant — `["Volume 13", "b53a7a4bcd621ca9d851391801d6453a5db132748d3d53add40f10531b4a8e3c", 2171, 1]`
- `MN141` line classes, wrong: about: Reno/Leno Ichikawa, a named co-subject, is missing — `["Chapter 7", "8564752169c2e0c3d7093bc2b0cc2ead6f054e7f87ec701264f4c3bab8afda5a", 585, 0]`
- `MN148` line classes, wrong: about: Leno is the line's grammatical subject and is missing — `["Episode 4", "f54e822b7a9f71fdbad38acd749c0e1111b46030a42346730dc94243e385f970", 936, 50]`
- `MN157` line classes, wrong: about: Kafka Hibino not in the line (the two rookies are Leno and Iharu); Reno missing — `["Chapter 16", "b057f566b0866429fee485089d15cf364cf4dcd263b9809fb8cd7e2d12245971", 307, 20]`
- `MN162` line classes, wrong: class: quoted dialogue in the lead, should be trivia — `["Isao Shinomiya", "10342d0820acf72f7fa321c000f7b5dfc367d3fd2af4b42f185dd170334c7c48", -206, 2]`
- `MN165` line classes, wrong: class: quoted dialogue in the lead, should be trivia — `["Gen Narumi", "f5af37de8409290414527fa67236500a791a12e585635e035461c57f5785ebd9", -194, 7]`
- `MN166` line classes, wrong: class: an ability ('is able to effortlessly push'), should be trait — `["Kaiju No. 10", "d8e652c14bb42cc0f411a8e14dfe561503ef894d476edd40b4ebe4bbabe32a81", 1307, 7]`
- `MN171` line classes, wrong: about: 'Kaiju No. 8 (anime)' not meant; Kaiju No. 8 = Kafka — `["Kaiju No. 9/Plot", "fb959c3afe4d1cc7a93cbaef4d66ce485c3f5967322efe63b689095a343ea0bc", 1480, 8]`
- `MN180` line classes, wrong: about: 'Kaiju No. 8 (anime)' not meant; it is Kafka's transformation — `["Chapter 1", "88e1c3657b103b3dcbc6438bbb9fbf05b5d44f5cb05930357c095e5df16cfe78", 138, 7]`
- `MN183` line classes, wrong: class: quoted dialogue in the lead, should be trivia — `["Rin Shinonome", "79253a7b5eba3d05722f9b4d1ff80d02c3409f0e1699a67235d01afea47b1b4d", -269, 4]`
- `MN185` line classes, wrong: about: Leno (Reno Ichikawa), named in the caption, is missing — `["Volume 6", "8024e76ca9e9e42bb2f245334a5023ed16e01f10d2c54085897671e20ed75a1c", 2203, 0]`
- `MN190` line classes, wrong: about: 'Kaiju No. 8 (anime)' not meant; Kaiju No. 8 = Kafka — `["Mina Ashiro/Relationships", "23c5806bbed3070b5b0552a0964a35e37ab209ede95703b7b70b8d575343fb01", 1756, 3]`
- `MN230` line classes, wrong: about: missing the line's subject Konomi Okonogi (and Reno Ichikawa) — `["Chapter 9", "15eb631db1ab92c8ea541d28ee3577352ecbb9743d6c1063635b41e22aaf22f3", 688, 0]`
- `MN231` line classes, wrong: class: a teaser question ('What will happen to him?') is not an event; trivia — `["Volume 4", "5ac43e4fef7fe218ff4945bedd855a0a5858083907de1dab8376da1bd10b65f4", 2193, 3]`
- `MN232` line classes, wrong: about: 'Kaiju No. 8 (anime)' is wrong; the line means the kaiju No. 8 (Kafka), not the anime — `["Kaiju No. 9/Plot", "715b087b2a01b798339e606543c1440a26fef5043819b3b436af638edef2aaa8", 1482, 1]`
- `MN240` line classes, wrong: about: 'Kaiju No. 8 (anime)' is wrong; the fight is against Kaiju No. 8 (Kafka) — `["Kafka Hibino/Plot", "250baabc430bc512f898fe441e83faea6f1a68218a2139b322331375cb0e91cc", 1265, 2]`
- `MN245` line classes, wrong: class: a quoted line of dialogue; trivia — `["Kaiju No. 9", "63701b6c33cfeb456e7526751bc974fd9a3a6ae89cc417a76e3829e8971340d2", -237, 0]`
- `MN246` line classes, wrong: class: a quoted line of dialogue, trivia; about: 'Kaiju No. 8 (anime)' should be Kaiju No. 8 (Kafka) — `["Kaiju No. 9", "43f97e0b0f1341b30f6dca3d0283e5e5395279b78349ee140b9987294e19d09b", -237, 1]`
- `MN247` line classes, wrong: class: states No. 9's ultimate goal and ongoing habit; standing state — `["Kaiju No. 9", "e1f5310fb95f2efa50ac33d90541217522f162b5f1aca06039506d8787808bfa", -237, 4]`
- `MN280` line classes, wrong: class: Ichitaka reflecting is a plot event, not a trait — `["Ichitaka Mitsuike", "a99ca03040f5c84461922685de3af5becfae2685cb881797509f71784a0ad267", 1117, 2]`
- `MN281` line classes, wrong: about: missing co-subject Reno Ichikawa (Leno) — `["Iharu Furuhashi", "58177f8e864625005420e2bdb44e5be13104de0bbfc29d0656a9ae23e4c96045", 1132, 0]`
- `MN284` line classes, wrong: about: missing co-subject Reno Ichikawa (Leno), named beside Iharu — `["Volume 2", "89af7b7e82fc3e9fae5c3cdfd88588e8b5baca5b1a2e9168c7c0f63faf8afc2d", 2185, 2]`
- `MN287` line classes, wrong: class: a real-world fact about a video game, not the story; trivia — `["Fortnite", "d1c2e9f921a23c05b9832df229a58cf9fd5937a54440d32f989e761171ffcc04", -192, 2]`
- `RL4` relations, wrong: 'personal cadet' states command (subordinate of Soshiro), not teaching; the teaching is line 7, not this sentence — `["Kafka Hibino", "student", "Soshiro Hoshina", "By having Kafka enter the Defense Force as his personal cadet"]`
- `RL9` relations, unsure: Bakko is Mina's pet; owner/pet is not command or employment, though line 3 says he follows her orders — `["Mina Ashiro", "superior", "Bakko", "Bakko is Mina's pet tiger and her feline companion"]`
- `RL35` relations, unsure: 'sees Iharu like most of his comrades' is too vague to state an alliance — `["Aoi Kaguragi", "ally", "Iharu Furuhashi", "Aoi sees Iharu like he does most of his comrades."]`
- `RL39` relations, wrong: one battle where Soshiro tried to eliminate No. 8; a single event, not a standing enmity — `["Soshiro Hoshina", "enemy", "Kafka Hibino", "Soshiro treated him as any other Kaiju and attempted to eliminated Kafka in their first battle"]`
- `RL49` relations, wrong: No. 9 deciding to kill Iharu in one fight; single event, not a standing enmity — `["Kaiju No. 9", "enemy", "Iharu Furuhashi", "No. 9 looked down on Iharu's efforts to save Leno, seeing the former as useless even as a collected corpse, thus de`
