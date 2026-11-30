---
title: "Every modernization is a *governance* modernization."
subtitle: "The Federal Modernization Workbook is a set of topic books for moving a federal IT estate from Active Directory, Group Policy and on-premises infrastructure to cloud identity and governed hybrid operations. Each book opens with one question, answers it in four parts, and footnotes every external claim to a primary source."
pagetitle: "Federal Modernization Workbook"
description: "The Federal Modernization Workbook's home page: start from a topic, a role or a learning path, and browse everything the workbook offers by type, role and topic."
doc-type: section-landing
fmw-eyebrow: "Federal Modernization Workbook"
nl-keep-eyebrow: true
page-layout: full
toc: false
css: new-look.css
body-classes: fmw-new-look nl-home-body
hide-description: true
---

<!-- The site's home page. scripts/newlook/postrender.py publishes it at the site root (index.html);
     docs/new-look/index.html forwards there. The title and subtitle come from index.qmd (the
     classic home) and the included parts from the catalog and data files: run
     python scripts/newlook/build_context.py after editing either. -->

```{=html}
<div class="nl-page nl-why-governance">
```

**Why governance.** For twenty years Active Directory did governance that nobody wrote down. Where a user or a computer sat in the forest decided what it could reach, which settings it received and who could change it. Moving to Microsoft Entra ID, Intune and hybrid operations removes that machinery piece by piece, so each rule it carried has to be rebuilt on purpose: which system is authoritative for each identity, who approves access, and how every change is recorded and checked for drift. [Book 01](../books/b01-transformation-arc/index.md) makes the case, [Book 02, Chapter 02](../books/b02-identity/02-the-structural-problem.md#the-migration-is-a-governance-event) shows what moves, and [Book 13](../books/b13-governance/index.md) keeps it from decaying.

**Federal requirements are the other half.** FISMA, the NIST SP 800-53 controls in the FedRAMP Moderate baseline, OMB memoranda and CISA directives already require an agency to know what it runs, control change and keep evidence. The workbook ties each step to those requirements, and its scripts produce the evidence that supports each control. [Book 14](../books/b14-compliance/index.md) covers the controls and the authorization package.

```{=html}
</div>
```

## Start with these {#start}

{{< include _start.md >}}

## Topics {#topics}

{{< include _topics.md >}}

## Roles {#roles}

{{< include _roles.md >}}

## Learning paths {#paths}

{{< include _paths.md >}}

{{< include _checked.md >}}

## More ways in {#more}

{{< include _more.md >}}
