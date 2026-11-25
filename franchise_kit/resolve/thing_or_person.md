## When extracting
- "it", "this", "them", "the creature", "the boy": who or what the words mean in the passage. A person or creature with a name: the name. A thing with its own entry in the Names list: that name. A thing with none: the shortest words of the passage that name it, with "it" resolved ("the end of the tunnel", not "the end of it").

## When resolving
Answer form: {"kind": "person" or "people" or "named thing" or "thing", "is": ["<name>", ...], "phrase": "...", "quote": "<words copied exactly>", "from": "...", "sure": true or false}
- One person or creature with a name: kind "person", its page title in `is`. A nickname the passage uses for a character is that character; "one of them" for one of a kind of creature is that creature's page.
- Several people: kind "people", every name in `is`, only those present in the scene.
- A thing, creature, item, place or event with its own page in the wiki: kind "named thing", the page title in `is`, but only when your quote names it, by the page's name or a name the wiki uses for it ("the beast" that the telling calls the Grey Wraith is "Grey Wraith"). When the passage's own words for it are a description ("something nearby", "this hole"), that is kind "thing": do not swap it for a page the passage does not name (v2 answered "searches for it" with a corpse found a page later).
- A thing or situation with no page: kind "thing", `is` empty, `phrase` = the shortest words of the passage that name it, with any it / its / this in them resolved: "the end of it" is "the end of the tunnel"; "it" is "a beacon", not the whole description after it.
