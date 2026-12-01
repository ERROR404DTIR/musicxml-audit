#!/usr/bin/env python3
"""Check common structural problems in partwise MusicXML files."""
import argparse, json, sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

def local(tag): return tag.rsplit("}", 1)[-1]
def children(node, name): return [x for x in node if local(x.tag) == name]
def first(node, name):
    return next((x for x in node.iter() if local(x.tag) == name), None)

def inspect(path):
    try: root = ET.parse(path).getroot()
    except ET.ParseError as e: raise ValueError(f"invalid XML: {e}")
    if local(root.tag) != "score-partwise": raise ValueError("only score-partwise MusicXML is supported")
    declared = {}
    plist = first(root, "part-list")
    if plist is not None:
        for item in children(plist, "score-part"):
            pid = item.get("id")
            if not pid: continue
            if pid in declared: raise ValueError(f"duplicate score-part id: {pid}")
            declared[pid] = first(item, "part-name").text if first(item, "part-name") is not None else ""
    issues, parts, note_total, rest_total = [], [], 0, 0
    for part in children(root, "part"):
        pid = part.get("id", "")
        if pid not in declared: issues.append(f"part {pid or '(no id)'} is absent from part-list")
        measures = children(part, "measure"); nums = [m.get("number", "") for m in measures]
        duplicates = [n for n,c in Counter(nums).items() if n and c > 1]
        for n in duplicates: issues.append(f"part {pid}: duplicate measure number {n}")
        notes = rests = 0
        for measure in measures:
            for node in measure:
                tag = local(node.tag)
                if tag == "note":
                    if first(node, "rest") is not None: rests += 1
                    else: notes += 1
                    dur = first(node, "duration")
                    if dur is not None:
                        try:
                            if int(dur.text or "0") <= 0: issues.append(f"part {pid}, measure {measure.get('number','?')}: non-positive note duration")
                        except ValueError: issues.append(f"part {pid}, measure {measure.get('number','?')}: invalid note duration")
                    elif first(node, "grace") is None:
                        issues.append(f"part {pid}, measure {measure.get('number','?')}: note has no duration")
                elif tag in ("backup", "forward"):
                    dur = first(node, "duration")
                    try:
                        if dur is None or int(dur.text or "0") <= 0: issues.append(f"part {pid}, measure {measure.get('number','?')}: invalid {tag} duration")
                    except ValueError: issues.append(f"part {pid}, measure {measure.get('number','?')}: invalid {tag} duration")
        note_total += notes; rest_total += rests
        parts.append({"id":pid,"name":declared.get(pid,""),"measures":len(measures),"notes":notes,"rests":rests})
    actual = {p.get("id") for p in children(root,"part")}
    for pid in declared:
        if pid not in actual: issues.append(f"declared part {pid} has no matching part element")
    return {"parts":parts,"part_count":len(parts),"note_count":note_total,"rest_count":rest_total,"issues":issues,"ok":not issues}

def self_test():
    xml="""<score-partwise><part-list><score-part id="P1"><part-name>Piano</part-name></score-part></part-list><part id="P1"><measure number="1"><note><pitch><step>C</step><octave>4</octave></pitch><duration>4</duration></note><note><rest/><duration>4</duration></note></measure></part></score-partwise>"""
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w",suffix=".xml") as f:
        f.write(xml); f.flush(); r=inspect(f.name)
    assert r["ok"] and r["note_count"]==1 and r["rest_count"]==1
    print("self-test: PASS")

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("file",nargs="?"); ap.add_argument("--json",action="store_true"); ap.add_argument("--self-test",action="store_true"); a=ap.parse_args()
    if a.self_test: self_test(); return
    if not a.file: ap.error("provide a MusicXML file or use --self-test")
    try: r=inspect(a.file)
    except (OSError,ValueError) as e: print(f"musicxml-audit: error: {e}",file=sys.stderr); raise SystemExit(2)
    if a.json: print(json.dumps(r,indent=2))
    else:
        print(f"{r['part_count']} parts · {r['note_count']} notes · {r['rest_count']} rests")
        for issue in r["issues"]: print("WARN:",issue)
        print("structure:","OK" if r["ok"] else "issues found")
if __name__=="__main__": main()
