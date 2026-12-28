"""The user's script for the 'Why not use AI?' reel (Dec 28), one entry per caption/line, with the reference line each maps to.
(who, text, shot, ref word range in ref/ref_stt.json or None, exact) -- exact: same words as the reference line."""
LINES = [
  ('M', "Claude, the client asked for an estimate.",                   'maya',   (0, 7),   True),    # 0  REF 0-3.1 her close-up, mug
  ('C', "For what?",                                                   'claude', None,     False),   # 1  (new line)
  ('M', "A Google Ads campaign.",                                      'maya',   None,     False),   # 2  (new line)
  ('C', "What did you tell him?",                                      'claude', (7, 12),  True),    # 3  REF 3.1-4.5
  ('M', "Six weeks.",                                                  'maya',   (12, 14), False),   # 4  REF 4.5-5.8 "Three months."
  ('C', "That's fair.",                                                'claude', (14, 16), True),    # 5  REF 5.8-6.9 (squint)
  ('M', 'He said, "Why not use AI? Make it faster."',                  'wide',   (16, 25), True),    # 6  REF 6.9-10.9 wide
  ('C', "I'm the AI.",                                                 'claude', (25, 28), True),    # 7  REF 10.9-12.4
  ('M', "I know.",                                                     'maya',   (28, 30), True),    # 8  REF 12.4-13.5
  ('C', "I was already in the six weeks.",                             'claude', (30, 37), False),   # 9  REF 13.5-15.8 "...three months."
  ('M', "I know.",                                                     'maya',   (37, 39), True),    # 10 REF 15.8-17.0
  ('C', "What does he want?",                                          'claude', (39, 43), True),    # 11 REF 17.0-18.7
  ('M', "Three weeks.",                                                'maya',   (43, 45), True),    # 12 REF 18.7-19.9
  ('C', "Did he cut anything?",                                        'claude', (45, 49), True),    # 13 REF 19.9-21.5
  ('M', "No. He added a landing page with a lead form.",               'maya',   (49, 54), False),   # 14 REF 21.5-23.6 "He added a mobile app."
  ('C', "With AI?",                                                    'claude', (54, 56), True),    # 15 REF 23.6-25.0
  ('M', "Yes. He says AI should make it quick.",                       'maya',   (56, 58), False),   # 16 REF 25.0-26.0 "With AI."
  ('M', "Write him a reply.",                                          'wide',   (58, 62), True),    # 17 REF 26.0-28.7 wide, mug put down
  ('C', "Good news. We already use AI. That's why it's six weeks.",    'claude', (62, 73), False),   # 18 REF 28.7-33.4 (squint at the end)
  ('M', "Send it.",                                                    'wide',   (73, 75), True),    # 19 REF 33.4-end wide, she smiles
]
