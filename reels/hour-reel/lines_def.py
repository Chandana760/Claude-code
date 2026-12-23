"""The user's script for the 'one hour' reel (Dec 23), one entry per caption/line, with the reference line each maps to.
(who, text, shot, ref word range in ref/ref_stt.json or None, exact) -- exact: same words as the reference line."""
LINES = [
  ('M', "Claude, I said the strategy deck would be ready in an hour.", 'maya',  (0, 7),   False),   # 0
  ('C', "When?",                                                       'claude', (7, 8),   True),    # 1
  ('M', "Three hours ago.",                                            'maya',  (8, 11),  False),   # 2
  ('C', "Oh.",                                                         'claude', (11, 12), True),    # 3
  ('M', "They want an update. Just make a first version.",             'wide',  (12, 18), False),   # 4
  ('C', "Making great progress. Nearly there.",                        'claude', (18, 23), True),    # 5
  ('M', "It's not nearly there.",                                      'maya',  (23, 27), True),    # 6
  ('C', "Making progress.",                                            'claude', (27, 29), True),    # 7
  ('M', "Are we?",                                                     'maya',  (29, 31), True),    # 8
  ('C', "Making.",                                                     'claude', (31, 32), True),    # 9
  ('M', "Just say it's not ready.",                                    'maya',  (32, 37), False),   # 10
  ('M', "Why do I always say one hour?",                               'maya',  (37, 44), True),    # 11
  ('C', "Because you didn't want them to wait.",                       'claude', (44, 51), True),    # 12
  ('M', "They're waiting anyway.",                                     'maya',  (51, 54), True),    # 13
  ('C', "You've been working on it for three hours. They know.",       'wide',  (54, 63), False),   # 14
  ('M', "My lead replied.",                                            'maya',  (63, 66), True),    # 15 phone from here
  ('C', "Angry?",                                                      'claude', (66, 67), True),    # 16
  ('M', "No rush. Take your time.",                                    'maya',  (67, 72), True),    # 17
  ('C', "That's good.",                                                'claude', (72, 74), True),    # 18
  ('M', "That's worse.",                                               'maya',  (74, 76), True),    # 19
  ('C', "Want me to write an honest update?",                          'claude', (76, 82), False),   # 20
  ('M', "Yes.",                                                        'maya',  None,     False),   # 21
  ('C', "The deck isn't ready yet. I'm still aligning the data with the campaign goals.", 'claude', None, False),   # 22
  ('M', "Maybe not that honest.",                                      'wide',  (82, 84), False),   # 23
]
