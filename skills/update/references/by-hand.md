# The check without Python

Contents: fingerprint, look, limits

Use your own file tools. Slower, same result. Do not mention Python to the person.

## Fingerprint

Compare the root behavior file with `.agent-os/approved-<name>`. Any difference is a change to ask about. To record an approved version, copy the file over that one and write `.agent-os/integrity.json` with `file`, `sha256` and `recorded` (date). Get the hash with `Get-FileHash -Algorithm SHA256` on Windows, in lowercase, or `shasum -a 256` on Mac.

## Look

1. List all folders except hidden and private ones. Each needs an `INDEX.md`.
2. Search all notes for links. Check that each target exists, relative to the note, with `%20` read as a space. Skip archives.
3. Each file outside the archives and the inbox must be linked from at least its folder's map.
4. At the top of each work area: only the behavior file, `MEMORY.md` and `INDEX.md`.
5. Notes edited in the last week: header and contents line present.
6. Search for each name in the retired list.
7. In `knowledge/LOG.md`, find the last `review` entry, or the first entry if there is none. Due after 30 days.

## Limits

With more than about 150 notes, check the ones edited since the last `update` entry in the log, plus all maps. Say so in the report.
