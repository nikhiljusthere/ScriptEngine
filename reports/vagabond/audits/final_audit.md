# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 172 | 8 | 0 | 95.6% |
| claims (reader) | 120 | 111 | 8 | 1 | 93.3% |
| events | 300 | 291 | 8 | 1 | 97.3% |
| line classes | 300 | 278 | 22 | 0 | 92.7% |
| state changes | 58 | 56 | 2 | 0 | 96.6% |

## Rows not marked right

- `CL11` claims (reader), unsure: passage only says a woman in a kimono; does not name Akemi — `["Chapter 1", "18001ec6b27251b59eb94fd54acf39332a51bfeada2d5286281159cbc7875f4a", "Musashi Miyamoto", "notices", "Akemi"]`
- `CL18` claims (model), wrong: missing object: line names Musashi and Otsu as revenge targets — `["Matahachi Honiden", "44e20d59a27f7a94ba4d6c7d366774314407930a41dbe1340ce66c90f4103ef6", "Gon", "travel to take revenge on", null]`
- `CL65` claims (model), wrong: predicate cut: screams cause Takezo to run back into the bushes — `["Musashi Miyamoto", "2e639e056f2351c7ade336b195cf777106d9daa3f9bbc9bd652930407470f341", "Otsu's screams", "cause", "Musashi Miyamoto"]`
- `CL72` claims (model), wrong: missing object: 'its' is the Tsujikaze Gang, named in the line — `["Kohei Tsujikaze", "7b207c1416c883bdff09f06d557b0f0a4eead2e492ad818e8140c17b2435678c", "Kohei Tsujikaze", "became its member at 12", null]`
- `CL81` claims (reader), wrong: predicate cut and pronoun: warmth makes Yagyu's body tense up — `["Ise-no-Kami Kamiizumi", "c09a9357da9628c826b8e6389b6901d9258a94a645b3fec136b34178843e9005", "warmth", "makes", "his body"]`
- `CL106` claims (reader), wrong: 'his opponent' is Denshichiro; should be Denshichiro's short sword — `["Second Yoshioka arc", "d0617369c114dea8123fed709ddfe17e846905f3dc0312f16d7d2763c13ed8e6", "Musashi Miyamoto", "takes", "Denshichirō's opponent's short sword"]`
- `CL108` claims (model), wrong: object missing; line names words of wisdom, food and housing — `["Inei Hozoin", "9005b7bfca2cdca65e2a89a504f9c104481253ddda383048f3e7d69f4fd09284", "Inei Hozoin", "gives", null]`
- `CL149` claims (model), wrong: '5 of them' is pointing; should be 5 low-level Yoshioka members — `["First Yoshioka arc", "e5c2ed682456fc1c536e6f7a975f0d22cdab1a5bc4e17fe43e806370c086a9f0", "Musashi Miyamoto", "kills", "5 of them"]`
- `CL151` claims (reader), wrong: subject wrong; Shinnosuke (Inshun) goes to find his mother Kaya, not Inei — `["Chapter 72", "1fdab273b13098d318eb4afc50915ac2be27534bfe4b39f1a84f64c8e03ebfab", "Inei Hozoin", "proceeds to find", "Kaya"]`
- `CL175` claims (reader), wrong: Matahachi is a co-swearer, not the object; they swear to make names for themselves — `["Vagabond", "59805d94e9366742b8a5f47bd05d83b96e254d4b4ca34638c72038c75f21cda0", "Musashi Miyamoto", "swear to make names for", "Matahachi Honiden"]`
- `CL179` claims (model), wrong: 'the squad' is a group word; should name members (e.g. Sadakore) — `["Kojiro Sasaki", "de47ae99345e13d3902d526f6c996fb9cf13b3bfcbb55e2752e4582a979b4e06", "the squad", "cross paths with", "soldiers"]`
- `CL180` claims (reader), wrong: 'the squad' is a group word; should name members (e.g. Sadakore) — `["Kojiro Sasaki", "aceefc22681a4939fc14f122eb2ed6d3df7664e3866d774243cfad2bb56e0d2d", "the squad", "kills", "three men hiding in the bushes"]`
- `CL235` claims (reader), wrong: his right hand is Ittosai's: should be Ittosai's right hand — `["Post-Yoshioka arc", "74f4aa8ecda225d0b90ba1047cbc23bf4e9f1b5490c1cf8a2e29cfb8f8fc9030", "Kojirō", "splitting", "his right hand"]`
- `CL268` claims (model), wrong: object missing: the sword, Musashi and Otsu — `["Yagyu arc", "740ba870244bbb9eb4cc3808c3285d7e3c05ceb2bceee3749ae71961d3ea5038", "Soho Takuan", "talk about", null]`
- `CL274` claims (model), wrong: not said: Takezo grabs the katana before the bandit swings down — `["Chapter 7", "27a33a8693e362404b4a95558b91a1b33da7c415f986444cd5ca1239b690ecc1", "a bandit with a katana", "swings down on", "Musashi Miyamoto"]`
- `CL277` claims (reader), wrong: object missing: Takezo (him) — `["Chapter 12", "74601a934b261d2038d9162b69b2707c058c723d59ee59992a780483e024958c", "Takezo's hunger", "gnaws at", null]`
- `CL295` claims (reader), wrong: the 3 is plainly Ittosai, Kojiro and Gonnosuke: name one — `["Ito Ittosai", "fa21759b361b2571f0cee23114f2e2e3ff5776ff3f644921333c68d1a60d186f", "Musashi Miyamoto", "approaches", "the 3"]`
- `EV114` events, unsure: 'shown awake' is a state; waking is implied, not stated — `["Chapter 75", "Inshun Hozoin", "awakened", "Inshun Hozoin", "Inshun awake, looking at the sky"]`
- `EV135` events, wrong: object is the person Musashi; the place left is Miyamoto village — `["Matahachi Honiden", "Matahachi Honiden", "departed", "Musashi Miyamoto", "He had previously left his village of Miyamoto"]`
- `EV180` events, wrong: object is an arc page; should be Baiken Shishido — `["Musashi Miyamoto", "Musashi Miyamoto", "met", "Baiken arc", "He meets the people who were killed by him"]`
- `EV221` events, wrong: 'the 3' names no member in this or the previous sentence (A12); Ittosai not named there — `["Kojiro Sasaki", "Ito Ittosai", "arrived", "Battle of Sekigahara", "the 3 go to the Battle of Sekigahara"]`
- `EV223` events, wrong: 'them' = 'the 3', not named in this or the previous sentence (A12); no row — `["Kojiro Sasaki", "Musashi Miyamoto", "met", "Ito Ittosai", "A young soldier approaches them: Takezo Shinmen"]`
- `EV224` events, wrong: a weak hit while yelling in conversation is a smack, not fought — `["Chapter 10", "Osugi Honiden", "fought", "Musashi Miyamoto", "weakly hits Takezo"]`
- `EV269` events, wrong: 'them' = 'the 3', unnamed in this or previous sentence (A12); no row — `["Kojiro arc", "Musashi Miyamoto", "met", "Ito Ittosai", "A young soldier approaches them"]`
- `EV270` events, wrong: 'them' = 'the 3', unnamed in this or previous sentence (A12); no row — `["Kojiro arc", "Musashi Miyamoto", "met", "Kojiro Sasaki", "A young soldier approaches them"]`
- `EV298` events, wrong: showed up at Oko's home; Matahachi not named in the sentence (rubric 6); no row — `["Musashi Miyamoto", "Tenma Tsujikaze", "met", "Matahachi Honiden", "Tenma Tsujikaze and his bandits showed up"]`
- `MN2` line classes, wrong: class: habitual description of her looks/how clients see her, trait not event — `["Akemi", "3c46d6df308fb5be76a037907d151f3b7bbace9bdc5bf557859963808d2f3a28", 7, 3]`
- `MN9` line classes, wrong: class: quoted line of dialogue in Quotes section, trivia not trait — `["Soho Takuan", "cbf41db48483cba483ccfc4e09404140d6b52d9d7cd21b26cdbd2aaf45875669", 1350, 6]`
- `MN32` line classes, wrong: class: describes the novel's version (adaptation difference), trivia not standing state — `["Osugi Honiden", "78f172ac0cb38bd993af8b4580c3a39fffb5bee9fb3f74b559378c4cb51ad048", 1271, 2]`
- `MN52` line classes, wrong: class: characters shown reflecting is a story happening, event not trivia — `["Post-Yoshioka arc", "cb694643eb9c6d1885f4d8ccbd8ba5c9c152f52df715eda3265639a1b435b9f2", 1289, 8]`
- `MN62` line classes, wrong: about: main subject Toji Gion (named Toji) missing; should be Toji Gion, Musashi Miyamoto — `["Second Yoshioka arc", "af315ac836043c23affcb5705e0841d8364ea00afeb689627ab955c96afd69de", 1318, 9]`
- `MN79` line classes, wrong: class: a quoted line of Inei's thought, trivia (quote) not trait — `["Ise-no-Kami Kamiizumi", "0b6da692e0a127560e400a75945f89d593831592bf3b373ea1b4a220c880b827", 1125, 9]`
- `MN112` line classes, wrong: class: being present at the rematch is a scene happening, should be event — `["Agon", "7cf94c493eccedeb7c8623523d78e7f47e957e58b891b3e47fbe55a9003c114b", 3, 13]`
- `MN117` line classes, wrong: class: real-world impact of Slam Dunk, not story; should be trivia — `["Takehiko Inoue", "95fd209b90f70d1a02f722e11264d82c8fe77644de3150959a22575e5d485d43", -386, 3]`
- `MN130` line classes, wrong: about: Jisai is the named main subject and is missing — `["Kojiro Sasaki", "7049a438e3c435818a70cf9ca73a41c1646bd402837259c57bc70a20ae5b826f", 1187, 19]`
- `MN147` line classes, wrong: about: main subject Takehiko Inoue (the artist) is missing — `["Osugi Honiden", "5cd6c47ca110d77979836ba13d1c43b5eb10c807780dac4b05e4e08c35fb8335", 1267, 3]`
- `MN160` line classes, wrong: class: a quoted line in the Quotes section; should be trivia — `["Inei Hozoin", "2ad96e8753c0dc670486e8cd6b43e427e7b61caf7aa267c8c53c8d7e9da857da", 1110, 3]`
- `MN171` line classes, wrong: class: image caption listing scenes clockwise; should be trivia — `["Takezo arc", "1ebc69f99c3f154e0e6f77ebe45bfef996fdfd9440d8dff909d6eeaa5a969e7d", -387, 1]`
- `MN177` line classes, wrong: about: Tenma Tsujikaze is the named main subject and is missing — `["Chapter 5", "cf6c06c8591b60d94b75c6bc7bac480933ca339dfe7140bf7d60a8fae97671c2", 855, 7]`
- `MN181` line classes, wrong: about: Inei Hozoin (and Kamiizumi) named co-subjects of the flashback are missing — `["Hozoin arc", "d56add57692d0d75bf106cde5dfdad96b909c5db9614fa18e442e89b634cd9d1", 1088, 5]`
- `MN193` line classes, wrong: about: Kojiro Sasaki, named co-subject, is missing — `["Kojiro arc", "70071ca846bbf6261f65e5ad21a6d9dbcafbb26c4c96ba3d33ba20e0f394be54", 1203, 0]`
- `MN225` line classes, wrong: about: Inshun Hozoin is not in the line; the old monk (Inei) and Jotaro are — `["Hozoin arc", "d24813b458a26cb5679cadbd23926ed2a87579b792c397e3e5be3463fef4bc5c", 1084, 1]`
- `MN232` line classes, wrong: class: the line recounts the battle taking place between two armies; event — `["Battle of Sekigahara", "a83c14c66bd6adf567397dc33b3d9af7d02cab8c41a7ea23d1c67ce040a42f49", 32, 1]`
- `MN235` line classes, wrong: about: Ito Ittosai is named and is the main subject (he finds Musashi and reveals himself); add Ito Ittosai — `["Post-Yoshioka arc", "65f9681de3415fbb0f5cd07faf0ff2603a926ca3f46a28e6d8e9824dbd81f934", 1291, 6]`
- `MN257` line classes, wrong: about: Shinjiro is named and is the line's subject; add Shinjiro — `["Kojiro Sasaki", "6d70aeb12acd85461c6e5953a0e13516239a3ec2a251acc897e5679be611ff49", 1189, 8]`
- `MN282` line classes, wrong: about: the main subjects Denshichiro Yoshioka and Toji Gion (and Sekishusai Yagyu) are missing — `["First Yoshioka arc", "ef85d6a3d57bd1fde166631843ce6d09aefb90c96a486b53c698168d24fede16", 1058, 5]`
- `MN288` line classes, wrong: about: Baiken Shishido is named as the subject of the first clause; add Baiken Shishido — `["Baiken arc", "0385049ffff397f8fb3505ea56a969e938557a539e9edd8daa99929e32d8fd38", 27, 14]`
- `MN298` line classes, wrong: class: site meta text about the Discord app, not the story; trivia — `["Discord Server", "30e61bb4a7f40ccd7ec25581c75ac93a49dbe9889df14247070fb775beb205c6", 1041, 1]`
- `ST41` state changes, wrong: line 9: the one passing away is Ueda (he slashes Musashi before passing away); Musashi does not die. Should be Ryohei Ueda -- life: dies — `["Ryohei Ueda", "321c5d32b2bd8cebe0c20c536ec819119789d49151bef8ee135007985f746b57", 367, "life", "dies", "dead"]`
- `ST49` state changes, wrong: blood lost from wounds is a passing injury, not a lasting loss of a thing/body part/ability — `["Musashi Miyamoto", "8459433c1665835cdd2d9b476a70c8b97a5fcdbf7fdc0f2608dda08c87de0e0a", 367, "holds", "loses", "a lot of blood"]`
