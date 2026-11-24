# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 177 | 3 | 0 | 98.3% |
| claims (reader) | 120 | 115 | 3 | 2 | 97.5% |
| line classes | 300 | 290 | 10 | 0 | 96.7% |

## Rows not marked right

- `CL8` claims (reader), wrong: line 14: the Narehate who teaches and tells Riko is Wazukyan, not Moogie — `["Made in Abyss Season 2 Episode 05", "a1faeca1eebc78169ba8c0f284acb661c78bd94ed4e2c4d9731e16b1ba30bf2b", "Moogie", "tells", "Riko"]`
- `CL37` claims (model), wrong: object should be the clause "Reg and Riko are crazy", not Riko alone; row as cut says nothing — `["Made in Abyss Chapter 006", "dc7b2e58778b5cbc7637f5ecd4db40c9668415d6b6df34fb4fd63abb7e14d7fb", "Nat", "insists that", "Riko"]`
- `CL68` claims (model), wrong: "They both" is a pointing word; section names them: Nat / Shiggy — `["Laffi/Relationships", "ec577f6c4ad2dc0d9ca1cd1350e5f40cba80954f1dc725b5d2b44c8cbc3b8971", "They both", "eat", "snacks"]`
- `CL85` claims (model), wrong: object is not his death; what he could not do is use the Burst-Donor Gronze — `["Gyottsi", "efb2b2dcaa662f50e249a197bbd8b0ef2f7aaca8b6f34772631a1c94a809442c", "Gyottsi", "is unable to do so before", "his death"]`
- `CL124` claims (reader), wrong: line 3: "they and Reg agree" means Nanachi and Reg; Riko is not in it. Subject should be Nanachi (or Reg). — `["Made in Abyss Chapter 027", "20cbf5848e1277ad54de97445eaae7294d56091b978b6b8da04257100f07fea4", "Riko", "agree", "that they need more information"]`
- `CL153` claims (reader), unsure: line 3 says only "Field of Eternal Fortunes which Lyza frequented"; the passage never names it Garden of the Flowers of Fortitude. — `["Eternal Fortunes/Image Gallery", "40be6be345f1815e188dfecb4a9a085c1c03c62e7d31b9126cab40716952c555", "Lyza", "frequented", "Garden of the Flowers of Fortitude`
- `CL233` claims (reader), wrong: "they" who let Riko decide are Majikaja and the other villagers (line 120), not Reg — `["Riko", "3b34cd225d56a9fa47206b2569aff6803597d475ef220d1712585ae2a14d9287", "Reg", "let", "Riko"]`
- `CL295` claims (reader), unsure: "they" at the logical conclusion is not settled by the passage: Wazukyan's Ganja (line 49) or Riko's group — `["Nanachi", "2b16dda6e0808a6cef31a3e92b412e0dc88d36aed83633bd6113f487df03db8c", "Hello Abyss", "find themselves at", "the logical conclusion"]`
- `MN38` line classes, wrong: about: line's main subject Flat-Creepers missing (should be Flat-Creepers, 4th Layer, Delvers) — `["Orb Piercer", "ec165ee73c86be204b2fd643c2d8ba03340ccbc14e86e748a49f4952064c922a", 2515, 4]`
- `MN46` line classes, wrong: about: Seeker Camp not in the line; Great Tree of Porta missing — `["Made in Abyss Episode 05", "ea6e704625ac83201e127298436b0d17b034c69800dac93d2efac7e6ebbaaab5", 1770, 0]`
- `MN96` line classes, wrong: class: mainly who Nishagora is (member of Hail Hex, bodyguard); should be standing state, the quote is a small part — `["Nishagora", "8f421e7e25ee94035b266ca352d6480b869ad8052d2251a3f3fcdf985cd3e4e0", -452, 0]`
- `MN119` line classes, wrong: class: a lyric line given as a quote is trivia, not trait — `["Deep in Abyss", "5f98ec8f4ee0f83e744fee4c8778a06b9f5716c7dc5b89971bcb00ac35c3f14b", 407, 4]`
- `MN120` line classes, wrong: class: a lyric line given as a quote is trivia, not trait — `["Deep in Abyss", "18c604699a1ba6a15c5f61bd63d1dc68acadf3b6980a994c6bffae39dc4f7540", 407, 5]`
- `MN194` line classes, wrong: about: main subject Lt. Pickax (the item the line describes) missing; only Whistles listed — `["Made in Abyss: Binary Star Falling into Darkness", "bb6ef38fa9fbc2381513a116477428c0755b396a48032311bb09a35e833de963", 2135, 24]`
- `MN195` line classes, wrong: about: main subject Wrist Charm (High) is named in the line but missing — `["Made in Abyss: Binary Star Falling into Darkness", "06891d83b4f5343f2928438b7f2e976fedd30a12e924bf1cd33935db6c0c8a6d", 2135, 158]`
- `MN211` line classes, wrong: about: line names Scarlet Shoes as its subject, list is empty (class trait is fair) — `["Made in Abyss: Binary Star Falling into Darkness", "c8c72bbc8029ed69c3b55aff16c12ae6c8ae098e9f2d52bbbec8b129f87443ca", 2135, 406]`
- `MN247` line classes, wrong: class: line is part of a quoted line of dialogue (Prushka quote), trivia not event — `["Prushka", "ccfaa190d0426416ed2ecfaae1c8f24ad528329a5ac61737bab0b239a367dc41", -476, 1]`
- `MN295` line classes, wrong: about: Menae (and Sherumi), a plain named subject of the line, missing — `["Made in Abyss Side Story Chapter 003", "37a8c9e68a68ad64344586fb72a7d1301c3c6b5bb7acae42935ef6fadaee3744", 1991, 1]`
