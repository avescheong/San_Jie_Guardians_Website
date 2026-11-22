"""
sync_data.py — Synchronizes data/<json> (default: data/world.json) into an
embedded offline <script id="..."> JSON snapshot inside index.html.
"""
import argparse
import json
import os
import re


def main():
    parser = argparse.ArgumentParser(description="Sync JSON registry into index.html fallback tag")
    parser.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    parser.add_argument("--json", default=None, help="Relative path to JSON file (auto-detects data/world.json or data/curriculum.json)")
    parser.add_argument("--html", default="index.html")
    parser.add_argument("--tag-id", default="kc-curriculum-fallback")
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    json_rel = args.json
    if not json_rel:
        for candidate in (os.path.join("data", "world.json"), os.path.join("data", "curriculum.json")):
            if os.path.isfile(os.path.join(root, candidate)):
                json_rel = candidate
                break
        if not json_rel:
            raise FileNotFoundError(f"Could not find data/world.json or data/curriculum.json under {root}")

    json_path = os.path.join(root, json_rel)
    html_path = os.path.join(root, args.html)

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    minified = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</script", "<\\/script")

    with open(html_path, "r", encoding="utf-8") as f:
        html = f.read()

    pattern = re.compile(
        rf'(<script\s+type="application/json"\s+id="{re.escape(args.tag_id)}">)(.*?)(</script>)',
        re.DOTALL,
    )
    if not pattern.search(html):
        raise RuntimeError(f'Could not find <script id="{args.tag_id}"> tag in {html_path}')

    new_html = pattern.sub(lambda m: m.group(1) + minified + m.group(3), html, count=1)
    with open(html_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(new_html)

    districts = len(data.get("districts", []))
    lessons = sum(len(c.get("lessons", [])) for c in data.get("chapters", []))
    print(f"Synced {districts} landmarks/districts and {lessons} items cleanly into {args.html}.")


if __name__ == "__main__":
    main()
