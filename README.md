usage: python main.py -key upwork_key.txt -url $1

use interact by mouse at checking point to bypass CloudFlare
when in debug mode, to allow it to run later, mute the breakpoint.

`main_ubuntu.py` saves the Upwork browser login state as
`.scrapling_session/upwork_state.json` after the first login and restores it in
later sessions. If the saved state expires, the script logs in again and
refreshes the state. Set `SCRAPLING_STATE_DIR` in the environment or `.env` to
choose another directory. Keep the state file private; the default directory is
excluded from Git.
