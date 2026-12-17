---
name: writing-ux-copy
description: Write or review the words people read in a product - buttons, titles, errors, empty states, confirmations, notifications, onboarding, settings, store listings, release notes and privacy text - so they are purposeful, concise, conversational and clear. Use when asked to "write copy for", "what should this button say", "review this error message", "check the wording", "make this clearer", or before any user-facing text ships. Works as a writer (drafts options) or as a reviewer (audits a diff of strings).
---

# Writing UX copy

Words are part of the interface. A clear button saves a support email; a vague
error loses a user. This skill drafts and reviews product text against four
standards, a small set of proven patterns, and the project's own voice guide.

## Read first

1. The project's **voice guide** (for example `docs/brand/voice-guide.md`). Its
   terms and tone win over anything below. If there is none, say so and use
   the standards here.
2. The **context** of each string: which screen, what the person is trying to
   do, how they probably feel (calm, rushed, worried, pleased), and the limits
   (characters, platform rules, translation).
3. The **product rules** the text describes. Never change a rule to make a
   sentence nicer; if the rule is hard to say, say so to the developer.

## The four standards

Every string must be all four. Edit in this order, because each pass depends on
the one before.

1. **Purposeful.** It helps the person do what they came to do, or tells them
   something they need. If it helps neither, delete it.
2. **Concise.** The fewest words that keep the whole meaning. Put the key words
   first. Merge repeats. Every word has a job.
3. **Conversational.** Say it aloud: would a helpful person say it like that?
   Active voice by default, "you" for the reader, contractions are fine, keep
   the small words (a, the, to) that make sentences read naturally.
4. **Clear.** One meaning only. Plain words (aim for a 12-year-old reader for
   a general audience). No idioms, jargon or internal names. The same thing has
   the same name everywhere, in the app, the website and the store.

## Patterns

| Element | Shape | Example |
| --- | --- | --- |
| Title | Short noun phrase or plain statement, sentence case | "Your free chirps are all in use" |
| Button / link | Verb + object; says what happens; never "OK", "Submit", "Click here" | "Share my link", "Delete 3 files" |
| Error | What happened. Why (if known). What to do now. No blame | "Payment declined. Your bank refused the card. Try another card." |
| Inline field error | Field + the requirement | "Password needs 8 characters" |
| Blocked / limit | What is blocked. Why. The ways forward, best first. Never a dead end | "…Invite a friend, or mark a pin Done to make room." |
| Permission ask | The benefit to the person, then the permission, asked when the feature is first used | |
| Success | Past tense, short, in proportion to the event | "Pin saved." |
| Empty state | What goes here. Why it is empty. How to start | |
| Confirmation | Name the action and the consequence; buttons name the choices | "Delete 3 files? This can't be undone." / "Delete files" · "Keep files" |
| Loading | Say what is happening; set expectations | "Getting the ad…" |
| Notification | What needs attention first, then context; only what the person must act on | |
| Store, release notes, privacy | Same terms as the app; promises must match what the build does | |

## Length guides

These are guides, not laws; the voice guide and real screens decide.

- Buttons: 2 to 4 words, 6 at most (about 25 characters).
- Titles: 3 to 6 words, about 40 characters.
- Errors: about 12 to 18 words including the fix.
- Instructions and body sentences: about 14 to 20 words; fewer for anxious
  moments. Comprehension falls quickly past about 25 words.
- Notification title plus body: about 10 to 15 words.

## Tone by moment

Voice stays the same; tone moves with the person's state.

- **Frustrated or blocked:** calm, no blame, lead with the way forward.
- **Confused:** patient, one step at a time.
- **Worried (privacy, money, deleting):** serious, specific, state consequences.
- **Pleased:** brief; don't over-celebrate small things.
- No jokes where something went wrong or money is involved.

## Accessibility

- Buttons and links make sense out of context (screen readers list them).
- Errors are announced with their field; meaning never relies on colour alone.
- Define a technical term the first time, or don't use it.
- Text must survive large fonts: no fixed heights that clip words.

## Honesty checks (always)

- Does each promise match the build? ("saved", "never lost", "only", "no ads",
  "not linked to you" are claims; check them against the code.)
- No dark patterns: no shaming opt-outs, fake urgency, hidden costs, or
  "watch to continue" where the person had other choices.
- Say what something is. If it is an ad, the button says ad.

## Process

1. **Collect** the strings: from a diff (`git diff <base>...HEAD -- <paths>`), a
   screen, or the developer's request. Note each string's file and line.
2. **Context** for each: screen, goal, feeling, limits.
3. **Draft or edit** through the four standards in order, using the patterns.
4. **Cross-check terms** across app, website, store listing, release notes and
   privacy text.
5. **Report** (below). As a reviewer you change nothing yourself.

## Output

When writing new copy:

```
## UX copy: <context>
Recommended: **<element>**: <copy>
Alternatives:
| Option | Copy | Tone | Best for |
Why: <two or three lines>
Translation notes: <idioms, length growth, plurals>
```

When reviewing:

```
## UX copy review: <scope>
Change (ranked by user impact):
| # | file:line | Current | Proposed | Why |
Good as is: <short list>
Terms that don't match: <term, where, which to keep>
Honesty: <any promise the build does not keep, or "none found">
```

Keep the meaning of every product rule. Keep length limits (for example the
500-character limit on Play release notes) and say the new count.
