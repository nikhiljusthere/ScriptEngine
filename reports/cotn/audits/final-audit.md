# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 173 | 7 | 0 | 96.1% |
| claims (reader) | 120 | 108 | 9 | 3 | 92.3% |
| events | 161 | 156 | 2 | 3 | 98.7% |
| line classes | 300 | 280 | 20 | 0 | 93.3% |
| relations | 159 | 158 | 1 | 0 | 99.4% |
| state changes | 23 | 18 | 5 | 0 | 78.3% |

## Rows not marked right

- `CL38` claims (model), wrong: object missing: line names what he recounts - 'the tale of his life' — `["Chapter 28", "07b8c8f73fdb3fe801ed93f205a4e2b9e7de291e54106acf6b430892f840e405", "Akihito Akiyama", "recounts", null]`
- `CL44` claims (model), wrong: predicate cut: Mahiru was happy that Kou came to see him; object should be the clause — `["Mahiru Seki", "c4baf3af424b38a616e0dafa0dc5c651aeea7146e729cc6cad4f4e7599c82d97", "Mahiru Seki", "was happy that", "Kou Yamori"]`
- `CL50` claims (reader), wrong: wrong object: he bid farewell to her = Akira Asai, not 'Chapter 6' — `["Mahiru Seki", "fd0ccb6f20e8891800ff6baf4ace47fa93c1291b11eb11b2ec73f72472251e4b", "Mahiru Seki", "bidding farewell", "Chapter 6"]`
- `CL51` claims (reader), wrong: wrong subject: the one who fell in love is Kabura's late first love (Haru), not Haruka Nanakusa — `["Kabura Honda", "3b8c7eab9c695cf70233d3148afc9d99dad2c3e85c0c90410972b31d77354352", "Haruka Nanakusa", "fell in love with", "someone else"]`
- `CL54` claims (model), wrong: object garbled: Kou wonders why (she waited to be hit on); the girl's explanation is not what Kou wonders — `["Episode 7", "ce22abf657bea0aaf62b8540acfcb17533cc3e1c765f3d504aa31bf70e0663e2", "Kou Yamori", "wonders", "why and the girl explains it’s because she is bored `
- `CL55` claims (reader), wrong: missing object: the girl (Seri) explains it's because she is bored and messes with guys to kill time — `["Episode 7", "ce22abf657bea0aaf62b8540acfcb17533cc3e1c765f3d504aa31bf70e0663e2", "Seri Kikiyou", "explains", null]`
- `CL75` claims (model), wrong: object should be the alias Anko Uguisu; storing the page name makes the alias row vacuous — `["Nazuna Nanakusa", "abe4808bb73142976de062302b7687a5edd5b0c44a71c841ecde25a1c79ba65c", "Kyouko Mejiro", "went by the alias of", "Kyouko Mejiro"]`
- `CL87` claims (reader), wrong: not said: only a conditional threat (they will kill him if he doesn't choose); condition dropped — `["Episode 7", "4aeaff151b0e84d2294f5d276b33501287b2c70c39ed439a6187ba6bbe17f300", "Midori Kohakobe", "will kill", "Kou Yamori"]`
- `CL88` claims (reader), wrong: not said / cut: they can't allow him to keep seeing Nazuna, only if he has no intent to turn — `["Episode 7", "b45b4ff54f5fda19c24e638c4e062e9b71dd8d3b0a87d1833d4463acc6397271", "Midori Kohakobe", "can't allow", "Kou Yamori"]`
- `CL151` claims (reader), wrong: line says she was NOT able to understand that; negation dropped — `["Kyouko Mejiro", "e92b7fa4691198c16b051c597cb92c8baa3150f84e52a761da5da82ce3e5a2d4", "Kyouko Mejiro", "was able to understand", "that my father was wrong for f`
- `CL165` claims (reader), wrong: object missing: the stranger warned them (Kyouko Mejiro and Kou Yamori) not to mingle with the cult — `["Call of the Night: Paradise Arc", "38a718a5e3fdf651962357dedfe50a2e67fd9f2c0522c0bec1a643430e2647b7", "The Stranger / Ushio's Childhood Friend", "warned", nul`
- `CL186` claims (reader), unsure: passage says only 'a Cute Girl from Ko's past'; it does not name Akira — `["Volume 1", "6ed6688a4bf88f90c7ad895693fd6ed535f29f95556c7ccb1d571ffd0e952757", "Akira Asai", "shows up", null]`
- `CL197` claims (reader), unsure: passage says only 'her friend' (Akira's friend); it does not name Sakura Asakura — `["Akira Asai", "3be779f47f7d48a156a4cdc68426e05ec599121289a059f5fbc4f7a5ef78a167", "Sakura Asakura", "was rejected", null]`
- `CL222` claims (model), wrong: 'the guy' is Akihito Akiyama, named in the passage (lines 53-54); subject should be Akihito Akiyama — `["Episode 9", "6f41552382b6ac97a366c91d9a47d5bcd925e1f62c9663d480c802513480da41", "the guy", "guesses", "that Seri talked to him back then"]`
- `CL235` claims (reader), wrong: the maid introduces herself as Arisa in the same line; subject should be Arisa — `["Episode 10", "51379304cb9591d4806709f5a25ddc56d96aa91efb3ea5f82331e2b9db50a6aa", "one of the maids", "brings", "Kou's order"]`
- `CL244` claims (model), wrong: predicate cut: Akira finds the time limit bad, not finds (discovers) it; should be 'finds bad | the time limit' — `["Episode 8", "f711fac3ac57f7222b44c6c8257e91fa11fca0f7c77a29404c3a6e8908ab2e12", "Akira Asai", "finds", "the time limit"]`
- `CL249` claims (reader), wrong: predicate cut: she finds the feeling fun; should be 'finds fun | the feeling...' — `["Episode 6", "8652dec15c1601f4c5eb1b9c1b86f9cd1acda08f6404f76ef9784b84b648286a", "Kiyosumi Shirakawa", "finding", "the feeling of walking in the middle of the `
- `CL281` claims (reader), unsure: 'they' in 'as they said' is not settled by the passage; 'Vampires' is a guess — `["Episode 9", "415c432cf1706ead69c431e29c8843da321861cae4e4c20d7e3c32e75b5b39da", "Vampires", "said that it isn't normal to try and be friends with a human with`
- `CL292` claims (model), wrong: object missing: Kou states he wants to be a vampire — `["Episode 6", "c31499dd1a0f2c9881eaaab999819a21f49e21d9a8ee4cd706d25f512ee12d13", "Kou Yamori", "states", null]`
- `EV33` events, unsure: 'calls ... and takes them to school': a call and an outing together; meeting up implied, not stated — `["Episode 11", "Mahiru Seki", "met", "Akira Asai", "Mahiru calls Kou and Akira and takes them to school at night"]`
- `EV34` events, unsure: 'calls ... and takes them to school': a call and an outing together; meeting up implied, not stated — `["Episode 11", "Mahiru Seki", "met", "Kou Yamori", "Mahiru calls Kou and Akira and takes them to school at night"]`
- `EV48` events, wrong: object stored as two names 'Kei Yamori | Kou Yamori'; 'him' is Kou Yamori only — `["Chapter 1", "Nazuna Nanakusa", "met", "Kei Yamori | Kou Yamori", "Nazuna Nanakusa approaches him somewhat menacingly"]`
- `EV95` events, wrong: Sentence names only Lady Ushio as the one Anko enters to and chants at; Ko is not named (rubric 6). Should be Kyouko Mejiro met Lady Ushio. — `["Call of the Night: Paradise Arc", "Kyouko Mejiro", "met", "Kou Yamori", "Anko entered the scene"]`
- `EV137` events, unsure: 'drops Kou from a building' does not settle whether this was an attack or an accident; borderline fought. — `["Azami", "Azami", "fought", "Kou Yamori", "he drops Kou from a building"]`
- `MN3` line classes, wrong: about: line's named main subject Mei Shintani (Satsuki) is missing; list is empty — `["Call of the Night: Paradise Arc", "98f0c0dbe915ad7b785524b24865c0855c14db8ef8c5537e79c97eb0ed7f9c34", 105, 24]`
- `MN4` line classes, wrong: about: Kyouko Mejiro is not in the line; the subject is Ko (Kou Yamori) — `["Call of the Night: Paradise Arc", "c77ee3a53a23aaac301debd29dc7569eae2a598af5c2b32bcc4ef76d1e679da5", 105, 42]`
- `MN5` line classes, wrong: about: Kyouko Mejiro is not meant; 'his' is Ko, so should be Kou Yamori, Nazuna Nanakusa — `["Call of the Night: Paradise Arc", "dbdaad332f06aa27dc60003ef64e700594c592ca39a938399d78a9abda95cbfc", 105, 49]`
- `MN39` line classes, wrong: about: main subject Kyoko (Kyouko Mejiro) missing; should be Kyouko Mejiro, Vampires — `["Volume 10", "6fd4957c9e804543a05beef4aca89d3be16a38f3bc250d030329899cf07e9fee", 1400, 0]`
- `MN40` line classes, wrong: about: character list misses Kabura Honda and Midori Kohakobe, both named in the line — `["Chapter 200.5", "e517744f503ea564d57eeb8ee6cbcca273c3fcdc0b93fce6ec4a6ae7ad5992c0", 589, 0]`
- `MN45` line classes, wrong: about: character list misses Kabura Honda, named in the line — `["Episode 7", "a59fc82451ccddbb4bddd22bd9c50f05ad05c605b551255400fd94ba152196dc", 1047, 0]`
- `MN105` line classes, wrong: class: line is about the magazine's publication (the pointing-finger mark's debut issue), not the story; should be trivia — `["Weekly Shōnen Sunday", "9d07fc3d12b7e05f621f00d815b73af88350b9d33c376d27501ab25538a6cd8b", -281, 3]`
- `MN112` line classes, wrong: about: 'Chapter 6' is not in the line; the quote cites Chapter 38 — `["Michihisa Kanou", "094054e25c163e3663770f0aca915dba204a21317671f661dc0b7f9ad095f959", 1252, 0]`
- `MN122` line classes, wrong: class: a quoted line of Kyouko's dialogue from the lead epigraph; should be trivia — `["Kyouko Mejiro", "e92b7fa4691198c16b051c597cb92c8baa3150f84e52a761da5da82ce3e5a2d4", -241, 2]`
- `MN174` line classes, wrong: class: a quoted line of Kou's dialogue from the lead epigraph; should be trivia — `["Kou Yamori", "365e575ad1f964254f52d6a7071e07f7dee91834ae354ae486a09a5daf546ea9", -238, 6]`
- `MN200` line classes, wrong: about: empty; the line names Haru Nanakusa and Kabura Honda — `["Kabura Honda", "c2084095ca0462ba9ca0c247e17dc086db7180b6b37fad45d1fd95ed15c341c5", 1111, 0]`
- `MN201` line classes, wrong: about: empty; the line names Haru Nanakusa and Kabura Honda — `["Kabura Honda", "f60b318f943a1bdcdf8efe5b1d038115cedec5d21d9415711bcdef0c95273c0a", 1111, 5]`
- `MN203` line classes, wrong: about: Kabura Honda is listed in the line but missing from about — `["Daten", "05822ce5e7d378fda46978ee4250fdf888a47f79b1817e5eeacab22ba5386fd7", 955, 0]`
- `MN238` line classes, wrong: class: release date of season 2 is about the work, should be trivia — `["Call of the Night (Anime)", "df4c65f4fb7420098acdfbf5e6424ed467a60325bb25275acdb809c18d824c62", -5, 2]`
- `MN263` line classes, wrong: about: main subject Niko (and Kyoko = Kyouko Mejiro) named in line but missing — `["Call of the Night (Manga)", "d4d12980271fe8dda872933dfc5545570341376aa0af4420948b49c08233253c", 73, 1]`
- `MN278` line classes, wrong: about: main subject Kabura Honda missing (only Nazuna listed) — `["Kabura Honda", "bb59b7dba1341108479b9b3ffa34da1b39c9ea5b36fbac84e593d8d6afc3d2bc", 1112, 3]`
- `MN279` line classes, wrong: about: main subject Kabura Honda missing — `["Kabura Honda", "3c7f54834b104a0c145872431ab096e2024e0af31e946080a6df3a37527f1658", 1106, 5]`
- `MN280` line classes, wrong: about: main subject Kabura Honda missing — `["Kabura Honda", "0ea33b2004e6eed9c6ba33ddfcaa4e510f45255dc41db7fc20685367aa8356df", 1106, 10]`
- `MN284` line classes, wrong: about: line names Kabura; about should be Kabura Honda, not no one — `["Kabura Honda", "0eae503bd277d11a00de1cce9dfa76bf9736f5c7a56e24d933f5d36cce2b3a49", 1106, 19]`
- `MN300` line classes, wrong: about: main subject Kabura Honda (texts him) missing; should be Kabura Honda, Haruka Nanakusa — `["Chapter 200.5", "3c000e8327260991b0157becf89193fd3be5c159695f163f76c3cbb5f5e51e0f", 584, 1]`
- `RL23` relations, wrong: Only 'Former Attempted Victim and Former Attempted Killer' in an Allies list: event labels, not a stated standing enmity; remove. — `["Kyouko Mejiro", "enemy", "Akihito Akiyama", "Akihito Akiyama - Former Attempted Victim and Former Attempted Killer"]`
- `ST8` state changes, wrong: receiving advice is not coming to hold a thing or ability; no lasting state change — `["Chapter 24", "ae21a1309a10add0968a13624a5de87c5545cd6c77c30bca9b790704a4c584d9", 238, "holds", "gains", "dating advice"]`
- `ST12` state changes, wrong: 'lost touch with reality' is a figure of speech, not losing a held thing — `["Kyouichi Mejiro", "f4d7cb74364e918e707a7267c7d6ee43e9fe3f37f2a9189ec2120a175f304c3c", 240, "holds", "loses", "reality"]`
- `ST14` state changes, wrong: personality traits (and a facade), not a creature, rank, kind of being or role — `["Kou Yamori", "9ff6324ab61e4990366b92108189964a390f339053a16439ede7c1e70de71ab0", 238, "form", "becomes", "charismatic, friendly, upbeat, and a showcase studen`
- `ST18` state changes, wrong: temporary effect only when near Kiku, a description of charm, not a lasting loss — `["Kiku Hoshimi", "9fcd8940ae38f8dc465744318f80d3e952fa447239529fad1c4d15ce7cbc11e6", 244, "holds", "loses", "ability to think"]`
- `ST21` state changes, wrong: a personality change (later mellows out), not becoming a creature, rank or role — `["Mahiru Seki", "d800282929a44d3f46c7a9482fa8897a87c45163668278ff460de7e4639d40d7", 244, "form", "becomes", "rude, blunt, violent, and enthusiastic about killin`
