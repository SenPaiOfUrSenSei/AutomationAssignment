# Spec: Ignore Docs Folder in Git and Docker

This specification outlines the updates to remove the `docs/` directory from Git's tracking index, add it to `.gitignore`, and configure a `.dockerignore` file.

## 1. Goal
- Untrack the `docs/` directory from Git tracking, keeping the files intact on the host disk.
- Prevent future files in the `docs/` folder from being tracked by Git.
- Exclude the `docs/` directory, SQLite database files, environment configs, and virtual environments from the Docker build context.

## 2. Component Design

### A. Git Ignores (`.gitignore`)
Append `docs/` to the existing `.gitignore` file to ensure the folder is completely ignored by Git.

### B. Docker Ignores (`.dockerignore`)
Create a new `.dockerignore` file in the root containing:
```
.git
.gitignore
.dockerignore
docs/
*.db
.env
.venv/
venv/
__pycache__/
*.pyc
```

### C. Git Index Removal
Run the following git command:
```bash
git rm -r --cached docs/
```

## 3. Verification Plan
- Run `git status` to verify `docs/` files are queued for untracking (listed as deleted in the index) but remain on disk.
- Check that changes inside `docs/` are no longer recognized by Git.
- Confirm `.dockerignore` contents are correct.
