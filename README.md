# linkit

Stop reading listings: post what you search or what you offer once, and get matched automatically.

**Live demonstrator: https://yann-ro.github.io/linkit/**

linkit is a concept for replacing consumer-to-consumer marketplaces and Facebook groups (sublets,
second-hand gear, boat crossings, tutoring, volunteering, small jobs):

1. each side posts what it searches or offers, as free text;
2. matching is automatic, and a post without a match stays active until one arrives;
3. both sides review their stack of matches (decline, save, write). One refusal hides the match.

## What the demonstrator shows

- The phone screens of the mock-ups: Search / Propose / Profile, then Discover / Saved / Messages.
- Posting without a form: write what you need in French or English, and see what was understood
  while you type.
- Offers come with a picture, searches with the words of the person. Each match shows
  the avatar of its author, and your own posts are labelled as yours. You can add a photo to
  an offer: it stays in your browser.
- Next to the phone, what the engine really did for the open post: who was dropped, where and why.
- Both sides of a match: the Profile tab lets you become any of the fictional people.
- First ideas of the "advanced mode": which constraint to relax, and a warning after 3 refusals.

Everything runs in the browser. There is no server, and reloading the page restarts the story.

## The matching engine

| Step | Demonstrator | Intended |
| --- | --- | --- |
| Free text to criteria | Known words, French and English (`RuleInterpreter`) | Language model |
| Hard constraints | Place, dates, price | Same |
| Text similarity | Weighted keywords, cosine (`KeywordEmbedder`) | Sentence embedding model |
| Review: score, what fits, what doesn't | Rules (`RuleReviewer`) | AI agent |

All but the hard constraints are stand-ins. To replace one, write a class that follows the
`Interpreter`, `Embedder` or `Reviewer` protocol.

## Code

```
src/main.py            entry point
src/linkit/domain/     posts, matches, places, periods
src/linkit/language/   from free text to a post: words, dates, interpreter
src/linkit/matching/   the engine, one file per step
src/linkit/marketplace.py   use cases: publish, decide, send, advise
src/linkit/demo.py     fictional data
src/assets/            pictures of the demo offers and people, drawn for this project
src/linkit/ui/         Flet screens, the only code that knows about Flet
```

## Run it

With [uv](https://docs.astral.sh/uv/):

```bash
uv run flet run --web src/main.py
uv run pytest
uv run ruff check .
```

Each push to `main` runs the checks and publishes the site with GitHub Actions.
