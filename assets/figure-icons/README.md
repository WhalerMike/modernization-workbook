# Icons for ideas

Microsoft's Fluent icons, which the figure masters use for ideas that the workbook's own color icons don't cover, such
as a fingerprint, a key or a clock. A current product keeps its own icon; see
[Workbook images](../../docs/images/diagrams/README.md).

Only the icons a master uses are kept here, as Microsoft published them.

| Folder | Set | Source | Microsoft's terms |
|---|---|---|---|
| `fluent/` | Fluent UI System Icons | [microsoft/fluentui-system-icons](https://github.com/microsoft/fluentui-system-icons) | MIT License: see [`fluent/LICENSE`](fluent/LICENSE). Filled with the color of the panel they sit in. |

**Active Directory** is the workbook's own blue triangle, drawn in the master. No current Microsoft icon set in use here
has an icon for the on-premises directory.

These icons aren't covered by the workbook's own licenses. To use another one, copy its file here unchanged and tag the
icon in the master with `data-fmw-icon` (its path in this folder) and `data-fmw-icon-sha256`.
`python scripts/diagrams/build_art.py --check` fails when an icon's shapes differ from its file.
