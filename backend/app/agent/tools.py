"""
Agent Tools — IT Service Desk domain
-------------------------------------
Defines the function-calling schema (Anthropic tool-use format) for mock
enterprise actions. 'Execution' means producing a valid, structured JSON
payload for the action — no live backend/API call is required per the
problem statement.
"""

TOOLS = [
    {
        "name": "create_ticket",
        "description": (
            "File an IT support ticket for a hardware, software, network, or access "
            "issue reported by an employee. Use this when the employee describes a "
            "problem that needs troubleshooting or a fix."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Short summary of the issue"},
                "description": {"type": "string", "description": "Full details of the problem"},
                "category": {
                    "type": "string",
                    "enum": ["hardware", "software", "network", "access", "other"],
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high", "critical"],
                },
                "requester": {"type": "string", "description": "Employee name or ID, if known"},
            },
            "required": ["title", "description", "category", "priority"],
        },
    },
    {
        "name": "request_software",
        "description": (
            "Submit a request to install, upgrade, or license a piece of software "
            "for an employee."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "software_name": {"type": "string"},
                "version": {"type": "string", "description": "Requested version, if specified"},
                "justification": {"type": "string"},
                "requester": {"type": "string"},
            },
            "required": ["software_name", "justification"],
        },
    },
    {
        "name": "schedule_meeting",
        "description": (
            "Schedule a meeting between the employee and a team (e.g. HR, IT, "
            "their manager) to resolve an issue that needs a live discussion."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "with_team": {"type": "string", "description": "e.g. 'HR', 'IT Infrastructure', 'Manager'"},
                "subject": {"type": "string"},
                "preferred_time": {"type": "string", "description": "Natural language time, e.g. 'tomorrow 3pm'"},
                "duration_minutes": {"type": "integer"},
            },
            "required": ["with_team", "subject"],
        },
    },
    {
        "name": "check_ticket_status",
        "description": "Look up the status of an existing IT ticket by its ID.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ticket_id": {"type": "string"},
            },
            "required": ["ticket_id"],
        },
    },
    {
        "name": "reset_password",
        "description": (
            "Trigger a password reset / account unlock flow for the employee's "
            "corporate account."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "account_type": {
                    "type": "string",
                    "enum": ["email", "vpn", "erp", "developer_portal", "other"],
                },
                "requester": {"type": "string"},
            },
            "required": ["account_type"],
        },
    },
]


def mock_execute(tool_name: str, tool_input: dict) -> dict:
    """
    Simulate execution of a tool call and return a structured JSON result,
    as required by the 'Action Test': no live backend call, just a valid
    structured response with a generated reference ID.
    """
    import random
    import string
    from datetime import datetime, timezone

    ref_id = "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
    timestamp = datetime.now(timezone.utc).isoformat()

    base = {
        "status": "success",
        "action": tool_name,
        "reference_id": ref_id,
        "timestamp": timestamp,
        "input": tool_input,
    }

    if tool_name == "create_ticket":
        base["message"] = f"Ticket #{ref_id} created with priority '{tool_input.get('priority')}'."
    elif tool_name == "request_software":
        base["message"] = f"Software request #{ref_id} submitted for approval."
    elif tool_name == "schedule_meeting":
        base["message"] = f"Meeting #{ref_id} scheduled with {tool_input.get('with_team')}."
    elif tool_name == "check_ticket_status":
        base["message"] = f"Ticket {tool_input.get('ticket_id')} is currently 'In Progress'."
        base["status_detail"] = "in_progress"
    elif tool_name == "reset_password":
        base["message"] = f"Password reset link generated for {tool_input.get('account_type')} account."
    else:
        base["status"] = "error"
        base["message"] = f"Unknown tool: {tool_name}"

    return base
