"""
SaaS Tools Lifecycle Manager — Webflow IT Support Ops POC
==========================================================
Demonstrates IT support automation skills for a Webflow EMEA IT Support Specialist role.

Covers:
- Employee onboarding automation (Okta provisioning, Google Workspace setup, Slack/Zoom/Jira access)
- Device enrolment tracker (Jamf MDM enrolment status)
- Offboarding checklist generator
- Licence audit (which tools are active per user)

Note: Uses mock/simulated data to demonstrate logic. In production, these would integrate
with the Okta API, Google Admin SDK, Jamf Pro API, and Slack API.
"""

from __future__ import annotations

import json
import random
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from typing import Optional


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------

@dataclass
class Employee:
    employee_id: str
    full_name: str
    email: str
    department: str
    location: str  # e.g. "EMEA - London", "US - San Francisco"
    start_date: str
    status: str = "active"  # active | offboarding | offboarded


@dataclass
class OktaUser:
    employee_id: str
    okta_id: str
    status: str  # active | suspended | deprovisioned
    mfa_enrolled: bool
    sso_apps: list[str] = field(default_factory=list)


@dataclass
class GoogleWorkspaceUser:
    employee_id: str
    google_email: str
    groups: list[str] = field(default_factory=list)
    drive_quota_used_gb: float = 0.0
    suspended: bool = False


@dataclass
class DeviceRecord:
    employee_id: str
    serial_number: str
    device_type: str  # macOS | Windows | iOS
    jamf_enrolled: bool
    os_version: str
    compliance_status: str  # compliant | non-compliant | pending
    last_check_in: str


@dataclass
class SaaSLicence:
    tool: str
    employee_id: str
    assigned: bool
    last_active: Optional[str] = None


# ---------------------------------------------------------------------------
# Mock Data Store
# ---------------------------------------------------------------------------

MOCK_EMPLOYEES = [
    Employee("E001", "Alice Morgan",   "alice.morgan@webflow.com",   "Engineering",  "EMEA - London",          "2024-09-01"),
    Employee("E002", "Ben Clarke",     "ben.clarke@webflow.com",     "Design",       "EMEA - London",          "2024-11-15"),
    Employee("E003", "Clara Nguyen",   "clara.nguyen@webflow.com",   "Marketing",    "US - San Francisco",     "2023-03-20"),
    Employee("E004", "Dan Patel",      "dan.patel@webflow.com",      "Sales",        "EMEA - London",          "2025-01-10"),
    Employee("E005", "Eva Schmidt",    "eva.schmidt@webflow.com",    "HR",           "EMEA - London",          "2024-07-01", status="offboarding"),
]

SAAS_TOOLS = ["Okta", "Google Workspace", "Slack", "Zoom", "Jira", "Confluence", "Zendesk"]

MOCK_OKTA_USERS = {
    "E001": OktaUser("E001", "okta-001", "active",   True,  ["Slack", "Jira", "Confluence", "Zoom"]),
    "E002": OktaUser("E002", "okta-002", "active",   True,  ["Slack", "Figma", "Zoom"]),
    "E003": OktaUser("E003", "okta-003", "active",   True,  ["Slack", "Zoom", "Marketo", "Salesforce"]),
    "E004": OktaUser("E004", "okta-004", "active",   False, ["Slack", "Salesforce", "Zoom"]),
    "E005": OktaUser("E005", "okta-005", "active",   True,  ["Slack", "Workday"]),
}

MOCK_GWS_USERS = {
    "E001": GoogleWorkspaceUser("E001", "alice.morgan@webflow.com",   ["eng-team@", "all-emea@"], 12.4),
    "E002": GoogleWorkspaceUser("E002", "ben.clarke@webflow.com",     ["design-team@", "all-emea@"], 5.1),
    "E003": GoogleWorkspaceUser("E003", "clara.nguyen@webflow.com",   ["marketing-team@", "all-us@"], 22.9),
    "E004": GoogleWorkspaceUser("E004", "dan.patel@webflow.com",      ["sales-team@", "all-emea@"], 1.2),
    "E005": GoogleWorkspaceUser("E005", "eva.schmidt@webflow.com",    ["hr-team@", "all-emea@"], 8.7),
}

MOCK_DEVICES = {
    "E001": DeviceRecord("E001", "C02XY1234",  "macOS",   True,  "macOS 14.4", "compliant",     "2025-03-16"),
    "E002": DeviceRecord("E002", "C02AB5678",  "macOS",   True,  "macOS 14.3", "compliant",     "2025-03-15"),
    "E003": DeviceRecord("E003", "C02CD9012",  "macOS",   True,  "macOS 13.7", "non-compliant", "2025-02-28"),
    "E004": DeviceRecord("E004", "PENDING",    "macOS",   False, "N/A",        "pending",       "N/A"),
    "E005": DeviceRecord("E005", "C02EF3456",  "macOS",   True,  "macOS 14.4", "compliant",     "2025-03-10"),
}


def _mock_licence_assigned(tool: str, emp_id: str) -> bool:
    """Simulate which tools are assigned to which employees."""
    always_on = {"Okta", "Google Workspace", "Slack", "Zoom"}
    if tool in always_on:
        return True
    tool_map = {
        "Jira":        {"E001", "E002", "E005"},
        "Confluence":  {"E001", "E002", "E005"},
        "Zendesk":     {"E003", "E004"},
    }
    return emp_id in tool_map.get(tool, set())


MOCK_LICENCES: list[SaaSLicence] = [
    SaaSLicence(tool, emp.employee_id, _mock_licence_assigned(tool, emp.employee_id),
                "2025-03-10" if _mock_licence_assigned(tool, emp.employee_id) else None)
    for emp in MOCK_EMPLOYEES
    for tool in SAAS_TOOLS
]


# ---------------------------------------------------------------------------
# Onboarding Automation
# ---------------------------------------------------------------------------

def run_onboarding(employee_id: str) -> dict:
    """
    Simulate onboarding automation for a new employee.
    Covers: Okta account creation, Google Workspace provisioning,
    Slack/Zoom/Jira access grants, Jamf MDM device enrolment trigger.
    """
    emp = next((e for e in MOCK_EMPLOYEES if e.employee_id == employee_id), None)
    if not emp:
        return {"error": f"Employee {employee_id} not found."}

    steps = []

    # Step 1: Okta user creation + MFA enrolment invite
    steps.append({
        "step": "Okta provisioning",
        "action": f"Created Okta account for {emp.email}",
        "mfa_enrollment_invite_sent": True,
        "status": "completed",
    })

    # Step 2: Google Workspace account + group membership
    dept_group = f"{emp.department.lower()}-team@webflow.com"
    region_group = "all-emea@webflow.com" if "EMEA" in emp.location else "all-us@webflow.com"
    steps.append({
        "step": "Google Workspace setup",
        "action": f"Provisioned {emp.email}, added to [{dept_group}, {region_group}]",
        "status": "completed",
    })

    # Step 3: Slack workspace invite + channel adds
    channels = ["#general", "#it-help", f"#{emp.department.lower()}"]
    steps.append({
        "step": "Slack access",
        "action": f"Sent Slack invite to {emp.email}, added to {channels}",
        "status": "completed",
    })

    # Step 4: Zoom licence assignment
    steps.append({
        "step": "Zoom licence",
        "action": f"Assigned standard Zoom Pro licence to {emp.email}",
        "status": "completed",
    })

    # Step 5: Jira/Confluence access (engineering & operations roles)
    if emp.department in ("Engineering", "Design", "HR"):
        steps.append({
            "step": "Jira / Confluence access",
            "action": f"Granted Jira Service Management + Confluence access to {emp.email}",
            "status": "completed",
        })

    # Step 6: Jamf MDM device enrolment
    device = MOCK_DEVICES.get(employee_id)
    if device and not device.jamf_enrolled:
        steps.append({
            "step": "Jamf MDM enrolment",
            "action": f"Sent Jamf enrolment invitation to {emp.email} for device {device.serial_number}",
            "status": "pending_user_action",
        })
    elif device and device.jamf_enrolled:
        steps.append({
            "step": "Jamf MDM enrolment",
            "action": f"Device {device.serial_number} already enrolled — compliance: {device.compliance_status}",
            "status": "already_enrolled",
        })

    return {
        "employee_id": employee_id,
        "employee_name": emp.full_name,
        "onboarding_date": emp.start_date,
        "steps_completed": len([s for s in steps if s["status"] == "completed"]),
        "total_steps": len(steps),
        "steps": steps,
    }


# ---------------------------------------------------------------------------
# Device Enrolment Tracker
# ---------------------------------------------------------------------------

def get_device_enrolment_report() -> list[dict]:
    """Return Jamf MDM enrolment status for all employees."""
    report = []
    for emp in MOCK_EMPLOYEES:
        device = MOCK_DEVICES.get(emp.employee_id)
        if device:
            report.append({
                "employee_id": emp.employee_id,
                "employee_name": emp.full_name,
                "location": emp.location,
                "serial_number": device.serial_number,
                "device_type": device.device_type,
                "jamf_enrolled": device.jamf_enrolled,
                "os_version": device.os_version,
                "compliance_status": device.compliance_status,
                "last_check_in": device.last_check_in,
                "action_required": not device.jamf_enrolled or device.compliance_status == "non-compliant",
            })
    return report


# ---------------------------------------------------------------------------
# Offboarding Checklist Generator
# ---------------------------------------------------------------------------

def generate_offboarding_checklist(employee_id: str) -> dict:
    """
    Generate a structured offboarding checklist for an employee.
    Covers: SaaS deprovisioning, device collection, data transfer, access audit.
    """
    emp = next((e for e in MOCK_EMPLOYEES if e.employee_id == employee_id), None)
    if not emp:
        return {"error": f"Employee {employee_id} not found."}

    okta = MOCK_OKTA_USERS.get(employee_id)
    gws = MOCK_GWS_USERS.get(employee_id)
    device = MOCK_DEVICES.get(employee_id)
    licences = [l for l in MOCK_LICENCES if l.employee_id == employee_id and l.assigned]

    checklist = [
        {
            "task": "Okta account suspension",
            "detail": f"Suspend Okta user {okta.okta_id} to block SSO access immediately",
            "priority": "CRITICAL",
            "completed": False,
        },
        {
            "task": "Google Workspace suspension",
            "detail": f"Suspend {gws.google_email}, transfer Drive data to manager, remove from groups: {gws.groups}",
            "priority": "HIGH",
            "completed": False,
        },
        {
            "task": "Slack deactivation",
            "detail": f"Deactivate {emp.email} in Slack, export DM history if required by HR/Legal",
            "priority": "HIGH",
            "completed": False,
        },
        {
            "task": "SaaS licence revocation",
            "detail": f"Revoke licences for: {[l.tool for l in licences]}",
            "priority": "HIGH",
            "completed": False,
        },
        {
            "task": "Device collection / wipe",
            "detail": (
                f"Collect device {device.serial_number} ({device.device_type}) from {emp.location}. "
                f"Initiate remote wipe via Jamf if device not returned within 2 business days."
            ) if device else "No device record found — verify with HR",
            "priority": "HIGH",
            "completed": False,
        },
        {
            "task": "Email forwarding setup",
            "detail": f"Configure auto-reply on {gws.google_email} and forward inbound to manager for 30 days",
            "priority": "MEDIUM",
            "completed": False,
        },
        {
            "task": "Access audit",
            "detail": "Review any shared accounts, service account memberships, or GitHub org access",
            "priority": "MEDIUM",
            "completed": False,
        },
        {
            "task": "IT asset register update",
            "detail": "Mark device as returned/decommissioned in asset inventory",
            "priority": "LOW",
            "completed": False,
        },
    ]

    return {
        "employee_id": employee_id,
        "employee_name": emp.full_name,
        "last_day": (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d"),
        "location": emp.location,
        "total_tasks": len(checklist),
        "critical_tasks": len([t for t in checklist if t["priority"] == "CRITICAL"]),
        "checklist": checklist,
    }


# ---------------------------------------------------------------------------
# Licence Audit
# ---------------------------------------------------------------------------

def run_licence_audit() -> dict:
    """
    Audit SaaS tool licence assignments across all employees.
    Flags inactive licences (assigned but no recent activity) for review.
    """
    tool_summary = {}
    inactive_flags = []

    for tool in SAAS_TOOLS:
        assigned = [l for l in MOCK_LICENCES if l.tool == tool and l.assigned]
        unassigned = [l for l in MOCK_LICENCES if l.tool == tool and not l.assigned]

        # Flag licences with no activity in 30+ days (simulated)
        for lic in assigned:
            emp = next((e for e in MOCK_EMPLOYEES if e.employee_id == lic.employee_id), None)
            if emp and emp.status == "offboarding":
                inactive_flags.append({
                    "tool": tool,
                    "employee_id": lic.employee_id,
                    "employee_name": emp.full_name,
                    "status": "offboarding — revoke licence",
                    "last_active": lic.last_active,
                })

        tool_summary[tool] = {
            "total_assigned": len(assigned),
            "total_unassigned": len(unassigned),
            "utilisation_pct": round(len(assigned) / len(MOCK_EMPLOYEES) * 100, 1),
        }

    return {
        "audit_date": datetime.now().strftime("%Y-%m-%d"),
        "total_employees": len(MOCK_EMPLOYEES),
        "tools_audited": SAAS_TOOLS,
        "tool_summary": tool_summary,
        "inactive_or_at_risk_licences": inactive_flags,
        "recommended_actions": len(inactive_flags),
    }


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------

def main() -> None:
    print("=" * 70)
    print("  SaaS Tools Lifecycle Manager — Webflow IT Support Ops POC")
    print("=" * 70)

    # 1. Onboarding demo
    print("\n[1] ONBOARDING AUTOMATION — Employee E004 (Dan Patel, new joiner)")
    print("-" * 60)
    onboarding_result = run_onboarding("E004")
    print(json.dumps(onboarding_result, indent=2))

    # 2. Device enrolment report
    print("\n[2] JAMF MDM DEVICE ENROLMENT REPORT")
    print("-" * 60)
    device_report = get_device_enrolment_report()
    for row in device_report:
        flag = " *** ACTION REQUIRED" if row["action_required"] else ""
        print(f"  {row['employee_name']:<20} | {row['device_type']:<6} | "
              f"Enrolled: {str(row['jamf_enrolled']):<5} | "
              f"Compliance: {row['compliance_status']:<14}{flag}")

    # 3. Offboarding checklist
    print("\n[3] OFFBOARDING CHECKLIST — Employee E005 (Eva Schmidt)")
    print("-" * 60)
    offboarding_result = generate_offboarding_checklist("E005")
    print(f"  Employee     : {offboarding_result['employee_name']}")
    print(f"  Last day     : {offboarding_result['last_day']}")
    print(f"  Total tasks  : {offboarding_result['total_tasks']}")
    print(f"  CRITICAL     : {offboarding_result['critical_tasks']}")
    print()
    for task in offboarding_result["checklist"]:
        print(f"  [{task['priority']:<8}] {task['task']}")
        print(f"             -> {task['detail'][:80]}{'...' if len(task['detail']) > 80 else ''}")

    # 4. Licence audit
    print("\n[4] SAAS LICENCE AUDIT")
    print("-" * 60)
    audit = run_licence_audit()
    print(f"  Audit date           : {audit['audit_date']}")
    print(f"  Total employees      : {audit['total_employees']}")
    print(f"  Recommended actions  : {audit['recommended_actions']}")
    print()
    for tool, summary in audit["tool_summary"].items():
        print(f"  {tool:<22} | Assigned: {summary['total_assigned']}/{audit['total_employees']} "
              f"| Utilisation: {summary['utilisation_pct']}%")

    if audit["inactive_or_at_risk_licences"]:
        print("\n  AT-RISK / INACTIVE LICENCES:")
        for flag in audit["inactive_or_at_risk_licences"]:
            print(f"    {flag['tool']:<22} | {flag['employee_name']:<20} | {flag['status']}")

    print("\n" + "=" * 70)
    print("  All checks complete. Review ACTION REQUIRED items above.")
    print("=" * 70)


if __name__ == "__main__":
    main()
