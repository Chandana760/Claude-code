# What's MCP? (classroom set)

Recreates the user's reference reel `Whats_MCP.mp4` shot for shot on our classroom set with our Maya and boxy Claude.

- `voices.py`: the user's script in our ElevenLabs voices.
  - The 8 lines the reference already has are its own readings, re-voiced with speech-to-speech.
  - The new lines are eleven_v3 takes.
  - Every take is made once (cached in `vo/`) and checked word for word by speech-to-text.
  - It writes `lines.json`, which includes each word's time so the board writes on the word.
- `script.py`:
  - cameras solved from the reference frames (board corners, Claude, Maya, desk and mug positions);
  - per-shot push-ins and pull-backs measured from the reference;
  - Claude square to camera in his close-ups;
  - Maya's gaze per line;
  - the board build (title, struck-out jargon, phones with their own plugs, the cable tangle, Claude box with
    Calendar/Email/Notes, red MCP lines, client/server, "API = own socket", "MCP = one shape"), each item on its word.
- `shots_vs_reference.jpg`: reference (top) vs ours (bottom) for all 21 reference shots.
- `shots_captions_board.jpg`: every line of the user's script with its shot and caption (IG guides drawn).

Build: `python3 ../first-reel-lowpoly/animate.py -- --ep . --set classroom --blend episode.blend`
