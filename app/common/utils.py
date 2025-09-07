import re, yaml
from typing import List, Dict

def load_skill_taxonomy(path: str) -> Dict[str, List[str]]:
    with open(path, "r", encoding="utf-8") as f:
        y = yaml.safe_load(f)
    return y or {}

def simple_skill_extractor(text: str, taxonomy: dict) -> List[str]:
    found = set()
    t = text.lower()
    for canon, variants in taxonomy.items():
        for v in variants + [canon]:
            if re.search(rf"\b{re.escape(v.lower())}\b", t):
                found.add(canon)
    return sorted(found)
