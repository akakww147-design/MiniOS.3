# MiniOS 3 — Siesta

MiniOS 3 — **Siesta** is a command-prompt OS simulator for Windows. It includes a lightweight desktop-style window with a command console. It is an application that runs on Windows, not a replacement for Windows.

## Install and run on a Windows PC

### 1. Install Python

1. Open the official [Python for Windows downloads page](https://www.python.org/downloads/windows/).
2. Download a current Python 3 release and run the installer.
3. On the first installer screen, check **Add python.exe to PATH**, then choose **Install Now**.
4. When installation finishes, open Command Prompt and check Python is available:

```bat
py --version
```

You should see a Python 3 version. If Windows says `py` is not recognized, reinstall Python and make sure **Add python.exe to PATH** is checked.

### 2. Download MiniOS 3

1. [Click here to download the MiniOS 3 ZIP directly](https://github.com/akakww147-design/MiniOS.3/archive/refs/heads/main.zip).
2. When the download finishes, right-click the ZIP and choose **Extract All**.
3. Open the extracted `MiniOS.3` folder. Keep the program files together in this folder.

### 3. Start MiniOS

1. In File Explorer, open the extracted `MiniOS.3` folder.
2. Click the folder's address bar, type `cmd`, and press **Enter**. Command Prompt will open in that folder.
3. Start the program with:

```bat
py minios.py
```

If `py` does not work, try:

```bat
python minios.py
```

The MiniOS window opens with its command console. Type `help` in the console to see available commands. Use `exit` or `shutdown` to close MiniOS; these commands do not turn off Windows.

### Troubleshooting

- **“can't open file minios.py”**: Confirm you extracted the ZIP and opened CMD in the folder containing `minios.py`.
- **“py is not recognized”**: Install Python 3 again and enable **Add python.exe to PATH**, or try `python --version`.
- **Window opens and closes immediately**: Start it from the CMD steps above so the error stays visible.

## Previous version

MiniOS 2 is **Destin**. The current version is MiniOS 3 — **Siesta**.
