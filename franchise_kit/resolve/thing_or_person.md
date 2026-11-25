## When extracting
- "it", "this", "them", "the creature", "the boy": who or what the words mean in the passage. A person or creature with a name: the name. A thing with its own entry in the Names list: that name. A thing with none: the shortest words of the passage that name it, with "it" resolved ("the end of the tunnel", not "the end of it").

## When resolving
Answer form: {"kind": "person" or "people" or "named thing" or "thing", "is": ["<name>", ...], "phrase": "...", "from": "...", "sure": true or false}
- One person or creature with a name: kind "person", its page title in `is`. A nickname the passage uses for a character is that character; "one of them" for one of a kind of creature is that creature's page.
- Several people: kind "people", every name in `is`, only those present in the scene.
- A thing, creature, item, place or event with its own page in the wiki (look it up when unsure): kind "named thing", the page title in `is`. Prefer this over the line's words: "the beast" that is the Grey Wraith is "Grey Wraith".
- A thing or situation with no page: kind "thing", `is` empty, `phrase` = the shortest words of the passage that name it, with any it / its / this in them resolved: "the end of it" is "the end of the tunnel"; "it" is "a beacon", not the whole description after it.
