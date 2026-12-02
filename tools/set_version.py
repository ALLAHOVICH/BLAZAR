import argparse
import json
import os
import re
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("version")
    parser.add_argument("--root", default=None)
    args = parser.parse_args()

    root = args.root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    raw = args.version.strip().lstrip("vV")
    nums = [int(x) for x in re.findall(r"\d+", raw)]
    if not nums:
        print("Некорректная версия:", args.version)
        return 1
    while len(nums) < 4:
        nums.append(0)
    file_parts = nums[:4]
    display = ".".join(str(x) for x in nums[:3])

    vpath = os.path.join(root, "version_info.txt")
    with open(vpath, encoding="utf-8") as f:
        text = f.read()
    text = re.sub(r"filevers=\(\d+,\s*\d+,\s*\d+,\s*\d+\)",
                  "filevers=(%d, %d, %d, %d)" % tuple(file_parts), text)
    text = re.sub(r"prodvers=\(\d+,\s*\d+,\s*\d+,\s*\d+\)",
                  "prodvers=(%d, %d, %d, %d)" % tuple(file_parts), text)
    text = re.sub(r"StringStruct\('FileVersion', '[^']*'\)",
                  "StringStruct('FileVersion', '%s')" % ".".join(map(str, file_parts)), text)
    text = re.sub(r"StringStruct\('ProductVersion', '[^']*'\)",
                  "StringStruct('ProductVersion', '%s')" % ".".join(map(str, file_parts)), text)
    with open(vpath, "w", encoding="utf-8") as f:
        f.write(text)

    loc = os.path.join(root, "localization.py")
    with open(loc, encoding="utf-8") as f:
        code = f.read()
    code, n = re.subn(r'"version":"v[^"]*"', '"version":"v%s"' % display, code)
    with open(loc, "w", encoding="utf-8") as f:
        f.write(code)
    print("localization.py:", n, "записей")

    for name in ("en.json", "ru.json"):
        path = os.path.join(root, "assets", "data", "localization", name)
        with open(path, encoding="utf-8") as f:
            payload = f.read()
        payload, cnt = re.subn(r'"version"\s*:\s*"v[^"]*"', '"version": "v%s"' % display, payload)
        json.loads(payload)
        with open(path, "w", encoding="utf-8") as f:
            f.write(payload)
        print(name, cnt, "записей")

    print("Версия:", display, "| файл:", ".".join(map(str, file_parts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
