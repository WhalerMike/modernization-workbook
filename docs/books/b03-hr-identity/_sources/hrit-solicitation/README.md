# Source files: Federal HRIT Modernization solicitation (24322626R0007)

Reference copies of two Office of Personnel Management procurement documents behind this book. They aren't published on the site. OPM's posting on [SAM.gov](https://sam.gov/workspace/contract/opp/8cfe1844758c4fb2b10f5ef192b62f89/view) is the authority.

> **Superseded version.** The PDF is the **original solicitation, issued October 17, 2025** (157 pages). The workbook cites **Amendment 4**, posted December 11, 2025 (159 pages). Use these files for background and for comparing versions. Quote and cite Amendment 4, and don't copy a page number from this PDF into a citation without checking it there.

| File | What it is | SHA-256 |
|---|---|---|
| [`24322626R0007_original_2025-10-17_solicitation.pdf`](24322626R0007_original_2025-10-17_solicitation.pdf) | Solicitation as first issued, including the Performance Work Statement (PWS) and its appendixes | `e6749055ec2ced1fac68e7f1026d8e8e0851080790c42e7e8e11c50faf57306c` |
| [`24322626R0007_attachment-0001_requirements-checklist.xlsx`](24322626R0007_attachment-0001_requirements-checklist.xlsx) | Attachment 0001, Appendix A Requirements Checklist: 246 numbered requirements, each for the offeror to mark as out of the box, configuration or customization. The file doesn't state which amendment it belongs to | `83511c1e9ecd1d0930ab61dfb5cf4a8057b1e33d1e7649cf539bcd11a19e8954` |

Both files are unmodified copies, renamed, added January 2, 2027.

## Where the identity requirements are

Pages are those of the October 17, 2025 PDF. The last column gives the Amendment 4 page where the workbook already cites the same item.

| Topic | Where | October 2025 page | Amendment 4 page |
|---|---|---|---|
| "Integrate and implement OPM approved identity management solution using OPM MS Entra-based solution" | PWS §5.1.1, item 3 | 26 | 26 |
| Integration with OPM's identity provider and single sign-on, accepting a SAML assertion | PWS §6.6.2 | 48 | 48 |
| Single sign-on and data pre-fill | PWS Appendix A, Req. 4; checklist Req. 4 | 59 | Not cited |
| SCIM 2.0 provisioning from the Government's identity provider to the contractor's system | PWS Appendix A, Req. 5; checklist Req. 5 | 59 | 59 |
| Integration with Microsoft Entra ID for identity federation and access control | PWS Appendix B, Core Implementation Integrations, item 3a | 83 | Not cited; check it there before using it |
| Sample interconnection: Identity Management Solution, with Core HCM as the authoritative source for user identity data | PWS Appendix B | 93 | 95 |
| Phishing-resistant multifactor authentication and SCIM provisioning | Clause 1752.224-70, Identification and Authentication | 97–98 | 99–100 (cited with clause 1752.224-71) |

The checklist never names Microsoft Entra. The Entra wording is only in the PWS.

For what these requirements mean for an agency, see [Chapter 03, Federal HR 2.0 and the Core HCM Platform](../../03-federal-hr-2-0.md).
