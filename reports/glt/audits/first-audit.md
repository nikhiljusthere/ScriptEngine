# Blind audit of the final rows

| layer | read | right | wrong | unsure | right of those settled |
|---|---:|---:|---:|---:|---:|
| claims (model) | 180 | 156 | 22 | 2 | 87.6% |
| events | 4 | 4 | 0 | 0 | 100.0% |
| line classes | 300 | 295 | 5 | 0 | 98.3% |
| relations | 1 | 1 | 0 | 0 | 100.0% |

## Rows not marked right

- `CL30` claims (model), wrong: 'the girls' is a group word; should be Chito and Yuuri — `["Sleep", "d5e6eab392b6cb6130be68604475a8a2eede6cafea6f985b7959465b9e852d31", "the girls", "carry on by foot", null]`
- `CL39` claims (model), wrong: 'the girls' is a group word; should be Chito and Yuuri — `["Oblivion", "c0f752d955ed1dc27ead0ec121a27cecbd5c122fbc1f85bb017cac9ae15980be", "the girls", "meet", "someone"]`
- `CL48` claims (model), wrong: object missing: there is a pathway inside the pipes — `["Episode 7", "ecb50f776be69632fbc36658d9fc36cc0297b9613562eaba8244f359b8387fd1", "Chito", "discovers", null]`
- `CL50` claims (model), wrong: object missing: that the machines were used to make rations — `["Episode 7", "fa3b9244199153f842e4c75135ba41c05f30e2a94ab73d9d3f8ea4838d44aae4", "Chito", "deduces", null]`
- `CL51` claims (model), wrong: object missing: that the machines were used to make rations — `["Episode 7", "fa3b9244199153f842e4c75135ba41c05f30e2a94ab73d9d3f8ea4838d44aae4", "Yuuri", "deduces", null]`
- `CL88` claims (model), wrong: object missing: Chito's book "Kappa" — `["Journal", "c40a35c41258e0f0b961d2d442bd0630f294642b3ae6da5a51c01f661d431944", "Yuuri", "accidentally burns", null]`
- `CL92` claims (model), wrong: object missing: "sorry" (misspelled) — `["Journal", "b8fb33f5b02f17c33aa87a6a95659862c6a6014ddfeed8d99d6af2564eb25d12", "Yuuri", "writes", null]`
- `CL113` claims (model), wrong: predicate cut: they 'bring the series to an end', not bring the series — `["Last Stop", "925d4d41e6bedd22c5b250d81d1112eacb5b63bc432164339f2ea8ca8b091ec6", "Chito", "brings", "the series"]`
- `CL114` claims (model), wrong: predicate cut: 'bring the series to an end' — `["Last Stop", "925d4d41e6bedd22c5b250d81d1112eacb5b63bc432164339f2ea8ca8b091ec6", "Yuuri", "brings", "the series"]`
- `CL118` claims (model), unsure: blurb line 'Time to hop aboard' is an exhortation, not clearly a told event — `["Volume 1", "4f38ad2feeb901c255d763d2ef8764429b4ceae0f459b0da7d54c27212c16d54", "Chito", "hop aboard", "Kettenkrad"]`
- `CL119` claims (model), unsure: blurb line 'Time to hop aboard' is an exhortation, not clearly a told event — `["Volume 1", "4f38ad2feeb901c255d763d2ef8764429b4ceae0f459b0da7d54c27212c16d54", "Yuuri", "hop aboard", "Kettenkrad"]`
- `CL120` claims (model), wrong: 'it' is plainly Chito's journal — `["Chito", "0304c2a3879e34c0aada58ca7fd9a39971c7e38ac5a80abd209aecfebab79b8d", "Chito", "burns", "it"]`
- `CL124` claims (model), wrong: 'the girls' should be Chito / Yuuri — `["Episode 6", "0dbb774556014292ccbe6ef91fb2117db908c1a84dcc1c797c35b001c3f091dd", "the girls", "encounter", "Ishii"]`
- `CL125` claims (model), wrong: 'they' = Chito, Yuuri and Ishii; should be named — `["Episode 6", "0af123ca59f6ec78e858b99a925144935d88c5fd3818298eeef4e144d8943983", "they", "finish constructing", "a simple airplane"]`
- `CL139` claims (model), wrong: 'the girls' should be Chito / Yuuri — `["Episode 10", "e0ef7e15b024e8c617c7bf784c01b2aa2c3078f4f2b8fd2059eb8e075665a874", "the girls", "drive their Kettenkrad onto", "a goods train"]`
- `CL140` claims (model), wrong: 'the girls' should be Chito / Yuuri — `["Episode 10", "1bc450ab111f9e396b40423f25ec9c6bc6b397fb138aa14b59b9aa85e86ea1e3", "the girls", "explore", "a large hole"]`
- `CL141` claims (model), wrong: 'the girls' should be Chito / Yuuri — `["Episode 10", "b5fda8eeec09b7cc935ee96d7bf8aa9761c1c20905621db6f5c8bf8c3c34f515", "the girls", "decide to take", "Nuko"]`
- `CL142` claims (model), wrong: 'the girls' should be Chito / Yuuri — `["Episode 10", "b5fda8eeec09b7cc935ee96d7bf8aa9761c1c20905621db6f5c8bf8c3c34f515", "the girls", "name", "Nuko"]`
- `CL149` claims (model), wrong: predicate cut: they discover the area was solid ice — `["Waterway", "88c0d1be9f9a80f5be39c0004f8bc647172f34a6f475ca139ce9bbc39e8184ff", "Chito", "discover", "the area surrounding them"]`
- `CL150` claims (model), wrong: predicate cut: they discover the area was solid ice — `["Waterway", "88c0d1be9f9a80f5be39c0004f8bc647172f34a6f475ca139ce9bbc39e8184ff", "Yuuri", "discover", "the area surrounding them"]`
- `CL156` claims (model), wrong: 'it' is plainly the dead fish — `["Laundry", "0bf36812961263490ba3aecba3eb4ec6990f92a8ad3721aa33caa015818d3a3d", "Chito", "decided to roast and eat", "it"]`
- `CL160` claims (model), wrong: 'the girls' should be Chito / Yuuri — `["Episode 9", "2ec8469a32d9cf4b32b8fd8429cd0a7a07fcb0299b1a9cbbcb83385bfdfed65c", "the girls", "are surprised by", "a large construction robot"]`
- `CL161` claims (model), wrong: predicate cut (allows the girls to swim in a tank) and 'the girls' unresolved — `["Episode 9", "47352bebdf2c06da8cb8754a681b237f76f7ba7e0605b2cd5d42be119869f557", "the robot", "allows", "the girls"]`
- `CL163` claims (model), wrong: 'the girls' should be Chito / Yuuri — `["Episode 9", "0c01248890ea7d144d3323ebfddcf4364069c7367695dc98f827aa1dd5f53b13", "the girls", "destroy using explosives", "the construction robot"]`
- `MN77` line classes, wrong: about: Yuuri (written Yuri) is named in the line as co-subject with Chito but missing from the list — `["Volume 5", "ec635e1488350bf7662a2f8d8362411c174ae47c1203578ddb2b131829402e60", 176, 0]`
- `MN127` line classes, wrong: class: line says what Chito likely was (higher education before the fall), a standing state, not trivia about the work — `["Chito/History", "c4319c5ad24b6b5f241899e70014d1fe37d7ec7e3215b26b93a4c2093aba2e95", -15, 2]`
- `MN228` line classes, wrong: about: line names Kanazaa (Kanazawa) as its subject; Kanazawa missing from about — `["Yuuri/Quotes", "a5a92d1bfbd7dd1566ce6e3e26a844979015ae91a76a55ba73cc5291532d8d1a", -104, 52]`
- `MN259` line classes, wrong: class: a caption recounting the girls coming out of the factory; event (or trivia as caption), not standing state — `["Starry Sky", "376084b6d7c65e46ffeeb16eef12e1ed58d55469d8d0e74aa64a335bf9c6a074", 137, 0]`
- `MN287` line classes, wrong: class: gallery image caption ('The Automaton standing.'); trivia, not standing state — `["Automaton/Gallery", "a857229b72e9c2b134b540a8a62164317519f1a73920dd1e1408d2015d71a43c", -5, 2]`
