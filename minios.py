#!/usr/bin/env python3
"""MiniOS 3 — Siesta: a small command-prompt OS simulator for Windows."""

from __future__ import annotations

import os
import platform
import shlex
import subprocess
import tkinter as tk
from datetime import datetime
from tkinter import scrolledtext, ttk


APP_NAME = "MiniOS 3 — Siesta"
VERSION = "3.2"


class MiniOSApp:
    """Desktop-style window containing a simulated command console."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("820x540")
        self.root.minsize(620, 400)
        self.root.configure(bg="#101820")
        self.started_at = datetime.now()

        self.cwd = "/"
        self.directories = {"/", "/home", "/home/guest", "/documents"}
        self.files = {
            "/home/guest/welcome.txt": (
                "Welcome to MiniOS 3 — Siesta!\n"
                "This is a simulated computer. Type help to see commands.\n"
            ),
            "/documents/readme.txt": (
                "Files and folders created here live in memory and reset "
                "when MiniOS closes.\n"
            ),
        }
        self.history: list[str] = []
        self.history_index = 0

        self._build_ui()
        self._write("MiniOS 3 — Siesta [Version 3.2]")
        self._write("A lightweight command-prompt OS simulator.")
        self._write('Type "help" to see available commands.')
        self._write("")
        self.command_entry.focus_set()

    def _build_ui(self) -> None:
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Toolbar.TFrame", background="#182632")
        style.configure(
            "Toolbar.TLabel", background="#182632", foreground="#e8f1f5",
            font=("Segoe UI", 11, "bold"),
        )
        style.configure("Status.TLabel", background="#182632", foreground="#9fb3c1")

        toolbar = ttk.Frame(self.root, style="Toolbar.TFrame", padding=(14, 10))
        toolbar.pack(fill="x")
        ttk.Label(toolbar, text="◉  SIESTA", style="Toolbar.TLabel").pack(side="left")
        ttk.Label(toolbar, text="MiniOS 3", style="Toolbar.TLabel").pack(side="right")

        self.console = scrolledtext.ScrolledText(
            self.root,
            wrap="word",
            state="disabled",
            bg="#0b1117",
            fg="#d7e3ea",
            insertbackground="#d7e3ea",
            selectbackground="#285577",
            relief="flat",
            padx=14,
            pady=12,
            font=("Consolas", 11),
        )
        self.console.pack(fill="both", expand=True, padx=12, pady=(12, 8))
        self.console.tag_configure("prompt", foreground="#65d6ad")
        self.console.tag_configure("error", foreground="#ff8585")
        self.console.tag_configure("muted", foreground="#93a4b0")

        input_row = ttk.Frame(self.root, padding=(12, 4, 12, 8))
        input_row.pack(fill="x")
        ttk.Label(input_row, text=f"{self._prompt()} ", foreground="#65d6ad").pack(side="left")
        self.command_entry = ttk.Entry(input_row, font=("Consolas", 11))
        self.command_entry.pack(side="left", fill="x", expand=True)
        self.command_entry.bind("<Return>", self._on_enter)
        self.command_entry.bind("<Up>", self._history_up)
        self.command_entry.bind("<Down>", self._history_down)
        ttk.Button(input_row, text="Run", command=self._run_entry).pack(side="left", padx=(8, 0))

        footer = ttk.Frame(self.root, style="Toolbar.TFrame", padding=(12, 7))
        footer.pack(fill="x", side="bottom")
        ttk.Label(footer, text="Siesta 3.2 · shutdown affects Windows", style="Status.TLabel").pack(side="left")
        ttk.Button(footer, text="Clear", command=self._clear).pack(side="right")
        ttk.Button(footer, text="Help", command=lambda: self._execute("help")).pack(side="right", padx=(0, 7))

    def _write(self, text: str, tag: str | None = None) -> None:
        self.console.configure(state="normal")
        if tag:
            self.console.insert("end", text + "\n", tag)
        else:
            self.console.insert("end", text + "\n")
        self.console.see("end")
        self.console.configure(state="disabled")

    def _prompt(self) -> str:
        return f"guest@siesta:{self.cwd}$"

    def _on_enter(self, _event: tk.Event) -> str:
        self._run_entry()
        return "break"

    def _run_entry(self) -> None:
        command = self.command_entry.get().strip()
        self.command_entry.delete(0, "end")
        if not command:
            return
        self._write(f"{self._prompt()} {command}", "prompt")
        self.history.append(command)
        self.history_index = len(self.history)
        self._execute(command)

    def _history_up(self, _event: tk.Event) -> str:
        if self.history:
            self.history_index = max(0, self.history_index - 1)
            self._replace_entry(self.history[self.history_index])
        return "break"

    def _history_down(self, _event: tk.Event) -> str:
        if self.history:
            self.history_index = min(len(self.history), self.history_index + 1)
            command = self.history[self.history_index] if self.history_index < len(self.history) else ""
            self._replace_entry(command)
        return "break"

    def _replace_entry(self, text: str) -> None:
        self.command_entry.delete(0, "end")
        self.command_entry.insert(0, text)
        self.command_entry.icursor("end")

    def _clear(self) -> None:
        self.console.configure(state="normal")
        self.console.delete("1.0", "end")
        self.console.configure(state="disabled")
        self.command_entry.focus_set()

    def _resolve_path(self, path: str) -> str:
        """Normalize a virtual path, keeping all paths inside virtual root."""
        if path.startswith("/"):
            parts: list[str] = []
        else:
            parts = [part for part in self.cwd.split("/") if part]
        for part in path.split("/"):
            if part in ("", "."):
                continue
            if part == "..":
                if parts:
                    parts.pop()
            else:
                parts.append(part)
        return "/" + "/".join(parts)

    @staticmethod
    def _parent(path: str) -> str:
        if path == "/":
            return "/"
        parent = path.rsplit("/", 1)[0]
        return parent or "/"

    def _execute(self, command_line: str) -> None:
        try:
            parts = shlex.split(command_line)
        except ValueError as exc:
            self._write(f"parse error: {exc}", "error")
            return
        if not parts:
            return

        command = parts[0].lower()
        args = parts[1:]

        if command in ("help", "?"):
            self._show_help()
        elif command in ("clear", "cls"):
            self._clear()
        elif command in ("version", "ver"):
            self._write(f"{APP_NAME} [Version {VERSION}]")
        elif command == "about":
            self._write("Siesta is a beginner-friendly command-prompt OS simulator.")
            self._write("It runs as a Python desktop app and does not replace Windows.")
        elif command == "echo":
            self._write(" ".join(args))
        elif command in ("date", "time"):
            fmt = "%Y-%m-%d" if command == "date" else "%H:%M:%S"
            self._write(datetime.now().strftime(fmt))
        elif command == "uptime":
            elapsed = int((datetime.now() - self.started_at).total_seconds())
            hours, remainder = divmod(elapsed, 3600)
            minutes, seconds = divmod(remainder, 60)
            self._write(f"Siesta has been running for {hours}h {minutes}m {seconds}s.")
        elif command == "sysinfo":
            self._write(f"System: {platform.system()} {platform.release()} (host OS)")
            self._write(f"Python: {platform.python_version()}")
            self._write(f"Simulator: {APP_NAME} [Version {VERSION}]")
            self._write("Storage: virtual in-memory filesystem")
        elif command == "pwd":
            self._write(self.cwd)
        elif command in ("ls", "dir"):
            self._list_directory()
        elif command == "cd":
            self._change_directory(args)
        elif command == "mkdir":
            self._make_directory(args)
        elif command == "touch":
            self._touch(args)
        elif command == "cat":
            self._show_file(args)
        elif command == "write":
            self._write_file(args)
        elif command in ("rm", "del"):
            self._remove_file(args)
        elif command == "sleep":
            self._sleep_simulator(args)
        elif command == "restart":
            self._restart_simulator(args)
        elif command == "exit":
            self._exit_siesta()
        elif command == "shutdown":
            self._shutdown_windows(args)
        elif command == "wake":
            self.root.deiconify()
            self._write("Siesta is awake.", "muted")
        else:
            self._write(f"{command}: command not found. Type help for available commands.", "error")

    def _show_help(self) -> None:
        self._write("Available commands:")
        self._write("  help                 Show this help")
        self._write("  clear                Clear the console (also: cls)")
        self._write("  about, version       Show information about MiniOS")
        self._write("  echo <text>          Print text")
        self._write("  date, time           Show the current date or time")
        self._write("  uptime               Show how long Siesta has been open")
        self._write("  sysinfo              Show host OS and simulator details")
        self._write("  pwd                  Show the current virtual directory")
        self._write("  ls                   List virtual files and folders (also: dir)")
        self._write("  cd <folder>          Change virtual directory; use cd .. to go up")
        self._write("  mkdir <folder>       Create a virtual folder")
        self._write("  touch <file>         Create an empty virtual file")
        self._write('  write <file> "text"  Create or replace a virtual text file')
        self._write("  cat <file>           Display a virtual text file")
        self._write("  rm <file>            Delete a virtual file (also: del)")
        self._write("  sleep                Minimize Siesta")
        self._write("  wake                 Restore Siesta after sleep")
        self._write("  restart              Restart the simulator")
        self._write("  exit                 Close Siesta; Windows stays running")
        self._write("  shutdown -y          Shut down Windows (explicit confirmation)")
        self._write("")
        self._write('Example: write notes.txt "Hello from Siesta"')
        self._write("shutdown affects the real Windows PC.", "muted")

    def _exit_siesta(self) -> None:
        self._write("Closing Siesta. Windows will remain running.", "muted")
        self.root.after(350, self.root.destroy)

    def _shutdown_windows(self, args: list[str]) -> None:
        if args != ["-y"]:
            self._write("WARNING: shutdown will power off the real Windows PC.", "error")
            self._write("Save your work, then run: shutdown -y", "muted")
            return
        if platform.system() != "Windows" or os.name != "nt":
            self._write("shutdown -y is only available on Windows.", "error")
            return

        self._write("Shutting down Windows in 10 seconds. Save your work now.", "error")
        try:
            subprocess.run(
                ["shutdown.exe", "/s", "/t", "10", "/d", "p:0:0"],
                check=False,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            self._write(f"Unable to start Windows shutdown: {exc}", "error")

    def _sleep_simulator(self, args: list[str]) -> None:
        if args:
            self._write("usage: sleep", "error")
            return
        self._write("Siesta is minimized. Restore it and type wake to resume.", "muted")
        self.root.after(350, self.root.iconify)

    def _restart_simulator(self, args: list[str]) -> None:
        if args:
            self._write("usage: restart", "error")
            return
        self._write("Restarting the Siesta simulator; virtual files will reset.", "muted")
        self.root.after(350, self._reset_simulator)

    def _reset_simulator(self) -> None:
        self.cwd = "/"
        self.directories = {"/", "/home", "/home/guest", "/documents"}
        self.files = {
            "/home/guest/welcome.txt": (
                "Welcome to MiniOS 3 — Siesta!\n"
                "This is a simulated computer. Type help to see commands.\n"
            ),
            "/documents/readme.txt": (
                "Files and folders created here live in memory and reset "
                "when MiniOS closes.\n"
            ),
        }
        self.started_at = datetime.now()
        self._clear()
        self._write("MiniOS 3 — Siesta restarted [Version 3.2]")
        self._write('Type "help" to see available commands.')
        self._write("")
        self.command_entry.focus_set()

    def _list_directory(self) -> None:
        entries: dict[str, bool] = {}
        prefix = "/" if self.cwd == "/" else self.cwd + "/"
        for directory in self.directories:
            if directory == self.cwd or not directory.startswith(prefix):
                continue
            remainder = directory[len(prefix):]
            if remainder and "/" not in remainder:
                entries[remainder] = True
        for file_path in self.files:
            if not file_path.startswith(prefix):
                continue
            remainder = file_path[len(prefix):]
            if remainder and "/" not in remainder:
                entries[remainder] = False
        if not entries:
            self._write("(empty)", "muted")
            return
        for name, is_directory in sorted(entries.items(), key=lambda item: (not item[1], item[0].lower())):
            self._write(name + ("/" if is_directory else ""))

    def _change_directory(self, args: list[str]) -> None:
        target = self._resolve_path(args[0] if args else "/home/guest")
        if target not in self.directories:
            self._write(f"cd: no such directory: {target}", "error")
            return
        self.cwd = target

    def _make_directory(self, args: list[str]) -> None:
        if len(args) != 1:
            self._write("usage: mkdir <folder>", "error")
            return
        target = self._resolve_path(args[0])
        if target in self.directories or target in self.files:
            self._write(f"mkdir: already exists: {target}", "error")
        elif self._parent(target) not in self.directories:
            self._write("mkdir: parent directory does not exist", "error")
        else:
            self.directories.add(target)
            self._write(f"created directory {target}", "muted")

    def _touch(self, args: list[str]) -> None:
        if len(args) != 1:
            self._write("usage: touch <file>", "error")
            return
        target = self._resolve_path(args[0])
        if target in self.directories:
            self._write(f"touch: is a directory: {target}", "error")
        elif self._parent(target) not in self.directories:
            self._write("touch: parent directory does not exist", "error")
        else:
            self.files.setdefault(target, "")
            self._write(f"created file {target}", "muted")

    def _show_file(self, args: list[str]) -> None:
        if len(args) != 1:
            self._write("usage: cat <file>", "error")
            return
        target = self._resolve_path(args[0])
        if target not in self.files:
            self._write(f"cat: no such file: {target}", "error")
            return
        content = self.files[target]
        for line in content.splitlines():
            self._write(line)

    def _write_file(self, args: list[str]) -> None:
        if len(args) < 2:
            self._write('usage: write <file> "text"', "error")
            return
        target = self._resolve_path(args[0])
        if target in self.directories:
            self._write(f"write: is a directory: {target}", "error")
        elif self._parent(target) not in self.directories:
            self._write("write: parent directory does not exist", "error")
        else:
            self.files[target] = " ".join(args[1:]) + "\n"
            self._write(f"saved {target}", "muted")

    def _remove_file(self, args: list[str]) -> None:
        if len(args) != 1:
            self._write("usage: rm <file>", "error")
            return
        target = self._resolve_path(args[0])
        if target not in self.files:
            self._write(f"rm: no such file: {target}", "error")
        else:
            del self.files[target]
            self._write(f"removed {target}", "muted")


def main() -> None:
    root = tk.Tk()
    MiniOSApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
