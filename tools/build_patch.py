import os
import re
import glob
import json
import struct
import argparse


def fix_json_delimiters(txt: str) -> str:
    txt = re.sub(r"\}\s*\{", ",\n", txt)
    txt = re.sub(r"(\"\s*)\n(\s*\")", r"\1,\n\2", txt)
    return txt


def build_patch(translations_dir: str, strings_dir: str):
    json_files = sorted(glob.glob(os.path.join(translations_dir, "*_tw.json")))
    if not json_files:
        print(f"[ERROR] No *_tw.json files found in: {translations_dir}")
        return

    by_file_id = {}
    affix_map = {}

    for jf in json_files:
        with open(jf, "r", encoding="utf-8") as f:
            txt = fix_json_delimiters(f.read())
        data = json.loads(txt)

        if os.path.basename(jf) == "affix_unique_tw.json":
            for k, v in data.items():
                affix_map[k.strip()] = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", v)
        else:
            for k, v in data.items():
                if "|" not in k:
                    continue
                fname, sid_str = k.split("|", 1)
                v_fixed = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", v)
                by_file_id.setdefault(fname, {})[int(sid_str)] = v_fixed

    updated_files = 0
    updated_entries = 0

    all_std_paths = sorted(glob.glob(os.path.join(strings_dir, "*.std")))
    for path in all_std_paths:
        fname = os.path.basename(path)
        id_map = by_file_id.get(fname, {})
        is_affix_file = (fname == "item_type_names.std" and bool(affix_map))

        if not id_map and not is_affix_file:
            continue

        with open(path, "rb") as f:
            raw = f.read()

        hdr = raw[:10]
        cnt = struct.unpack_from("<I", raw, 6)[0]
        entries = []
        changed = False

        for i in range(cnt):
            b = 10 + i * 20
            sid, l, _, o, resv = struct.unpack_from("<IIIII", raw, b)
            s = raw[o:o+l].decode("utf-8", errors="ignore")

            if sid in id_map:
                if s != id_map[sid]:
                    s = id_map[sid]
                    changed = True
                    updated_entries += 1
            elif is_affix_file and s.strip() in affix_map:
                new_s = affix_map[s.strip()]
                if s != new_s:
                    s = new_s
                    changed = True
                    updated_entries += 1

            entries.append((sid, s.encode("utf-8"), resv))

        if changed:
            sep = b"\x0d\x0c\x0b\x0a"
            cur_off = 10 + cnt * 20 + 4
            idx_buf = bytearray()
            body_buf = bytearray(sep)
            for sid, sb, resv in entries:
                bl = len(sb)
                idx_buf += struct.pack("<IIIII", sid, bl, bl, cur_off, resv)
                body_buf += sb + b"\x00"
                cur_off += bl + 1
            body_buf += sep

            with open(path, "wb") as f:
                f.write(hdr + idx_buf + body_buf)
            updated_files += 1

    print(f"Build complete! Updated {updated_entries} entries across {updated_files} .std files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compile translated JSON files into Dungeon Siege III .std files.")
    parser.add_argument("--trans", default="translations", help="Directory containing *_tw.json files")
    parser.add_argument("--strings", default="patch/global/strings", help="Target directory containing .std files")
    args = parser.parse_args()
    build_patch(args.trans, args.strings)
