# Icon library

The one place the workbook's figures, documents and decks get icons from. It is written for AI tools first; people use it the same way.

## Rules for AI tools

1. **Look up the concept** in [manifests/semantic-aliases.csv](manifests/semantic-aliases.csv). It is short: read all of it.
2. **Not there? Search** every collection: `python assets/icons/icon.py find <words>`.
3. **Insert it with the tool:** `python assets/icons/icon.py get <alias or icon ID> --x 40 --y 20 --size 32`. Paste the whole `<g>` it prints into the SVG, unchanged.
4. **No shell?** Copy the file at the `path` in its catalog, byte for byte. Never retype, trace, simplify or redraw an icon.
5. **Check the figure:** `python assets/icons/icon.py check <figure.svg>` must report 0 problems.
6. **No match? Say so** and draw a plain labeled box. That is a good answer, not a failure. Never invent an icon, an icon ID or a look-alike. The same goes for an alias with an empty `icon_id`: those products have no icon that may be used.

You may move an icon and scale it evenly. **Never** recolor, crop, rotate, flip or stretch it, or add effects.

Always write the product's name next to a product icon.

## Which icon to choose

Take the first that is accurate:

1. The product's own icon, when the figure means that product.
2. The alias for a general idea, such as a document, a server or an alert. These are full-color icons from Azure's set.
3. A workbook original (`fmw:…`).
4. A plain labeled box.

**Don't use Fluent icons,** or other flat one-color icon sets (Font Awesome, Material and the like), in new figures. The workbook uses full-color icons only.

Choose by meaning, not by shape. Use one icon for one meaning within a figure. The Windows logo and the Entra ID icon don't mean Active Directory: use `active_directory`.

## Examples

```bash
python assets/icons/icon.py find certificate
python assets/icons/icon.py get key_vault --x 40 --y 20 --size 32
python assets/icons/icon.py get active_directory --x 120 --y 20 --size 32
python assets/icons/icon.py get key_vault --x 200 --y 20 --size 32 --id icon-key-vault-2
python assets/icons/icon.py get server --file server.svg
python assets/icons/icon.py check my-figure.svg
```

- One figure using an icon twice needs a different `--id` for each copy.
- In a `*.flow.yaml` diagram source, write `icon: key-vault` (a name in [diagram-names.csv](manifests/diagram-names.csv)), an alias, or a quoted ID: `icon: "microsoft:azure:virtual-wans"`. The renderer inserts it.
- For Word or PowerPoint, save the file with `--file` and insert it as a picture.
- For an AI tool that can't reach this repository, make a small set of files to upload: `python assets/icons/icon.py pack icons.zip`.

`check` recognizes an icon by its `data-icon-id`. It can't tell that an untagged drawing is a retyped icon, so look at the finished figure too.

## Icon IDs

| Collection | Pattern | Example |
|---|---|---|
| Microsoft products | `microsoft:<collection>:<name>` | `microsoft:entra:id`, `microsoft:azure:key-vault` |
| Microsoft Fabric | `microsoft:fabric:<name>:<size>:<style>` | `microsoft:fabric:lakehouse:64:item` |
| AWS, Google Cloud | `aws:<name>`, `google-cloud:<name>` | `aws:kms` |
| Workbook originals | `fmw:<subject>:<name>` | `fmw:directory:active-directory` |

## What is here

| Path | Contents |
|---|---|
| [manifests/semantic-aliases.csv](manifests/semantic-aliases.csv) | The icon to use for each concept |
| `manifests/icon-catalog-<collection>.csv` | Every icon: ID, name, kind, file, size, SHA-256, source |
| [catalog/index.md](catalog/index.md) | The collections, and a picture of every alias |
| `catalog/icon-catalog.html` | A page to search by picture; open it from a checkout |
| `microsoft/`, `aws/`, `google-cloud/`, `fmw/` | The SVG files |
| `source-packages/` | The vendors' downloads |

Sources, vendors' terms, and how to add or update icons: [ICON-GOVERNANCE.md](ICON-GOVERNANCE.md).
