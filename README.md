# Rerouting under DDoS congestion: simulator and experiments
Python 3 with numpy, networkx, matplotlib. Run in this order:
    python3 expA.py   # Network A            -> resA.json
    python3 expB.py   # Abilene and NSFNET   -> resB.json (a few minutes, 2 processes)
    python3 expW.py   # DMMD weight profiles -> resW.json
    python3 figs.py   # Figures 2 and 3
    python3 mkpaper.py  # result tables      -> tables.json
engine.py: simulator and routing methods. topoA.py: Network A and its attack traffic.
