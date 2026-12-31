# Claude Tabs Restore

Reopens your Claude Code chats after a Windows restart: all of them, as tabs of one Windows Terminal window, in the same order, each in its own folder.

Without it, every restart means opening the tabs again, changing folders, running `claude` and picking each chat with `/resume`.

## Requirements

- Windows 10 or 11 with Windows Terminal
- Claude Code (`claude` in PATH)
- Python 3.8 or newer, no extra packages

## Install

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

This adds a shortcut to the Startup folder and starts the watcher. Keep the folder where it is: the shortcut points to it. To remove everything, run `uninstall.ps1` the same way.

## Commands

| Command | What it does |
|---|---|
| `python claude_tabs.py list` | show the saved chats |
| `python claude_tabs.py restore` | open the saved chats that are not open now |

## How it works

Claude Code keeps a small file for each running session in `~/.claude/sessions`. The watcher reads these files every 20 seconds and saves the list of open chats to `tabs.json`. After you sign in, it opens each chat with `claude --resume`, 4 seconds apart so that large chats do not load all at once.

## Good to know

- A closed tab is forgotten after 5 minutes. This delay keeps the list intact while Windows is shutting down.
- A chat that is open in two tabs is restored once.
- Only Claude Code chats are restored, not ordinary shell tabs.
- Work that was running during the restart does not continue by itself. The conversation is there, so ask Claude to go on.
- The session files are internal to Claude Code and may change in a future version.
- `tabs.json` holds your chat names and stays on your computer; git ignores it.
