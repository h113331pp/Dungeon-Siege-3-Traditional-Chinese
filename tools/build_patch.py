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


def build_patch(translations_dir: str, strings_dir: str, en_dir: str = "reference/en"):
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
                v_fixed = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", v)
                affix_map[k.strip()] = v_fixed
                # 若新譯文為「（XXX）」，同步註冊舊版 3DM 譯文「XXX之」與「XXX之之」作為替換鍵
                if k.startswith("of ") and v_fixed.startswith("（") and v_fixed.endswith("）"):
                    core = v_fixed[1:-1]
                    affix_map[f"{core}之"] = v_fixed
                    affix_map[f"{core}之之"] = v_fixed
        else:
            for k, v in data.items():
                if "|" not in k:
                    continue
                fname, sid_str = k.split("|", 1)
                v_fixed = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", v)
                by_file_id.setdefault(fname, {})[int(sid_str)] = v_fixed

    # 透過 reference/en/*_en.json 將 affix_unique_tw.json 映射回「檔名.std|ID」
    if affix_map and os.path.isdir(en_dir):
        for ef in sorted(glob.glob(os.path.join(en_dir, "*_en.json"))):
            if os.path.basename(ef) == "affix_unique_en.json":
                continue
            with open(ef, "r", encoding="utf-8") as f:
                en_data = json.loads(fix_json_delimiters(f.read()))
            for k, en_val in en_data.items():
                if "|" not in k:
                    continue
                fname, sid_str = k.split("|", 1)
                sid = int(sid_str)
                en_stripped = en_val.strip()
                if en_stripped in affix_map and sid not in by_file_id.get(fname, {}):
                    by_file_id.setdefault(fname, {})[sid] = affix_map[en_stripped]

    updated_files = 0
    updated_entries = 0

    all_std_paths = sorted(glob.glob(os.path.join(strings_dir, "*.std")))
    for path in all_std_paths:
        fname = os.path.basename(path)
        id_map = by_file_id.get(fname, {})
        is_affix_file = (fname in ("item_type_names.std", "item_descriptor.std") and bool(affix_map))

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
    parser.add_argument("--en", default="reference/en", help="Directory containing *_en.json reference files")
    args = parser.parse_args()
    build_patch(args.trans, args.strings, args.en)
