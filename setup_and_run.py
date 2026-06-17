import os
import sys
import subprocess
import venv

def main():
    project_dir = os.path.dirname(os.path.abspath(__file__))
    venv_dir = os.path.join(project_dir, 'venv')
    
    print("--- BigQuery Release Hub Setup ---")
    
    # 1. Create Virtual Environment if not exists
    if not os.path.exists(venv_dir):
        print(f"Creating virtual environment in: {venv_dir}...")
        venv.create(venv_dir, with_pip=True)
        print("Virtual environment created.")
    else:
        print("Virtual environment already exists.")
        
    # 2. Get the correct pip and python paths based on OS
    if sys.platform == 'win32':
        pip_path = os.path.join(venv_dir, 'Scripts', 'pip.exe')
        python_path = os.path.join(venv_dir, 'Scripts', 'python.exe')
    else:
        pip_path = os.path.join(venv_dir, 'bin', 'pip')
        python_path = os.path.join(venv_dir, 'bin', 'python')
        
    # 3. Install requirements
    req_file = os.path.join(project_dir, 'requirements.txt')
    if os.path.exists(req_file):
        print("Installing requirements.txt...")
        try:
            subprocess.check_call([pip_path, 'install', '-r', req_file])
            print("Requirements installed successfully!")
        except Exception as e:
            print("Error installing requirements:", e)
            return
    else:
        print("requirements.txt not found!")
        return

    print("\n--- Setup Complete ---")
    print(f"To run the app, execute:")
    print(f"  {python_path} app.py")
    
if __name__ == '__main__':
    main()
