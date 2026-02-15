import os
import subprocess
import google.generativeai as genai
from typing import Optional

class GitClient:
    def sync(self, project: str) -> str:
        """
        Clones or pulls the repository.
        Expected project format: 'owner/repo'
        """
        repo_name = project.split("/")[-1]
        
        # Ensure we are in a workspace where we can clone
        # For Docker, we might map a volume or use /app/work
        work_dir = "/app/work"
        os.makedirs(work_dir, exist_ok=True)
        
        target_path = os.path.join(work_dir, repo_name)
        
        if not os.path.exists(target_path):
            print(f"Cloning {project} into {target_path}...")
            subprocess.run(["git", "clone", f"https://github.com/{project}.git", target_path], check=True)
        else:
            print(f"Pulling latest changes in {target_path}...")
            subprocess.run(["git", "-C", target_path, "pull"], check=True)
            
        return target_path

    def create_pr(self, title: str, body: str, repo_path: str) -> str:
        """
        Creates a PR using GitHub CLI.
        Assumes `gh auth login` is handled or specific token env var is set.
        """
        cmd = ["gh", "pr", "create", "--title", title, "--body", body]
        # output = subprocess.check_output(cmd, cwd=repo_path, text=True)
        # return output.strip()
        # For simulation if GH_TOKEN not present or just testing:
        if os.environ.get("GITHUB_TOKEN"):
             try:
                output = subprocess.check_output(cmd, cwd=repo_path, text=True)
                return output.strip()
             except subprocess.CalledProcessError as e:
                return f"Error creating PR: {e}"
        return "https://github.com/simulation/pr/1"

class Editor:
    def read_file(self, path: str) -> str:
        with open(path, "r") as f:
            return f.read()

    def write_file(self, path: str, content: str):
        with open(path, "w") as f:
            f.write(content)

class Tester:
    def __init__(self, repo_path: str):
        self.repo_path = repo_path

    def install_dependencies(self):
        req_path = os.path.join(self.repo_path, "requirements.txt")
        if os.path.exists(req_path):
            print(f"Installing dependencies from {req_path}...")
            subprocess.run(["pip", "install", "-r", "requirements.txt"], cwd=self.repo_path, check=True)

    def run_tests(self) -> bool:
        # Check for pytest or unittest
        try:
             self.install_dependencies()
             print("Running tests...")
             subprocess.run(["pytest"], cwd=self.repo_path, check=True)
             return True
        except subprocess.CalledProcessError:
             print("Tests failed.")
             return False
        except Exception as e:
             print(f"Error running tests: {e}")
             return False

class GeminiBrain:
    def __init__(self):
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-1.5-pro-latest') 
        else:
            self.model = None

    def plan(self, issue: str, context: str) -> str:
        if self.model:
            prompt = f"Act as a senior software engineer. I have an issue: '{issue}'. The repository path is '{context}'. Outline a plan to fix it."
            response = self.model.generate_content(prompt)
            return response.text
        return f"Dummy Plan: Fix issue '{issue}' in '{context}' (No API Key)"
