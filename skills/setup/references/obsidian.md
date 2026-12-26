# Obsidian

Contents: what to tell them, check, install, open the folder, verify, first look, if they say no

Obsidian is a free program that shows the notes as pages and as a map of connections. The notes stay as normal files on their computer. It needs no account.

Reason to prefer it over graph generators such as graphify: it updates by itself as notes change, lets the person read and edit, and needs neither Python nor AI usage to draw the map.

## Check

Windows: `%LOCALAPPDATA%\Programs\Obsidian\Obsidian.exe` or `C:\Program Files\Obsidian\Obsidian.exe` (if neither exists, `winget list --id Obsidian.Obsidian` settles it). Mac: `/Applications/Obsidian.app`. If present, skip to "Open the folder".

## Install

Ask once: "Obsidian is free and comes from obsidian.md. May I install it and accept its terms of use for you?" Only after a yes:

- Windows: `winget install -e --id Obsidian.Obsidian --accept-source-agreements --accept-package-agreements`
- Mac with Homebrew: `brew install --cask obsidian`
- Linux: `flatpak install -y flathub md.obsidian.Obsidian`

If the command is missing or fails, or you are not running on their computer: give them https://obsidian.md/download, tell them which button to press, and wait. On a Mac without Homebrew do this directly. Never install Homebrew for this.

## Open the folder

The settings are already inside their folder, so it opens arranged. The person does these clicks, because Obsidian keeps its list of folders to itself. Give the full path of the folder so they can paste it. Labels follow the computer's language.

1. Open Obsidian.
2. First time: press **Open** next to **Open folder as vault**. If Obsidian already shows other notes: click the name at the bottom left, then **Manage vaults**, then **Open** next to **Open folder as vault**.
3. Choose the Agent OS folder itself, not the one above it.

Do not edit Obsidian's own list of folders. From inside the Claude app those edits may never reach Obsidian.

## Verify

Read (do not change) `%APPDATA%\obsidian\obsidian.json` on Windows, `~/Library/Application Support/obsidian/obsidian.json` on Mac, `~/.config/obsidian/obsidian.json` or `~/.var/app/md.obsidian.Obsidian/config/obsidian/obsidian.json` on Linux. The folder should be listed. If not, ask what they see and guide them.

## First look

Three things, no more:

1. The list on the left is their folders. The start guide is already open.
2. The **Graph** tab is the map. Each dot is a note, each line a link. The dots called INDEX are the map page of each folder. It grows as they use it.
3. The panel on the right shows what links to the open note.

They can read and edit anything. Moving and renaming is better asked of Claude, so the links stay right.

## If they say no

Set `obsidian` to false in the config. Everything works without it.
