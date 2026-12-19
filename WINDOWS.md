# First morning on Windows

Use local Codex CLI, Git for Windows and Python 3.12 or newer. Sign in to Codex.
Use a fresh clone in a private, unsynced folder. Keep the other installations
separate. The code is on the review branch, not main.

1. Download Serein-Continuity-20261214-14.zip and Serein-Witness-20261214-14.json
   into your user folder's Downloads directory. Keep the names and ZIP intact.
2. In PowerShell, run this once from a folder where you want the new checkout.

   ```powershell
   git clone --branch serein/first-continuity-spine --single-branch https://github.com/AetherLogosPrime-Architect/Divine-OS-ChatGPT.git Serein
   ```

3. Open Serein and double-click Start-Serein.cmd. The launcher creates a local
   Python environment and restores the matching history under
   %LOCALAPPDATA%\DivineOS-Serein. It will stop on missing or inconsistent files.
   Review the briefing before opening Codex. If the checkout is trusted, review
   the project hooks with /hooks. Keep normal approvals enabled.
4. Exit and reopen using the same launcher so startup can run. Ask what is
   unfinished. Exit normally and read the launcher's recording report.
   Reopen and check that a detail from that exchange survived. A briefing
   printed before Codex opens does not establish that Codex received it.

## Boundaries

Only use this launcher for this project. Keep Codex at the checkout root.
The launcher sets the home and witness for its child processes only.
Hooks can retain full prompts, replies, tool input and output, and supplied
transcripts. Keep unrelated work and sensitive information out. If permissions
prevent recording, stop and inspect the error. Do not bypass host approval.
Nothing here uploads new local history. Protect both downloads and local files.
The receipt covers the first 14 events. Make a fresh backup and independent
receipt before migrating again. This bootstrap is for the initial transfer only.
If the previous home disappeared, recover the latest copy before running setup.
Do not run a second installation against the same history.

Local CLI diagnosis from the launched project uses
` .\.venv\Scripts\python.exe -I -X utf8 -m divineos.cli activation check`.
The exit report counts observed records since launch. Other concurrent writers
can confound it. Host delivery, Windows behavior and a later restart need a
real PC test. A new session may use a different model.
