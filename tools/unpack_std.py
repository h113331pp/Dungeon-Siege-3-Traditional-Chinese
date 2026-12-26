import os
import glob
import json
import struct
import argparse


def unpack_std_folder(strings_dir: str, output_dir: str, only_english: bool = False):
    os.makedirs(output_dir, exist_ok=True)
    std_files = sorted(glob.glob(os.path.join(strings_dir, "*.std")))
    if not std_files:
        print(f"[ERROR] No .std files found in: {strings_dir}")
        return

    total_exported = 0
    for path in std_files:
        fname = os.path.basename(path)
        with open(path, "rb") as f:
            raw = f.read()

        if len(raw) < 10:
            continue

        cnt = struct.unpack_from("<I", raw, 6)[0]
        extracted = {}
        for i in range(cnt):
            b = 10 + i * 20
            sid, l, _, o, _ = struct.unpack_from("<IIIII", raw, b)
            s = raw[o:o+l].decode("utf-8", errors="ignore")
            if only_english and any("\u4e00" <= c <= "\u9fff" for c in s):
                continue
            extracted[f"{fname}|{sid}"] = s

        if extracted:
            out_file = os.path.join(output_dir, f"{fname}.json")
            with open(out_file, "w", encoding="utf-8") as f:
                json.dump(extracted, f, ensure_ascii=False, indent=2)
            total_exported += len(extracted)

    print(f"Done! Exported {total_exported} entries from {len(std_files)} files into {output_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Unpack Dungeon Siege III .std string files to JSON.")
    parser.add_argument("--strings", default="patch/global/strings", help="Directory containing .std files")
    parser.add_argument("--out", default="unpacked_json", help="Output directory for JSON files")
    parser.add_argument("--only-en", action="store_true", help="Only export lines without Chinese characters")
    args = parser.parse_args()
    unpack_std_folder(args.strings, args.out, args.only_en)
