# The Transformation Arc, Chapter 01, in pictures (pilot)

A narrated picture tour of [Why Modernization Is Hard](../../docs/books/b01-transformation-arc/01-why-modernization-is-hard.md): the chapter's ten figures, each shown whole and then close up, for people without a technical background. It adds to the Transformation Arc deck in [`../b01-transformation-arc/`](../b01-transformation-arc/README.md) and doesn't replace it. This is a pilot, waiting for the editor's review; no page links to it yet.

| File | Use |
|---|---|
| `build.js` | Slide text, narration, alt text and the region each close-up shows; the layout is [`../_build/illustrated.js`](../_build/illustrated.js) |
| `img/` | The chapter's figures at full resolution (3,072 pixels on the long side), so close-ups stay sharp. The chapter page now shows figures built from the SVG masters in `docs/images/diagrams/b01-transformation-arc/masters/`, with the same wording and a slightly different layout. Before the deck is published, rebuild these from the masters and reset each close-up's `crop` |

Build it on GitHub with **Actions > Illustrated deck > Run workflow**: the finished decks, with the voice and captions, come back as the `illustrated-deck` artifact. Or build it on any computer with Node, Python and access to the voice service, using the commands in [`../_build/README.md`](../_build/README.md#build-a-picture-tour).

The narration is written once, in `build.js`; it becomes the speaker notes, and `narrate.py` reads it from there.
