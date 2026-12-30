# StudyBuddy

StudyBuddy is a friendly Flask app for organizing schoolwork and study tasks. Add tasks with a subject, due date, and priority, then track progress from the dashboard. Task data is stored in a local SQLite database.

## Features

- Add, edit, delete, and mark tasks complete
- Search tasks and filter by status or overdue state
- Sort by due date, priority, or newest
- Dashboard with task statistics, charts, XP, and levels
- Export tasks as a UTF-8 CSV file
- Light and dark themes, daily study quote, and responsive layout
- SQLite database with sample tasks on the first run

## Screenshots

> Screenshot placeholder: add a screenshot of the StudyBuddy home page here.

> Screenshot placeholder: add a screenshot of the StudyBuddy dashboard here.

## Tech stack

- **Python** — application language
- **Flask 3.1.2** — web framework and routing
- **SQLite** — local task database
- **Jinja2** — HTML templates
- **Bootstrap 5.3** — responsive layout and UI components
- **Chart.js** — dashboard charts

## Install and run

You need Python 3.9 or newer.

### Windows PowerShell

From the folder where you want the project:

```powershell
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git Study_Buddy
cd Study_Buddy
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

If PowerShell says script execution is disabled, allow activation for the current terminal only, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### macOS or Linux

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git Study_Buddy
cd Study_Buddy
python3 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

Open <http://127.0.0.1:5000/> in your browser. Press **Ctrl+C** in the terminal to stop the server. The SQLite database is created and seeded automatically on startup.

## Folder structure

```text
Study_Buddy/
├── .gitignore
├── README.md
├── StudyBuddy_PRD.pdf
├── app.py
├── database.py
├── requirements.txt
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
└── templates/
    ├── _task_form.html
    ├── about.html
    ├── add_task.html
    ├── base.html
    ├── dashboard.html
    ├── edit_task.html
    ├── index.html
    ├── 404.html
    └── 500.html
```

The virtual environment, Python cache files, and SQLite database are generated locally and excluded from Git.

## Share the code on GitHub (website only)

GitHub Pages serves static websites and **cannot run this Python/Flask app**. Use GitHub to share the source code; use a Python host if you want people to run it online.

1. Sign in at [github.com](https://github.com/) and choose **New repository**.
2. Enter a repository name such as `StudyBuddy`. Choose Public or Private.
3. Since you already have a README and `.gitignore`, leave the options to initialize those files unchecked, then create the repository.
4. On the new repository page, choose **Add file → Upload files**.
5. Upload the project source files and the `templates/` and `static/` folders while preserving their folder paths. Do **not** upload `venv/`, `__pycache__/`, `studybuddy.db`, or `.env`; `.gitignore` does not automatically protect files uploaded through the website.
6. Enter a commit message such as `Add StudyBuddy Flask app`, then choose **Commit changes**.
7. Check the repository page to make sure `app.py`, `database.py`, `requirements.txt`, `templates/`, and `static/` are present.

If your browser does not preserve folder paths when uploading, use **Add file → Create new file** and enter paths such as `templates/base.html` or `static/css/style.css`, then paste the corresponding file contents.

## Optional: host it on PythonAnywhere

These are beginner-level steps; hosting providers can change their free-plan limits and available Python versions.

1. Create a PythonAnywhere account and open its **Consoles** page. Start a Bash console.
2. Put the project files on PythonAnywhere, for example by cloning your GitHub repository:

   ```bash
   cd ~
   git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git studybuddy
   cd ~/studybuddy
   ```

3. Create a virtual environment using a Python version available on your account, then install the project requirements. For example, if Python 3.13 is available:

   ```bash
   mkvirtualenv --python=/usr/bin/python3.13 studybuddy-venv
   cd ~/studybuddy
   pip install -r requirements.txt
   ```

   If that Python version is not available, choose a version shown in your PythonAnywhere account and use the same version when configuring the web app.

4. In the **Web** tab, choose **Add a new web app → Manual configuration** and select that same Python version.
5. In the web app’s **Virtualenv** section, enter `studybuddy-venv`.
6. Open the WSGI configuration file linked from the Web tab. Set the project path and import the Flask app:

   ```python
   import sys

   project_path = "/home/YOUR-USERNAME/studybuddy"
   if project_path not in sys.path:
       sys.path.insert(0, project_path)

   from app import app as application
   ```

   Replace `YOUR-USERNAME` with your PythonAnywhere username. Do not call `app.run()` in the WSGI file; the app’s `if __name__ == "__main__"` guard keeps the local development server from starting during import.

7. Save the WSGI file, then choose **Reload** in the Web tab and visit the web address shown there.
8. For a public deployment, set a private `STUDYBUDDY_SECRET_KEY` in the host’s configuration and do not publish it in GitHub. Also review the app’s debug and CSRF protections before sharing it widely.

For platform-specific details, see PythonAnywhere’s [Flask setup guide](https://help.pythonanywhere.com/pages/Flask/).

## Credits

Built at TICL Academy.
