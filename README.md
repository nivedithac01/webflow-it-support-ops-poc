# Webflow IT Support Ops POC — SaaS Tools Lifecycle Manager

A Python demonstration tool built to showcase IT support automation skills relevant to the **Webflow IT Support Specialist, EMEA** role.

## What It Demonstrates

This POC simulates the core IT operations workflows a dedicated EMEA IT support specialist would own at a remote-first SaaS company like Webflow:

| Module | Description |
|--------|-------------|
| **Employee Onboarding** | Automated Okta account creation, Google Workspace provisioning, Slack/Zoom/Jira access grants, Jamf MDM device enrolment trigger |
| **Device Enrolment Tracker** | Jamf MDM enrolment status report — flags non-enrolled and non-compliant macOS endpoints |
| **Offboarding Checklist Generator** | Structured offboarding tasks: Okta suspension, SaaS licence revocation, Jamf remote wipe, Google Workspace data transfer |
| **Licence Audit** | Scans all SaaS tool assignments per user, identifies inactive/at-risk licences for cleanup |

## Tech Stack

- **Language:** Python 3.10+
- **SaaS platforms simulated:** Okta, Google Workspace, Slack, Zoom, Jira Service Management, Confluence, Zendesk
- **MDM:** Jamf Pro (enrolment and compliance simulation)
- **No external dependencies** — uses Python standard library only (mock data for demo purposes)

## Running the Tool

```bash
python saas_lifecycle_manager.py
```

### Sample Output

```
======================================================================
  SaaS Tools Lifecycle Manager — Webflow IT Support Ops POC
======================================================================

[1] ONBOARDING AUTOMATION — Employee E004 (Dan Patel, new joiner)
...

[2] JAMF MDM DEVICE ENROLMENT REPORT
  Alice Morgan         | macOS  | Enrolled: True  | Compliance: compliant
  Clara Nguyen         | macOS  | Enrolled: True  | Compliance: non-compliant  *** ACTION REQUIRED
  Dan Patel            | macOS  | Enrolled: False | Compliance: pending        *** ACTION REQUIRED

[3] OFFBOARDING CHECKLIST — Employee E005 (Eva Schmidt)
  [CRITICAL] Okta account suspension
  [HIGH    ] Google Workspace suspension
  [HIGH    ] SaaS licence revocation
  ...

[4] SAAS LICENCE AUDIT
  Okta                   | Assigned: 5/5 | Utilisation: 100.0%
  Google Workspace       | Assigned: 5/5 | Utilisation: 100.0%
  Jira                   | Assigned: 3/5 | Utilisation: 60.0%
  ...
```

## Relevance to Webflow EMEA IT Support Role

This POC directly maps to the key responsibilities listed in the Webflow job description:

- **Tier 1–3 support independence** — structured triage and escalation logic per incident type
- **Employee technology lifecycle** — automated onboarding/offboarding covering all SaaS platforms
- **Google Workspace + Okta administration** — user provisioning, group management, SSO/MFA, deprovisioning
- **Mac endpoint management via Jamf** — enrolment status tracking, compliance monitoring, remote wipe trigger
- **SaaS platform administration** — Slack, Zoom, Atlassian (Jira, Confluence) access management
- **Runbook-driven operational consistency** — structured checklist output for repeatable processes
- **Python automation** — reduces manual EMEA IT workload for recurring lifecycle tasks

## Author

**Niveditha Cherukuri**
London, UK | [LinkedIn](https://www.linkedin.com/in/niveditha-cherukuri-8440033b5) | [GitHub](https://github.com/nivedithac01)
