#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Two refreshers that the module gates (tools/gates.js, gate B) found missing.

R lessons 5 and 6 each assume an idea that their opening section did not refresh: a logical condition, and a logical
vector. The output quoted here was produced with R 4.5.1. Running this twice gives the same files."""
import io, json, re, sys
sys.path.insert(0, "tools")
from teach_lib import next_version, sync_visual_scripts
BASE = "a062e5b3"
ITEMS = {
"rprog_t5": ("the refresher on logical conditions", {
  "ask": "Let x <- 7. What are x > 5 & x < 6 and x > 5 | x < 6?",
  "recall": "FALSE and TRUE.",
  "refresh": [
    "A condition is a question that R answers with TRUE or FALSE. The comparison signs are >, <, >=, <=, == for “equal” and != for “not equal”.",
    "& means “and”: both parts must be TRUE. | means “or”: one TRUE part is enough. ! turns TRUE into FALSE. For x = 7 the first part, x > 5, is TRUE and the second, x < 6, is FALSE. So & gives FALSE and | gives TRUE."]}),
"rprog_t6": ("the refresher on logical vectors", {
  "ask": "Let x <- c(3, 8, 5). What are x > 4 and sum(x > 4)?",
  "recall": "FALSE TRUE TRUE, and 2.",
  "refresh": [
    "Comparing a vector with a number gives one TRUE or FALSE for each element. Here 3 is not above 4, but 8 and 5 are.",
    "In a sum TRUE counts as 1 and FALSE as 0. So sum(x > 4) counts the elements above 4, which is 2, and mean(x > 4) gives their share, 2/3."]}),
}
if __name__ == "__main__":
    for stem, (what, item) in ITEMS.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE); raw = io.open(seed, encoding="utf-8").read(); L = json.loads(raw)
        s = next(x for x in L["scenes"] if x["kind"] == "foundation")
        s["items"] = [x for x in s["items"] if x["ask"] != item["ask"]] + [item]
        if L["version"] != ver:
            s["mins"] += 1; L["estMin"] += 1; L["version"] = ver
            L["provenance"] = "v%s, December 2026: added %s to the opening section (teach_rprog_refresh.py). " % (ver, what) + L["provenance"]
        m = re.search(r"\n( +)\S", raw)
        io.open(seed, "w", encoding="utf-8", newline="\n").write(json.dumps(L, ensure_ascii=False, indent=len(m.group(1)) if m else 1) + ("\n" if raw.endswith("\n") else ""))
        sync_visual_scripts(seed, ver); print(stem, ver)
