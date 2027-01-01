# Contribution arcade

[Open the player file](../arcade.html), click **Download raw file** on GitHub, then open the downloaded HTML in a browser. It works offline. Select Snake, Byte or Outlines. Pause, replay or drag the timeline to inspect a frame.

The README shows the same artwork in expandable sections. Its animated SVGs respect reduced motion. The player starts paused when reduced motion is enabled.

## Refresh the snapshot

From the repository root, run `python3 scripts/render.py` with Python 3.10 or newer. This reads [the public calendar](https://github.com/users/Satyam-Goyal-123/contributions) without a token. Only the date range, daily activity levels and their positions are used. No repository names or private events are fetched.

The renderer rejects incomplete calendars. Check the three SVGs in `assets/` and `arcade.html` before committing them together on a branch. The script never commits or pushes changes. To reproduce a saved calendar, pass its local HTML path as the first argument.

Snake moves in discrete steps because active days can be disconnected. Byte glides between them, leaving a hollow square at each stop. The position of each day and its original intensity are preserved in Outlines.
