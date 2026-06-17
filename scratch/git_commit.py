import os
import subprocess

def run_git_cmd(args):
    project_dir = r"C:\Users\NANI\bigquery-release-notes"
    git_exe = os.path.join(project_dir, "git-portable", "cmd", "git.exe")
    
    print(f"Running: git {' '.join(args)}")
    res = subprocess.run([git_exe] + args, cwd=project_dir, capture_output=True, text=True)
    if res.returncode == 0:
        print("Success.")
        if res.stdout:
            print(res.stdout.strip())
        return True, res.stdout
    else:
        print(f"Error (exit code {res.returncode}):")
        if res.stderr:
            print(res.stderr.strip())
        if res.stdout:
            print(res.stdout.strip())
        return False, res.stderr

def main():
    print("=== Setting up Git Repository locally ===")
    
    # 1. git init
    run_git_cmd(["init"])
    
    # 2. Configure user details locally (avoids commit error if user has no global config)
    run_git_cmd(["config", "--local", "user.name", "24A31A4411"])
    run_git_cmd(["config", "--local", "user.email", "24a31a4411@users.noreply.github.com"])
    
    # 3. Add files (respects .gitignore)
    run_git_cmd(["add", "."])
    
    # 4. Commit files
    run_git_cmd(["commit", "-m", "Initial commit: BigQuery Release notes dashboard"])
    
    # 5. Set branch to main
    run_git_cmd(["branch", "-M", "main"])
    
    # 6. Configure remote origin
    # Check if remote already exists
    success, output = run_git_cmd(["remote", "get-url", "origin"])
    if success:
        run_git_cmd(["remote", "set-url", "origin", "https://github.com/24A31A4411/agy.git"])
    else:
        run_git_cmd(["remote", "add", "origin", "https://github.com/24A31A4411/agy.git"])
        
    print("\nLocal Git repository is fully initialized and committed!")
    print("Remote repository configured to: https://github.com/24A31A4411/agy.git")

if __name__ == '__main__':
    main()
