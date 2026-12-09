# SMID Compass — Hybrid licensing policy

## Purpose

Protect the project's implementation and internal materials while enabling
noncommercial dissemination of approved public-facing and educational content.
This policy does not transfer ownership or itself grant a Creative Commons license.

## Scope

| Material | Default / proposed license |
| --- | --- |
| Application source code, scripts, dependencies authored for the project | Rights reserved (third-party terms remain applicable) |
| Terraform, infrastructure, deployment and operational configuration | Rights reserved |
| Agent instructions, prompts, workflows, safety/privacy controls, tests and validation evidence | Rights reserved |
| Internal architecture, plans, snapshots, technical documentation and other unmarked project materials | Rights reserved |
| Approved original public-facing documentation | CC BY-NC-ND 4.0, only when individually authorized and marked |
| Approved original educational materials | CC BY-NC-SA 4.0, only when individually authorized and marked |
| Third-party content, including imported PDFs and legal/public information | Original applicable rights and terms; no relicensing by this policy |

The root [LICENSE](../../LICENSE) is the default rights notice. Existing material
is not automatically reclassified or relicensed. In particular, the immutable
source snapshot must remain unchanged, and imported documents must not be
assumed to be owned by Save My Identity.

## Creative Commons options

- [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/):
  permits noncommercial sharing of unadapted material with attribution.
  Sharing adapted material requires separate permission unless otherwise allowed by law.
- [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/):
  permits noncommercial sharing and adaptation with attribution; shared
  adaptations must use the same or a compatible license under its terms.

Use the official license texts, not a modified license. CC licenses are not
recommended for software itself.

## Approval and publication workflow

1. Confirm the rights holders and their authority to license each work, including
   contributions, embedded images and third-party excerpts.
2. Review for personal data, secrets, internal infrastructure and security
   details; remove or exclude material not authorized for disclosure.
3. Obtain and record approval from the authorized rights holders and the
   designated Save My Identity governance representative.
4. Identify the exact approved file/version and selected license in a reviewable
   change. Use [docs/public/](../public/README.md) for approved public-facing
   documentation and [docs/educational/](../educational/README.md) for
   approved educational materials; directory names do not grant a license.
5. Include an explicit notice on each approved work (or an unambiguous sidecar
   for non-text files) identifying the work, rights holder, year, license name,
   official license URL, and any excluded third-party content.
6. Publish only the approved version, keeping a record of the decision and date.

Example attribution notice (template only; not a license grant):
`[Title] — © [year] [confirmed rights holder], licensed under [CC license name
and official URL], except where otherwise noted.`

## Changes and revocation

The authorized rights holders may change the policy and choose different
terms for future releases or stop distributing a work. Previously granted
Creative Commons permissions are irrevocable for recipients complying with
their terms; making the repository private does not undo those grants.
No change may override applicable third-party licenses or statutory rights.

## Repository security

The repository remains public during the pilot. Public visibility does not
constitute an open-source license. Licensing is not access control and cannot
prevent viewing, cloning or other actions permitted by law or GitHub's terms.
Restrict write and administrative permissions to authorized collaborators.
Do not publish secrets, personal data or material not authorized for disclosure;
audit Git history and artifacts and revoke or rotate any exposed credentials.
Do not commit Terraform state or secrets. Enable or verify Secret Scanning,
Push Protection and Dependabot alerts. Review security controls, intellectual
property governance and applicable Cyber Resilience Act (CRA) requirements
when transitioning to the official nonprofit GitHub organization. Any future
visibility or licensing change requires a separate authorized decision.

## Initial status

No existing files have been approved or marked for Creative Commons release
by this policy. The ownership and third-party rights review is pending.
