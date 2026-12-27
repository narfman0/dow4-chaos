#!/usr/bin/env python3
"""Better Chaos Space Marines models, made from your own copy of Warhammer 40,000: Battlesector (with its Daemons of
Khorne DLC) or Space Marine 2.

    python better_models.py             find the games through Steam, convert, put the models into Dawn of War IV
    python better_models.py --check     say what was found, change nothing
    python better_models.py --remove    back to this pack's own models

Needs dow4-factions next to this folder (git clone https://github.com/narfman0/dow4-factions), or its place in the
environment variable DOW4_FACTIONS. The work is done by its tools/better_models.py; all options: --help.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
places = [os.environ.get("DOW4_FACTIONS"), os.path.join(HERE, "..", "dow4-factions")]
for place in filter(None, places):
    tool = os.path.join(os.path.expanduser(place), "tools", "better_models.py")
    if os.path.isfile(tool):
        try:
            sys.exit(subprocess.run([sys.executable, tool, HERE] + sys.argv[1:]).returncode)
        except KeyboardInterrupt:
            sys.exit(1)
sys.exit("dow4-factions was not found next to this folder. Get it with\n"
         "    git clone https://github.com/narfman0/dow4-factions\n"
         "in the folder that holds this one, or set DOW4_FACTIONS to where it is.")
