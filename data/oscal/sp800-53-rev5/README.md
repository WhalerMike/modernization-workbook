# NIST SP 800-53 Rev 5 OSCAL catalog (pinned copy)

An unmodified copy of NIST's SP 800-53 Rev 5 catalog in OSCAL JSON, from [usnistgov/oscal-content](https://github.com/usnistgov/oscal-content/blob/5006f18c8047643eaa70e35dd0d20a58bcc41856/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json) at commit `5006f18c8047643eaa70e35dd0d20a58bcc41856` (October 22, 2026, the latest change to the file), downloaded December 4, 2026. It carries the SP 800-53A assessment objectives and methods for every control.

| File | Bytes | SHA-256 |
|---|---|---|
| `NIST_SP-800-53_rev5_catalog.json` | 10448237 | `64ca6b4161de51ab6af098a7d101d326f14c95e1abf721396cd8a049e8115eeb` |

**What reads it.** `scripts/render_authorities_table.py --check` confirms that each row of `data/federal-compliance-compliance-spine.yml` names an assessment objective that exists for its control, and a method (EXAMINE, INTERVIEW or TEST) that the catalog gives that control.

**License.** NIST publishes the OSCAL content repository as a work of the United States government, in the public domain in the United States and dedicated worldwide under CC0 1.0 ([LICENSE.md](https://github.com/usnistgov/oscal-content/blob/main/LICENSE.md)). The file is NIST's, provided "as is"; NIST is the source. Don't edit it.

**To move to a newer copy**, download the file from a newer commit, replace it, update the commit, date, size and SHA-256 here, and run `python scripts/render_authorities_table.py --check`. A row whose objective or method no longer exists will fail and needs a new one from the catalog.
