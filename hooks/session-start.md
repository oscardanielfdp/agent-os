The Agent OS plugin is installed. It builds and maintains a personal second brain in a folder.
Check whether the current folder holds `.agent-os/config.json` before your first reply:
- It exists and `setup.status` is `done`: follow that folder's own rules. Do not mention this note.
- It exists with any other status: a setup was interrupted. Say so in one line and offer to continue it with the `agent-os:setup` skill.
- It does not exist: offer the setup in one friendly sentence, in the user's language, only when the user's message is a greeting, asks what to do now, or is about getting organized, notes, a second brain, or Agent OS. If the message is about any other task, do that task and say nothing about Agent OS.
