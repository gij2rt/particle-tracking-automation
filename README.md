# Particle Tracking Automation

Python automation to sync Jira particle tracking tickets to Confluence PALMS Overview.

## Features

- Query Jira for all particle tracking issues (OE nubs and rotor chipping particles)
- Extract PALMS ID, Jira key, status, assignee from each issue
- Group by status (Open, In Progress, Analysis Complete, Closed)
- Generate Confluence HTML table
- Update Docupedia PALMS Overview page automatically

## Requirements

- `jarvis` CLI installed and configured for Jira and Confluence access
- Python 3.7+
- Bosch network access

## Installation

```bash
git clone https://github.com/gij2rt/particle-tracking-automation.git
cd particle-tracking-automation
pip install -r requirements.txt
```

## Configuration

Edit `particle_sync.py` to set:
- `confluence_page_id`: ID of your PALMS Overview page
- `confluence_instance`: Confluence instance name (default: Inside-Docupedia-2)

## Usage

### Manual run
```bash
python particle_sync.py
```

### Scheduled (Windows Task Scheduler)
Create a scheduled task running:
```
powershell -Command "cd C:\path\to\repo && python particle_sync.py"
```

Schedule for weekly execution (e.g., Monday 8 AM).

### Scheduled (Linux/macOS cron)
```bash
0 8 * * 1 cd /path/to/repo && python particle_sync.py
```

## Output

- Console: status and summary
- Docupedia: updated PALMS Overview table with:
  - PALMS ID
  - Jira Task key (linked)
  - Method (IRR, IRV, SEM, LO)
  - Number of parts
  - Created date
  - Assignee

## Jira Query

Fetches issues matching:
```
project = BMIFIVEEIGHTX AND labels in (OE-nubs-particles, rotor-chipping-particles)
```

Includes Tasks only (excludes Sub-tasks).

## Troubleshooting

### "jarvis not found"
Run `ensure-jarvis` skill in VS Code Copilot to set up the CLI.

### "Failed to update Confluence"
Check that:
- You have edit permissions on the PALMS Overview page
- The page ID in the script is correct
- Jarvis is authenticated (`jarvis auth status`)

## Author

Joan Giner (gij2rt)

## License

Internal Bosch use only
