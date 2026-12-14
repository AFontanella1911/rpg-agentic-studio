# Check a gated exit

Use an authorized disposable copy and the [read-only QA setup](README.md). This example expects map 1, an action-button exit at (8,4) and a lever at (7,4). The exit initially says "Exit locked." The lever enables the exit and says "Exit unlocked." The enabled exit leads to (12,6) on the same map. For another project, agree on the route and expected observations separately before testing.

1. From the game root run `python3 studio/mcp/check_exit.py --steps`. Pass the exact array as steps to run_playtest in a fresh session. Use normal input and keep evidence outside the game.
2. Save the returned JSON object with ok, steps and finalState. Keep the original result, including problems, for review. The checker verifies observations. Button parameters are not echoed by MCP, so retain the request alongside the result.
3. Run `python3 studio/mcp/check_exit.py /path/to/result.json` or pipe JSON to `python3 studio/mcp/check_exit.py -`. Exit 0 means the observed route matched. Exit 1 indicates a mismatch such as finalState.x expected 12, observed 13. Exit 2 indicates unavailable evidence or a tool failure. Investigate browser problems separately.
4. Compare project hashes before and after each run. Stop on drift. QA never repairs the game. Repeat with identical inputs in a fresh session after an authorized fix.
