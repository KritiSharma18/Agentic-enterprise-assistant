import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.agent.tools import TOOLS, mock_execute


def test_tools_have_valid_schema():
    for tool in TOOLS:
        assert "name" in tool
        assert "description" in tool
        assert "input_schema" in tool
        assert tool["input_schema"]["type"] == "object"
        assert "properties" in tool["input_schema"]


def test_mock_execute_create_ticket():
    result = mock_execute("create_ticket", {
        "title": "VPN not connecting",
        "description": "Cannot connect to VPN from home network",
        "category": "network",
        "priority": "high",
    })
    assert result["status"] == "success"
    assert result["action"] == "create_ticket"
    assert "reference_id" in result
    assert len(result["reference_id"]) == 8


def test_mock_execute_schedule_meeting():
    result = mock_execute("schedule_meeting", {
        "with_team": "HR",
        "subject": "Leave policy clarification",
    })
    assert result["status"] == "success"
    assert "HR" in result["message"]


def test_mock_execute_unknown_tool():
    result = mock_execute("delete_everything", {})
    assert result["status"] == "error"


def test_all_tool_names_have_mock_handlers():
    known_handled = {
        "create_ticket", "request_software", "schedule_meeting",
        "check_ticket_status", "reset_password",
    }
    defined = {t["name"] for t in TOOLS}
    assert defined == known_handled
