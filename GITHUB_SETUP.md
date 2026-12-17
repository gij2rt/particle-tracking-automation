# GitHub Setup Instructions for particle-tracking-automation

## Prerequisites

1. GitHub account with gij2rt username
2. Access to create repositories
3. Bosch network access

## Setup Steps

### 1. Initialize Git Repository

```bash
cd path/to/particle-tracking-automation
git init
git config user.name "Joan Giner"
git config user.email "giner.joan@bosch.com"
git add .
git commit -m "Initial commit: Particle tracking automation script

- Python script syncs Jira particle tickets to Confluence PALMS Overview
- Weekly automation with Jira query and Confluence update
- Support for OE nubs and rotor chipping particles"
```

### 2. Create GitHub Repository

Go to https://github.com/new and create:
- **Repository name:** particle-tracking-automation
- **Description:** Automated sync of Jira particle tracking to Confluence PALMS Overview
- **Visibility:** Private (or public if no confidential data)
- **Initialize:** No (we already have files)

### 3. Add Remote and Push

```bash
git remote add origin https://github.com/gij2rt/particle-tracking-automation.git
git branch -M main
git push -u origin main
```

### 4. Configure Secrets (for GitHub Actions)

Go to repository Settings → Secrets and variables → Actions, add:

- **JARVIS_TOKEN:** Your jarvis CLI token
  ```bash
  jarvis auth token  # Get your token
  ```

- **CONFLUENCE_PAGE_ID:** The ID of your PALMS Overview page
  - Edit the script to use this secret:
  ```python
  os.environ.get("CONFLUENCE_PAGE_ID", "1453089366")
  ```

### 5. Enable Workflows

Go to Actions tab, enable workflows if prompted.

The workflow runs every Monday at 8 AM UTC.

### 6. Manual Test

Push a small change, or manually trigger:
```bash
git push origin main
# Go to Actions tab, click "Particle Tracking Sync" → "Run workflow"
```

## Troubleshooting

### "jarvis not found" in GitHub Actions
The workflow assumes jarvis is installed via the installation script. If that fails:
1. Use a custom Docker image with jarvis pre-installed
2. Or manually install in the CI step

### "Authentication failed"
Check that JARVIS_TOKEN secret is set and valid:
```bash
jarvis auth status
```

### "Failed to update Confluence"
Verify:
- Confluence page ID is correct
- Your jarvis token has edit permissions
- The page exists and is accessible

## Customization

**Edit `particle_sync.py`:**
- Change `confluence_page_id` to your PALMS Overview page
- Change `confluence_instance` if using a different Confluence
- Adjust status grouping or table format

**Edit `.github/workflows/sync.yml`:**
- Change schedule (cron expression)
- Change runner OS (ubuntu-latest, windows-latest, etc.)
- Add notifications (Slack, Teams, email)

## Support

See README.md for details on the script and manual execution.
