"""Extract every annotated pronunciation error from L2-ARCTIC TextGrids into a CSV.

Usage: python extract_l2arctic_errors.py <data_dir> <out_dir>
Label format in the 'phones' tier: "expected,heard,type" where type is
s = substitution, d = deletion, a = addition (L2-ARCTIC README, Manual annotations).
"""
import csv, os, re, sys
from collections import Counter

L1 = {"ABA":"Arabic","SKA":"Arabic","YBAA":"Arabic","ZHAA":"Arabic",
      "BWC":"Mandarin","LXC":"Mandarin","NCC":"Mandarin","TXHC":"Mandarin",
      "ASI":"Hindi","RRBI":"Hindi","SVBI":"Hindi","TNI":"Hindi",
      "HJK":"Korean","HKK":"Korean","YDCK":"Korean","YKWK":"Korean",
      "EBVS":"Spanish","ERMS":"Spanish","MBMPS":"Spanish","NJS":"Spanish",
      "HQTV":"Vietnamese","PNV":"Vietnamese","THV":"Vietnamese","TLV":"Vietnamese"}

def read_tiers(path):
    txt = open(path, encoding="utf-8", errors="replace").read()
    tiers = {}
    for block in re.split(r'item \[\d+\]:', txt)[1:]:
        m = re.search(r'name = "([^"]*)"', block)
        if not m: continue
        ivs = re.findall(r'xmin = ([\d.]+)\s*xmax = ([\d.]+)\s*text = "([^"]*)"', block)
        tiers[m.group(1).strip()] = [(float(a), float(b), t) for a, b, t in ivs]
    return tiers

def norm(p):
    return re.sub(r'\d', '', p.strip().upper())   # drop stress digits: IH0 -> IH

def main(data_dir, out_dir):
    rows, skipped = [], 0
    for spk in sorted(L1):
        adir = os.path.join(data_dir, spk, "annotation")
        if not os.path.isdir(adir): continue
        for f in sorted(os.listdir(adir)):
            if not f.endswith(".TextGrid"): continue
            tiers = read_tiers(os.path.join(adir, f))
            phones, words = tiers.get("phones", []), tiers.get("words", [])
            for (s, e, t) in phones:
                if "," not in t: continue
                parts = [x.strip() for x in t.split(",")]
                if len(parts) < 3 or parts[2].lower() not in ("s", "d", "a"):
                    skipped += 1; continue
                word = next((w for (ws, we, w) in words if ws <= s + 1e-4 and e <= we + 1e-4), "")
                rows.append({"speaker": spk, "L1": L1[spk], "utt": f[:-9],
                             "wav": f"{spk}/wav/{f[:-9]}.wav", "word": word.strip(),
                             "expected": norm(parts[0]), "heard": norm(parts[1]),
                             "type": {"s": "substitution", "d": "deletion", "a": "addition"}[parts[2].lower()],
                             "start_s": round(s, 3), "end_s": round(e, 3)})
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "l2arctic_all_errors.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    subs = [r for r in rows if r["type"] == "substitution" and not r["heard"].endswith("*") and r["heard"] != "ERR"]
    pairs = Counter((r["expected"], r["heard"]) for r in subs)
    with open(os.path.join(out_dir, "substitution_pairs.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["expected", "heard", "count", "speakers"])
        for (a, b), n in pairs.most_common():
            w.writerow([a, b, n, len({r["speaker"] for r in subs if r["expected"] == a and r["heard"] == b})])
    first = [r for r in subs if (r["expected"], r["heard"]) in {("TH","T"),("DH","D"),("V","W"),("TH","S"),("V","B"),("Z","S")}]
    with open(os.path.join(out_dir, "first_testset.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0])); w.writeheader(); w.writerows(first)
    c = Counter(r["type"] for r in rows)
    print("total errors:", len(rows), dict(c), "| skipped labels:", skipped)
    print("clean substitutions:", len(subs), "| first test set:", len(first))
    print("top 15 substitution pairs (expected -> heard: count, speakers):")
    for (a, b), n in pairs.most_common(15):
        print(f"  {a:>3} -> {b:<3} {n:4d}  {len({r['speaker'] for r in subs if r['expected']==a and r['heard']==b})}")
    print("first test set by pair:", Counter((r['expected'], r['heard']) for r in first))
    print("first test set by L1:", Counter(r['L1'] for r in first))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
