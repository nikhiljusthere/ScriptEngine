# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 163 | 17 | 0 | 90.6% |
| events | 300 | 269 | 31 | 0 | 89.7% |
| line classes | 300 | 271 | 29 | 0 | 90.3% |
| relations | 2 | 2 | 0 | 0 | 100.0% |

## Rows not marked right

- `CL6` claims (model), wrong: Object 'him' is a pointing word; should be Shinichi (Migi tries to kill Shinichi). — `["Episode 13", "f38f6c9843232b45d07802c91da69d6b28f6ed8cd6caa4b87bb7be71b79cdfb5", "Migi", "unsuccessfully attempts to kill", "him"]`
- `CL11` claims (model), wrong: Missing object: retaliation is against Mitsuo — `["Mitsuo", "4ceae690d98e9cc656d9f5ce59c0d47e5be04cb86326b699c9058f09c678d1b3", "Shinichi Izumi", "retaliate", null]`
- `CL20` claims (model), wrong: Line only says Shinichi and Uda decide/plan to kill it; no killing is said to have happened. — `["Chapter 15", "3db1fd20b4b25b4e51a1c7fd955e293048c760b37b39c6a5d008dce1be74d2f9", "Mamoru Uda", "kill", "the parasite that killed his mom"]`
- `CL31` claims (model), wrong: The 'he' who realizes is Kusano, not Maesawa (his last ally is Hikawa). — `["Chapter 45", "38887f433a13acc94d8a7627ef62822ca1c66cf9f7855a932d0e243447cf748f", "Maesawa", "realizes", null]`
- `CL53` claims (model), wrong: Object missing: baseball smacks into Hideo's head — `["Chapter 21", "7fe9abe8dc1265fe80b32b9a8e81f690913c4048ad2d1616478c73d22586b143", "a baseball", "smacks into", null]`
- `CL73` claims (model), wrong: Missing object: line says A tries to merge with Ryōko. — `["Chapter 8", "1f26357579889c5989ae9fa86a8f5d0598d925e15d39faa5c6ed697ef2014f77", "A", "tries to merge with", null]`
- `CL84` claims (model), wrong: Object missing: line says Migi relocates to Shinichi's body. — `["Episode 23", "c1195be7a74902b6d6f771b8dbe45217dcdb36b1ccbfa3aaf5bb57862de8cd4a", "Migi", "relocates to", null]`
- `CL88` claims (model), wrong: object should be military men — `["Episode 20", "58670ba7bbd13f9c6482ac624ef4e245a96e6685a5f3c0e0a0fe0107e2953e67", "Yamagishi", "orders", "them"]`
- `CL97` claims (model), wrong: Line says Shinichi pays her no notice; should be 'pays no notice to Akiho Suzuki' — `["Akiho Suzuki", "82be221bb540cbd46f8c2b0b8426a554f5f1dc84fc96fdee6cd1bf7305b6e596", "Shinichi Izumi", "pays", "Akiho Suzuki"]`
- `CL105` claims (model), wrong: Missing object: line says he demands Uragami let Murano go — `["Chapter 64", "7d6ceec8e825488d894221494127c72f45bec692b9dccc54f0ad4a66b7812ab8", "Shinichi Izumi", "then firmly demands", null]`
- `CL110` claims (model), wrong: Missing object: line says he kills her (the woman) — `["Chapter 37", "7b177449200a38a0f36580f340703017a83f233ed0e4a7990a055e344610a247", "the parasite", "kills", null]`
- `CL134` claims (model), wrong: Missing object: line 9 says they explain the tests (X-rays, hair test) on Su-in — `["Episode 4 (Parasyte: The Grey)", "c4ed08a8a521bca34236c7a01f221a846a34287bb34cb491c1af8ef2cc045dba", "Team Grey member", "explains", null]`
- `CL153` claims (model), wrong: Missing object: line says it states that Su-In still needs a detailed explanation of their condition. — `["Episode 1 (Parasyte: The Grey)", "f146a4e35644404edfd75de49525912ef6b06221bce0f629ec733e50e7e00c0d", "The parasite", "states", null]`
- `CL160` claims (model), wrong: Missing object: line names what she reveals (that she saw him change shape, that others know of parasites, that he must stop killing). — `["Chapter 22", "b597713f6f43a5afb2eb77aafbd466e867d89a8a4a03b600171a60910c152123", "Yuko Tachikawa", "revealing", null]`
- `CL161` claims (model), wrong: Object 'his bag' is a pointing word; it is Shinichi's bag Terai tries to take. — `["Chapter 13", "b6e7c0752d1f125c141ee85aae23d8a75d417da5f5071dca34487d3e00e980fa", "Terai", "tries to take", "his bag"]`
- `CL162` claims (model), wrong: Missing object: line says they follow him (Gotou) into the room. — `["Chapter 56", "9056122e7cdb6ef5d2b64a415e0c5a9527c56de03e4329702915da58c12da2b8", "the surviving members of Yamagishi's crew", "follow", null]`
- `CL180` claims (model), wrong: Missing object: Migi says he doesn't think they'll have to fight (despite past parasites attacking them). — `["Chapter 18", "5579da1ae8975b6af605cf19486fd63c3392ccabe3a99e424ca6175788baff91", "Migi", "says", null]`
- `EV2` events, wrong: Gotou appears, but Uragami is not named in that sentence as the one met — `["Katsumata", "Gotou", "met", "Uragami", "until Gotou appears"]`
- `EV4` events, wrong: Makiko shows up at the inn, but Shinichi is not named in that sentence; no stated meeting with him. — `["Chapter 13", "Makiko Hayase", "met", "Shinichi Izumi", "Makiko shows up"]`
- `EV5` events, wrong: crossing paths silently is not a meeting; should be no row — `["Chapter 18", "Shinichi Izumi", "met", "Satomi Murano", "Shinichi and Satomi cross paths"]`
- `EV12` events, wrong: decides to meet is intention, not a stated meeting — `["Chapter 34", "Shinichi Izumi", "met", "Satomi Murano", "he decides to meet with Satomi, where things go less than ideal"]`
- `EV14` events, wrong: Shinichi not in sentence; no stated meeting with him — `["Makiko Hayase", "Makiko Hayase", "met", "Shinichi Izumi", "Makiko shows up"]`
- `EV22` events, wrong: “he” is not Shirou Kuramori; line 30 has Kuramori as the one turned on, so the attacked person is unresolved here — `["Reiko Tamura", "Migi", "fought", "Shirou Kuramori", "he ends up attacked by Migi"]`
- `EV25` events, wrong: “they” are the three conspirators, not Kusano; no Reiko–Kusano meeting is stated — `["Reiko Tamura", "Reiko Tamura", "met", "Kusano", "The evening they meet"]`
- `EV47` events, wrong: outclasses states a defeat/result, not an attack; should be defeated — `["Episode 16", "Gotou", "fought", "Shinichi Izumi", "outclasses Shinichi"]`
- `EV48` events, wrong: Parasites is a generic class, not a named end — `["Sandbox/Kuramori Family", "Parasites", "killed", "Yumi Kuramori", "who is later killed by parasites"]`
- `EV65` events, wrong: piercing ground is not an attack on Kuramori — `["Chapter 35", "Jaw", "fought", "Shirou Kuramori", "They pierce the ground around him."]`
- `EV66` events, wrong: piercing ground is not an attack on Kuramori — `["Chapter 35", "Migi", "fought", "Shirou Kuramori", "They pierce the ground around him."]`
- `EV81` events, wrong: Sentence says he must stop Hideo, not that he stopped/saved Mitsuo — `["Chapter 21", "Shinichi Izumi", "saved", "Mitsuo", "he must stop him from killing Mitsuo"]`
- `EV82` events, wrong: finding nearby is detection, not a meeting/contact — `["Chapter 24", "Shinichi Izumi", "met", "Satomi Murano", "He finds a group of three students nearby, one of them being Satomi"]`
- `EV98` events, wrong: decapitation alone does not state death; should be fought — `["Nobuko Izumi (Parasite)", "Jaw", "killed", "Nobuko Izumi", "successfully decapitates her"]`
- `EV122` events, wrong: Subject A is not a named end on this wiki; no valid subject for killed. — `["Parasyte: Part 1", "A", "killed", "Nobuko Izumi", "A kills and takes over Nobuko Izumi."]`
- `EV130` events, wrong: “him” is the child, not Shirou; should be Reiko Tamura's child awakened — `["Reiko Tamura's child", "Shirou Kuramori", "awakened", "Shirou Kuramori", "This wakes him up"]`
- `EV132` events, wrong: “goes to meet” states travel/intent, not a stated meeting — `["Reiko Tamura's child", "Reiko Tamura", "met", "Shinichi Izumi", "When Reiko goes to meet Shinichi"]`
- `EV162` events, wrong: line 59 clash is A and Migi; Shinichi's fight is line 60 — `["Shinichi Izumi", "Shinichi Izumi", "fought", "A", "the two of them clash blades evenly"]`
- `EV166` events, wrong: Telling/reporting is not a meeting; no stated coming together. — `["Chapter 49", "Satomi Murano", "met", "Kazuki Nagai", "tells Kamijo and Nagai"]`
- `EV171` events, wrong: Introduction is Chul-min meeting Gang-Woo, not Su-In meeting Gang-Woo — `["Episode 3 (Parasyte: The Grey)", "Jung Su-In", "met", "Seol Gang-Woo", "introduces him to Gang-Woo"]`
- `EV182` events, wrong: Sentence says he plays a role in killing, not that he caused the death — `["Sandbox/Police Force", "Mita", "killed", "Reiko Tamura", "He plays a role in killing Reiko Tamura."]`
- `EV196` events, wrong: defending is not an attack; only Hideo's attack is stated — `["Hideo Shimada's Rampage", "Yuko Tachikawa", "fought", "Hideo Shimada", "defends herself from his attack with a jar of caustic liquid"]`
- `EV200` events, wrong: no stated death in the sentence; should be fought, not killed — `["B", "Migi", "killed", "B", "slices him in three"]`
- `EV208` events, wrong: Sentence says Shinichi remembered A; met applies to the first parasite, not A. — `["Chapter 20", "Shinichi Izumi", "met", "A", "the first human-host parasite he met as well as A"]`
- `EV217` events, wrong: No stated meeting; 'pushed to go chat' is urging, not an event. — `["Chapter 33", "Shinichi Izumi", "met", "Satomi Murano", "Shinichi is pushed to go chat with Satomi"]`
- `EV239` events, wrong: Passive sentence gives no doer; Hideo is not stated as the one who punched Nagai. — `["Kazuki Nagai", "Hideo Shimada", "fought", "Kazuki Nagai", "He quickly confronts Hideo but is punched in the nose"]`
- `EV269` events, wrong: Only a conversation ('speaking with Murano') is stated, not a meeting/encounter; no met row — `["Episode 11", "Kana Kimishima", "met", "Satomi Murano", "who, despite speaking with Murano"]`
- `EV273` events, wrong: Interview is not stated as a meeting; no met row — `["Sandbox/Police Force", "Kubo", "met", "Shirou Kuramori", "the man who initially interviewed Kuramori"]`
- `EV280` events, wrong: line 8 has Maesawa leap on Hikawa; subject/object reversed — `["Chapter 45", "Hikawa", "fought", "Maesawa", "leaps on his ally"]`
- `EV281` events, wrong: line 17 kills Hikawa, not Reiko Tamura — `["Chapter 45", "Kusano", "killed", "Reiko Tamura", "He kills her by cutting her into pieces"]`
- `EV300` events, wrong: daughter is Shōko Fujii, not Yumi — `["Youko Kuramori", "Kusano", "killed", "Yumi Kuramori", "she and her daughter are killed by Kusano and Hikawa"]`
- `MN17` line classes, wrong: about missing: villagers — `["Chapter 60", "a03742e8f27bbf2f35d90fe99309079be6bb4d0f4ffee9c0754c191242a01451", 271, 1]`
- `MN30` line classes, wrong: about: Shinichi is not in or meant by line 5; line is about Migi praising Ryoko — `["Chapter 6", "b55334cee04160d84eb4ca80e806b408e6df7e0f678c5e019d030ef299a91d23", 268, 4]`
- `MN32` line classes, wrong: about: missing main subject Ryoko, who is named in line 18 — `["Chapter 6", "99db4c2c1bde987514d3b9aa3a2713f36afe61759be627e3c580ba721460208a", 268, 17]`
- `MN56` line classes, wrong: about: police missing as main subject — `["Chapter 13", "2ab9ba0bd959c8ad810e565b46f4f242fcb6cfeb279040cd774613652b782fcd", 58, 16]`
- `MN57` line classes, wrong: Class wrong: line describes his appearance (stained shoulder), a trait, not work-related trivia. — `["Nakano", "0b50847fccb268ee2d0399655356245e40a93edd5b9655962b0cd29b5e02ff1c", 838, 3]`
- `MN60` line classes, wrong: about: main subject Ryoko/Reiko Tamura missing — `["Migi", "213ea27ba3f4fa5ebcd09a2d634c8dda894cf8f49e4389b2d9363d7bb1615746", 773, 33]`
- `MN61` line classes, wrong: about: main subject Ryoko/Reiko Tamura missing — `["Migi", "78c905d8f08e168da63204e77d45f1712e29fb30188971aca3c87101527866f5", 773, 36]`
- `MN62` line classes, wrong: about: main subject Ryoko/Reiko Tamura missing — `["Migi", "09dfcab617b78f509137e05a45d9b7f626035869c75a780b98c572c18023f2cf", 773, 41]`
- `MN91` line classes, wrong: class should be trait (appearance), not event — `["Gotou", "44f27f7b8a934cc08f997513dcf3fc104ed6e647710b4f5f387a8eaed498fe4a", 537, 1]`
- `MN103` line classes, wrong: about: line is Heidi/Su-in only; 'Reiko Tamura's child' not in line — `["Episode 4 (Parasyte: The Grey)", "a37a56c41114a89b9de18c5ea7a6ee62ad09b371977d7d49222327bfdf601c21", 453, 20]`
- `MN104` line classes, wrong: about: line is Heidi/Su-in (and Su-in's father); 'Reiko Tamura's child' not in line — `["Episode 4 (Parasyte: The Grey)", "bd0114f6c7141679aae216470ee6b7f7d61bddadbe08e88ed1af30041b85bbc6", 453, 22]`
- `MN109` line classes, wrong: about wrong: line's main subject Ryoko's mother (and Ryoko) missing from list; class event is fine — `["Chapter 9", "f91d02988d0ed88640700e78d7f3e2beaa9dc69237d1011e27fd3d4978dc8fcc", 301, 0]`
- `MN122` line classes, wrong: about wrong: Heidi (and the other parasite) are named in the line — `["Episode 2 (Parasyte: The Grey)", "647030de3830917c74ecaf8fc64bebb97647ae45c9807c9f4f6989f6d06adcba", 396, 55]`
- `MN128` line classes, wrong: class wrong; should be standing state — `["Episode 6 (Parasyte: The Grey)", "e276a2a34f3b77ba9abab78f81f7b594a0df168d75fc8c4e67c7b40fb79cf767", 486, 12]`
- `MN129` line classes, wrong: about wrong; main subject press conference missing — `["Episode 6 (Parasyte: The Grey)", "3960d2493537070011c70cf1792a1ea81efbb3192136819c0dad08c1657c5629", 486, 13]`
- `MN133` line classes, wrong: about wrong: Kato is only a mistaken name, not meant; line is about the woman and the man (parasite) — `["Chapter 26", "b06a15fa01484bad52681485462b697468382b5cb62e042615e3d1d1ddc93331", 115, 9]`
- `MN138` line classes, wrong: Class wrong: line states Migi's role in the story, so standing state, not trivia; about is fine. — `["Migi", "8c5abab0710d483b62da8a9be6a79301268f4b39fdae5b84773195b5ac13acde", -173, 3]`
- `MN160` line classes, wrong: about missing: the man (Uda) is also a main subject of the line — `["Chapter 20", "7d12b37ccb0f8404ec4664aab24439118839558d8d80c166f211f2909f46bc30", 91, 15]`
- `MN184` line classes, wrong: class: should be trait, not event — `["Episode 3 (Parasyte: The Grey)", "2a37b7d2dadbbca1f3cc4c6eb3a9dac42f8151630409a193acd9d1a4052cf3c0", 436, 77]`
- `MN188` line classes, wrong: about: main subject Ryōko missing; Shinichi/Migi only implied by 'them' — `["Herald Coffee Shop", "99db4c2c1bde987514d3b9aa3a2713f36afe61759be627e3c580ba721460208a", 559, 6]`
- `MN190` line classes, wrong: about: A is not in or meant by line 45; line is about Ryoko, Shinichi, and her child — `["Shinichi Izumi", "09dfcab617b78f509137e05a45d9b7f626035869c75a780b98c572c18023f2cf", 1188, 44]`
- `MN201` line classes, wrong: about wrong: 'him' is Yuko's brother, not Hideo Shimada; Hideo is not in or meant by the line — `["Chapter 22", "a690dc68f72611c8e433ca81d526e08e4de9dd00cb751ac50badcda77b110d45", 99, 32]`
- `MN202` line classes, wrong: about wrong: line's main subject Shinichi is missing from the list — `["Chapter 7", "640d882e7e6dce2744347b4a1931b8713007adb180098bff58a365cc405f78ae", 292, 2]`
- `MN217` line classes, wrong: about: main subject traveling parasite (Jaw) missing — `["The Strange One", "537c7c4659fbbcc20061403ce3747ec51ca7ae1694eef04ff1b5aa00d12d496a", 1233, 0]`
- `MN235` line classes, wrong: about missing Shinobu — `["Secret Library", "82acf19ce5140d6b4ff62133708c2c24a5b507c0f956275596f6e3924c4ca867", 1155, 16]`
- `MN236` line classes, wrong: about missing Hinako — `["Secret Library", "5b6973755a5e3f1990c74b39510af8b88087094e4d2a860ff23b39113f41cde2", 1155, 18]`
- `MN260` line classes, wrong: about: line is about the scanner/civilians; City Hall not named — `["Yamagishi", "bb40aa34834dc7b35146a64d931391c8650dcb759b261d02f538d459497ea3b8", 1312, 14]`
- `MN271` line classes, wrong: about: line's main subject (the outside crew) missing; only 'parasites', the object, listed. Class event is fine. — `["Chapter 56", "c96c14f534590eff498600997efdfe7b5de23bcc7b40bc0a8cc15d2df5417b86", 252, 26]`
- `MN289` line classes, wrong: about: Yano is not named or meant in line 4 (only Shinichi and Shimada) — `["Yano", "cc80db415a2255605c932310ca3d05a30181f20229d301ffc543a725e6ec9163", 1324, 3]`
