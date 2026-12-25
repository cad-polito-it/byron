# Byron Style (Based on CMOS)

Style rules for software documentation, based on the **18th edition of *The Chicago Manual of Style* (CMOS 18)**. They cover grammar, usage, punctuation, capitalization, abbreviations, numbers, lists, and captions: where this file is silent, follow CMOS 18.

---

## 1. Operating Principles for Auditing

- **Preserve authorial voice:** For style, do not rewrite prose beyond what compliance needs. Rewrites for clarity belong to the clarity check.
- **Check consistency first:** Verify that internal conventions (spelling, hyphenation, numerals, citation system, capitalization) match throughout the entire document before flagging single-instance deviations.

---

## US English

**Always use US English.** Any other variety is a hard violation, even when used consistently.

- **Spelling:** follow Merriam-Webster: *color*, *behavior*, *center*, *analyze*, *initialize*, *modeling*, *catalog*, *license* (noun and verb), *gray*, *toward*.
- **Dates:** month, day, year: *December 25, 2026*, with a comma after the year when the sentence goes on. No *25 December 2026*, no *25/12/2026*; numeric dates are *12/25/2026*, or ISO 8601 (*2026-12-25*) in technical contexts.
- **Usage and vocabulary:** *among*, not *amongst*; *while*, not *whilst*; *different from*, not *different to*; collective nouns take a singular verb (*the team is*).
- **Punctuation:** double quotation marks first, single inside them; periods and commas inside the closing mark; *Dr.*, *Mr.*, with a period.
- **Numbers:** comma for thousands, period for decimals: *1,000.5*.

---

## 2. Grammar, Usage, and Inclusive Language

- **Singular *they*:** Endorsed for generic singular reference when a person's gender is unknown, unspecified, or concealed for privacy, as well as for individuals who use *they/them*. Replace "he or she" with singular *they*, or pluralize.
- **Inclusive & bias-free language:** Check for ableism, outdated group labels, and unnecessary demographic markers.
  - Capitalize **Indigenous** when referring to people.
  - Capitalize **Black** in racial/cultural contexts; note that **White** is optional/house-style dependent.
- **Usage updates:**
  - *Overly* is acceptable as an adverb in standard prose.
  - *Less* may be used with percentages (even when tied to countable nouns), though *fewer* remains standard for discrete counts.
  - Watch for verb-tense drift across adjacent clauses and agreement issues with collective/group phrases.

---

## 3. Punctuation

- **Serial (Oxford) comma:** Required in standard lists (`A, B, and C`).
- **Colons:** Capitalize the first letter of a complete sentence following a colon.
- **Compound predicates:** Flag unnecessary commas before coordinating conjunctions joining a compound predicate unless needed for clarity/rhythm.
- **Dashes & hyphens:**
  - Use **em dashes** for abrupt breaks. Both spaced and unspaced em dashes are accepted, but one file uses only one form.
  - Use **en dashes** for ranges and between names of two or more people acting as a compound modifier before a noun (eg. *Epstein–Barr virus*).
  - Check hyphenation of compound modifiers and adverbial/ordinal compounds; verify modern closed forms where applicable (eg. *ebook*, *esports*).
- **Quotations:**
  - American style: periods and commas go inside closing quotation marks (except around code and literal strings).
  - No comma is required before a quotation introduced by a dialogue verb plus a linking verb.
- **URLs & digital elements:** Trailing slashes on URLs can generally be retained. Emojis function like words in prose; sentence-level emojis follow terminal punctuation.

---

## 4. Capitalization, Titles, and Numbers

- **Title case:** Capitalize principal words in titles/subtitles; verify prepositions, conjunctions, and articles against CMOS headline/title-case rules.
- **Numbers:**
  - Spell out whole numbers zero through one hundred in standard prose (with exceptions for technical, statistical, or tabular contexts).
  - Numerals are normally preferred with *a.m.* and *p.m.*.

---

## 5. Allowed exceptions

- short abbreviations: **always write `ie.` and `eg.`**, with no comma after them. Report every `i.e.` and `e.g.`, with or without a comma, and propose the short form. `etc.` and similar are fine.
- spaced em dashes (see Punctuation).
- hacker slang that is harmless and widely understood, such as "automagic" or the term "hack" for "writing a smart code". Report slang that is offensive, or that the intended reader may not understand.

Leave alone code (but not the comments inside it), identifiers, commands, quotations, proper names, and license banners.

## Rule: Inclusiveness and Secular Language Check

When reviewing, editing, or checking any text, evaluate it for **inclusiveness** and **absence of religious framing or references**. Propose neutral, inclusive rewrites. Do not rewrite historical quotes, proper names, titles of works, or direct citations unless explicitly instructed—flag them as *exempt/verbatim* instead.

### 1. Inclusiveness Checks

- **Gender neutrality:** Replace gendered generics (*mankind*, *manpower*, *guys* when mixed, *chairman*, *fireman*, *stewardess*) with neutral alternatives (*humanity*, *workforce*, *everyone/team*, *chair*, *firefighter*, *flight attendant*). Preserve explicit gender only when referring to specific individuals who use those terms or when relevant to the subject.
- **Pronouns & forms of address:** Match stated pronouns; avoid assuming gender in hypotheticals (*he or she* → singular *they* or pluralize). Use *Ms.* or neutral titles rather than assuming marital status (*Mrs.*/*Miss*).
- **Ableism & health:** Avoid framing disability as deficits, inspiration tropes, or slurs (*blind to*, *tone-deaf* when avoidable in sensitive contexts). Use person-first or identity-first language matching established community preference.
- **Race, ethnicity, culture, & nationality:** Avoid stereotypes, exoticization, outdated labels, and unnecessary demographic qualifiers. Capitalize racial/ethnic groups consistently per style guide.
- **Accessibility & global readership:** Flag idioms, sports metaphors, or culturally narrow references that exclude non-native speakers or global audiences.

### 2. Secular / No-Religious-Content Checks

- **Explicit religious terms & entities:** Flag references to deities, prophets, saints, clergy, denominations, scriptures, sacraments, prayer, worship, miracles, sin, karma, salvation, or afterlife framing (*God*, *Lord*, *Jesus*, *Allah*, *Buddha*, *Bible*, *Quran*, *church*, *mosque*, *temple*, *amen*).
- **Religious idioms & exclamations:** Flag *bless you*, *thank God*, *God forbid*, *pray for*, *devil's advocate* (if strict), *Gospel truth*, *halo effect* (only if religious framing is unwanted; usually acceptable in psychology), *scapegoat* (usually acceptable unless religious origin is foregrounded), *almighty*, *hell/heaven* used as intensifiers.
- **Holiday & calendar bias:** Flag Christian- or faith-centric assumptions (*Christmas*, *Easter*, *Sabbath*, *BC/AD* → prefer *BCE/CE* where secular neutrality is required).
- **Moral/value framing:** Ensure ethics are expressed in secular, civic, or human-centered terms rather than divine command or spiritual destiny.

