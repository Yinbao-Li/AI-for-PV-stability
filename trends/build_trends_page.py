#!/usr/bin/env python3
"""Render trends/index.html from template.html + trend_signals.json + clues.html (hand-written interpretation)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "trend_signals.json")))
t = open(os.path.join(HERE, "template.html")).read()
clues = open(os.path.join(HERE, "clues.html")).read()
data = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
out = t.replace("__DATA__", data).replace("__CLUES__", clues).replace("__GENERATED__", d["generated"])
open(os.path.join(HERE, "index.html"), "w").write(out)
print("wrote trends/index.html")
