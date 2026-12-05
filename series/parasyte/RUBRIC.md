# Parasyte: what counts as a right row

For the readers who rule on stored rows (`scriptengine/ledger.py`). The
general rules are `scriptengine/ingest/event_guideline.md`, sections A to G:
read them first. This file holds only what that guideline leaves open on this
wiki, decided once so two readers give the same verdict. A ruling changed here
means the rows it touches are read again.

Copy this file to `series/<id>/RUBRIC.md` before the first reader step. It
starts with the rulings Made in Abyss needed, with that wiki's names taken
out: each was added because two readers split on a case. Keep the ones that
fit this wiki, change the ones that do not, and add a numbered ruling, with
the case that prompted it, every time two readers disagree. The model's own
checking readings are given this file as well (`ingest/reader.py`).

## The one test

A row is right when **the sentence its quote is in, read in its passage,
states it** under the guideline. The passage is used to tell who "he", "they"
or "the creature" is. Nothing else is evidence: not another page, not the
anime, not what a reader knows about the story.

- The sentence states it, but the stored quote is a poor piece of it: `keep`.
- The quote's sentence does not state it, and another sentence on the same
  page does: `correct`, with `to.quote` taken from that sentence.
- No sentence on the page states it: `remove`, even when it is true. A true
  fact is carried by the row on the page that states it.
- The guideline's rule 14 holds: a case still ambiguous after these rules is
  `remove`.

## Events

1. **Ends.** A creature, a group or a place with a page on this wiki is an
   end. "The creature", "the trio", "the group" count only when the passage
   makes plain which named one is meant, and a group word expands only to
   members the sentence or the one before it names. One animal of a species
   that has a page is that species. The guideline's bar on "a generic class"
   is for people and things with no page ("the soldiers"), not for a kind the
   wiki gives a page.
2. **`arrived`.** Going into a named place is arriving there. Being taken or
   brought to a place is arriving, for the one brought. Being at a place is
   not ("takes a rest in the inn", "stays at the camp").
3. **`departed`.** The object is the place left, never the destination.
4. **`awakened`.** Waking, regaining consciousness, coming back to life,
   reaching a new form or power. Not using an ability already had.
5. **`saved`.** Rescue, shielding, carrying to safety, and treating an injury
   or poison. Watching over someone, helping with a task or giving advice is
   not.
6. **`met`.** The two come together in the sentence. "X shows up" or "X
   appears" is a meeting with someone only when that someone is named in the
   same sentence, or is the one X then speaks to in it.
7. **`killed`.** The sentence states the death and who caused it. "Passes
   away", "dies", "is destroyed" with no doer in the sentence is no row. A
   request or a plan to kill is no row.
8. **`fought`.** An attack on the person or creature. An attack on a thing or
   on another attack, a chase with no blow, are not.
9. **`sealed`.** Imprisoning or trapping in a place or thing.
10. **Told twice.** The same event on a chapter page, an episode page and a
    character page is three right rows, not duplicates: each is judged on its
    own sentence.
11. **A name the wiki files under another title.** The row may name an end
    by its page title where the sentence uses another name for the same
    thing: `keep`, not `correct`. (List the pairs this wiki has here, and
    under `reader_aliases` in overrides.yaml.)
12. **A place named by description.** "The orphanage", "the camp", "the
    village" is the named place when the section makes plain which one it is.
13. **Reported speech states it.** "A tells him B has protected them" states
    that B protected them.
14. **A purpose is not the act.** "To save her", "in order to protect" is a
    row only when the sentence also says it was done.
15. **Letting go of one's own captive is not `saved`.**
16. **Another thing with the same name.** A pet, a ship or a place that
    shares a character's name is not the character: `remove`.
17. **What `met` is not** (first audit, 2026-12-06: a third of the wrong
    event rows). Deciding, planning or going to meet; telling, phoning or
    interviewing with no coming together stated; sensing or finding a
    parasite nearby; remembering someone; passing each other without
    contact. None of these is `met`. Speaking face to face in the sentence
    is.
18. **Parasites and their names.** A parasite with a page is an end under
    that page: "A" (and a row's "Subject A" for him) is the page `A`. Reiko Tamura
    is the same character as Ryōko Tamiya (her host's earlier name): `keep`
    either. A host's body taken over is the parasite, not the dead human,
    unless the sentence is about the human before the takeover.

## Relationships

A row reads "`character` is the `relation` of `other`". Both ends are
characters or creatures with a page; a row whose other end is a group, a place
or a thing is `remove`.

1. **family:** blood, marriage, adoption, or a bond the sentence itself calls
   parental or sibling-like. Being in someone's care for a time is not.
2. **romantic:** love, lovers, spouses, a stated wish to be together as a
   couple. Devotion, loyalty, simply being together are not.
3. **creator / creation:** made, built, gave birth to, brought into being.
   Reviving, naming, influencing or passing on a will does not count.
4. **mentor / student:** teaching or training over time, or the sentence's own
   word (teacher, apprentice). One piece of advice is not.
5. **superior / subordinate:** command, employment, leadership of a group the
   other belongs to. Working alongside, watching or guarding is not.
6. **ally:** acting together or siding with each other in the sentence.
7. **enemy / rival:** the sentence frames them as opposed, or they fight in
   earnest. A test, a scare or one side fearing the other is not.
8. **friend:** friends, close, fond of each other, in the sentence's words.

## Abilities

A row is right when the name is an ability the character's page states under
its ability section. Say here whether `kind` and `acquired` are read from the
text or are declared defaults on this wiki.

## Claim ends the line does not name

Owner rulings, 2026-11-25. These apply to every franchise.

The rulings came from Made in Abyss rows where the readers had stored the same kind of words two ways
(`reports/mia/resolve_lab/FINDINGS.md`). There is no fixed form for any kind of end. Each row stores what the words
mean in that sentence, decided from the scene and the wiki's facts.

- **Groups.** "the team", "the group" and "both groups" become the characters they mean in that sentence, one row each.
  The same words can mean other people on a later line or page. A group page is not a stand-in for its members.
- **Body and self.** "his body", "her body" and "her head" become whoever "his" or "her" is in that scene, decided
  from the scene, not by a word list. In "the beast crushes his body" the end is the one whose body it is.
- **Relatives.** "their mother" or "her brother" become the person, named, when the facts say who they are.
  Otherwise the words stay as the line writes them.
- **Give, tell, lead, show.** Which end is the object depends on what happens in that row and what it is about: the
  one given to or told, or the thing given or told. There is no general rule. Read the row's own action.
- **Things.** "it" or "this" for a thing with its own wiki page becomes that page. A thing with no page becomes the
  shortest words of the passage that name it, with the pointing word resolved ("the end of the tunnel").
