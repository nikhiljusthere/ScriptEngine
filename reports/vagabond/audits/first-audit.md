# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 156 | 24 | 0 | 86.7% |
| events | 300 | 292 | 6 | 2 | 98.0% |
| line classes | 300 | 263 | 37 | 0 | 87.7% |

## Rows not marked right

- `CL5` claims (model), wrong: subject/object garbled: line says this led Takezo to train himself with nature; should be Musashi Miyamoto | train himself with | nature — `["Musashi Miyamoto", "2f6d1f21fd1e1fa7e3f727e5d5423d0717b165d309a717fc7c6ae53e048978e5", "This", "led to train himself with", "Musashi Miyamoto"]`
- `CL28` claims (model), wrong: wrong one: 'he' who lets go of the villager is Takezo (Musashi Miyamoto), not Matahachi — `["Musashi Miyamoto", "01484d43c3bbdc5046bb21793480ecd1446950b3ed8bda0d836e5026b99b34ae", "Matahachi Honiden", "lets go of", "the villager"]`
- `CL29` claims (model), wrong: object 'him' is plainly Takezo; should be Musashi Miyamoto — `["Musashi Miyamoto", "6501ed68d7226005804cefb98b5093ee140807d3d98f233e2771ae28e9823977", "Osugi Honiden", "cooks for", "him"]`
- `CL31` claims (model), wrong: object cut: Takuan states that Takezo is here; object should be the clause 'Takezo is here' — `["Musashi Miyamoto", "c21a14753d31ac1c8799f2c6ea237ea09b8d61ae800a7675d30d030a87357783", "Soho Takuan", "states that", "Musashi Miyamoto"]`
- `CL32` claims (model), wrong: missing object: Musashi thought Matahachi was his best friend — `["Musashi Miyamoto", "2131a6f4e4c4989048c3f1e337ba3f9cf084c6b0580c2d27510017283cf8e3d1", "Musashi Miyamoto", "thought", null]`
- `CL35` claims (model), wrong: missing object: Tenma tells the gang (to rape Akemi) — `["Chapter 4", "8fdf546e3af52f84081bc5693573414edfe72d093d9aa51348adad816c6519b9", "Tenma", "tells", null]`
- `CL41` claims (model), wrong: missing object: Tenki believes that Ittosai is going to attack — `["Ito Ittosai", "b1bb022bf5cbeed2323ce8851fa37e831526670a12695fc20204e3d1c97f2608", "Tenki Kusanagi", "believes that", null]`
- `CL55` claims (model), wrong: predicate cut: Musashi makes Inshun nervous — `["Musashi Miyamoto", "858b97fd2f3e81e72831c076223845bbccf15f29f5b470063526544dc7433c49", "Musashi Miyamoto", "makes", "Inshun Hozoin"]`
- `CL58` claims (model), wrong: 'that' is a pointing word; should be that he is Invincible Under The Heaven — `["Ito Ittosai", "748ba70f6c3c9f8f0b517994b5b5e77f9e5ea26c99493c2f43ec4086a96f4982", "Gonnosuke Muso", "claims", "that"]`
- `CL73` claims (model), wrong: missing object: Osugi remarks that his kindness is such that Musashi and she can't hope to match — `["Osugi Honiden", "1470ccba69f58cf92e24042ec84049cf582a64c11a727949f7d534c286c52ffe", "Osugi Honiden", "remarks", null]`
- `CL84` claims (model), wrong: missing object: Takezo approaches them (Kojiro, Ittosai and Gonnosuke) — `["Kojiro arc", "fa21759b361b2571f0cee23114f2e2e3ff5776ff3f644921333c68d1a60d186f", "Musashi Miyamoto", "approaches", null]`
- `CL88` claims (model), wrong: 'that' is a pointing word; should be that he is Invincible Under The Heaven — `["Kojiro Sasaki", "748ba70f6c3c9f8f0b517994b5b5e77f9e5ea26c99493c2f43ec4086a96f4982", "Gonnosuke Muso", "claims", "that"]`
- `CL94` claims (model), wrong: object 'it' is the small house (line 17) — `["Matahachi Honiden", "dc6e41b15b3def7384f0f4b8320ef662411a1fe23ab22aad596910498e6bdef0", "Takezō", "awakes inside of", "it"]`
- `CL105` claims (model), wrong: missing object: Jisai kills Fudo — `["Kojiro arc", "338361f0c36e91c8860d4812f5edd82cb35bc3d6ab2499a1de69881d0ddc0f28", "Jisai", "kills", null]`
- `CL109` claims (model), wrong: predicate cut: Matahachi calls Takezo crazy, not calls him — `["Chapter 7", "719acf1a2f4de2efd2d3022e96409bb7d9d496855c5075b7ffa9df242ef1b364", "Matahachi Honiden", "calls", "Musashi Miyamoto"]`
- `CL121` claims (model), wrong: missing object: mentions that Matahachi could leave — `["Chapter 3", "ce35dbea96b6e98e89df771bf0278dce7d23a7ec841623a4bf2e89594d5c59ec", "Oko", "mentions", null]`
- `CL125` claims (model), wrong: missing object: suspecting Matahachi's fame as Kojiro is a fraud — `["Matahachi Honiden", "e5d1def207a490b6fea62d9770d450e792755624a211ce366da8911ba64af5ce", "Gon", "starts suspecting", null]`
- `CL129` claims (model), wrong: missing object: watch Horikawa's mother pass away — `["Ryohei Ueda", "1a1301bec73abc1c36ff4c00d0a853e09b92517fff367379c668db69ed0844ca", "Ryohei Ueda", "watch", null]`
- `CL137` claims (model), wrong: 'his cheek' is Koun's cheek — `["Kojiro Sasaki", "fb7181f40973254b2d1f0976fbb5046d02ede94e7bd5fc4561c0db0f85b9487f", "Kojiro Sasaki", "pinches", "his cheek"]`
- `CL140` claims (model), wrong: garbled/turned around: Inshun became hated by his peers — `["Inshun Hozoin", "a4524e5d4265b8dc633321aa6fb3c6c13e5094fb9e2437888e2ffc8244fa6af7", "This", "caused to become hated by", "Inshun Hozoin"]`
- `CL149` claims (model), wrong: missing object: reveals that it was a ruse — `["Chapter 10", "0ce8911b9dc6977e88e5a3b211c572141d1b7bff74660aa3be9e384668e03a16", "Osugi Honiden", "reveals", null]`
- `CL150` claims (model), wrong: predicate cut: Rindo attempted to catch Kohei off guard (and failed) — `["Kohei Tsujikaze", "b3d276908cd6af91652fb41ef046980c5ebe34e03c4584a1f616b7fff55b9174", "Rindo", "never could", "Kohei"]`
- `CL163` claims (model), wrong: 'them' is the errant swordsmen — `["Agon", "f12585fc60daa6434793a02487cd476731ef5e66d718e54697e62cf0ca6257e6", "Agon", "defeats with ease", "them"]`
- `CL168` claims (model), wrong: 'it' is Inshun's spear thrust — `["Hozoin arc", "c0f93dc1b5a49cf7fc525078f1eb2d4ae337ee5b8f895feeb57488f572c714f4", "Musashi Miyamoto", "dodges", "it"]`
- `EV53` events, wrong: killed needs an object; self-directed act stated: Akemi | killed | Akemi — `["Akemi", "Akemi", "killed", "Akemi", "She then kills herself by jumping off a cliff"]`
- `EV68` events, wrong: object is the place left, Miyamoto village, not the character Musashi Miyamoto — `["Matahachi Honiden", "Matahachi Honiden", "departed", "Musashi Miyamoto", "He had previously left his village of Miyamoto"]`
- `EV92` events, unsure: 'the Yagyu' is a group; members Hyogonosuke/Sekishusai are named only in the following sentence (rubric 1 expands to the sentence or the one before) — `["Yagyu arc", "Soho Takuan", "met", "Hyogonosuke Yagyu", "Takuan visits the Yagyu"]`
- `EV93` events, unsure: 'the Yagyu' is a group; Sekishusai is named only in the following sentence (rubric 1) — `["Yagyu arc", "Soho Takuan", "met", "Sekishusai Yagyu", "Takuan visits the Yagyu"]`
- `EV137` events, wrong: object is the arc page 'Baiken arc'; should be Baiken Shishido (arc pages are never an end) — `["Musashi Miyamoto", "Musashi Miyamoto", "killed", "Baiken arc", "who were killed by him"]`
- `EV141` events, wrong: object is the arc page 'Baiken arc'; should be Baiken Shishido (arc pages are never an end) — `["Musashi Miyamoto", "Musashi Miyamoto", "met", "Baiken arc", "He meets the people who were killed by him"]`
- `EV237` events, wrong: 'Tenma and his bandits showed up' names no one met in the sentence ('their stay' only); rubric 6: no met row — `["Musashi Miyamoto", "Tenma Tsujikaze", "met", "Matahachi Honiden", "Tenma Tsujikaze and his bandits showed up"]`
- `EV294` events, wrong: duplicate of EV293 in the same window with reversed direction; fought is one row per pair (rule D.9) — `["Chapter 13", "Kohei Tsujikaze", "fought", "Musashi Miyamoto", "Kohei swiftly cuts Takezo's wrist again"]`
- `MN21` line classes, wrong: class: a quoted line of dialogue given as a quote (Quotes section); should be trivia — `["Inei Hozoin", "fe3eac72d73f0c59eabdc3eb21e63863ed1e51b93d985f9833b906139f892f56", 1110, 1]`
- `MN52` line classes, wrong: about: main subject Ito Ittosai (who names the style) missing; add Ito Ittosai — `["Kojiro Sasaki", "ef3cb5cee8280fdebd0026aa9fc86ac8826c0d8a850d2c474b63077b42a8cd90", 1188, 2]`
- `MN56` line classes, wrong: about: line's subject Inei is named but missing; should be Inei Hozoin — `["Chapter 75", "594e3f5655b601376a88e9f40a6e2696d0ca4fb54a44db5b92d50cea77e54e89", 939, 10]`
- `MN78` line classes, wrong: about: line's main subject Ichizo is missing; add Ichizo — `["Kojiro Sasaki", "841eb86db90f7aa7681f605e4573f8e61c67937c82881067b5285e60b2bda1dd", 1190, 13]`
- `MN79` line classes, wrong: about: line is about Koun being killed; Kojiro not in line, should be Koun — `["Kojiro Sasaki", "8ffbb0e0e4c50301520be519443520b13e6576f9f1338c1d1e59aaca2e40c8e4", 1190, 17]`
- `MN87` line classes, wrong: about: Itakura (co-subject, named) missing; add Itakura Katsushige — `["Post-Yoshioka arc", "b05525d02174f4ed63c3fa6a915f7b3f30e0c313d0142971a18f69ca6e467269", 1290, 10]`
- `MN90` line classes, wrong: about: Matahachi is not in line 19 (he is in line 18); drop Matahachi Honiden — `["Chapter 12", "4ab146277f4e9acbc1364bca09581baf231e983c324810491bc0b268f4af84fa", 108, 18]`
- `MN101` line classes, wrong: about: line 5's main subject Tenki (Tenki Kusanagi) missing — `["Matahachi Honiden", "f0e1bfb60ed78d8d7bccf80ac9f1bf6c919f93e06046221f5c99ac64031a90a3", 1224, 4]`
- `MN105` line classes, wrong: about: main subject Shojiro Kai (who challenges him) missing — `["Matahachi Honiden", "d3f2363212863a219746ec800df3d4b83e0775906f6d41c2dc1af0669e4ea3f1", 1224, 16]`
- `MN110` line classes, wrong: about: main subject Ito Ittosai missing (no one listed) — `["Kojiro arc", "e37725a5b660652f1b48772ef0c043f5d149a5942551c1073f6148d8af393730", 1203, 8]`
- `MN120` line classes, wrong: about: main subject Iori missing — `["Musashi Miyamoto", "0625355b6ff9fa19effea7cda6ec7b18ddc6a07f92ea47a1ba69c5f6e71a07b6", 1253, 3]`
- `MN145` line classes, wrong: class: quoted letter text given as a quote -> trivia (or event of Otsu reading), not standing state — `["Chapter 10", "6a1812bcbddaca7c2732f3dd2788d40b5d1693b4efda9bbdbe7b3d896eeeaf34", 42, 5]`
- `MN147` line classes, wrong: about: Tenma Tsujikaze missing (no one listed) — `["Chapter 5", "74d1e611f93e1dc155fa4957936a3f2afaa7a8e8ee894d8f6fa8efa18c342aaf", 855, 0]`
- `MN148` line classes, wrong: about: Musashi Miyamoto (Takezo) missing, Tenma also named — `["Chapter 5", "53da3a23a268ef6f004bbb65a9d06e9088776000621eb10a9e25142905880139", 855, 1]`
- `MN149` line classes, wrong: about: Tenma Tsujikaze and Musashi Miyamoto (Takezo) missing — `["Chapter 5", "7fd37ff84a7b468d86be10374f36f4e039bcc59c60a461d115a2147e36b52a54", 855, 4]`
- `MN150` line classes, wrong: about: Musashi Miyamoto (Takezo) and Tenma Tsujikaze missing — `["Chapter 5", "97ec68b91eca9d8ef2c1774c7a682e6154a48d7da43c29d83429325770337897", 855, 5]`
- `MN156` line classes, wrong: about: main subject Kojiro Sasaki missing — `["Ito Ittosai", "3c44b302d7bb9331240eca9d1e63c69fbdacc7c401c8d481b17518bac2ebb237", 1134, 15]`
- `MN161` line classes, wrong: about: Denshichiro Yoshioka missing (no one listed) — `["Second Yoshioka arc", "bc499d2d3bf64c5a32508a37a33720045f6a48079792c36a604109e4c87224e5", 1319, 8]`
- `MN175` line classes, wrong: about: main subject Kojiro Sasaki missing — `["Kanemaki Jisai", "2ede37393aa905d55788d827f5467e1a42bba674b59901b651cae220af5fa479", 1156, 40]`
- `MN189` line classes, wrong: about: main subject Munisai (Shinmen Munisai) missing — `["Musashi Miyamoto", "ebeadd9627a977119c5af6ae08a686f6b59a89046fc98f54ca45ccfa8d743a2b", 1254, 18]`
- `MN193` line classes, wrong: about: main subject Shojiro Kai missing — `["Baiken arc", "3186bc85000e8ddd558b3e428667df0e587e2540e9c26ff9e9230297022c22c3", 26, 9]`
- `MN204` line classes, wrong: class: line is the novel's version (adaptation difference), trivia not event — `["Osugi Honiden", "620b19665db7cf77051a084a0456d5d2b04b9f7f5b8c33716eeb67ab87b3d398", 1271, 6]`
- `MN206` line classes, wrong: about: line's subject Gonnosuke Muso (Musou Gennosuke) missing — `["Kojiro Sasaki", "b34c984be740c07570c8ac5d2cb61ea6196a03681f1a5286458e34eda1b7407e", 1192, 1]`
- `MN221` line classes, wrong: about: Shinjiro (Shinjiro Magaki) is the named subject, missing — `["Kojiro Sasaki", "6d70aeb12acd85461c6e5953a0e13516239a3ec2a251acc897e5679be611ff49", 1189, 8]`
- `MN222` line classes, wrong: about: Shinjiro and Ugen named, missing — `["Kojiro Sasaki", "84ff44ce6ab4d831e8cb264a18c977e44549f682372e5ec0f7bba1ce8435582b", 1189, 19]`
- `MN224` line classes, wrong: about: Ito Ittosai (and Kojiro) named, missing — `["Denshichiro Yoshioka", "cc0b14c448eb105464e0719e4b31fe53e1badfc3d2da9fdbbdc32ac10c66bbd4", 1037, 10]`
- `MN225` line classes, wrong: about: Kojiro Sasaki (main subject) and Ito Ittosai missing — `["Denshichiro Yoshioka", "f7518cdac601b93793f20088ba2f248047068c2d9b0ffed2d7fa3b3bdefcb9bb", 1037, 12]`
- `MN226` line classes, wrong: about: Kojiro Sasaki missing — `["Denshichiro Yoshioka", "271aa6bd509481a94d22826286c9941c8ee2569eebc2f964422a68837ff47347", 1037, 16]`
- `MN232` line classes, wrong: about: Hikita Bungoro named subject, missing — `["Inei Hozoin", "118dd3c2822f6c0dc0fcdfc7d0dfcd10f9c6325eecb3623fcce85791dc87bebb", 1103, 14]`
- `MN242` line classes, wrong: about: Kojiro Sasaki missing (also a caption, trivia would fit better) — `["Hosokawa arc", "8681959a1130ff6249fbb097ea75a60bcab16f9db82f699f7923d20e981f3bb0", 1077, 0]`
- `MN243` line classes, wrong: about: Tadaoki (and Kojiro) named, missing — `["Hosokawa arc", "0f1b812d7029e3049abd7c7c4139a4a68cee1307aed22883d8c3cedeeaa041d0", 1077, 2]`
- `MN264` line classes, wrong: about: Kanemaki Jisai (and Fudo) named, missing — `["Kojiro Sasaki", "75b9498cc4d6ea27ac146cfc83be319173ebfe380c98feb9ce06465de30cc663", 1186, 16]`
- `MN266` line classes, wrong: about: Koun and Shinjiro named, missing — `["Sadakore", "c053c7c00d98dd7c783f7062e1a8fe91d35ec1bc507973d2c6a0a8bc106bb805", 1309, 5]`
- `MN280` line classes, wrong: class: a quoted line in a Quotes section, trivia not trait — `["Soho Takuan", "4773d2bd1c5a9437c2e29d6da1366ea72c62ca218a32eaabe9616eee9e160ede", 1350, 1]`
- `MN284` line classes, wrong: about: Ito Ittosai named subject, missing — `["Kojiro arc", "37e86bfc8d0d1dc8a6ca59c6a1e017f5a97364b175bb4a3ad22d11003f9cab99", 1202, 8]`
- `MN286` line classes, wrong: about: Kojiro Sasaki named and the line's topic, missing — `["Kojiro arc", "f25be9ecb462f88ad05aea13595c16381dd670f4cac1d5b55c831050361deb52", 1202, 14]`
- `MN287` line classes, wrong: about: Kanemaki Jisai named subject, missing — `["Kojiro arc", "7aa09b0bf1621422fd0b8f04885648e3879c9635bbb87b382e8a7dbe92ac6e49", 1202, 19]`
