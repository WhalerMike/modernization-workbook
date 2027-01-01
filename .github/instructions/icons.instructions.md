---
applyTo: "**/*.svg,**/*.flow.yaml,presentations/**"
---

Icons come only from the shared library. Read [assets/icons/README.md](../../assets/icons/README.md) before adding one.

- Look up the concept in `assets/icons/manifests/semantic-aliases.csv`, or run `python assets/icons/icon.py find <words>`.
- Insert it with `python assets/icons/icon.py get <alias or icon ID> --x <x> --y <y> --size <size>`. Never retype, trace or redraw an icon.
- Don't use Fluent or other flat one-color icons in new figures.
- Never recolor, crop, rotate, flip or stretch an icon, and write a product's name next to its icon.
- No match, or an alias with an empty `icon_id`: draw a plain labeled box and say so.
- Run `python assets/icons/icon.py check <figure.svg>` before committing.
