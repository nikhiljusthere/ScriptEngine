# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 150 | 30 | 0 | 83.3% |
| events | 161 | 159 | 2 | 0 | 98.8% |
| line classes | 300 | 256 | 43 | 1 | 85.6% |
| relations | 159 | 156 | 0 | 3 | 100.0% |

## Rows not marked right

- `CL18` claims (model), wrong: 'those' is nameable: his vampiric abilities — `["Kyouichi Mejiro", "bfb24c1f018acf380ef7a4941272070f84012204ca832ca78165e6d83c5a80f8", "Kyouichi Mejiro", "never got to make use of", "those"]`
- `CL19` claims (model), wrong: line only says he must discover things before he can heed it; not said to happen — `["Call of the Night (Anime)", "9ff1886d173ec2e63c15f09a8abfd0ec33bd9fbd9cf3d5b29abcac2203bb0ee9", "Kou Yamori", "can heed", "the Call of the Night"]`
- `CL22` claims (model), wrong: 'it' is nameable: placing the walkie-talkie on Akira's postbox — `["Akira Asai", "f1e83017d3f8bd118ae2b6cba8d522476b8a0e55304a14a7459ed1f28cd27dc6", "Kou Yamori", "did it accidentally", null]`
- `CL23` claims (model), wrong: object missing: Akira Asai (they met again) — `["Akira Asai", "3db322835bafd36a79d39c76db5853f3b943c1e4364f709cd95da90c6fdbc8c4", "Kou Yamori", "met", null]`
- `CL24` claims (model), wrong: object missing: interfered with Seri Kikiyou — `["Seri Kikiyou", "aa9f9e8da1ebd30f4fe5132c99eb07d7fb7271cd6b6f36503f21debd989d03b1", "Kou Yamori", "interference", null]`
- `CL26` claims (model), wrong: predicate cut: saw him as a nuisance — `["Seri Kikiyou", "aa9f9e8da1ebd30f4fe5132c99eb07d7fb7271cd6b6f36503f21debd989d03b1", "Seri Kikiyou", "saw", "Akihito Akiyama"]`
- `CL31` claims (model), wrong: object should be Kiyosumi Shirakawa ('she' in predicate) — `["Chapter 18", "0a71d230c6d24cad01da66056a058752500b2f00cc2a4201bb398812aec42c02", "Kou Yamori", "makes sure she doesn't die", null]`
- `CL33` claims (model), wrong: object missing: Kabura Honda — `["Nazuna Nanakusa", "bcd16838c3164ef9b8835f4ecfdd73259f1fc5f150fa0a9ae8e345ae3f698e7d", "Nazuna Nanakusa", "was very clingy to", null]`
- `CL54` claims (model), wrong: wrong object: 'her' is the client Kiyosumi Shirakawa, not Kou — `["Episode 5", "41b95ae50ccee3e92f78ac4d2fdbdf11b7b258e36abd2a52dfe9a987e5e24015", "Nazuna Nanakusa", "can't let go", "Kou Yamori"]`
- `CL58` claims (model), wrong: subject should be Anko (Kyouko Mejiro), who chanted the song — `["Call of the Night: Paradise Arc", "e1b8340cc7fae9b0ac7803a5b5753c2156e1fc7b5a4ccbecb384f31947c0cddb", "the song", "revealed", "the truth"]`
- `CL59` claims (model), wrong: 'This' is nameable: Ko's remark (Kou Yamori) — `["Call of the Night: Paradise Arc", "e43685cb615ab666cdb6aa160263a5ed35a57f21c2a0bc66a16fc638a852dc5e", "This", "prompted", "Shio"]`
- `CL67` claims (model), wrong: object missing: his mother (Kei) — `["Chapter 200.5", "d35e132b96ebd0725d0c1ed361e1743b6ce9cea488a3497eac20b8fc9881962f", "Kou Yamori", "asks", null]`
- `CL68` claims (model), wrong: 'new ones' is nameable: new questions — `["Volume 12", "766daf3041d930e1820bbcd932a8ed58c949e78047f8f9a3426e1b01055f6e80", "new ones", "arise", null]`
- `CL72` claims (model), wrong: object missing: the drunk men — `["Episode 1", "4c2bd4d1f70abe0ceea92e7bd7424ead01088b682ec6c3f27fb8c8317f86c14f", "Nazuna Nanakusa", "tells", null]`
- `CL93` claims (model), wrong: object missing: they try to impress her = Kabura Honda — `["Kabura Honda", "798406e9dc3dc5aff4bccf49c9d79ae7ee1d7553962005a4a8338f0a53f4e8ad", "Kou Yamori", "try to impress", null]`
- `CL94` claims (model), wrong: object missing: let go of Kiku Hoshimi — `["Kyouko Mejiro", "b21d6920a6b8c69698e0ed3e9761af79f26532c9dc2f2000920f882053f7e691", "Kyouko Mejiro", "let go of", null]`
- `CL99` claims (model), wrong: object missing: drafts him = Ko (Kou Yamori) — `["Volume 2", "c648407807de4b6e547418b923a3e16649ea4c8322c0d2c9068363aae0c3abe4", "Nazuna Nanakusa", "drafts into temping for her", null]`
- `CL108` claims (model), wrong: subject 'they' is a pointer (Nico/the vampires); predicate cut and conditional: can't allow him to keep seeing Nazuna — `["Episode 7", "b45b4ff54f5fda19c24e638c4e062e9b71dd8d3b0a87d1833d4463acc6397271", "they", "can't allow", "Kou Yamori"]`
- `CL109` claims (model), wrong: subject 'they' is a pointer: the other vampires (Nico, Midori, Hatsuka, Kabura, Seri) — `["Episode 7", "b05b989b714483b3a0cf9c1e89a14545d66269362279c0c36888f8f8d90124c7", "they", "want to know how she will make him fall in love with her", null]`
- `CL111` claims (model), wrong: object missing: states she told him if he wants to fall in love to go ahead — `["Episode 7", "92a3fbcfdac26e856903d8274a0e63956b8aaed40f30b820466aaa6927d2f509", "Kou Yamori", "states", null]`
- `CL114` claims (model), wrong: object missing: explains if Nazuna can't control herself he needs to be stronger — `["Chapter 200", "0d569f548346c674b521bf6330431f7746dfcdfe5bd6cdbb48e84f877bd98dec", "Kou Yamori", "explains", null]`
- `CL119` claims (model), wrong: object 'them' is a pointer: Hatsuka's offspring (the three adults) — `["Episode 13", "bba5f019bbb0f0315cf3788c05d5e825d9a30805ab7d5cca5a7de514dfec1ae9", "Hatsuka Suzushiro", "tells", "them"]`
- `CL120` claims (model), wrong: object missing: that Hatsuka is actually a man — `["Episode 13", "0dcb7aa802174a7b6f8ccc5dfb501a3143714ec33265c614a72cf9851fe4edb0", "Kou Yamori", "is then shocked to learn that", null]`
- `CL129` claims (model), wrong: object missing: guesses he must have some complicated reasons — `["Episode 6", "1b8c7cef74ae7ccc5135e49a9c010cb7101bd95af76211494946ece9192d4e7a", "Kiyosumi Shirakawa", "guesses", null]`
- `CL146` claims (model), wrong: object missing: turns to see Kiyosumi Shirakawa — `["Episode 7", "184e76a2de6fd7bf939a77c1d4ad48c64eb53eb93f20ce5d9c65f1d7b2e3b3a6", "Kou Yamori", "turns to see", null]`
- `CL147` claims (model), wrong: object missing: wonders if he should run — `["Episode 7", "184e76a2de6fd7bf939a77c1d4ad48c64eb53eb93f20ce5d9c65f1d7b2e3b3a6", "Kou Yamori", "wonders", null]`
- `CL148` claims (model), wrong: 'the girl' is Seri Kikiyou (named line 34): cuts Seri Kikiyou's arm — `["Episode 7", "4b02873e488ed9692bdf4aa6666a90c8c82e4e4ba1fc5d216ef358349f1dbedc", "Nazuna Nanakusa", "cuts", "the girl arm"]`
- `CL149` claims (model), wrong: group description where the passage names them: Nico Hirata, Midori Kohakobe, Hatsuka Suzushiro — `["Episode 7", "392163ae42c0703ebf71014069c255690cde383e0fabf5158ca8d709a1a1e276", "three more women", "wait", null]`
- `CL168` claims (model), wrong: object missing: reveals the conditions to not kill Kou are for Nazuna to make him fall in love with her — `["Episode 13", "217a0e6187a44a798d62671531ee6e292a4925ae8287f15b422da8bc862f0437", "Nico Hirata", "reveals", null]`
- `CL178` claims (model), wrong: object missing: wonders what they are playing hanky-panky — `["Episode 3", "447a4ac550553dad9e8ac21e842092ac364170eb234cbe1dfbc7ce68feb6b8d9", "Nazuna Nanakusa", "wonders", null]`
- `EV90` events, wrong: object field holds two names 'Kei Yamori | Kou Yamori'; passage's 'him' is Kou Yamori only, should be Kou Yamori — `["Chapter 1", "Nazuna Nanakusa", "met", "Kei Yamori | Kou Yamori", "Nazuna Nanakusa approaches him somewhat menacingly"]`
- `EV149` events, wrong: rubric 6: 'Anko entered the scene' names only Lady Ushio in the sentence; Kou is not named or spoken to there, so should be Kyouko Mejiro met Lady Ushio — `["Call of the Night: Paradise Arc", "Kyouko Mejiro", "met", "Kou Yamori", "Anko entered the scene"]`
- `MN1` line classes, wrong: about: Ko (Kou Yamori) is named as the line's subject and missing — `["Call of the Night (Manga)", "ac308b19049c2a3c74153368484fd4d50b6a34e74bbb1b0f316fc22e4572836e", 80, 1]`
- `MN5` line classes, wrong: class: a beat in the scene (Kou does not understand her), event not standing state — `["Episode 3", "0ceea38c20d8f72dada566f91a398ee2df5367f510de4002ac0b23aee0f168d3", 1014, 35]`
- `MN11` line classes, wrong: about: Anko (Kyouko Mejiro) is one of the four characters the added shots show, missing — `["Episode 13", "1beb19daa9e5edb196323e7a58167e804f1af5a2739745f926f00f1e231fb59d", 998, 11]`
- `MN18` line classes, wrong: about: Anko Uguisu (Kyouko Mejiro) is in the character list, missing — `["Chapter 43", "3f6a8cd2f77aafc53c4f45f2583af201e6c6d299498ed3ebf4f6192e40e749bf", 701, 0]`
- `MN27` line classes, wrong: about: Kei Yamori is the line's subject and missing — `["Chapter 200.5", "55369af7417f479d9df184e6447f6469aba22153272d4b1231c040bdfcf2ddd8", 577, 1]`
- `MN30` line classes, wrong: about: Mei Shintani / Satsuki is the line's subject and missing — `["Call of the Night: Paradise Arc", "98f0c0dbe915ad7b785524b24865c0855c14db8ef8c5537e79c97eb0ed7f9c34", 105, 24]`
- `MN31` line classes, wrong: about: Inamura (and Mei, 'her') named; list is empty — `["Call of the Night: Paradise Arc", "ee900f395420d2d0f214e4915141f459b017d1486d17e99469617b73ab1b0c72", 105, 26]`
- `MN32` line classes, wrong: about: Shio Arashima (Lady Ushio) is the line's subject and missing — `["Call of the Night: Paradise Arc", "1912fcd7a856b80918668e16853ec308f57e555a81ed916e2b14a97f3be1c219", 105, 36]`
- `MN33` line classes, wrong: about: Ushio (Shio Arashima) and Mei Shintani are named; list is empty — `["Call of the Night: Paradise Arc", "bfd170b3a727d20252c569889fb5fb51c2aeaba731af98edba3d20e5b488b2b5", 105, 40]`
- `MN51` line classes, wrong: class: Kou perceiving the vampire teacher in the scene is an event, not a trait — `["Episode 11", "6bac4bac8fb5b079eead611c51b783986d78b14ab5c678ed07a03847a2a66c66", 981, 41]`
- `MN56` line classes, wrong: about: 'Kotoyama's Call of the Night' is the manga, not the anime — `["Kotoyama", "154ba46ce983cf99b159142465b0bed98b46177dd1cd9ce1a208bddcd6296e02", 1151, 0]`
- `MN57` line classes, unsure: about: the 2020 music video may be the manga's, not the anime's; passage does not say — `["Kotoyama", "620834e4c4759ed8e24a56cb63fee1e9169a120d5307bd8e3ce0782d3a42db5d", 1151, 2]`
- `MN61` line classes, wrong: about: Anko (Kyouko Mejiro) is the line's subject and missing — `["Episode 11", "a9029afb0dc5d934acbb1b6589bade1b9cb43bf5ca60d61b207e6b0405bd31ad", 981, 14]`
- `MN84` line classes, wrong: about: Anko Uguisu (Kyouko Mejiro) is in the cast list, missing — `["Call of the Night (Anime)", "40d96ecbfbbe9a0ad925118b43a573e78a395ba54c9e0582ec50ebd874491660", 53, 0]`
- `MN85` line classes, wrong: class: a quoted line of dialogue (lead quote), trivia not event — `["Kyouko Mejiro", "f1c725c78564958aadef041af1d307f391aa2b467d366fbce3aeae817e876e33", -241, 1]`
- `MN98` line classes, wrong: about: Anko (Kyouko Mejiro) is the line's subject and missing — `["Nazuna Nanakusa", "54317509ac27c37760674e448069cc54c9e94152094003f94305704cf43b4978", 1311, 27]`
- `MN102` line classes, wrong: class: line is a quoted dialogue fragment (trivia); about: Akira Asai not named in the line — `["Akira Asai", "78e356b30c2f46b98fffe3e0eeae21a40f72061515eae9249940112959d4d9c1", -2, 2]`
- `MN105` line classes, wrong: about: main subject Ko (Kou Yamori) missing — `["Call of the Night (Manga)", "d500f96c8e1f725d48d5dccc75d273f15ee5546b042cdec4a86b47435b180451", 82, 0]`
- `MN106` line classes, wrong: about: main subject Kyoko (Kyouko Mejiro) missing — `["Call of the Night (Manga)", "aaba68565d1d0d8a09013722c75ae591994815da18e81c666b50a5018045f5c5", 82, 1]`
- `MN144` line classes, wrong: about: main subject Kabura Honda missing — `["Kabura Honda", "bb59b7dba1341108479b9b3ffa34da1b39c9ea5b36fbac84e593d8d6afc3d2bc", 1112, 3]`
- `MN145` line classes, wrong: about: main subject Kabura Honda missing — `["Kabura Honda", "7ce0ecd88a06601a3a33df8999cb3c6fbadbdc01350bced84d7b6c95fec17a7d", 1112, 6]`
- `MN147` line classes, wrong: about: Anko Uguisu (Kyouko Mejiro) is in the cast list but missing — `["Call of the Night Season 2 (Anime)", "79dd6741546230af8802306a0db1a0a0581109c13dc54dcaf72eae8599a1dc63", 94, 0]`
- `MN172` line classes, wrong: about: Ko (Kou Yamori) is named and missing — `["Volume 15", "8b0c7ec2964c92fe8e28b7d0f45a8519753ddc9f0c9219c4591ae6a721ff9cc9", 1425, 1]`
- `MN174` line classes, wrong: about: main subject Ko (Kou Yamori) missing, also Kiku Hoshimi — `["Call of the Night (Manga)", "d89ef17b3b8bf10f7333ef2e3665d3bc53e3fec725f17a25f0824e6cc2a9fca6", 70, 5]`
- `MN188` line classes, wrong: about: main subject Kyoko (Kyouko Mejiro) missing — `["Call of the Night (Manga)", "bf48c3bbb1f6377fc5fd9de923142f1c62f1635600354adfdd530cf093416a52", 75, 0]`
- `MN189` line classes, wrong: about: Ko (Kou Yamori) is named and missing — `["Call of the Night (Manga)", "89969a8dcc63619a1870485bde152ef7ae9d2ec3440293814653bcdef50ee5e6", 75, 2]`
- `MN193` line classes, wrong: about: Ko (Kou Yamori) missing (also Kyouko Mejiro) — `["Volume 11", "d12b234cf4a3a9d358cd2f6b5830b6c2a17a22fb7800d06bfe701de9c8275cf3", 1405, 0]`
- `MN194` line classes, wrong: about: Ko (Kou Yamori) is named and missing — `["Volume 11", "559d517049113b77bc010b29e4f848ac63d0c6c60e72e1c4df65732c88d4a7f5", 1405, 2]`
- `MN195` line classes, wrong: about: Anko Uguisu (Kyouko Mejiro) missing — `["Chapter 36", "c108dfd778fa7e9fa3aa257ea64d98b375ce72345b9e4178572ad93d4c850681", 667, 0]`
- `MN198` line classes, wrong: about: Kou Yamori not in the line (generic boyfriend) — `["Lira Echigo", "0348b007528c0f4c04b780b6c6dedfd7933553c6b460681e3afe931156952f0d", 1217, 10]`
- `MN217` line classes, wrong: about: line names Anko (Kyouko Mejiro) as subject; she is missing — `["Call of the Night Season 2 (Anime)", "11bcf9bdf5a316b5b0e0d18bfbb0f9a614a71ded1758a340f911a60199e5edae", 92, 9]`
- `MN220` line classes, wrong: class: a hope he states in his letter, an event, not a trait — `["Mahiru Seki", "87df5a72e93e22622848b28dd12b43865440818f270f8a0daed036c9c16a645f", 1241, 9]`
- `MN222` line classes, wrong: about: Kabura (Kabura Honda) is named and agrees; missing — `["Kabura Honda", "fd1521ed5c36fa14f71c89bae49b57cc19c3ba6712fbaa2adf61713952f696ba", 1113, 1]`
- `MN227` line classes, wrong: class: Anko telling Kou what she will do, an event in the summary, not a standing state — `["Episode 12", "4948df0d47bbb105dc112467b6f8f503b675d2512550463a7471cf85bad714d8", 989, 50]`
- `MN230` line classes, wrong: about: Kabura Honda listed in the cast line but missing — `["Chapter 58", "4773f485a5aaa2315543e9a620a61518e4598c4ae84c48c6d236bcc1ff2604ce", 767, 0]`
- `MN231` line classes, wrong: about: Kiku Hoshimi named (knives thrown at Kiku) but missing — `["Kyouko Mejiro", "a8a010612cc7cf47b1b72657e6c507c85a84211f25b23fcb33681ac74384c38d", 1209, 7]`
- `MN232` line classes, wrong: about: subject is Midori (Midori Kohakobe), missing — `["Episode 10", "087770289715be388fee4a81ebbd023e7f94b944d6fc0aa0494d8d798f6c62d5", 973, 1]`
- `MN233` line classes, wrong: class: a reference in another work, trivia not event — `["Weekly Shōnen Sunday", "7916561452a7887488a35a6d1648181dc9b5cec79cbcce9ac375a7d453c6f1a3", -281, 4]`
- `MN242` line classes, wrong: about: Kiku Hoshimi named (delivered flowers to Kiku) but missing — `["Mahiru Seki", "2a90cb442f7ad472d3441134d4803e5c1473edf8b8dd4969c4e9905795aa0491", 1239, 0]`
- `MN259` line classes, wrong: about: Kou Yamori, Kyouko Mejiro and Kiku Hoshimi are named; list is empty — `["Volume 16", "6c3eda22aa92c11a36a6749493f341637a663bf43dfe00760c09fe722ca495ff", 1430, 6]`
- `MN267` line classes, wrong: class: 'Vampire.' is an image caption, trivia not standing state — `["Kyouichi Mejiro", "f3f15472139b252fa60822163e18847e96e31e906f80fa330687224eab92562f", 1188, 5]`
- `MN274` line classes, wrong: about: Kabura (Kabura Honda) is the subject, missing — `["Episode 7", "228bde0f9fe1aeb2dbb79c7907b96e904860d3bfc42980938155a1ed0bf99e25", 1046, 64]`
- `MN289` line classes, wrong: about: Kabura Honda listed in the cast line but missing — `["Chapter 63", "b8ca5c1e105d2293eeb254eb115dd32b64453ebed3ecb908d34a2fcd3bb05756", 791, 0]`
- `MN300` line classes, wrong: about: Kiku (Kiku Hoshimi) is the main subject, missing — `["Call of the Night (Manga)", "b8698e7f9616af94ef686b1ef349c4cacf232f811b3ca448342a178f45b18a48", 78, 3]`
- `RL12` relations, unsure: label says only 'Former Attempted Victim and Former Attempted Killer' (attempted-kill events), not Enemy; standing enmity not stated — `["Kyouko Mejiro", "enemy", "Akihito Akiyama", "Akihito Akiyama - Former Attempted Victim and Former Attempted Killer"]`
- `RL148` relations, unsure: "Mistress" listed beside "Love Interest" may mean master (subordinate right) or lover; the line alone does not settle which — `["Azami", "subordinate", "Kiku Hoshimi", "Kiku Hoshimi † - Love Interest, Savior, Mistress and Temporary Enemy"]`
- `RL152` relations, unsure: "Mistress" listed beside "Love Interest" may mean master (subordinate right) or lover; the line alone does not settle which — `["Haruka Nanakusa", "subordinate", "Haru Nanakusa", "Haru Nanakusa † - Love Interest, Savior and Mistress"]`
