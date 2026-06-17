import os
import urllib.request
import zipfile
import subprocess

def main():
    project_dir = r"C:\Users\NANI\bigquery-release-notes"
    git_dir = os.path.join(project_dir, "git-portable")
    zip_path = os.path.join(project_dir, "mingit.zip")
    
    # We can use v2.45.0.windows.1 as a stable, available MinGit release
    url = "https://github.com/git-for-windows/git/releases/download/v2.45.0.windows.1/MinGit-2.45.0-64-bit.zip"
    
    print(f"Downloading MinGit from: {url}...")
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req) as response, open(zip_path, 'wb') as out_file:
            data = response.read()
            out_file.write(data)
        print("Download complete. Extracting zip archive...")
        
        # Extract the zip file
        os.makedirs(git_dir, exist_ok=True)
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(git_dir)
            
        print(f"Extraction complete. MinGit extracted to: {git_dir}")
        
        # Clean up zip file
        if os.path.exists(zip_path):
            os.remove(zip_path)
            
        # Test git.exe
        git_exe = os.path.join(git_dir, "cmd", "git.exe")
        if os.path.exists(git_exe):
            print(f"Testing Git executable: {git_exe}")
            res = subprocess.run([git_exe, "--version"], capture_output=True, text=True)
            print("Git Version:", res.stdout.strip())
        else:
            print("Error: git.exe not found inside the expected path!")
            
    except Exception as e:
        print("Error downloading or extracting MinGit:", e)

if __name__ == '__main__':
    main()
