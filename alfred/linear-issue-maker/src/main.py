import os
import re
import sys

import requests


PRIORITY_MAP = {
    "u": 1,
    "urgent": 1,
    "h": 2,
    "high": 2,
    "m": 3,
    "n": 3,
    "normal": 3,
    "l": 4,
    "low": 4,
}

# Team flags: -mb = Meatbags, -sas = Sasha (default)
TEAM_FLAGS = {
    "mb": "MEATBAGS",
    "meatbags": "MEATBAGS",
    "sas": "SASHA",
    "sasha": "SASHA",
}

# State flags mapping
STATE_FLAGS = {
    "b": "BACKLOG",
    "backlog": "BACKLOG",
    "t": "TODO",
    "todo": "TODO",
    "ip": "IN_PROGRESS",
    "inprogress": "IN_PROGRESS",
    "d": "DONE",
    "done": "DONE",
}

# Load environment variables
API_KEY = os.environ.get("API_KEY", "").strip()
API_URL = os.environ.get("API_URL", "https://api.linear.app/graphql").strip()
DEBUG = os.environ.get("DEBUG", "").strip().lower() in ("1", "true", "yes", "y")

# Default team settings (Sasha)
DEFAULT_TEAM_ID = os.environ.get("TEAM_ID", "").strip()
DEFAULT_PROJECT_ID = os.environ.get("PROJECT_ID", "").strip()
DEFAULT_ASSIGNEE_ID = os.environ.get("ASSIGNEE_ID", "").strip()
DEFAULT_LABEL_IDS = os.environ.get("LABEL_IDS", "").strip()
DEFAULT_PRIORITY = os.environ.get("DEFAULT_PRIORITY", "").strip()

# Sasha team states
SASHA_TEAM_ID = os.environ.get("SASHA_TEAM_ID", DEFAULT_TEAM_ID).strip()
SASHA_TRIAGE_STATE_ID = os.environ.get("STATE_ID", "").strip()  # Default state
SASHA_BACKLOG_STATE_ID = os.environ.get("BACKLOG_STATE_ID", "").strip()
SASHA_TODO_STATE_ID = os.environ.get("TODO_STATE_ID", "").strip()
SASHA_IN_PROGRESS_STATE_ID = os.environ.get("IN_PROGRESS_STATE_ID", "").strip()
SASHA_DONE_STATE_ID = os.environ.get("DONE_STATE_ID", "").strip()

# Meatbags team states
MEATBAGS_TEAM_ID = os.environ.get("MEATBAGS_TEAM_ID", "").strip()
MEATBAGS_BACKLOG_STATE_ID = os.environ.get("MB_BACKLOG_STATE_ID", "").strip()  # Default for Meatbags
MEATBAGS_TODO_STATE_ID = os.environ.get("MB_TODO_STATE_ID", "").strip()
MEATBAGS_IN_PROGRESS_STATE_ID = os.environ.get("MB_IN_PROGRESS_STATE_ID", "").strip()
MEATBAGS_DONE_STATE_ID = os.environ.get("MB_DONE_STATE_ID", "").strip()

# Team configurations
TEAMS = {
    "SASHA": {
        "team_id": SASHA_TEAM_ID,
        "default_state": SASHA_TRIAGE_STATE_ID,  # Triage is default
        "states": {
            "BACKLOG": SASHA_BACKLOG_STATE_ID,
            "TODO": SASHA_TODO_STATE_ID,
            "IN_PROGRESS": SASHA_IN_PROGRESS_STATE_ID,
            "DONE": SASHA_DONE_STATE_ID,
        }
    },
    "MEATBAGS": {
        "team_id": MEATBAGS_TEAM_ID,
        "default_state": MEATBAGS_BACKLOG_STATE_ID,  # Backlog is default (no Triage)
        "states": {
            "BACKLOG": MEATBAGS_BACKLOG_STATE_ID,
            "TODO": MEATBAGS_TODO_STATE_ID,
            "IN_PROGRESS": MEATBAGS_IN_PROGRESS_STATE_ID,
            "DONE": MEATBAGS_DONE_STATE_ID,
        }
    }
}


def _fail(message, status=1):
    print(message)
    sys.exit(status)


def _parse_priority(raw):
    if not raw:
        return None
    key = raw.strip().lower()
    if key.isdigit():
        try:
            value = int(key)
        except ValueError:
            return None
        return value if 0 <= value <= 4 else None
    return PRIORITY_MAP.get(key)


def _parse_query(raw):
    """Parse query for title, priority, state, and team flags.
    
    Supports flags at the end (any order):
    - Priority: -u, -h, -m, -l
    - State: -b (backlog), -t (todo), -ip (in progress), -d (done)
    - Team: -mb (Meatbags), -sas (Sasha, default)
    
    Examples:
        "Fix bug -u" -> priority=1, team=SASHA
        "Fix bug -mb" -> team=MEATBAGS
        "Fix bug -mb -t" -> team=MEATBAGS, state=TODO
        "Fix bug -u -b -mb" -> priority=1, state=BACKLOG, team=MEATBAGS
    """
    text = raw.strip()
    if not text:
        return "", None, None, "SASHA"
    
    priority = None
    state_key = None
    team = "SASHA"  # Default team
    
    # Parse all flags from the end (can be in any order)
    while True:
        match = re.search(r"\s+-([a-zA-Z]+)\s*$", text)
        if not match:
            break
        
        tag = match.group(1).lower()
        
        # Check if it's a team flag
        if tag in TEAM_FLAGS:
            team = TEAM_FLAGS[tag]
            text = text[:match.start()].strip()
            continue
        
        # Check if it's a priority flag
        prio = _parse_priority(tag)
        if prio is not None:
            priority = prio
            text = text[:match.start()].strip()
            continue
        
        # Check if it's a state flag
        if tag in STATE_FLAGS:
            state_key = STATE_FLAGS[tag]
            text = text[:match.start()].strip()
            continue
        
        # Unknown flag - stop parsing
        break
    
    if not text:
        return raw.strip(), None, None, "SASHA"
    
    return text, priority, state_key, team


def create_issue(title, priority, team_key, state_key=None):
    team_config = TEAMS.get(team_key)
    if not team_config or not team_config["team_id"]:
        _fail(f"Team {team_key} not configured. Set {team_key}_TEAM_ID in workflow settings.")
    
    headers = {
        "Authorization": API_KEY,
        "Content-Type": "application/json",
    }
    query = """
        mutation CreateIssue($input: IssueCreateInput!) {
            issueCreate(input: $input) {
                issue {
                    id
                    title
                    identifier
                    url
                    priority
                }
            }
        }
    """
    issue_input = {
        "teamId": team_config["team_id"],
        "title": title,
    }
    
    if priority is not None:
        issue_input["priority"] = priority
    
    # Determine state: use explicit state flag or team's default
    if state_key and team_config["states"].get(state_key):
        issue_input["stateId"] = team_config["states"][state_key]
    elif team_config["default_state"]:
        issue_input["stateId"] = team_config["default_state"]
    
    # Add default project/assignee/labels only for default team (Sasha)
    if team_key == "SASHA":
        if DEFAULT_PROJECT_ID:
            issue_input["projectId"] = DEFAULT_PROJECT_ID
        if DEFAULT_ASSIGNEE_ID:
            issue_input["assigneeId"] = DEFAULT_ASSIGNEE_ID
        if DEFAULT_LABEL_IDS:
            label_ids = [item.strip() for item in DEFAULT_LABEL_IDS.split(",") if item.strip()]
            if label_ids:
                issue_input["labelIds"] = label_ids
    
    payload = {"query": query, "variables": {"input": issue_input}}
    response = requests.post(API_URL, headers=headers, json=payload, timeout=20)
    return response


def main(raw_query):
    if not API_KEY:
        _fail("Missing API_KEY. Set it in the workflow settings.")
    if not raw_query.strip():
        _fail("Empty issue title.")

    title, prio, state_key, team = _parse_query(raw_query)
    
    if prio is None and DEFAULT_PRIORITY:
        prio = _parse_priority(DEFAULT_PRIORITY)

    response = create_issue(title, prio, team, state_key)
    if response.status_code != 200:
        _fail(f"Linear API HTTP {response.status_code}: {response.text[:400]}")

    data = response.json()
    if "errors" in data and data["errors"]:
        message = data["errors"][0].get("message", "Unknown Linear error")
        _fail(message)

    issue = data.get("data", {}).get("issueCreate", {}).get("issue")
    if not issue:
        if DEBUG:
            _fail(f"Unexpected response: {data}")
        _fail("Linear returned no issue data.")

    identifier = issue.get("identifier") or "Issue"
    title = issue.get("title") or title
    url = issue.get("url") or ""
    output = f"{identifier}: {title}".strip()
    if url:
        output = f"{output} ({url})"
    print(output)
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        _fail("Missing issue title.")
    sys.exit(main(sys.argv[1]))
