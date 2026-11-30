# Library Management System

A Python starter project organized into database, authentication, librarian,
student, fines, UI, and utility packages. The current scaffold initializes a
local SQLite database and opens a minimal Tkinter login window.

## Requirements

- Python 3.10 or newer
- Tkinter (included with most standard Python installations)

No third-party packages are required.

## Run

From the project directory:

```powershell
python main.py
```

The SQLite database is created at `database/library.db` on first launch.

## Tests

Run the starter unit tests with:

```powershell
python -m unittest discover -s tests
```

The service and management modules are extension points; the complete
library workflows have not been implemented in this scaffold.
