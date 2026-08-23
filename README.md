# Folder Stacks

Folder Stacks is a Windows system tray launcher for frequently used directories. Its two-panel window shows saved folders on the left and the selected folder's contents on the right.

## Features

- grid, list, and details views
- sorting by name, modification time, creation time, or size
- dark and light themes
- Romanian and English interfaces
- custom colors for saved folders
- drag and drop support
- optional startup with Windows

The application stores its settings in `.folder_stacks.json` inside the current user's home directory. It does not send folder names or file data over the network.

## Install from source

Folder Stacks requires Windows 10 or Windows 11 and Python 3.10 or newer.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python folder_stacks.py
```

## Build the Windows application

Run `build.bat` from a regular Command Prompt. It installs the build dependencies, creates `dist\FolderStacks.exe`, and invokes Inno Setup 6 when the compiler is installed.

```bat
build.bat
```

Generated files under `build`, `dist`, and `installer_output` are excluded from Git. Release installers belong on the GitHub Releases page.

## Tests

```powershell
python -m unittest discover -s tests -v
```

## License

MIT
