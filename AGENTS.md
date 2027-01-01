# Working on CronExpression

Use [cron-review](skills/cron-review/SKILL.md) for questions about a schedule. Run examples with explicit local dates so results do not depend on the machine clock. Read the JSON fields from `cron_core.py`. Neither the desktop nor the optional stdio bridge should write a job or run a supplied command.

- Keep numeric field expansion, weekday semantics and date checks in `cron_core.py`. Preserve the positional CLI and the exact boundary `after < run <= until`. A year of one-second triggers should need only a day of tick sets. Include impossible dates, a sparse valid date and a century boundary in calendar changes.
- Keep `CronExpression_GUI.py` independent of the SDK. Do not update the user's clipboard during tests. Exercise Tk in a withdrawn window or Xvfb. Confirm both input changes and errors clear previous results.
- Install `requirements-mcp.txt` only to work on the local MCP service. Both tools require explicit timestamps. Reject extra parameters. Keep policy on input format in the server and schedule math in the shared core.
- From the project root run `python -m unittest discover -s tests -v`. Confirm the stdio and Tk tests actually run in an environment with the optional SDK and a display. Both languages in the README should use examples checked against the CLI.
