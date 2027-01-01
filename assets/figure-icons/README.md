# Icons for ideas and on-premises servers

Microsoft symbols that the figure masters use for ideas. New and redrawn figures use the workbook's own color icons
first, and the `fluent/` icons for anything those don't cover. The other two sets stay for the figures that still use
them. A current product keeps its own icon; see [Workbook images](../../docs/images/diagrams/README.md).

Only the icons a master uses are kept here, as Microsoft published them. File names are lowercased, except in `fluent/`.

| Folder | Set | Source | Microsoft's terms |
|---|---|---|---|
| `microsoft-365/` | Microsoft 365 architecture icons, 2024, "Microsoft Blue", dark blue | [Architecture icons and templates](https://learn.microsoft.com/microsoft-365/solutions/architecture-icons-templates) | Permitted in architectural diagrams, training materials and documentation. Copy, distribute and display them only for that use. Microsoft reserves all other rights. |
| `cloud-enterprise/` | Microsoft Azure, Cloud and Enterprise Symbol / Icon Set, version 2.7 | Microsoft [retired the download](https://www.microsoft.com/download/details.aspx?id=41937). These files come from a [public copy](https://github.com/Azure-Player/icons-and-symbols/tree/62c61cb39b473bd5a404f2a5983678df9c8c9f55) that includes Microsoft's instructions. | The instructions permit use in architectural diagrams, training decks, documentation, books and videos that explain Microsoft products. Resize them, but don't change their shape. A one-color symbol may be white on a colored background. |
| `fluent/` | Fluent UI System Icons | [microsoft/fluentui-system-icons](https://github.com/microsoft/fluentui-system-icons) | MIT License: see [`fluent/LICENSE`](fluent/LICENSE). Filled with the color of the panel they sit in. |

**Active Directory** is the workbook's own blue triangle, drawn in the master. No current Microsoft icon set in use here
has an icon for the on-premises directory; older figures use `cloud-enterprise/domain-controller.svg`.

These icons aren't covered by the workbook's own licenses. To use another one, copy its file here unchanged and tag the
icon in the master with `data-fmw-icon` (its path in this folder) and `data-fmw-icon-sha256`.
`python scripts/diagrams/build_art.py --check` fails when an icon's shapes differ from its file.
