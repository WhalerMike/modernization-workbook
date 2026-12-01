---
title: "Every modernization is a *governance* modernization."
subtitle: "The Federal Modernization Workbook is a set of topic books for modernizing a federal IT estate as one governed system: its identities, devices, networks, applications and data, across every cloud provider and what stays on premises. It works toward Zero Trust and a secure access edge (SASE), ties every step to federal requirements, and keeps the evidence an authorizing official needs. Where the estate starts from Active Directory and Microsoft 365, it shows the move step by step. Each book opens with one question, answers it in four parts, and footnotes every external claim to a primary source."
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

**Every provider, one posture.** The network, every cloud provider and on-premises virtualization are one system to govern. Each provider's own tool sees only its own platform, so no single product or tenant score can certify Zero Trust; only the agency can hold one posture across all of them. [Book 10](../books/b10-cloud-boundary/index.md) sets the authorization boundary, [Book 09](../books/b09-network/index.md) the network and SASE, and [Book 11](../books/b11-zero-trust/index.md) assesses Zero Trust across the whole estate.

```{=html}
</div>
```

## Topics {#topics}

{{< include _topics.md >}}

## Start with these {#start}

{{< include _start.md >}}

## Roles {#roles}

{{< include _roles.md >}}

## Learning paths {#paths}

{{< include _paths.md >}}

{{< include _checked.md >}}

## More ways in {#more}

{{< include _more.md >}}
