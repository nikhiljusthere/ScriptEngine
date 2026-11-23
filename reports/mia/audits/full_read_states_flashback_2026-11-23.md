# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| state changes | 358 | 343 | 12 | 3 | 96.6% |
| told later than it happened | 340 | 323 | 13 | 4 | 96.1% |

## Rows not marked right

- `FB1` told later than it happened, wrong: line mixes present (party performs Last Dive, ch38/39) with a past Ganja sentence; the told-in-ch39 event is present, only the trailing Ganja sentence (ch48) is past — `["Last Dive", "c8de373ddbdf4bac9a21e5b56d14a6b04412cc3df0dd8a859e3a2e9432446349"]`
- `FB22` told later than it happened, wrong: line is mainly the present fight (Faputa vows to make Reg remember); only the trailing sentence opens the flashback — `["Made in Abyss Season 2 Episode 10", "13bf23d87c3d6d7f4c10b6d551aa1be71136809ded417c2a820170616e039838"]`
- `FB38` told later than it happened, wrong: memories returning as he descends is a present event of the journey, not backstory; bound before ch4 impossible — `["Reg", "1209d728d3f7bdb4c7c08bacf04ea357db0824fce8c055667b14ed31d471a12c"]`
- `FB39` told later than it happened, wrong: the recalling happens in the present journey (ch21/25); only the remembered meeting is past; bound before ch4 impossible for the recall — `["Reg", "e04957e52ca6f00577bea47744f26e3d889f57698070cb8c64006ebcf0fb1db7"]`
- `FB70` told later than it happened, wrong: Srajo suggesting this is a present event (ch65); only the origin it speculates about is past — `["Meinya", "2ca87abb20859cc79c1913eab17c03a618a69dc925a9f903e5a79b0d127d2dba"]`
- `FB84` told later than it happened, unsure: no event: a statement that membership is unknown; nothing to place before ch46 — `["Enbelietz", "d373d2255eef250455693349f74360797912600dfa76372193b5cfb8ba980dca"]`
- `FB199` told later than it happened, wrong: line is a present-tense description of how Maaa lives, not a past event — `["Maaa", "be9b0d84c25bb5e937febdd33b917947169e0cfa73285ea05140ffb8fa1f3c6b"]`
- `FB207` told later than it happened, wrong: second visit, 7 years later, is the present story (Riko with Reg the boy), not backstory — `["Mio", "a13594d71c78d790f818f2f3543c29a97a0d8505ad436909dd72268854b16b07"]`
- `FB273` told later than it happened, wrong: second visit 7 years later is the present (Reg as boy), not early life — `["Mio", "21c1b6c0a0c4d58bcadaaa515d90e4e35f35572cda2d20d98f002078acd2dc71"]`
- `FB287` told later than it happened, wrong: statement that Wakuna has not appeared; no past event — `["Wakuna", "66bad03948b6fb1414bf1dfa47ca9170abe72f16374737909d1ebfc6a3014061"]`
- `FB288` told later than it happened, wrong: being mentioned by Ozen/Bondrewd is a present-story event (ch 17) — `["Wakuna", "687a60eb5ff6cfdb927f1b8697a20d933abf6dc27dfe39e6cf09aab42aee01ad"]`
- `FB289` told later than it happened, wrong: Bondrewd stating it is present; only mentions a past invasion — `["Wakuna", "5e9b7114a266ba69372aa6fa3267d8e99ec99905fba4971eb0d0f667ab7e44d5"]`
- `FB305` told later than it happened, unsure: mixed: goggles given in the past, but loss happens in the present assault (ch 55/57) — `["Faputa", "171e87e310bfa5ca51715c32967628121f9aa3725349d9c0da302d289f562673"]`
- `FB308` told later than it happened, unsure: no event: only says founding membership is unknown — `["Poriyon", "0c96951f42f4b605900170e27c246a576952a6de9a385e4e2d05cae183c55a13"]`
- `FB312` told later than it happened, unsure: description of what Maaa is, not clearly a past event — `["Maaa", "a8b9cfa7d75d27f2201098ea813ab24e3843efb51ff12ec0d55f4c239ac69120"]`
- `FB313` told later than it happened, wrong: timeless fact about Maaa's nature (not Narehate), not a past event — `["Maaa", "3e6f6fccab6591905252b72df9c07d1ac75e2394c3e941779f2b3118fd28e49e"]`
- `FB314` told later than it happened, wrong: present state: cannot exist outside village — `["Maaa", "ef7fa494b758c86576a9ed6fa9e41df85cd6b77a40eadf65d72b00bdce1711ce"]`
- `ST40` state changes, wrong: wrong kind and garbled value: should be holds: gains the ability to give birth, not form: becomes — `["Irumyuui", "aa814fdd507b75ed5512808c4111dcac8c01f3b85cd4d40b5f54751da587aa24", 203, "form", "becomes", "gains ability to give birth to Hermit-Dweller-like cre`
- `ST61` state changes, wrong: value is not a place: should be place: enters The Abyss — `["Made in Abyss Chapter 001", "d26ee1c4da71e140e388dd233c350c47dbbd576f3da8d73d1dac02cb54399a6e", 508, "place", "enters", "her delving trip into The Abyss"]`
- `ST80` state changes, wrong: garbled value: Nanachi becomes Belaf's possession, not form: becomes joins Belaf — `["Majikaja", "624f33f692d0b809a1aba9a2d0482627c48f0e8ca854415fca58491b64f61756", 437, "form", "becomes", "joins Belaf"]`
- `ST85` state changes, wrong: not a lasting join: Nanachi just comes to where Riko is; they were already in her party — `["Made in Abyss Chapter 032", "0e541e6ee278995d26951caf72aba70f2f26ebc000a00ef83afe9a7c9ad8fa23", 437, "belongs", "joins", "Riko"]`
- `ST86` state changes, wrong: not a lasting join: Reg just comes to where Riko is; he was already in her party — `["Made in Abyss Chapter 032", "0e541e6ee278995d26951caf72aba70f2f26ebc000a00ef83afe9a7c9ad8fa23", 486, "belongs", "joins", "Riko"]`
- `ST104` state changes, unsure: line says the duo 'departs for' the 3rd Layer; arrival not stated (a departure, not an entry) — `["Doni", "014149b2354abfd5de46f9e2ce584494e1de20a6669e1aded0a0c45a808fa9b0", 486, "place", "enters", "the 3rd Layer"]`
- `ST105` state changes, unsure: line says the duo 'departs for' the 3rd Layer; arrival not stated (a departure, not an entry) — `["Doni", "014149b2354abfd5de46f9e2ce584494e1de20a6669e1aded0a0c45a808fa9b0", 508, "place", "enters", "the 3rd Layer"]`
- `ST147` state changes, wrong: losing a battle is not losing a held thing; not a holds change — `["Bondrewd", "9be863caa88741feb5a72dbe8cbc319c57be481c0a585e5aa1f6537b55daaf73", 53, "holds", "loses", "the battle"]`
- `ST154` state changes, wrong: receiving wounds is an injury, not gaining a held thing; at most the lasting change is hair permanently curled — `["Prushka", "4ea3e219392ff207bee7041a646f840b1d9650df60c82df7dc10a02b01e69615", 476, "holds", "gains", "grievous wounds"]`
- `ST215` state changes, wrong: 'lost their way' is a figure of speech, not a loss of a held thing — `["Made in Abyss Season 2 Episode 03", "eb49b233fec1120873400763fbd612665bf6f586767f6bd955b38d201eec2994", 441, "holds", "loses", "their way"]`
- `ST242` state changes, unsure: line says Prushka volunteers to become a collaborator; does not state she became one — `["Timeline of World History", "840dafe52ee684b9e4cf3f6eb96e592847537bbc7c9090c626649ca4128fa167", 476, "form", "becomes", "a collaborator in his research"]`
- `ST282` state changes, wrong: losing consciousness is a passing state, not a lasting loss of a thing/ability — `["Reg", "d2ef139738b9373f174fe314c59671a4c9b4790f00220615d7524735ef830da6", 508, "holds", "loses", "consciousness"]`
- `ST291` state changes, wrong: value is the ability to sense the village's signals, not 'signals' held as a thing — `["Made in Abyss Chapter 051", "892fa36d1eba7a8e70a1a947cc649fffa6ebcc7f702ef07299cde7c275a116cc", 631, "holds", "gains", "signals from various parts of the vill`
- `ST305` state changes, wrong: a fight is not a group or person's company; belongs: joins does not fit — `["Poriyon", "e9b2283d3c8421deaed2289648113227e739a753b76260197920ead773663399", 471, "belongs", "joins", "the fight against the Fuzosheppu"]`
- `ST342` state changes, wrong: losing a fight is not losing a possession; not a holds change — `["Riko", "5a6bb8f4b1144614f8a62c527cb35d3f70558f2d9677ee2cb4b8468210748ff5", 211, "holds", "loses", "a short fight"]`
