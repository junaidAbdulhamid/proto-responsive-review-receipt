"""Offline design preview review receipt."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

def token(v):
    if not isinstance(v,str) or not v or v.strip()!=v:
        raise ValueError("expected nonempty unpadded text")
    return v

def width(v):
    if type(v) is not int or not 1 <= v <= 10000:
        raise ValueError("width must be an integer CSS pixel count in 1..10000")
    return v

def receipt(doc):
    revision=token(doc["revision"])
    expected=set()
    for row in doc["required"]:
        key=token(row["state"]),width(row["width"])
        if key in expected:
            raise ValueError("duplicate required cell")
        expected.add(key)
    if not expected:
        raise ValueError("empty review plan")
    seen=defaultdict(set)
    for row in doc["captures"]:
        key=token(row["state"]),width(row["width"])
        seen[key].add((token(row["revision"]),token(row["capture"])))
    rows=[]
    for state,w in sorted(expected):
        evidence=seen.get((state,w),set())
        current=sorted(c for rev,c in evidence if rev==revision)
        status=("covered" if len(current)==1 else "conflict" if current else
                "stale" if evidence else "missing")
        rows.append(dict(state=state,width=w,status=status,current_captures=current))
    counts=Counter(r["status"] for r in rows)
    return dict(revision=revision, required=len(rows),counts={k:counts[k] for k in
        ("covered","missing","stale","conflict")},extra_cells=len(seen.keys()-expected),
        rows=rows,decision="READY" if counts["covered"]==len(rows) else "HOLD")

def unique(pairs):
    out={}
    for key,value in pairs:
        if key in out:
            raise ValueError("duplicate JSON object key")
        out[key]=value
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    a=p.parse_args()
    try:
        result=receipt(json.loads(a.manifest.read_text(encoding="utf-8"),object_pairs_hook=unique))
    except (OSError, KeyError, ValueError, TypeError, RecursionError) as exc:
        p.exit(2,f"invalid manifest: {exc}\n")
    print(json.dumps(result,indent=2))
    return int(result["decision"]=="HOLD")

if __name__=="__main__":
    raise SystemExit(main())
