# Icon governance

Where the icons come from, what their owners allow, and how the library changes. How to use an icon: [README.md](README.md).

## Sources and terms

[manifests/package-provenance.csv](manifests/package-provenance.csv) records each download: vendor, page, date, SHA-256 and the vendor's terms. The packages kept here are in `source-packages/`, unmodified.

- **The icons belong to their vendors.** The workbook's own [license](../../LICENSE.md) doesn't cover them.
- **Microsoft's architecture icons** (Azure, Entra, Power Platform, Dynamics 365, Microsoft 365 content): "Microsoft permits the use of these icons in architectural diagrams, training materials, or documentation." Don't use one as a logo for the workbook or anything else.
- **Fabric icons** are under the MIT License. It covers copying the files, not Microsoft's trademarks: use the Purview, Power BI and Copilot icons in that package only to show those products in a figure.
- **AWS and Google Cloud:** each one's terms are in the provenance file.

Not in the library:

- **Fluent icons.** The editor decided against their look. For the same reason the Microsoft 365 content package and Fabric's one-color icons are kept in `source-packages/` but not unpacked.
- **Microsoft 365 product icons** (Teams, SharePoint, Exchange, OneDrive and others). None of the packages has them, and [Microsoft's trademark guidelines](https://www.microsoft.com/legal/intellectualproperty/trademarks) say many uses of its product icons need a license. Their aliases have an empty `icon_id`, so figures use a plain labeled box.
- **Oracle and Cisco icons.** Oracle's come under a notice that doesn't grant redistribution; Cisco's come as files that "you may not alter".

## Files a person edits

| File | Rule |
|---|---|
| `manifests/semantic-aliases.csv` | One row per concept. Add one only when the icon accurately means the concept, and look at it in `catalog/aliases.svg` first |
| `manifests/diagram-names.csv` | Short names for `icon:` in diagram sources. Don't rename one that a source uses |
| `manifests/package-provenance.csv` | One row per download; `build` fills in the SHA-256 and size |
| `fmw/*.svg` and `manifests/icon-catalog-fmw.csv` | Workbook originals. Draw one only when no vendor icon has the meaning, never as a look-alike of a vendor's icon, and say in its name that it was drawn for the workbook |

Everything else is written by `python assets/icons/icon.py build`. Never edit an icon file.

## Adding or updating a package

1. Put the vendor's zip in `source-packages/microsoft/` and add its row to `package-provenance.csv`. For a newer version, change the package name in `COLLECTIONS` in `icon.py`.
2. Run `python assets/icons/icon.py build`, then `python assets/icons/icon.py check`.
3. Look at the result in `catalog/icon-catalog.html`, and commit the package with what `build` wrote.

`build` keeps the ID of an icon it already knows, by its place in the package or its content. An icon that a newer package drops keeps its file and is marked `retired`. Files with the same content are unpacked once; [duplicate-assets.csv](manifests/duplicate-assets.csv) lists the copies.

Only the icons in use from the Entra, AWS and Google Cloud downloads are kept, without the packages. Adding the Entra zip under the name in the provenance file unpacks the rest and keeps the current IDs.
