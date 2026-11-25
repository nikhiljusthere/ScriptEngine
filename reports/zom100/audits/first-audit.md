# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 155 | 23 | 2 | 87.1% |
| events | 241 | 238 | 1 | 2 | 99.6% |
| line classes | 300 | 266 | 33 | 1 | 89.0% |
| relations | 43 | 41 | 2 | 0 | 95.3% |

## Rows not marked right

- `CL10` claims (model), wrong: object missing: Joji saw Akira (trying to explain to Shizuka) / Akira's group — `["Joji Koganei", "6af2cae578d4354562079cb36d81b6149f1eaae896461213c535f4d353e94d0f", "Joji Koganei", "saw", null]`
- `CL19` claims (model), wrong: object missing: Saori — `["Episode 1", "145f4c4d6fd3c73476551cc3a964b7eeb6af8c74e90705401ee5face375b4b7c", "Akira Tendou", "accidentally collides with", null]`
- `CL25` claims (model), wrong: wrong subject: 'They' are Takemina and Izuna, not Shizuka — `["Volume 16", "c47bf1484ec02a3b35735c6c1d3cae4a5591ec3d6db772fd171556cdb249d7b2", "Shizuka Mikazuki", "soon learn this house has a sinister history", null]`
- `CL26` claims (model), wrong: object missing: her (Shizuka's) love for Akira — `["Takeru Minakata", "a383af312878ac1e59ce276f6e71a7966b901ffee3e2ff80f58a06f33157b183", "Takeru Minakata", "supports", null]`
- `CL41` claims (model), wrong: wrong subject/missing object: the group completes #17 'Drive a Camping Van'; the list is not the doer — `["Chapter 8", "969a9bbf5068317a4752a4ec63b009ebcea5688e8c74c82090fafa0f39f9dca8", "Akira's Bucket List", "completing", null]`
- `CL48` claims (model), wrong: object missing: Yui Yonamine — `["Kaito Tokeshi", "6bde4c7dafdba23cfc68d882f6f9b3333dbde2b3bb85d77e34bb4c3528da5088", "Kaito", "hugged", null]`
- `CL63` claims (model), wrong: object is pointing word 'this'; should be Dave's talks about living life to the fullest — `["Erika", "f9610570af9515fba5323aa1771aeb6268be2606b51a626705138f046a98eb93", "Erika", "took to heart", "this"]`
- `CL74` claims (model), wrong: object missing: Kanta Higurashi — `["Episode 12", "e5b39d4289e72310b9ab058e7dc0548fa913d324525a80be045d63fa11822791", "Akira Tendou", "confronts", null]`
- `CL77` claims (model), wrong: object missing: his parents — `["Episode 12", "5c2fccbbd6b97ec1399f751f76a24b00115000eb7d5084e5b569c13fd38960e1", "Akira Tendou", "says goodbye to", null]`
- `CL88` claims (model), wrong: 'do so' left unresolved; should be addressed Shizuka without the suffix -san — `["Shizuka Mikazuki", "97fab8a3f5bd5bf31d92cd30ab89472f726d1733bdf56b31d90cee017146a6b6", "Akira Tendou", "managed to do so", null]`
- `CL95` claims (model), wrong: Line 17 is Takamine and Izzy; subject should be Takeru Minakata (Takamine) or Izuna, not Tsurumi — `["Izuna Tokage", "5cb504affe00881a77430efe7d6d2be5b3820d1086453dfcadfd080f5ed9dd26", "Yuudai Tsurumi", "did not even want to hear", "the mention of those words"`
- `CL98` claims (model), wrong: object should be Saori Ohtori (her) — `["Akira Tendou", "5a696d9f65f94a655d4102703c05e5df1c1f37c7cbf45a86fcf415a1019d0ed1", "Akira Tendou", "told her that he loves her", null]`
- `CL100` claims (model), wrong: object missing: proved that they weren't bitten — `["Akira Tendou", "8b8568a0b09b1af34c5eb65cd51d7d0a2147b1a0f5cfbdeac67ed23727a05168", "Kenichirou Ryuuzaki", "proved", null]`
- `CL102` claims (model), wrong: 'it' is the scream; told Kencho to dismiss the scream — `["Akira Tendou", "aad0a505636b393e9d19ba05879671ab572b1ec6392bc167dcfbb0a8f88c119f", "Maki", "told him to dismiss", "it"]`
- `CL105` claims (model), wrong: 'them' is plainly Sugizo and his grandpa — `["Sugizo", "3c7954ccbb735330147f3d8f663a5f65c0a002c6b2a343c151cac8eec9a7b5f0", "Izzy", "scolded", "them"]`
- `CL109` claims (model), wrong: object missing: remarks that he knows Higurashi — `["Kanta Higurashi", "5fd4fbefa84acd559ff330f066c64893566860d5c1562c11a5d88a5d119aed33", "Akira Tendou", "remarks", null]`
- `CL118` claims (model), wrong: object missing: Teruo — `["Episode 10", "acec0b5aecd882f0dd91563c02f8080deb91ad8d1100dd0b9062358c29f3f790", "Akira Tendou", "nearly lashes out at", null]`
- `CL123` claims (model), wrong: 'each other' stands for Yui; object should be Yui Yonamine — `["Yui Yonamine", "6f135f41a09a91d083a545d2a9679eefd73a70d4b06730a3710d8c237bd30ee2", "Shizuka Mikazuki", "startled", "each other"]`
- `CL135` claims (model), wrong: object missing: Erika — `["Erika", "68fe26aee0d94055ee8f7017c4629f7c9aa6288ac60cc93d5bb5fcf4287f6fc3", "Akira Tendou", "asked her to do the same", null]`
- `CL152` claims (model), wrong: object missing: Beatrix (asked her what he should do) — `["Satoru Shibata", "341aef5a6892266d9024e577843e46770188061d34daee08552531c63dc253b8", "Satoru Shibata", "asked", null]`
- `CL159` claims (model), wrong: predicate cut: gives Akira an idea — `["List of Chapters and Volumes", "92430eef79bb068d59c17ab68315f7c1e390d95750a8c074f93dcafa5a23b646", "that", "gives", "Akira Tendou"]`
- `CL168` claims (model), wrong: predicate cut: gave them time to run — `["Izuna Tokage", "d93123d876182eac9ce636435a3514384a597917edb06779ad9020c5a0f8dacf", "this", "gave", "Izuna Tokage"]`
- `CL171` claims (model), unsure: 'he was overrun' may be Tatsuya rather than Shou — `["Shou", "2a2d6139bda0af903b5bfc3bed3d61dadfe576ce7d65220b16a12a090b8bd4cd", "Shou", "was overrun", null]`
- `CL172` claims (model), unsure: Shou believed Tatsuya died, but line notes he was not seen among the zombies — `["Shou", "2a2d6139bda0af903b5bfc3bed3d61dadfe576ce7d65220b16a12a090b8bd4cd", "Tatsuya", "had died", null]`
- `CL173` claims (model), wrong: 'it' is the beard; object should be a beard — `["Chapter 3", "45c98456def2d404f8e3477ba4290a44e1e3caa446eb12be9a743fa33e53b5b5", "Akira Tendou", "dislikes", "it"]`
- `EV87` events, unsure: Shizuka is saved 'thanks to a blood serum from Izuna'; Izuna is the blood source, not stated as the one who saved her (the serum maker is not named here) — `["Shizuka Mikazuki", "Izuna Tokage", "saved", "Shizuka Mikazuki", "Shizuka is saved thanks to a blood serum from Izuna Tokage"]`
- `EV139` events, wrong: suicide is a stated self-directed kill; killed needs an object: Kanta Higurashi (self), not none — `["Kanta Higurashi", "Kanta Higurashi", "killed", "Kanta Higurashi", "commits suicide by letting himself drown in the river"]`
- `EV145` events, unsure: Akira approached but Higurashi ran away and they missed becoming friends; contact not clearly stated — `["Kanta Higurashi", "Akira Tendou", "met", "Kanta Higurashi", "Akira approached him"]`
- `MN11` line classes, wrong: about: (no one) but line names Higurashi (main subject) and Teruo; should list Kanta Higurashi, Teruo Tendou — `["Episode 12", "8850d2d5d9357757612ffe19b57eab546a1b5dc2965bba1dbe7cb609f7029535", 612, 13]`
- `MN22` line classes, wrong: class: line mainly states a trait (natural leader, leadership skill); should be trait — `["Izuna Tokage", "8aa3cc7281f8519477daa4c7954ea428c9eda988a36b396a13a954883a4dab63", 753, 0]`
- `MN25` line classes, wrong: about: main subject Old Man Hikoe (who barges in and hugs Shizuka) missing — `["Episode 10", "1321e3894562cd6e4432e80d4416972c4d3c25908d03e69f4ca35faf40e3b133", 596, 6]`
- `MN26` line classes, wrong: about: (no one) but Beatrix is named; should list Beatrix Amerhauser — `["Episode 10", "bceabcd23b506a4f36716d80859502b8819cc898ef5344e1fb4c1c7f209eb45b", 596, 15]`
- `MN27` line classes, wrong: about: Teruo named and a main actor (encourages Akira, laughs with him) missing — `["Episode 10", "8f6e86c543fad3e6be6f738d7eb32225d57e74f4a1b6dbf8b2c17432c460434d", 596, 27]`
- `MN28` line classes, wrong: about: Teruo is a main subject (sees destruction, tells Akira) and is missing — `["Episode 10", "aa708bc99bd923e4d7be0f51190032f27667aea3ed5d48501c3b8c7aa0819ce2", 596, 31]`
- `MN65` line classes, wrong: class: Akira's resolve to find Kencho is a moment in the episode, not a quality; should be event — `["Episode 3", "8b4b16fb05144a3d9da05f97a72d7a518b8263c9b05fcebdc51c7c1854e7cbeb", 630, 1]`
- `MN70` line classes, wrong: about: Kenichirou is co-subject (Akira and Kenichirou decide) and missing — `["Bonus 2", "b49870590cae3defcc6aa711c0c00fed274fce1050edc33043fad2fcce18683f", 80, 0]`
- `MN76` line classes, wrong: about: list line, Hana Sanada, Nora Miike and Yudemochi are named but missing — `["Chapter 83", "3a0984f043225aff89eeffbf78f8af7f442e667d5254b7364e22d5f7e470028f", 525, 0]`
- `MN81` line classes, wrong: about: main subject Gonzou (refused to let Akira go, brainwashed him) missing — `["Kenichirou Ryuuzaki", "4a84dd260e74deb713c091f20e9c5048ab9a14e20d5d1efdb721ad8854815dba", 817, 10]`
- `MN82` line classes, wrong: about: Beatrix has not joined yet at line 13 (she appears in line 14); 'they' is Akira, Kencho, Shizuka — `["Kenichirou Ryuuzaki", "9f12ce776a73a9785e55a25a3f7e5b5ca04f774fd4ae6e9b201f723f67bee132", 817, 12]`
- `MN85` line classes, wrong: about: (no one) but Beatrix is named as the one captured; should list Beatrix Amerhauser — `["Volume 11", "fc57c439da6ad90a32024a276e918de4ea929ebc5832ecc4b5718031bd6adf22", 1081, 1]`
- `MN99` line classes, wrong: about: main subject Nao missing; Zombie is only incidental — `["Erika", "d68ceb424135b9fbf483e691f848f70709e214b7b3ae67468eb5d00238ad4def", 697, 0]`
- `MN100` line classes, wrong: class: line recounts Shizuka's compliance with her father in the story; event or standing state, not trivia — `["Episode 7", "79ee758594086e3d5982593bd56fd47eb689c09ab19a14a7630848098181d2ea", 664, 9]`
- `MN124` line classes, unsure: fragment 'Hokkaido and the northernmost tip of Japan' (their goal); Hokkaido is the only named thing but list is empty; class debatable (event/plan) — `["List of Chapters and Volumes", "0dc4b87108da7ecac339eb8ca7a7df62aa307a79ff7050de9d4e8d7b5605ed58", -147, 62]`
- `MN140` line classes, wrong: class: gallery caption, should be trivia — `["Gonzou Kosugi", "a622321635a9b738debc1d3579364af71486d5f97cdc0ae6259cd361433d6595", 729, 0]`
- `MN142` line classes, wrong: about: Nora, the line's named subject, is missing; cover-character list not what the line is about — `["List of Chapters and Volumes", "4679eb0fb9314720dbd25878c00f74028df6aba0f30b3bd0fbcdc035ce437e58", -147, 179]`
- `MN154` line classes, wrong: about: Gonzou is the plain subject and is missing — `["Zom 100: Bucket List of the Dead (film)", "425ab488256e2e599e45a3258386f6dbb1a74f8472411b1243f2719e2257e2dc", 1285, 17]`
- `MN165` line classes, wrong: about: Takemina (Takeru Minakata) and Ukaji are named subjects, missing — `["Volume 18", "003fe298826f862f8cc4a7a43ef8a63d72e8f8e87dad06941421c14658457acb", 1130, 1]`
- `MN168` line classes, wrong: about: the line's subjects are the matches and the zombies (Zombie missing); names listed are not in the line — `["Episode 8", "35a5ee3473e4c75043f80f10183e04571fdd723584cfa5d2be8f6fe18c2eaba5", 674, 17]`
- `MN169` line classes, wrong: about: Beatrix Amerhauser named in the line is missing (and the sushi chef) — `["Episode 8", "fc062051ffc00e4411717c8ced74428c08f5c789427ff8c5dcb22b3a3fb9b612", 674, 20]`
- `MN182` line classes, wrong: about: General/Sushi Chef and Beatrix Amerhauser are named, list is empty — `["General/Sushi Chef", "b7c90be75cab43e4022280dcc3631c019d30c70098b13966676c235a36a52e27", 705, 0]`
- `MN189` line classes, wrong: about: Beatrix Amerhauser named in the line is missing — `["Shizuka Mikazuki", "8c18a4bd61a664c1b0b4be8d0c352dd4ea08bf59a1d659fe7ef5ee51c258388f", 979, 1]`
- `MN198` line classes, wrong: about: debut characters Kesuke, Shinji, Marin named in the list are missing — `["Chapter 78", "b18a66822bb3ea7f6dc48bdea353e386eb34bbc13850e48068549124d708eae8", 495, 0]`
- `MN241` line classes, wrong: about: list omits Hana Sanada, named in the line — `["Chapter 82", "3b60b04ee25e347e65c7b6629b49948ae3472baaa41b795dc06548651dc8f72a", 520, 0]`
- `MN246` line classes, wrong: about: none of the listed cover characters are in line 110 (they belong to line 106); line names no one — `["List of Chapters and Volumes", "1afec56867f75246c753661ea700523ed9c22c3a93501e45001998eed4ffba0b", -147, 109]`
- `MN258` line classes, wrong: about: Takamine (Takeru Minakata), a main subject of the line, is missing — `["Izuna Tokage", "b88b204e31f8aefdf844a41657bf06894eadcaa1d8ad97e79bebd4c1dce96617", 749, 7]`
- `MN259` line classes, wrong: about: Takamine (Takeru Minakata), the line's main subject, is missing — `["Izuna Tokage", "0e7f43ef667e0b1db43a12233cd87912fccf9d21460a7916ae16d6976079ad9b", 749, 13]`
- `MN265` line classes, wrong: about: list omits Mr. Kousaka and Mrs. Kousaka, named in the line — `["Episode 2", "128f4245fd4caa26d3027d169a9fe1ea6d75383c8d51ee2583a5fc716daa725d", 622, 0]`
- `MN271` line classes, wrong: about: Shizuka (spelled 'Shizuaka') is named and is the subject; should list Shizuka Mikazuki — `["Zombie", "27caa4c7998d25738dc282519465eb0b2d785da09e457491173ebf46ed47e161", 1296, 6]`
- `MN273` line classes, wrong: about: 'Kaito' is the host-club character; this line is about Kaito Tokeshi — `["Kaito Tokeshi", "d6a9fbaa96960233d4dc4e08663b383693a41422c1fa0faa59b105476f65f9c4", 772, 3]`
- `MN279` line classes, wrong: about: Izzy (Izuna Tokage) is the named subject; also Takeru Minakata — `["Akira's Group", "aedb09a56822e9f245338581093f6ea16d0d2f20e5bce1f1e8e547b2a64485f5", 37, 1]`
- `MN293` line classes, wrong: about: Kurasagi (Shigenobu Kurasugi), who climbs and attacks, is missing — `["Episode 11", "6657d2e7bdaa06b98956607be869f2fbb0c2304a685fec589448ba45dcd905d7", 604, 2]`
- `MN296` line classes, wrong: class: Beatrix describing German culture is an event, not standing state; about: Beatrix Amerhauser missing — `["Episode 11", "82ec0d5cc022c00ae65211a9dedca9c58183a92053fcec68e18e1580b8bb9a44", 604, 21]`
- `RL7` relations, wrong: self-pair: character and other are both Saori Ohtori; should be Akira Tendou romantic of Saori Ohtori — `["Saori Ohtori", "romantic", "Saori Ohtori", "Akira has a crush on her"]`
- `RL37` relations, wrong: wrong other end: section and passage are about Touko Kanbayashi, not Naoki Atenbou — `["Kanta Higurashi", "superior", "Naoki Atenbou", "A member of Higurashi's group."]`
