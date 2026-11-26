# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 165 | 15 | 0 | 91.7% |
| claims (reader) | 120 | 108 | 12 | 0 | 90.0% |
| events | 300 | 290 | 9 | 1 | 97.0% |
| line classes | 300 | 283 | 17 | 0 | 94.3% |
| relations | 76 | 74 | 2 | 0 | 97.4% |
| state changes | 59 | 55 | 4 | 0 | 93.2% |

## Rows not marked right

- `CL12` claims (reader), wrong: line says she defends 'Heaven' (the town), not Takahara Academy — `["Sakuya", "2a9eab2292985dc4e3e7ca330fdc0d3e1b21723578f0a23b145dc302a97c090c", "Sakuya", "defends", "Takahara Academy"]`
- `CL45` claims (model), wrong: only Kuwata's plan (will take them); not said to happen — `["Maru/History", "bedebefdf887162ba90ecf7ae921655b33dc90c69cb349910ef5807c0e19b7d0", "Yoneda", "will take to the entrance to the basement where Naito is positio`
- `CL51` claims (reader), wrong: Kuku has died; 'they' who play the final piece is Ohma — `["Ohma", "9c1f48933a1125cdc65c1c5c977de6c431bb72bd86d4d835c17b98533e7f9027", "Kuku", "plays one final piece on", "their melodica"]`
- `CL64` claims (reader), wrong: Kondo's reported claim that the goal will be reached, not an event — `["Chief Technician", "3f80040e547e98f8cccb83d634a3365593ad1d6b54ceb9f9d7e2c758a8826604", "Shino Kaminaka's goal", "will soon be reached", null]`
- `CL69` claims (model), wrong: 'the group' is Usami's group (line 8) — `["Episode 8", "7dd98b04494ba6c1d07a4b5f666509773a6139867d80fd3be263eb1ac9a1a348", "the group", "leaves", null]`
- `CL70` claims (model), wrong: 'she' who hesitates is Naoko Yoshino, not Mina — `["Naoko Yoshino", "89299e8a4900fc19244dd1872c02bb32a19df10827e75d2f62049d8801e157d6", "Mina", "hesitates to go inside", null]`
- `CL71` claims (model), wrong: Nikaido asks Naoko Yoshino, not Mina — `["Naoko Yoshino", "89299e8a4900fc19244dd1872c02bb32a19df10827e75d2f62049d8801e157d6", "Nikaido", "asks", "Mina"]`
- `CL72` claims (model), wrong: subject should be Naoko Yoshino (with Nobuo, Nikaido), not Mina — `["Naoko Yoshino", "1a6aabec75adfc00dac65c56ee052e8ad2cb6a96309bb17bccdbd867eced28cb", "Mina", "finds themselves with", "Shino Kaminaka"]`
- `CL77` claims (reader), wrong: 'that person' is the mutilated person worshipped (Mimihime/Hoshio), not Shoko Haibane — `["Mizuhashi", "234d7b5d5d217c6532176141b9cb6565e8c585fc232d70c9fa46a90ac0f2e081", "Liviuman", "are fighting for", "Shoko Haibane"]`
- `CL78` claims (model), wrong: plan only (will signal); not said to happen — `["Mizuhashi", "07a966b852a0d2faac96dc6d99b8012104864538804e8688c85877f1b8cb7cbc", "Naito", "will signal that the way is clear", null]`
- `CL82` claims (reader), wrong: the person to kill is Hoshio (the mangled woman), not Mizuhashi — `["Maru/History", "bd39c620db4796bdd6fe244048382832c861ec923f55a0eb9f1b97a51061f69b", "Usami", "asks that they use the same method to kill", "Mizuhashi"]`
- `CL91` claims (model), wrong: predicate cut: attraction led Anzu and Taka to marry — `["Anzu/History", "805e402457839ac8600692672c33b35277376078eca1991170e0f0240b93403c", "her romantic attraction to Taka", "led", "Anzu"]`
- `CL109` claims (model), wrong: 'they' who find themselves with Naoko are Takeuchi and Hiroyasu Abiko, not Mina — `["Takeuchi", "361a98f9daea19f960a5bd80729b9410a9ebba5b266d8fdfa0501e61650c608f", "Mina", "find themselves with", "Naoko Yoshino"]`
- `CL122` claims (reader), wrong: 'her core' is Anzu's own core (last named), not Totori's — `["Totori", "05662e12ba30df2ab2164ca8572d587d0a6e0823677b4b308e38d4d968ff5e9e", "Anzu", "had already expired to", "Totori's core"]`
- `CL127` claims (reader), wrong: 'She believes' is the innkeeper, not Kiruko — `["Maru/History", "b871554a3cb7f1675c2ca95c03aada30a2082fc0c488371ab6ebaddb4f91560d", "Kiruko", "believes that it became her son", null]`
- `CL152` claims (model), wrong: Yoneda tells Kuwata's side to get out (Mizuhashi's side of the protest); Maru is not there — `["Volume 4", "ce39d15178e10fe8c1d2cded7a3bab5693f77b9d9546c5a9674cc9562c4866da", "Yoneda", "tells to get out", "Maru"]`
- `CL156` claims (model), wrong: object missing: Robin and his ex-girlfriend's activities — `["Episode 13", "18d14e80c3b3ec3a0517fd446ff7145663b7fcd5e4212c6ab4c73a456e0078e2", "the guards", "mention", null]`
- `CL194` claims (reader), wrong: it is Kiruko's period, not Mizuhashi's — `["Mizuhashi", "7118c291ca3d1defc014162a636dda9ca05b3759eb86aee4e2e5ef77f448eb0e", "Mizuhashi's period", "shocks", "Kiruko"]`
- `CL199` claims (reader), wrong: object missing: the Mitsuba Home Center abandoned building — `["Episode 4", "b19c4dd1829451272602dca49ec36a8cef1a96f03c99807f50e53e06901d1be1", "Kiruko", "find", null]`
- `CL203` claims (model), wrong: object 'them' is Maru and Kiruko, nameable — `["Maru/History", "0c1d266942ba7f53585b8ab76d3e5304b9ecc70aa7367e161de9c287628ae770", "a large animal", "begins charging directly towards", "them"]`
- `CL214` claims (model), wrong: Kiruko brought the manga to Gosaku, not Gosaku herself; object should be the manga — `["Gosaku Kenuma", "d49ef28ea1cef1988f16ca47386e6c3b78307d44050f8eac3fefcde369a2b434", "Kiruko", "brought", "Gosaku Kenuma"]`
- `CL249` claims (model), wrong: 'they' is Kusakabe and Momoko, nameable — `["Kusakabe", "be2ac6d68f0741751e8eacfa2237a52227451188819a1e9b6a377dd809efa871", "they", "started farming in", "a garden"]`
- `CL261` claims (reader), wrong: predicate cut: they consider him defective — `["Soldier", "0d4829e1ce6d47e59907393c3e04dc16c9c786684cbe3f4e307b5a80adeb13e3", "the other soldiers", "consider", "Soldier"]`
- `CL280` claims (reader), wrong: the girl is Ran Kawashima, not Marin; object should be Ran's parents — `["Ran Kawashima", "23d5c281d36846a592f00a8b1c5622a340220338b5d5b5462385a95a615454ce", "Robin Inazaki", "explains that she was separated from", "Marin Inazaki's `
- `CL289` claims (model), wrong: missing object: Robin Inazaki and Dr. Sakota — `["Robin Inazaki", "aac0a596a970825cb6fba0d2ce2f1276479ec74cf4a73bfd8107db9ac89c9da1", "Haruki Takehaya", "sets out on a journey to find", null]`
- `CL290` claims (reader), wrong: passage says only 'a child' (original vs clone confusion); Maru not named — `["Tokio", "7061b3adfe55b49b8045e3c35b606ca4e2a72d84c5b85967db90e153e7804e25", "Tokio", "gives birth to", "Maru"]`
- `CL299` claims (model), wrong: 'his boots' is Teruhiko's boots, nameable — `["Nobuo Shimazaki", "30abfae08bad1e7dddf8499fe8b5f83f163ab26a8b868e9e6d89d2435079ba4a", "Nobuo Shimazaki", "lick", "his boots"]`
- `EV90` events, wrong: passage names only 'a Hiruko'/'the Ningyo', not Sakuya; subject should be Hiruko — `["Maru/History", "Sakuya", "fought", "Maru", "are jumped by a Hiruko"]`
- `EV91` events, wrong: passage names only 'a Hiruko'/'the Ningyo', not Sakuya; subject should be Hiruko — `["Maru/History", "Sakuya", "fought", "Kiruko", "spits highly pressurized water at Kiruko"]`
- `EV92` events, wrong: passage names only 'the Ningyo'/Hiruko, not Sakuya; object should be Hiruko — `["Maru/History", "Maru", "killed", "Sakuya", "Maru crushes the core"]`
- `EV103` events, wrong: duplicate reverse fought row for the same pair (Haruki fought Hiruko already stored); one row per pair — `["Haruki Takehaya", "Hiruko", "fought", "Haruki Takehaya", "the man-eater morphs around his hand and begins to digest him"]`
- `EV134` events, wrong: 'she' who dies and transforms is Mimihime (Shiro locks her corpse), not Ohma; subject should be Mimihime — `["Mimihime/History", "Ohma", "awakened", "Ohma", "she dies in the building's garage and transforms into her full Hiruko form"]`
- `EV146` events, wrong: Mina set off the alarm; the one entering the room with Hiroyasu is Takeuchi; subject should be Takeuchi — `["Takeuchi", "Mina", "met", "Naoko Yoshino", "they find themselves with Nikaido, Nobuo Shimazaki, Naoko Yoshino and Shino Kaminaka"]`
- `EV147` events, wrong: Mina set off the alarm; the one entering the room with Hiroyasu is Takeuchi; subject should be Takeuchi — `["Takeuchi", "Mina", "met", "Nobuo Shimazaki", "they find themselves with Nikaido, Nobuo Shimazaki, Naoko Yoshino and Shino Kaminaka"]`
- `EV148` events, wrong: Mina set off the alarm; the one entering the room with Hiroyasu is Takeuchi; subject should be Takeuchi — `["Takeuchi", "Mina", "met", "Shino Kaminaka", "they find themselves with Nikaido, Nobuo Shimazaki, Naoko Yoshino and Shino Kaminaka"]`
- `EV174` events, unsure: an angry strike at reunion may be a smack in conversation rather than a fight — `["Kiruko", "Kiruko", "fought", "Teruhiko Sakota", "she strikes him out of anger over what happened to the siblings"]`
- `EV187` events, wrong: killed needs an object; self-directed hanging should be Asura killed Asura — `["Episode 9", "Asura", "killed", "Asura", "unexpectedly hanging itself"]`
- `MN33` line classes, wrong: class: line describes a scene (likely an image caption) in the story, not a standing state; should be event (or trivia as a caption) — `["Yuri Osugi", "3b6b71564cbf1ae0d2e891b0a39c4fadd28cebcf136a97619d80a1bad7c58c3d", 1833, 12]`
- `MN37` line classes, wrong: about: Hoshio, the line's named main subject, is missing (Usami/Shiro also named); class event is right — `["Episode 8", "92b74a2c0044dac141dbf68771318a140b024d4ddcbed13235ac0f55a16666d0", 311, 6]`
- `MN57` line classes, wrong: about: Mina is not in line 2 (she is in line 1); the line's people are Naoko's group meeting Abiko, Takeuchi, Shino — `["Naoko Yoshino", "1a6aabec75adfc00dac65c56ee052e8ad2cb6a96309bb17bccdbd867eced28cb", 1129, 1]`
- `MN76` line classes, wrong: class: a real-world award won by the author is about the work, should be trivia — `["Masakazu Ishiguro", "329ce965832c7ed5569d0da2094d32f33b45d5b5d1bba2fd0f1259ff8760b7aa", -112, 2]`
- `MN85` line classes, wrong: about: the line's named main subject, the Asakusa Electro-Kart Race Association, is missing — `["Neo Asakusa", "46e7f2c8fd66accb07066df83a0bcf06fa9bd461fe43a3c87fe0004b8427e36a", 1166, 0]`
- `MN87` line classes, wrong: about: the line's named main subject, Sensoji Hospital, is missing (Teruhiko only secondary) — `["Neo Asakusa", "65c217f8d1d149668c2e0f7807e48dc82d1ffdcba859f5632e62639b5f3d559a", 1166, 4]`
- `MN91` line classes, wrong: class: 'the cold persists' is a moment in the narrated night scene, should be event — `["Jugo", "98c5bd494ddbd82a39a3f9df97fcd1c808a3c2d94bd1894c0b0a5e9da5f5148f", 612, 5]`
- `MN107` line classes, wrong: about: missing Aoshima (Mitsuki Imanaga) and Sakota (Teruhiko Sakota), the line's named subjects — `["Anime and Manga Differences", "54596ff28db673575d27f458d0800aa526058e10f0783a8f554a3cdd3a6141e4", 61, 0]`
- `MN159` line classes, wrong: class: Maru suspecting a set-up is a plot moment in the summary; should be event — `["Episode 7", "af55d92c3c6a4ee9a84e9f53643210169dee69037c7112274b007da35cda8006", 307, 5]`
- `MN170` line classes, wrong: about: 'the military' is the raiding army, not Soldier (Mina's soldiers); should be Takahara Academy only — `["Mako", "054215060baeb573843132fc5a856e82b49404e191fd4d7c060577e22635e8d1", 824, 4]`
- `MN173` line classes, wrong: class: a quoted comment by a band member about the work; should be trivia — `["Innocent Arrogance", "c1d0c585b36df759a4c3c389db7cfa5b6346502ce789d397b5dae416e122663e", 548, 0]`
- `MN182` line classes, wrong: about: missing Shino Kaminaka and Teruhiko Sakota (Sawatari), the line's named subjects — `["Anime and Manga Differences", "a4634ab3c64f80eeda5e13e8554f43ea851f60080661cb828ec395d12633cf5e", 74, 7]`
- `MN188` line classes, wrong: about: line is the etymology of the name Yuko; should list Mitsuki Imanaga — `["Mitsuki Imanaga", "edafc7a37af3665265042686db22274d4123702e4a8280b4bbf611afc1eab3b9", 1024, 2]`
- `MN197` line classes, wrong: about: Toru is named in the line and missing from the list — `["Nijimoto", "1ecfc4cbfe300bd8a64abeb039c56809a2c3dcca44e7628f7724a9c1604c3eaf", 1189, 1]`
- `MN203` line classes, wrong: class: 'neither is seen again' is about appearances in the work, trivia (as MN247 on the same line), not standing state — `["Kinjo", "ab54dd592061a6d638d61aa831222a6b28b4540027faed336343a788a2d1ad35", 667, 3]`
- `MN250` line classes, wrong: class: having the disease is a standing state (a condition), not a trait — `["Tarao", "14584b038d2944315a9f76ae4807b12ee67daa279a68bc1abd9a33e72d106b89", 1684, 0]`
- `MN270` line classes, wrong: about: Takahara Academy is not in the line; the main subject, the Heaven town, is missing — `["Sakuya", "81440c1c8be244966dca74b11857eec8bba0b7cc8987ebce78eea8ba6b972a4d", 1421, 2]`
- `RL43` relations, wrong: only shared group membership; passage shows Yoneda betraying Kuwata plan (helps Mizuhashi escape), not a standing alliance — `["Yoneda", "ally", "Kuwata", "The three then introduce themselves as members of the Liviuman"]`
- `RL71` relations, wrong: only shared group membership; Kuwata later has Mizuhashi targeted for death to seize the Liviuman (opposed), not ally — `["Kuwata", "ally", "Mizuhashi", "The three then introduce themselves as members of the Liviuman, a group opposed to the methods of the Immortl Order."]`
- `ST2` state changes, wrong: losing a battle is an event, not a held thing lost — `["Maru", "25511553d839ed75e42d30ebb211ca7c2574eb23eaf0fe2cd52f698084ef73b1", 110, "holds", "loses", "a battle"]`
- `ST12` state changes, wrong: being one of four people analyzed is not a change of form/role — `["Misaki Imanaga", "50dd294a09a48c06b4b314a28e105bb1dbe566f0596b4d9a7ea10c69a539c016", 124, "form", "becomes", "one of the four people analyzed by i373"]`
- `ST24` state changes, wrong: losing consciousness is a passing state, not a lasting loss — `["Mimihime/History", "94aba5dcd562f277728a9ffcaf18b8c343d56d080f161cee4532e485167ab66d", 118, "holds", "loses", "consciousness"]`
- `ST40` state changes, wrong: value wrong: becomes a high-ranking member of the Old and New Heaven — `["Iketani", "7440693a5770848f8773ef864ca559ec0ad74a422da56c144afeec4da965bd32", 75, "form", "becomes", "the Old Heaven and the New Heaven"]`
