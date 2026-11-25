# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 178 | 2 | 0 | 98.9% |
| claims (reader) | 80 | 77 | 3 | 0 | 96.2% |
| events | 4 | 4 | 0 | 0 | 100.0% |
| line classes | 300 | 292 | 8 | 0 | 97.3% |
| relations | 1 | 1 | 0 | 0 | 100.0% |
| state changes | 1 | 0 | 1 | 0 | 0.0% |

## Rows not marked right

- `CL111` claims (model), wrong: the one pursued is the larger Nuko creature, not the girls' Nuko; object should be 'the creature (a larger Nuko)' — `["Episode 12", "dbd1fafeea48a3b98ef847c8796ca19bc392b97481031b5ff46e91d8c5a8466b", "Chito", "pursues", "Nuko"]`
- `CL125` claims (reader), wrong: subject is only 'the girls'; should be Chito / Yuuri (separate rows) — `["Episode 9", "0c01248890ea7d144d3323ebfddcf4364069c7367695dc98f827aa1dd5f53b13", "the girls", "save", "the fish"]`
- `CL134` claims (model), wrong: predicate cut: they discover the area was solid ice, not 'discover the area' — `["Waterway", "88c0d1be9f9a80f5be39c0004f8bc647172f34a6f475ca139ce9bbc39e8184ff", "Chito", "discover", "the area surrounding them"]`
- `CL172` claims (reader), wrong: predicate cut: the beer makes Chito drunk; 'making' alone says something else — `["Moonlight", "9ecabb42bcd139347dcd39bf73c9b28560e6c921c9a0b325c341ce42587927fa", "some bottles of beer", "making", "Chito"]`
- `CL173` claims (reader), wrong: predicate cut: the beer makes Yuuri drunk; 'making' alone says something else — `["Moonlight", "9ecabb42bcd139347dcd39bf73c9b28560e6c921c9a0b325c341ce42587927fa", "some bottles of beer", "making", "Yuuri"]`
- `MN137` line classes, wrong: class: line mainly gives the vehicle's name and etymology (real-world reference) - trivia, not event — `["Kettenkrad", "66b730e42b83b181ea1586433379c028cd14374b4f7ddca63b259ffd68b3c29e", 96, 0]`
- `MN174` line classes, wrong: about: the line's subject Moonlight (the chapter) is named but missing; should be Moonlight — `["Moonlight", "42ec05b015d007f6aba6bdc48a81d3a4bfa115bc3aadf5628f52e0270d3e7d02", -64, 0]`
- `MN182` line classes, wrong: about: the line's subject Streetlights (the chapter) is named but missing; should be Streetlights — `["Streetlights", "29bb61cf70caa2dd1eaf3f2317c873532233221121f691346bdf1b69d189b879", -82, 0]`
- `MN196` line classes, wrong: class: image caption on a gallery page - trivia, not standing state — `["Automaton/Gallery", "a857229b72e9c2b134b540a8a62164317519f1a73920dd1e1408d2015d71a43c", -5, 2]`
- `MN241` line classes, wrong: about: Yuri (Yuuri) is named in the line and missing; class fine — `["Volume 3", "881576e0008cce75f16b4644082e6936ca57127b659625619fc96939fc4d72c8", 168, 0]`
- `MN284` line classes, wrong: about: Yuri (Yuuri) is named in the line and missing; class fine — `["Volume 5", "ec635e1488350bf7662a2f8d8362411c174ae47c1203578ddb2b131829402e60", 176, 0]`
- `MN287` line classes, wrong: class: the volume being the final installment of the manga is about the work, trivia not standing state — `["Volume 6", "c52fa5282579027d6c8213f5eed2ddaedc7d3ae27b7b2afbca07cadc6b874cf8", -97, 0]`
- `MN296` line classes, wrong: class: line says Chito likely had higher education before the series, a standing state about her, not trivia — `["Chito/History", "c4319c5ad24b6b5f241899e70014d1fe37d7ec7e3215b26b93a4c2093aba2e95", -15, 2]`
- `ST1` state changes, wrong: Change and WHO are right (Kanazawa loses his maps when the bag falls), but X is the bare pronoun 'them'; it should be 'his maps'. — `["Maps", "e48facfb9817957183820270fb352e345375971271060baa5b72d78be7d9650e", 53, "holds", "loses", "them"]`
