import os
import base64
import json
import requests
import urllib.parse

# List of files we want to push
FILES_TO_PUSH = [
    "app.py",
    "requirements.txt",
    "setup_and_run.py",
    "templates/index.html",
    "static/css/style.css",
    "static/js/app.js",
    ".gitignore"
]

def main():
    print("=== Push to GitHub via API (No Git Required) ===")
    print("This script will upload your files to a GitHub repository.")
    
    username = input("Enter your GitHub username: ").strip()
    if not username:
        print("Username cannot be empty.")
        return
        
    token = input("Enter your GitHub Personal Access Token (PAT): ").strip()
    if not token:
        print("Token cannot be empty.")
        return
        
    repo_name = input("Enter repo name [bigquery-release-notes]: ").strip()
    if not repo_name:
        repo_name = "bigquery-release-notes"
        
    is_private_input = input("Make repository private? (y/n) [y]: ").strip().lower()
    is_private = is_private_input != 'n'
    
    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    # 1. Verify credentials and check if repository exists
    repo_url = f"https://api.github.com/repos/{username}/{repo_name}"
    print(f"\nChecking repository {username}/{repo_name} status...")
    response = requests.get(repo_url, headers=headers)
    
    if response.status_code == 200:
        print(f"Repository {repo_name} already exists. We will write files to it.")
    elif response.status_code == 404:
        # Create repository
        print(f"Repository does not exist. Creating new {'private' if is_private else 'public'} repository...")
        create_url = "https://api.github.com/user/repos"
        payload = {
            "name": repo_name,
            "private": is_private,
            "description": "BigQuery Release notes dashboard with Twitter/X sharing integration."
        }
        create_response = requests.post(create_url, headers=headers, json=payload)
        if create_response.status_code == 201:
            print(f"Successfully created repository: {repo_name}")
        else:
            print("Failed to create repository:", create_response.json())
            return
    else:
        print("Error connecting to GitHub:", response.status_code, response.text)
        return

    # 2. Upload files
    print("\nUploading project files...")
    for rel_path in FILES_TO_PUSH:
        full_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), rel_path.replace('/', os.sep))
        
        if not os.path.exists(full_path):
            print(f"Skipping {rel_path} (File not found locally)")
            continue
            
        with open(full_path, 'rb') as f:
            content = f.read()
            
        # Base64 encode file content
        encoded_content = base64.b64encode(content).decode('utf-8')
        
        # Check if file already exists in repo to get its sha (needed for updates)
        file_url = f"https://api.github.com/repos/{username}/{repo_name}/contents/{rel_path}"
        file_check = requests.get(file_url, headers=headers)
        
        payload = {
            "message": f"Upload {rel_path} via BigQuery Release Hub setup",
            "content": encoded_content
        }
        
        if file_check.status_code == 200:
            # File exists, update it by adding its sha
            payload["sha"] = file_check.json()["sha"]
            print(f"Updating {rel_path}...")
        else:
            print(f"Creating {rel_path}...")
            
        # Put content
        put_response = requests.put(file_url, headers=headers, json=payload)
        
        if put_response.status_code in (200, 201):
            print(f"  Successfully uploaded {rel_path}")
        else:
            print(f"  Failed to upload {rel_path}:", put_response.status_code, put_response.text)
            
    print(f"\n=== Upload Complete! ===")
    print(f"Your repository is live at: https://github.com/{username}/{repo_name}")

if __name__ == '__main__':
    main()
