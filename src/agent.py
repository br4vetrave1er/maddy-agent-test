import typer
import os
import json
from rich.console import Console
from rich.logging import RichHandler
import logging
from src.tools import GitClient, Editor, Tester, GeminiBrain

app = typer.Typer()
console = Console()

logging.basicConfig(
    level="INFO",
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler(console=console, rich_tracebacks=True)]
)
log = logging.getLogger("rich")

STATUS_FILE = "agent_status.json"

def update_status(status: str, task: str = None):
    data = {"status": status}
    if task:
        data["current_task"] = task
    with open(STATUS_FILE, "w") as f:
        json.dump(data, f)
    log.info(f"Status updated: {status} - {task}")

@app.command()
def start(project: str = typer.Option(..., help="Project name (e.g., owner/repo)"),
          issue: str = typer.Option(..., help="Issue description or ID")):
    """
    Start the autonomous agent to resolve an issue.
    """
    update_status("Starting", f"Analyzing issue for {project}")
    
    # Initialize tools
    git_client = GitClient()
    editor = Editor()
    brain = GeminiBrain()
    
    # 1. Sync Project
    update_status("Syncing", "Cloning/Pulling repository")
    repo_path = git_client.sync(project)
    
    # 2. Analyze Issue
    update_status("Analyzing", f"Understanding issue: {issue}")
    plan = brain.plan(issue, repo_path)
    console.print(f"[bold green]Plan:[/bold green] {plan}")
    
    # 3. Execution Loop (Simplified for now)
    update_status("Executing", "Applying changes")
    # In a real scenario, the brain would drive this. 
    # For now, we'll simulate a change based on a dummy plan.
    
    # 4. Verify
    update_status("Verifying", "Running tests")
    tester = Tester(repo_path)
    # Dependencies are installed inside run_tests now
    result = tester.run_tests()
    
    if result:
        update_status("Success", "Tests passed. Creating PR.")
        pr_url = git_client.create_pr("Fix issue", "Automated fix by Gemini Agent", repo_path)
        console.print(f"[bold green]PR Created:[/bold green] {pr_url}")
    else:
        update_status("Failure", "Tests failed.")
        console.print("[bold red]Tests failed![/bold red]")

@app.command()
def sync(project: str):
    """
    Sync the repository.
    """
    GitClient().sync(project)

if __name__ == "__main__":
    app()
