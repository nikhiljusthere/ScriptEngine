# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 162 | 17 | 1 | 90.5% |
| events | 300 | 283 | 15 | 2 | 95.0% |
| line classes | 300 | 281 | 19 | 0 | 93.7% |
| relations | 76 | 73 | 3 | 0 | 96.1% |

## Rows not marked right

- `CL27` claims (model), wrong: object 'it' is the large cement pillar, named in the line — `["Maru/History", "5bb60321844baadbb4d2b55b7a81138255a36b9a1224a6ff472cfa1e2f736668", "Maru", "find themselves trapped upon", "it"]`
- `CL30` claims (model), wrong: object missing: Kiruko shows her photos (to the employees) — `["Ministry of Reconstruction Receptionist", "fad65643315f31fd74a426f3cc6168b65a312451cddffdc7e48fab6cd152cd87", "Kiruko", "shows", null]`
- `CL33` claims (model), wrong: subject 'He' is the tall white-haired man, Usami (line 18) — `["Maru/History", "3fed49694f11c644da5da0f47aa33cdb2e30ae3b1f685f22b60a8476c9ceb9b7", "He", "turns back to", "Maru"]`
- `CL35` claims (model), wrong: object missing/pronoun: they wheel Hoshio to the balcony — `["Maru/History", "0d5a79e73734614c52034467b5580f2dfaf90ad2182dc7578b576543e637db59", "Maru", "wheel her to the balcony of the building", null]`
- `CL42` claims (model), wrong: 'the couple' is plainly Kondo and Baba; object should name them — `["Kondo", "be0a9311a49c75ec0bdaaf70412c7cd4c421a6588a0ecf68535ca4053cce1c08", "Nobuo Shimazaki", "leaves", "the couple"]`
- `CL45` claims (model), wrong: object missing: Takeuchi pushed Shino Kaminaka in her wheelchair — `["Takeuchi", "e95f3a7b342a98bdc6db78100d00e2424b589d41c123ae1a82cff048aa28bb13", "Takeuchi", "pushed", null]`
- `CL77` claims (model), wrong: wrong object: the three inform Maru and Kiruko, not Yoneda — `["Yoneda", "68543ab59804e2a2c9fda1e6b5abd4272f623e907397bdd24f25fb3212861b1f", "Kuwata", "inform that the Immortal Order keep one of these monsters in their bas`
- `CL78` claims (model), wrong: not said: Yoneda only says he will kill her; he helps Mizuhashi escape — `["Yoneda", "677b36163c78d65e7e79215e3f05eeba126e771f9597017bf2f1d6eea7b49bd5", "Yoneda", "kills", "Mizuhashi"]`
- `CL86` claims (model), wrong: predicate cut: Gosaku offers a deal to Kiruko, not offers Kiruko — `["Gosaku Kenuma", "f0bc801b94fd95ad299f2ac97b79f85813f8b06aaddb1908cbdebb5939d05b3a", "Gosaku Kenuma", "offers", "Kiruko"]`
- `CL87` claims (model), wrong: 'his neck' is Taka's neck; Taka plainly named — `["Taka/History", "4be9f1cc1a83177a732c66ab8ecee97f70119c9d5aaadf6f66039473472f2ea8", "Michika", "manages to fatally sever", "his neck"]`
- `CL93` claims (model), unsure: passage says rescued by Yuko Aoshima; right only if the store joins Yuko Aoshima to Mitsuki Imanaga — `["Anzu/History", "5a70cc562cb4315bb00d0b0239a20ef85cf3e13d6a03fe0b25bdebc41b0b6ac4", "Taka", "are rescued by", "Mitsuki Imanaga"]`
- `CL95` claims (model), wrong: 'it' is the piece of man-eater (flesh) in his bag — `["Boat Stalker", "061b8470637a34579c108ba1e1f7212458bdd3412b46a74a11d77f7b0661ac6a", "it", "has completely disintegrated", null]`
- `CL100` claims (model), wrong: object missing: Kiruko asks the man (Kiriko's Fan) — `["Kiriko's Fan", "c7571a82def24aecafbd1d11d40a850bd8db7d3e29b36fa304858557f45323f6", "Kiruko", "asks", null]`
- `CL119` claims (model), wrong: 'it' is the Takahara logo the man lit up — `["Maru/History", "810a086d6e64df62da1e24b1962854f7386b49ae5b861bee553eb070836452de", "Maru", "compares it to", "the A-mk3 in Kiruko's holster"]`
- `CL124` claims (model), wrong: Shino asks 'them' (Takeuchi and Hiroyasu Abiko), not Mina — `["Takeuchi", "361a98f9daea19f960a5bd80729b9410a9ebba5b266d8fdfa0501e61650c608f", "Shino Kaminaka", "asks", "Mina"]`
- `CL145` claims (model), wrong: 'it' is the man-eater — `["Kiriko Takehaya", "9cd85e3f45fe58992a33ecfc22c7d305abffc2a9ea783375d446094d084e319d", "Haruki Takehaya", "was devoured by", "it"]`
- `CL151` claims (model), wrong: 'it' is the scorpion-like monster (Hiruko) — `["Mako", "9077b4131d14678c5de8b179542b1f6aae925decc8633bc0df5240d4d813423d", "Mako", "seal", "it underground"]`
- `CL172` claims (model), wrong: subject wrong: 'they' are Naoko Yoshino, Nobuo Shimazaki, Nikaido, not Mina — `["Naoko Yoshino", "1a6aabec75adfc00dac65c56ee052e8ad2cb6a96309bb17bccdbd867eced28cb", "Mina", "finds themselves with", "Hiroyasu Abiko"]`
- `EV19` events, wrong: Maru here is a newborn only present in the room (A10); no met — `["Kondo", "Kondo", "met", "Maru", "the two join Yuko and the two nurses in the room where Teruhiko is with Maru and Yamato"]`
- `EV21` events, wrong: Maru is a newborn only present in the room (A10); no met — `["Kondo", "Nobuo Shimazaki", "met", "Maru", "the two join Yuko and the two nurses in the room where Teruhiko is with Maru and Yamato"]`
- `EV23` events, wrong: Yamato is a newborn only present in the room (A10); no met — `["Kondo", "Nobuo Shimazaki", "met", "Yamato", "the two join Yuko and the two nurses in the room where Teruhiko is with Maru and Yamato"]`
- `EV40` events, unsure: 'settled at' the inn: moving there to live, arrival not stated outright — `["Innkeeper", "Innkeeper", "arrived", "Hachinosu Inn", "she settled after it at the Hachinosu Inn"]`
- `EV61` events, unsure: Nata is unconscious; joining her with no contact may not be a met (A10) — `["Mako", "Mako", "met", "Nata", "He manages to join Nata who is unconscious on a bed"]`
- `EV79` events, wrong: passage never names Sakuya; the attacker is the Ningyo Hiruko — `["Maru/History", "Sakuya", "fought", "Kiruko", "spits highly pressurized water at Kiruko"]`
- `EV80` events, wrong: passage never names Sakuya; Maru killed the Ningyo (Hiruko) — `["Maru/History", "Maru", "killed", "Sakuya", "Maru crushes the core"]`
- `EV99` events, wrong: 'they' are Takeuchi and Hiroyasu Abiko, not Mina; Mina is not in the meeting — `["Takeuchi", "Mina", "met", "Naoko Yoshino", "they find themselves with Nikaido, Nobuo Shimazaki, Naoko Yoshino and Shino Kaminaka"]`
- `EV100` events, wrong: 'they' are Takeuchi and Hiroyasu Abiko, not Mina; Mina is not in the meeting — `["Takeuchi", "Mina", "met", "Nikaido", "they find themselves with Nikaido, Nobuo Shimazaki, Naoko Yoshino and Shino Kaminaka"]`
- `EV115` events, wrong: line 6 'she' is Mimihime (Ohma is 'they'); should be Mimihime awakened — `["Mimihime/History", "Ohma", "awakened", "Ohma", "she dies in the building's garage and transforms into her full Hiruko form"]`
- `EV116` events, wrong: the reanimated corpse locked in the garage is Mimihime's; should be Shiro sealed Mimihime — `["Mimihime/History", "Shiro", "sealed", "Ohma", "Shiro locks her reanimated corpse inside the garage"]`
- `EV267` events, wrong: Rescuer is Yuko Aoshima, not Mitsuki Imanaga: Yuko Aoshima saved Anzu — `["Anzu/History", "Mitsuki Imanaga", "saved", "Anzu", "later they are rescued by Yuko Aoshima"]`
- `EV268` events, wrong: Rescuer is Yuko Aoshima, not Mitsuki Imanaga: Yuko Aoshima saved Mimihime — `["Anzu/History", "Mitsuki Imanaga", "saved", "Mimihime", "later they are rescued by Yuko Aoshima"]`
- `EV269` events, wrong: Rescuer is Yuko Aoshima, not Mitsuki Imanaga: Yuko Aoshima saved Taka — `["Anzu/History", "Mitsuki Imanaga", "saved", "Taka", "later they are rescued by Yuko Aoshima"]`
- `EV288` events, wrong: Self-directed hanging: object should be Asura (Asura killed Asura), not null — `["Episode 9", "Asura", "killed", "Asura", "unexpectedly hanging itself"]`
- `EV298` events, wrong: 'they' is Takeuchi (the page's 'she') and Abiko, not Mina: Takeuchi met Nobuo Shimazaki — `["Takeuchi", "Mina", "met", "Nobuo Shimazaki", "they find themselves with Nikaido, Nobuo Shimazaki, Naoko Yoshino and Shino Kaminaka"]`
- `EV299` events, wrong: 'they' is Takeuchi (the page's 'she') and Abiko, not Mina: Takeuchi met Shino Kaminaka — `["Takeuchi", "Mina", "met", "Shino Kaminaka", "they find themselves with Nikaido, Nobuo Shimazaki, Naoko Yoshino and Shino Kaminaka"]`
- `MN1` line classes, wrong: about: misses the line's named subjects Boar No. 6 and Boar No. 9 (and Boar No. 11 = Juichi); Maru/Kiruko only implied by 'their' — `["Juichi", "e9388f5a798da7164636241882d21baa4e062579766ce95e8dcd174bfe49a048", 625, 5]`
- `MN23` line classes, wrong: class: Momoika saying/calling him frightening is an event (what she said at the battle), not a trait — `["Momoika", "a2aee928d61ef0725ba2e5248b89895ce250ab93ed84de3426f3bb3c8d38ef1c", 1070, 1]`
- `MN28` line classes, wrong: about: main subject Dr. Usami (who meets them) is missing — `["Shiro/History", "c4b067be1c9b9a710e82eae34f14b5b03ffa0d3b0f2ae2724fd1fe3f9006c07b", 1568, 0]`
- `MN35` line classes, wrong: class: etymology line about the Shinto deity Omagatsuhi-no-Kami's reputation is trivia, not a trait of Ohma; 'her' is the Kami — `["Ohma", "4467660ce8ba2cc27f9ee97bb8b831ca68bb504f02ae86affdac6e6cbb68bf94", 1273, 2]`
- `MN48` line classes, wrong: about: Maru is not in the line; 'She' is Kiruko who lures the Hiruko; should be Kiruko, Hiruko — `["Maru/History", "7052847884d514a1834fe4fa28200ee932619fdb360fa71e8c36727e58794515", 868, 20]`
- `MN84` line classes, wrong: class: 'nobody there to ambush them' recounts a moment in the narrative -> event, not standing state — `["Maru/History", "d79c18885df6435eda0c1eaec619aaaca291a6a018d4e5ba0b13c466f7df23b0", 870, 7]`
- `MN92` line classes, wrong: class: 'experimental early on with relationships, having one with Nanaki' is a trait/relationship (standing state), not an event — `["Iwa", "73356903bcea1877752298ad7549ea9d977acddb554baeec4430b5b575f3af1c", 570, 2]`
- `MN95` line classes, wrong: about: 'Soldier' is the Mina-made soldier page; the line is about a Ministry soldier killed before the messenger's eyes — `["Ministry of Reconstruction Messenger", "dd1c1f76b57649e587685fc4e08dfe84c3dae7bfc5ed7b1989faff724e19c715", 969, 3]`
- `MN104` line classes, wrong: about: Sachio is named and is the line's subject; should list Sachio — `["Mochizuki", "3162595a3eb437d5de46047e9517b030c6e30986a588550038a2c5ef42a37199", 1045, 2]`
- `MN124` line classes, wrong: about: line names Kasumi Kujirai (gamete donor); should list Kasumi Kujirai — `["Takahara Academy", "45d4d7c81a339124c7ef5ff74ef9ceee09c4aac9baae3fe030e4092d3849d41a", 1655, 88]`
- `MN125` line classes, wrong: about: line names An Saisho; should list An Saisho — `["Takahara Academy", "1e063d381077786868d345b65e4107ea0c44b659757b8fb3f942a58a45b5c7b1", 1655, 90]`
- `MN134` line classes, wrong: class: 'Grown Mako years after the extradition.' is an image caption; trivia — `["Mako", "a937a49fc6f66449f82c19b2574cccc5c8ff28aef4d9439b8d77528dbddfade6", 824, 6]`
- `MN157` line classes, wrong: about: main subject Asakusa Black Market (named) missing — `["Neo Asakusa", "09a358de82f736658a0a3b0a543239970d387a0eb0a85c7c804c8497ec7d2a3b", 1166, 3]`
- `MN158` line classes, wrong: about: list omits named characters Masashi Sada, Minato Taguchi, Sakura Suzuki, Ren Yomotsuka — `["Chapter 4", "5afdaaf40e4b6cf3736c48d363f7873bcde8be6c2e89f2b2eb543b3fe7945322", 198, 0]`
- `MN163` line classes, wrong: about: line is about the episode (Episode 7), not the Immortal Order — `["Episode 7", "b33a33e0ccf66ca72f0181dabf0929a84546e99b4695eeba6a2b37c3f28c8d74", -47, 1]`
- `MN197` line classes, wrong: about: line names Sara Nakajima; should list Sara Nakajima — `["Takahara Academy", "80a6f233b14211253650436ca63026ed7d816dce0b218eb494105051a5c55c06", 1655, 98]`
- `MN198` line classes, wrong: about: line names An Saisho; should list An Saisho — `["Takahara Academy", "1e063d381077786868d345b65e4107ea0c44b659757b8fb3f942a58a45b5c7b1", 1655, 99]`
- `MN213` line classes, wrong: about: Sachio, the line's subject, is missing (about lists no one) — `["Iketani", "3735668a2fc3f220bb1817d6153daf8fa6900b5924bdf02a6b5810a12bb74dc8", 516, 0]`
- `MN258` line classes, wrong: about: Ken (Ken Tachibana), co-subject named in the line, is missing — `["Haruki Takehaya", "9d243c220e2ccb0d4e0e677386309916d0ab3df9de952c635eb33cc8dd8212c0", 384, 2]`
- `RL44` relations, wrong: single fight (Taka attacks Michika once); no standing enmity stated — `["Michika", "enemy", "Taka", "He tries to kill Michika with one blow to the back"]`
- `RL64` relations, wrong: one failed attack on Anjulas; single event, not a standing relationship — `["Anzu", "enemy", "Maru", "Maru attempting to crush the core of Anjulas but failing due to Anjulas's electric shock"]`
- `RL65` relations, wrong: Michika weakens Anjulas in one battle; single event, not a standing relationship — `["Anzu", "enemy", "Michika", "Michika actived her 'Secret Weapon' and weakened Anjulas to a point that Maru was able to crash the core of Anjulas, killing Anzu'`
