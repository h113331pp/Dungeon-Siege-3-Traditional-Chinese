#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Search bilingual strings across translations/ and reference/en/")
    parser.add_argument("query", help="Keyword (English/Chinese) or String ID (e.g. 37149 or rpg_properties.std|37149)")
    parser.add_argument("--tw-dir", default="translations", help="Directory of *_tw.json files")
    parser.add_argument("--en-dir", default="reference/en", help="Directory of *_en.json files")
    parser.add_argument("-i", "--ignore-case", action="store_true", default=True, help="Case-insensitive search (default: True)")
    args = parser.parse_args()

    tw_dir = Path(args.tw_dir)
    en_dir = Path(args.en_dir)
    q = args.query.lower() if args.ignore_case else args.query

    hits = 0
    for tw_path in sorted(tw_dir.glob("*_tw.json")):
        en_path = en_dir / tw_path.name.replace("_tw.json", "_en.json")
        tw_data = json.loads(tw_path.read_text(encoding="utf-8"))
        en_data = json.loads(en_path.read_text(encoding="utf-8")) if en_path.exists() else {}

        all_keys = list(dict.fromkeys(list(tw_data.keys()) + list(en_data.keys())))
        for k in all_keys:
            en_val = en_data.get(k, "")
            tw_val = tw_data.get(k, "")
            haystack = f"{k}\n{en_val}\n{tw_val}"
            if args.ignore_case:
                haystack = haystack.lower()
            if q in haystack:
                hits += 1
                print(f"[{tw_path.name}] {k}")
                print(f"  EN: {en_val}")
                print(f"  TW: {tw_val}")
                print("-" * 60)

    print(f"共找到 {hits} 筆符合「{args.query}」的雙語對照結果。")

if __name__ == "__main__":
    main()
