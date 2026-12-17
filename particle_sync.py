#!/usr/bin/env python3
"""
Particle Tracking Automation: Jira → Confluence PALMS Overview
Extracts particle tracking tickets from Jira and updates a Docupedia PALMS Overview table.
"""

import json
import subprocess
import sys
import os
import tempfile
from datetime import datetime
from typing import List, Dict, Any

class ParticleTrackingSync:
    """Sync Jira particle tracking issues to Confluence PALMS Overview."""
    
    def __init__(self):
        self.jira_project = "BMIFIVEEIGHTX"
        self.confluence_page_id = "1457750395"  # PALMS Overview page ID
        self.confluence_instance = "Inside-Docupedia-2"
        self.particle_labels = ["OE-nubs-particles", "rotor-chipping-particles"]
    
    def run_jarvis(self, cmd: List[str]) -> Dict[str, Any]:
        """Execute a jarvis command and return JSON output."""
        try:
            result = subprocess.run(
                ["jarvis"] + cmd,
                capture_output=True,
                text=True,
                check=False
            )
            if result.returncode != 0:
                print(f"Error: {result.stderr}", file=sys.stderr)
                return {"status": "error", "error": result.stderr}
            return json.loads(result.stdout)
        except json.JSONDecodeError as e:
            print(f"JSON decode error: {e}", file=sys.stderr)
            return {"status": "error", "error": str(e)}
    
    def fetch_jira_issues(self) -> List[Dict[str, Any]]:
        """Fetch all particle tracking issues from Jira."""
        jql = f'project = {self.jira_project} AND labels in ({", ".join(self.particle_labels)})'
        cmd = [
            "jira", "search",
            "--jql", jql,
            "--fields", "summary,issuetype,status,labels,created,updated,assignee",
            "--all"
        ]
        
        result = self.run_jarvis(cmd)
        if result.get("status") != "ok":
            print("Failed to fetch Jira issues", file=sys.stderr)
            return []
        
        return result.get("issues", [])
    
    def extract_palms_data(self, issues: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Extract PALMS ID and relevant fields from Jira issues."""
        rows = []
        
        for issue in issues:
            fields = issue.get("fields", {})
            summary = fields.get("summary", "")
            issue_type = fields.get("issuetype", {}).get("name", "")
            status = fields.get("status", {}).get("name", "")
            labels = fields.get("labels", [])
            created = fields.get("created", "")
            assignee = fields.get("assignee", {}).get("displayName", "")
            
            # Extract PALMS ID from summary (format: PALMS xxxx)
            palms_id = "n/a"
            if "PALMS" in summary:
                parts = summary.split("PALMS")
                if len(parts) > 1:
                    palms_part = parts[1].strip().split()[0]
                    palms_id = palms_part.rstrip("-,.")
            
            # Only include Tasks (inspections), not Sub-tasks
            if issue_type == "Task":
                row = {
                    "palms_id": palms_id,
                    "jira_key": issue.get("key", ""),
                    "summary": summary,
                    "status": status,
                    "created": created.split("T")[0] if created else "",
                    "assignee": assignee,
                    "labels": ", ".join(labels)
                }
                rows.append(row)
        
        return rows
    
    def group_by_status(self, rows: List[Dict[str, str]]) -> Dict[str, List[Dict[str, str]]]:
        """Group issues by their status."""
        status_map = {
            "Open": "Open",
            "In Progress": "In Progress",
            "Done": "Analysis Complete",
            "Closed": "Closed"
        }
        
        grouped = {
            "Open": [],
            "In Progress": [],
            "Analysis Complete": [],
            "Closed": []
        }
        
        for row in rows:
            status = row["status"]
            mapped_status = status_map.get(status, "Open")
            if mapped_status in grouped:
                grouped[mapped_status].append(row)
        
        return grouped
    
    def generate_confluence_table(self, grouped_data: Dict[str, List[Dict[str, str]]]) -> str:
        """Generate Confluence storage format HTML table matching TATOOINE structure."""
        html = ''
        
        for status, rows in grouped_data.items():
            html += f'<h3>{status}</h3>\n'
            html += '<table><tbody>\n'
            html += '<tr><th>Jira Key</th><th>PALMS Number</th><th>Method</th><th>Status</th><th>Group</th><th>DUT Count</th><th>Parts (IDs)</th><th>Assigned to</th><th>Submission Date</th><th>Last Step</th><th>Comment</th></tr>\n'
            
            if rows:
                for row in rows:
                    # Extract method from summary (IRR, IRV, SEM, LO)
                    method = "n/a"
                    if "IRR" in row["summary"]:
                        method = "IRR"
                    elif "IRV" in row["summary"]:
                        method = "IRV"
                    elif "SEM" in row["summary"]:
                        method = "SEM"
                    elif "LO" in row["summary"]:
                        method = "LO"
                    
                    # Extract group from labels (grp-1-assembly, grp-2-after-FT, grp-3-stress)
                    group = "n/a"
                    for label in row["labels"].split(", "):
                        if label.startswith("grp-"):
                            group = label.replace("grp-", "Group ")
                            break
                    
                    # Extract DUT count and parts from summary
                    dut_count = "see Jira"
                    parts = "see Jira"
                    
                    jira_link = f'<a href="https://rb-tracker.bosch.com/tracker/browse/{row["jira_key"]}">{row["jira_key"]}</a>'
                    
                    html += f'<tr>'
                    html += f'<td>{jira_link}</td>'
                    html += f'<td>{row["palms_id"]}</td>'
                    html += f'<td>{method}</td>'
                    html += f'<td>{status}</td>'
                    html += f'<td>{group}</td>'
                    html += f'<td>{dut_count}</td>'
                    html += f'<td>{parts}</td>'
                    html += f'<td>{row["assignee"]}</td>'
                    html += f'<td>{row["created"]}</td>'
                    html += f'<td>see Jira</td>'
                    html += f'<td></td>'
                    html += f'</tr>\n'
            else:
                html += '<tr><td colspan="11"><em>No tickets in this status</em></td></tr>\n'
            
            html += '</tbody></table>\n'
        
        return html
    
    def update_confluence_page(self, html_content: str) -> bool:
        """Update the Confluence PALMS Overview page - replace Overview section only."""
        # Fetch current page
        get_cmd = [
            "confluence", "fetch", self.confluence_page_id,
            "--instance", self.confluence_instance,
            "--markdown"
        ]
        
        result = self.run_jarvis(get_cmd)
        if result.get("status") != "ok":
            print(f"Failed to fetch Confluence page: {result}", file=sys.stderr)
            return False
        
        body_md = result.get("bodyMarkdown", "")
        
        # Find the Overview section and replace it
        if "# Overview" in body_md:
            parts = body_md.split("# Overview")
            preamble = parts[0] + "# Overview\n\n"
        else:
            preamble = body_md + "\n\n# Overview\n\n"
        
        # Reconstruct body with new tables
        new_body = preamble + html_content + "\n\n---\n\n**Last Updated:** " + datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC") + "\n\nAuto-generated by particle-tracking-automation script"
        
        # Write to temp file
        import tempfile
        temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False, encoding='utf-8')
        temp_file.write(new_body)
        temp_file.close()
        
        # Update Confluence page
        cmd = [
            "confluence", "update", self.confluence_page_id,
            "--instance", self.confluence_instance,
            "--body-file", temp_file.name,
            "--message", "Auto-updated from Jira particle tracking tickets"
        ]
        
        result = self.run_jarvis(cmd)
        
        # Clean up temp file
        import os
        try:
            os.unlink(temp_file.name)
        except:
            pass
        
        if result.get("status") == "ok":
            print(f"✓ Updated Confluence page {self.confluence_page_id}")
            return True
        else:
            print(f"Failed to update Confluence: {result}", file=sys.stderr)
            return False
    
    def run(self):
        """Main execution."""
        print("Fetching Jira issues...")
        issues = self.fetch_jira_issues()
        print(f"Found {len(issues)} issues")
        
        if not issues:
            print("No issues found, skipping update")
            return
        
        print("Extracting PALMS data...")
        rows = self.extract_palms_data(issues)
        
        print("Grouping by status...")
        grouped = self.group_by_status(rows)
        
        print("Generating Confluence table...")
        html = self.generate_confluence_table(grouped)
        
        print("Updating Confluence page...")
        if self.update_confluence_page(html):
            print("Success!")
        else:
            print("Failed to update Confluence page", file=sys.stderr)
            sys.exit(1)

if __name__ == "__main__":
    sync = ParticleTrackingSync()
    sync.run()
