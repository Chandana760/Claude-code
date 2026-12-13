# What's MCP? (classroom set)

Recreates the user's reference reel `Whats_MCP.mp4` shot for shot on our classroom set with our Maya and boxy Claude.

- `make_lines.py`: builds the timeline (`lines.json`, `cut_early.json`) from the reference. Every one of its 21 cuts
  and every line start sits at the reference time. The reference audio is only a timing guide
  (`dialogue.wav` / `mix.wav`, not committed). The user's own script and voices replace it later.
- `script.py`:
  - cameras solved from the reference frames (board corners, Claude, Maya, desk and mug positions);
  - per-shot push-ins and pull-backs measured from the reference;
  - Claude square to camera in his close-ups;
  - Maya's gaze per line;
  - the board build (title, struck-out jargon, phones with their own plugs, the cable tangle, Claude box with
    Calendar/Email/Notes, red MCP lines, client/server, "API = own socket", "MCP = one shape"), each item on its word.
- `shots_vs_reference.jpg`: reference (top) vs ours (bottom) for all 21 shots.

Build: `python3 ../first-reel-lowpoly/animate.py -- --ep . --set classroom --blend episode.blend`
