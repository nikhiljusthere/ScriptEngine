# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 163 | 17 | 0 | 90.6% |
| claims (reader) | 120 | 109 | 11 | 0 | 90.8% |
| events | 300 | 298 | 0 | 2 | 100.0% |
| line classes | 300 | 266 | 33 | 1 | 89.0% |
| relations | 59 | 55 | 4 | 0 | 93.2% |
| state changes | 105 | 102 | 3 | 0 | 97.1% |
| told later than it happened | 3 | 3 | 0 | 0 | 100.0% |

## Rows not marked right

- `CL5` claims (reader), wrong: Kaiju No. 8 here is Kafka Hibino, not the anime page — `["The Daikaiju of the Meireki Era", "442a2172df2882db5e7791de1500b4dc142802b52c2d64f8dd2b1b89f78f8d3d", "Kaiju No. 8 (anime)", "noticed", "a mass of Kaiju comin`
- `CL6` claims (model), wrong: subject's object is Kafka Hibino not the anime page; predicate cut (leaving him apparently dead) — `["The Daikaiju of the Meireki Era", "1b310d988eee4f042697eb068aac0294a5689bca83350151cb01b04fb7847180", "The Daikaiju of the Meireki Era", "leaving", "Kaiju No.`
- `CL8` claims (model), wrong: object should be Kafka Hibino, not the anime page — `["The Daikaiju of the Meireki Era", "eacc9d4df294a710067b4013fb98f879c9c3365d4fe7d15e617614ff95c49488", "The Daikaiju of the Meireki Era", "completely outmatche`
- `CL19` claims (model), wrong: predicate cut: considers Soshiro lucky — `["Chapter 26", "779782be92d58063a285de13e229cdac5614ce54f43ad8e87b48441c9e743beb", "Kaiju No. 10", "considers", "Soshiro Hoshina"]`
- `CL24` claims (reader), wrong: 'he is correct' is Kafka Hibino, not Soshiro — `["Chapter 28", "aacb65a190536f9b671295b5e1ed12983aeb5f64e363c128539dde86aafa7f94", "Soshiro Hoshina", "is correct", null]`
- `CL25` claims (reader), wrong: 'its limit' is the suit's limit, not Soshiro's — `["Chapter 28", "e7d7fad17edce801585fe5f05ba5a2f8ba625247da1c1d041d1e2318916652e9", "Soshiro's suit", "reaches", "Soshiro Hoshina's limit"]`
- `CL31` claims (model), wrong: 'the two' are Leno Ichikawa and Iharu Furuhashi; subject is the Humanoid kaiju — `["Chapter 16", "a73e310314906ffbcb4b47db7dfe4b7915e6750dd6f2cd058a6608644330ddc1", "the kaiju", "tells", "the two"]`
- `CL39` claims (reader), wrong: they attended Isao's funeral, not Isao — `["Juzo Nogizaka", "51fa1441937cac630f4ace174d99ec5ccfeed5755a56c525c62e65a82e90aab8", "First Division", "attended", "Isao Shinomiya"]`
- `CL63` claims (model), wrong: 'he' is Soshiro's father, not Soichiro — `["Soshiro's father", "3fd7af2b97f283f46c6175adf206e595904201daa8acc566744774dfcf9df59c", "Soichiro Hoshina", "managed to slay", "numerous Kaiju"]`
- `CL83` claims (reader), wrong: 'One' is one of the Lacerta Fratris — `["Kaiju/Known Species & Types", "56e72b2f6c100ced572dac098e5dbd24879b8b97c31245a5d2fa67aa3622de89", "One", "prepared to devour", "Chieko Tokuda"]`
- `CL120` claims (model), wrong: 'the kaiju' is a pointing phrase; line 5 names it: Kaiju No. 10 — `["Raid on Tachikawa Base Arc", "dad3ba2e53273e96a5836c1e61290645cc80f95d6b5d44089405c7c0a62190ee", "Mina Ashiro", "is able to shoot", "the kaiju"]`
- `CL127` claims (model), wrong: object cut: Isao stated that No. 9 operates like a virus, not 'stated Kaiju No. 9' — `["Isao Shinomiya/Plot", "482325a4145f6128aac8ed54edabf84a5269d15e01d50d987eedd9627506d269", "Isao Shinomiya", "stated", "Kaiju No. 9"]`
- `CL130` claims (model), wrong: object should be Isao Shinomiya (exchanged blows with him), not the clause fragment — `["Isao Shinomiya/Plot", "ef2c66fef4924d648a3b22b8d8263e9403b47ff5a96678c206e7c18d35682067", "Kaiju No. 9", "exchanged powerful blows", "that ended in a stalemat`
- `CL138` claims (model), wrong: subject 'each' should be the examinees; also only a future statement in Soshiro's explanation — `["Episode 3", "e5d4818aca10d07ad4c40eaffd01eb5becd5621db3614d9bc19b20785899b456", "each", "will receive", "a Defense Force Suit"]`
- `CL151` claims (reader), wrong: Kafka tries to comfort the old man, not Reno — `["Chapter 2", "29067bce08e6adf5d7ff22e1bdf87fa004e74cd3b82c700a7286104381092d14", "Kafka Hibino", "tries to smile to comfort", "Reno Ichikawa"]`
- `CL152` claims (model), wrong: missing object: the damage shocks Kafka and Leno (Reno Ichikawa) — `["Chapter 2", "ee4f4de28490fbf2f0907d174d76b4c75e821a90a40e86305a29001938a662f7", "Kafka Hibino", "shocks", null]`
- `CL162` claims (model), wrong: only a purpose (to retrieve) in this line; not said to have happened here — `["Kaiju No. 9/Plot", "c0b532c1988676c1c8f65c953f3c79ce57e69185c3994fdf5db05d0d958b5da9", "Kaiju No. 9", "retrieved", "Kaiju No. 2's power"]`
- `CL169` claims (reader), wrong: 'her platoon' is Kota Tachibana's (page subject), not Rin Shinonome — `["Kota Tachibana", "7380dec7b2a5e60d3fce2fb7df317aa8874c36191950ae5f7bc06d59684071a1", "Rin Shinonome", "was dispatched in", "Oizumi"]`
- `CL170` claims (reader), wrong: turned/wrong one: the strange disposal crew member (Kaiju No. 9) was revealed to be the kaiju, not Reno — `["Iharu Furuhashi", "675fc6850b88182dc6effc35b0c061381ca870e9b2cddbb4ed42276da6bd914a", "Reno Ichikawa", "was revealed to be", "the kaiju who injured Kikoru"]`
- `CL181` claims (model), wrong: object missing: Gen's bond with Kafka Hibino grew — `["Kafka Hibino/Relationships", "488d89adf4b26fe9d68b14f2d30b82f081ee9c25fca041ff67c1c599b6033cf1", "Gen", "bond grew", null]`
- `CL184` claims (reader), wrong: 'her' plainly Mina Ashiro: his past with Mina Ashiro — `["The Man Who Became a Kaiju Arc", "1894243d511105bc016f60539458268b4399aaf7f29ade1d065f32c487e1aa0f", "Kafka Hibino", "briefly thinks back on", "his past with `
- `CL188` claims (reader), wrong: only what Kafka tells the child Leno will do; object garbled (the child and her mother) — `["Episode 2", "451294e9ae08a35b3327b2020ac489a31b8a82359d860f8fa434aa5a3f9803c7", "Leno", "will take", "the child's and her mother"]`
- `CL202` claims (reader), wrong: 'his car' should be Kafka Hibino's car — `["Chapter 3", "adf3a9affcce48bce0ae5b8c64903923e4f14368afdf79dbbe647440c0e82c4b", "Kikoru Shinomiya", "decides to move", "his car"]`
- `CL215` claims (model), wrong: line 9 names what was discovered: that No. 9 had assimilated Isao; object missing — `["Kafka Hibino/Plot", "a87dc90d013cbea1df0fee293adea906141d1c0c3a14020af8b75a690a11ff66", "Kafka Hibino", "discovered", null]`
- `CL232` claims (model), wrong: object cut: should be 'No. 1's inherent abilities' — `["Chapter 87", "f5afc586f634bb5c2ff105d925ae3ee82122aa2138d98b875adf1442759f709c", "this ability", "developed as a result of his own training rather than", null`
- `CL245` claims (model), wrong: subject should be Kafka Hibino (Kaiju No. 8), not the anime page — `["Kaiju No. 9/Plot", "45e21745f8928754fbc25f7d683fb80d0c55a0a1f1cfdbbb85b0b5a9d62cd87a", "Kaiju No. 8 (anime)", "was carrying away", "Leno"]`
- `CL263` claims (model), wrong: Reno encouraged Kafka to reach Mina; object should be Mina (or Kafka as encouraged) — `["Reno Ichikawa/Plot", "b5ee874bec2222813063193f6da2a1b0a3e1c67164dddcf52bcee579680b0ef9", "Reno Ichikawa", "encouraged to reach", "Kafka Hibino"]`
- `CL289` claims (model), wrong: Gen promised Kikoru to make her strong enough to kill No. 9; object should be Kaiju No. 9 — `["Gen Narumi/Relationships", "60239ad8606ad6d490bed92ad6ecb40dd5eec4437dcb298440db64d790f6fc89", "Gen Narumi", "promised to make her an officer strong enough to`
- `EV167` events, unsure: passage never names Kaiju No. 9; end is only "the Humanoid Kaiju" (identity not settled in passage) — `["Chapter 20", "Kafka Hibino", "fought", "Kaiju No. 9", "Recalling his fight with the Humanoid Kaiju"]`
- `EV169` events, unsure: passage never names Kaiju No. 9; end is only "the kaiju"/"the Humanoid Kaiju" (identity not settled in passage) — `["Chapter 17", "Kaiju No. 9", "fought", "Reno Ichikawa", "The kaiju hits Leno multiple times as he is on the grown."]`
- `MN10` line classes, wrong: about: Leno (Reno Ichikawa) is named co-subject ('he and Leno were discharged'), missing — `["Iharu Furuhashi", "5819f1825d7a271b2b13182ff9c8266ab5ba6cdbe252fcb11d8df748d363b4a2", 1129, 14]`
- `MN13` line classes, wrong: about: Kafka Hibino not in the line; subject is 'the latter' (the humanoid kaiju) piercing Kikoru — `["Kikoru Shinomiya/Plot", "816275c42a10fca7ee96993a4775926a0b04972cbbd1053041157203e0211728", 1635, 15]`
- `MN15` line classes, wrong: about: caption's subject Camponotus is missing ((no one) listed) — `["Kaiju/Known Species & Types", "9cd66e2d844e980eeaa9abcfe01d1d28d0b4b6832bd66537537ac5b97dbf6669", 1544, 0]`
- `MN16` line classes, wrong: about: main subject Camponotus missing; only Kaiju No. 9 listed — `["Kaiju/Known Species & Types", "b4c12d739e61a0798e0839360d9cf88035831903a5e862e262693614af1d1ad6", 1544, 4]`
- `MN19` line classes, wrong: about: 'Kaiju No. 8 (anime)' is the anime, not meant; Kaiju No. 8 here is Kafka — `["Mina Ashiro/Relationships", "23c5806bbed3070b5b0552a0964a35e37ab209ede95703b7b70b8d575343fb01", 1756, 3]`
- `MN22` line classes, wrong: about: Kurusu is listed in the line but missing from about — `["Chapter 96", "bf60f478bd9ed064fae13d9b325873659ccf68119beffc1b1b55c08f18010abc", 717, 0]`
- `MN23` line classes, unsure: class: a rhetorical teaser question, says nothing happened; could be trivia rather than event — `["Volume 5", "8a973aed702d9e0f09239dd6b7a515c37736e2e36fa644010e1ead16a0dd8bf2", 2197, 3]`
- `MN39` line classes, wrong: about: 'Kaiju No. 8 (anime)' wrong; No. 8 here is Kafka the character — `["Chapter 20", "307968e52412e149b10d610f601c49d7b0c4d721f474991e429ffe412fbccdff", 338, 3]`
- `MN78` line classes, wrong: about: 'Kaiju No. 8 (anime)' wrong; the colour page shows the character Kaiju No. 8 (Kafka) — `["Volume 13", "b53a7a4bcd621ca9d851391801d6453a5db132748d3d53add40f10531b4a8e3c", 2171, 1]`
- `MN90` line classes, wrong: about: Leno (Reno Ichikawa) is the subject of 'Leno tells Iharu to run away', missing — `["Chapter 15", "28aa4f17f42dbc7d1384ddfd9d2d45d7b39f4a6fb14b7e851dc8246312a11394", 302, 11]`
- `MN96` line classes, wrong: about: main subject Imitatio Mantidis (named in the line) missing — `["Kaiju/Known Species & Types", "d319e4dbad33e1eaf8fec751b8b6705ddd702d0eb993d728e16ceaf96b42f9a2", 1564, 1]`
- `MN100` line classes, wrong: about: 'Kaiju No. 8 (anime)' wrong, should be Kafka/Kaiju No. 8 the character; Leno also named — `["Chapter 18", "7a919cf1ac0fd793cb36851d2c41ee5e0dfa17546adc00c55cdc622f8f0f984e", 318, 0]`
- `MN106` line classes, wrong: class: Reno's comment conveys Zoee's split personality; trait — `["Zoee Wanderfalke", "01c4d548c7ec4ae88d2485a9a3d18646dacb306b1efab06f1c292827e1f780e0", 2238, 4]`
- `MN107` line classes, wrong: about: Kurusu (and the Unnamed Brain Kaiju) listed in the line but missing — `["Chapter 69", "7c22815c78ade96c706e284b38123a7dc7a4b8fb65d86de277c5169df8009d04", 577, 0]`
- `MN113` line classes, wrong: class: Gen keeping his weapon pointed at Kafka is a moment in the fight; event — `["Gen Narumi/Plot", "d0ffff52cfc113017c67e227b4fddabd2b077b1ddc1f41f4c1f1dfae45db42d2", 1026, 3]`
- `MN125` line classes, wrong: about: main subjects Philinosoma and Trichonephila missing (page name listed instead); class arguably trivia (first to appear in the series) — `["Kaiju/Known Species & Types", "f6d7161acad524432cbfe1f593cbf0a7cee64171581e4ddf99b289f13c81a62a", 1520, 3]`
- `MN143` line classes, wrong: class: quoted line of dialogue; trivia — `["Iharu Furuhashi", "6ef6b80c0f0676b8973c0119effba181bea7b17495e143d0dbf694e4aa7892a3", -203, 0]`
- `MN144` line classes, wrong: class: quoted line of dialogue; trivia (Okonogi named, missing) — `["Mina Ashiro", "5f773c8f4d77a27e61a371c75c008b027d8c64a8f01355f3a729f6c9ebdf7b30", -255, 1]`
- `MN148` line classes, wrong: about: 'Kaiju no. 8' here is the character (Kafka Hibino), not the anime — `["Episode 4", "a277ae40b505368af7d24f0725a23b6b8b3b655e4dca765614ac97622d9f1e16", 936, 34]`
- `MN168` line classes, wrong: about: main subject Anguilla Amplance missing — `["Kaiju/Known Species & Types", "2656425190cc6383b8143c3f69f67f942a1dda94c582cb4eb03b28025793f4e1", 1573, 0]`
- `MN170` line classes, wrong: about: main subject Leno (Reno Ichikawa) missing — `["Chapter 16", "bddc960d9b6bd6e41f33f30dcd2cbe2bc5aa9b231c40bf17f6ab10d37029efbd", 307, 9]`
- `MN176` line classes, wrong: about: Leno (Reno Ichikawa), the line's subject, missing — `["Chapter 22", "4b64478857e1f3dddc2620c091a6d914708dc9e7b142d0bf238337c4daa2e5a7", 346, 0]`
- `MN196` line classes, wrong: about: Leno (Reno Ichikawa), the line's subject, missing — `["Chapter 2", "22ef7c183d167c6f0bd9fa16d614d87ba6525aebc8c67002615a3335cacd84e5", 332, 9]`
- `MN202` line classes, wrong: about: 'Kaiju No. 8 (anime)' is the anime, not Kafka; line means Kafka (Kaiju No. 8) — `["Kaiju No. 9/Plot", "6f3f8433516fe1c2c79274f34fb9f25c93f463fc040c6a8dd305330a2737dfca", 1480, 7]`
- `MN223` line classes, wrong: about: 'Kaiju No. 8 (anime)' is the anime, not Kafka; line means Kafka (Kaiju No. 8) — `["Kikoru Shinomiya/Plot", "6c97a7a5ffa8e7c0813cf8e6001ae506d8aa856f607a09115ee5f4eee991c2f1", 1637, 9]`
- `MN227` line classes, wrong: class: a gallery caption of a volume's extra pages; trivia, not event — `["Volume 12", "2028d5f7953d38f9c1b3debe9a85a4eac9f2fa5c60f2fa44527603d1df88c323", 2167, 7]`
- `MN242` line classes, wrong: about: 'Kaiju No. 8 (anime)' is the anime, not Kafka; line means Kafka (Kaiju No. 8) — `["Kaiju/Known Species & Types", "8b0b418e8dd052450cf4b2e984c66940460f480154c3ce7d40f8acd9b6456240", 1538, 2]`
- `MN261` line classes, wrong: about: missing Kaiju No. 3 (Numbers Weapon 3 is its corpse), the line's main subject — `["Defense Force", "9c7e9a0c40ac11f727fbc5ef176d4a6b8134c47433ebd08ca1c3b0d2ac804bd9", 755, 25]`
- `MN262` line classes, wrong: about: missing Kaiju No. 5 (Numbers Weapon 5 is its corpse), the line's main subject — `["Defense Force", "dbf8ce795a1a1264d02b5e68b70d832d1bf07757de92457cf7daf7d2c9e80dda", 755, 27]`
- `MN272` line classes, wrong: class: a caption in an arsenal list; trivia — `["Izumo Tech", "ca63cd09fc65f957dda3138ef5cff44f6dfb2c2a11a0872b27cd06ddadacdd5f", 1195, 1]`
- `MN284` line classes, wrong: about: the line is about Leno (Reno Ichikawa), not Kafka Hibino — `["Chapter 5", "d97d4b2cdb6148a44776b05ca230f033be54191db0792449d8e0e825327e0627", 485, 2]`
- `MN290` line classes, wrong: about: missing Ikaruga (Ryo Ikaruga), the line's subject who informs Soshiro — `["Chapter 21", "d76aca25cf3c26db56720973db4440438e26377d4676af1398f11a0fafd688dd", 342, 8]`
- `MN294` line classes, wrong: about: 'Kaiju No. 8 (anime)' is the anime, not Kafka; line means Kafka (Kaiju No. 8) — `["Kafka Hibino/Plot", "948e731f84a58bfe8817aa919c86a19b966e6c62bffb10cd01b1753d9e322c2a", 1265, 14]`
- `MN296` line classes, wrong: about: 'Kaiju No. 8 (anime)' is the anime, not Kafka; line means Kafka (Kaiju No. 8) — `["Mina Ashiro/Plot", "6058d2950506ab0ef85dc20d86a4a0f2550b98e1e11db17d8a54442c670be322", 1747, 6]`
- `RL9` relations, wrong: single first-battle attempt to kill; not a standing enmity (the standing rivalry is RL10) — `["Soshiro Hoshina", "enemy", "Kafka Hibino", "Soshiro treated him as any other Kaiju and attempted to eliminated Kafka in their first battle"]`
- `RL19` relations, wrong: one event: No. 9 decides to kill Iharu in one fight; no standing enmity stated — `["Kaiju No. 9", "enemy", "Iharu Furuhashi", "No. 9 looked down on Iharu's efforts to save Leno, seeing the former as useless even as a collected corpse, thus de`
- `RL28` relations, wrong: "personal cadet" is command, not teaching; the teaching is stated in line 7 (Soshiro teaches Kafka hand-to-hand combat) — `["Kafka Hibino", "student", "Soshiro Hoshina", "By having Kafka enter the Defense Force as his personal cadet"]`
- `RL39` relations, wrong: line 1 says pet/companion, not command; pet owner is not a listed relation (the orders are in line 3) — `["Mina Ashiro", "superior", "Bakko", "Bakko is Mina's pet tiger and her feline companion"]`
- `ST19` state changes, wrong: form value is not what he became: line says he became a member of the Defense Force (belongs: joins Defense Force) — `["Kafka Hibino/Plot", "6262ce26bba19e2c86edbfddcd11939bf5a670dd6cef38d7ec212be5f6161a9f", 214, "form", "becomes", "Defense Force"]`
- `ST38` state changes, wrong: Reno did not turn into anyone; Kafka turned into a kaiju (Kafka Hibino form: becomes a kaiju) — `["Reno Ichikawa/Plot", "365a2a98458ffd5fdaaacb2804ef3b0b843bc64e167d65b733d8c434c2e517ae", 265, "form", "becomes", "Kafka Hibino"]`
- `ST47` state changes, wrong: joined with him means joined the Defense Force alongside Kafka; value should be the Defense Force, not Kafka — `["Reno Ichikawa", "0eb6281107b57e422bc5f3112fe6c948a6e86477a131a74255b11feb18a33e3b", 265, "belongs", "joins", "Kafka Hibino"]`
