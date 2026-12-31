# Vendor product icons for the diagrams

The diagrams can show Microsoft's, AWS's and Google Cloud's own product icons on their cards. A card in a
`*.flow.yaml` source names one with `icon: <name>`:

```yaml
kv: {icon: key-vault, tone: blue, width: 185, title: "Key Vault", body: ["RBAC, purge protection"]}
```

`render.py` draws the icon left of the card's title.

## Where they come from

- `azure/*.svg` are Microsoft's [Azure architecture icons](https://learn.microsoft.com/azure/architecture/icons/), copied unmodified from Microsoft's download (`Azure_Public_Service_Icons_V25.zip`, downloaded November 22, 2026) by `vendor.py`.
- `entra/*.svg` are Microsoft's [Microsoft Entra architecture icons](https://learn.microsoft.com/entra/architecture/architecture-icons) (color set), copied unmodified from `Microsoft Entra architecture icons - Oct 2023.zip` (downloaded November 22, 2026), under the same terms.
- `aws/*.svg` are the [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/), copied unmodified from `Icon-package_07312026.zip` (downloaded November 23, 2026). AWS's terms on that page: "We allow customers and partners to use these toolkits and assets to create architecture diagrams. You can also put icons in materials like whitepapers, presentations, data sheets, and posters."
- `google-core/*.svg` and `google-category/*.svg` are Google Cloud's [product icons](https://cloud.google.com/icons), copied unmodified from `core-products-icons.zip` and `category-icons.zip` (downloaded November 23, 2026). Since 2025 Google gives unique icons only to about 20 core products; every other product uses its category's icon (Cloud KMS, Secret Manager and Certificate Manager: Security & Identity; Cloud DNS: Networking). Google's icon page: "Here you can find the Google Cloud product icons you need for your diagrams, technical documentation, and more."
- `power-platform/*.svg` are Microsoft's [Power Platform icons](https://learn.microsoft.com/power-platform/guidance/icons) and `dynamics/*.svg` its [Dynamics 365 icons](https://learn.microsoft.com/dynamics365/get-started/icons), copied unmodified from `Power-Platform-icons-scalable.zip` and `Dynamics-365-icons-scalable.zip` (downloaded December 31, 2026), under the same terms as the Azure icons.
- `icons.yml` lists every icon the diagrams may use, by name and by its path in the download.
- `manifest.json` records each download, its vendor's terms and each file's SHA-256. `scripts/tests/test_diagram_icons.py` fails if a file changes or isn't listed.

## Terms

AWS's terms are quoted above. Microsoft's terms on the icons page: "Microsoft permits the use of these icons in architectural diagrams, training materials, or documentation. You can copy, distribute, and display the icons only for the permitted use unless granted explicit permission by Microsoft. Microsoft reserves all other rights." The workbook uses them only in its diagrams, unmodified, and never as a logo for the workbook itself.

## The library

`InBox/Icons/` holds whole downloads, so any icon in them can be added without finding the download again:

| Set | Download | Holds |
|---|---|---|
| `azure` | `Azure_Public_Service_Icons_V25.zip` | Azure, Entra, Arc, Intune, Monitor, Sentinel, Defender for Cloud and Key Vault icons |
| `power-platform` | `Power-Platform-icons-scalable.zip` | Power Platform products, Copilot Studio, Agent 365 |
| `dynamics` | `Dynamics-365-icons-scalable.zip` | Dynamics 365 products |
| `m365-content` | `2024-microsoft-365-content-icons.zip` | Generic concept icons, not product icons |
| `fabric` | `Icons.zip` | `@fabric-msft/svg-icons` 6.1.0: Microsoft Fabric item and concept icons (MIT) |
| `fluent` | `fluentui-system-icons-svg.zip` | Fluent UI system icons (MIT). Only the SVGs of Microsoft's `fluentui-system-icons-main.zip`, which is over GitHub's 100 MB file limit; the parts left out are the same icons as PDF, Android and iOS files, and code |

The `cloud-curated` set reads `microsoft-cloud-product-icons-main.zip`, a third party's collection that has Teams, SharePoint, Purview and other Microsoft 365 icons. It isn't a Microsoft download, and its license grants no rights to Microsoft's icons. [Microsoft's trademark guidelines](https://www.microsoft.com/legal/intellectualproperty/trademarks) say many uses of its product icons need a license, so check them before adding an icon from it.

## Adding an icon

1. Find it: `python scripts/diagrams/icons/vendor.py --find key vault` lists each match as `set:path`.
2. Add it: `python scripts/diagrams/icons/vendor.py --add <name>=<set>:<path>`. The file name alone is enough if only one icon has it. This adds the line to `icons.yml`, copies the SVG and updates `manifest.json`.
3. Add `icon: <name>` to the card, and render in WSL: `python3 scripts/diagrams/render.py --dir docs/images/diagrams/<series> --only <diagram>`.

For Entra, AWS and Google Cloud, whose downloads aren't in the library, add the line to `icons.yml` by hand and give the zip: `python scripts/diagrams/icons/vendor.py aws=<AWS zip>`. Sets with no download given or in the library keep their committed files.

Other vendors: Oracle (OCI) publishes its diagram icons only as PowerPoint, draw.io and Visio toolkits, under a legal notice that doesn't grant redistribution, and Cisco's network topology icons come as JPG, EPS and Visio files that "you may not alter". Neither is vendored here; OCI and Cisco cards keep plain titles.
