#!/usr/bin/env python3
"""
feishu-docx-write.py — 向飞书 docx 写入 Markdown 内容

用法:
    python3 feishu-docx-write.py <wiki_url_or_doc_id> < content.md
    python3 feishu-docx-write.py --clear <wiki_url_or_doc_id> -f content.md

支持的 Markdown 元素:
    # H1 / ## H2 / ### H3 → heading1/2/3
    - item / * item        → bullet
    1. item                → ordered
    普通行                  → text
    空行                    → 忽略

Feishu block_type: 2=text, 3=h1, 4=h2, 5=h3, 12=bullet, 13=ordered
"""

import argparse, json, re, subprocess, sys


def lark(method, path, data=None):
    cmd = ["lark-cli", "api", method, path]
    if data:
        cmd += ["--data", json.dumps(data, ensure_ascii=False)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout or r.stderr).strip()
    try:
        return json.loads(out)
    except json.JSONDecodeError:
        return {"code": -1, "msg": out[:300]}


def resolve_doc_id(target: str) -> str:
    """wiki URL → obj_token (docx doc_id)。已是 doc_id 则直接返回。"""
    m = re.search(r"/wiki/([A-Za-z0-9]+)", target)
    if not m:
        return target  # already a doc_id
    node_token = m.group(1)
    r = lark("GET", f"/open-apis/wiki/v2/nodes",
             None)  # try direct node API first
    # Use the spaces/my_library node list with token filter
    r = lark("GET",
             f"/open-apis/wiki/v2/spaces/7543647221007482899/nodes/{node_token}",
             None)
    obj = r.get("data", {}).get("node", {}).get("obj_token")
    if obj:
        return obj
    # fallback: search my_library root listing
    r = lark("GET", "/open-apis/wiki/v2/spaces/my_library/nodes", None)
    for item in r.get("data", {}).get("items", []):
        if item.get("node_token") == node_token:
            return item["obj_token"]
    raise ValueError(f"Cannot resolve wiki node: {node_token}")


def tr(text):
    return {"text_run": {"content": text, "text_element_style": {
        "bold": False, "italic": False, "strikethrough": False,
        "underline": False, "inline_code": False}}}


def heading(level, text):
    bt = {1: 3, 2: 4, 3: 5}[level]
    return {"block_type": bt, f"heading{level}": {"elements": [tr(text)], "style": {}}}


def para(text):
    return {"block_type": 2, "text": {"elements": [tr(text)], "style": {}}}


def bullet(text):
    return {"block_type": 12, "bullet": {"elements": [tr(text)], "style": {}}}


def ordered(text):
    return {"block_type": 13, "ordered": {"elements": [tr(text)], "style": {}}}


def parse_md(md: str) -> list:
    blocks = []
    for line in md.splitlines():
        line = line.rstrip()
        if not line.strip():
            continue
        if line.startswith("### "):
            blocks.append(heading(3, line[4:].strip()))
        elif line.startswith("## "):
            blocks.append(heading(2, line[3:].strip()))
        elif line.startswith("# "):
            blocks.append(heading(1, line[2:].strip()))
        elif re.match(r"^[-*] ", line):
            blocks.append(bullet(line[2:].strip()))
        elif re.match(r"^\d+\. ", line):
            blocks.append(ordered(re.sub(r"^\d+\. ", "", line).strip()))
        else:
            blocks.append(para(line))
    return blocks


def children_count(doc_id):
    r = lark("GET",
             f"/open-apis/docx/v1/documents/{doc_id}/blocks/{doc_id}/children",
             None)
    return len(r.get("data", {}).get("items", []))


def clear_doc(doc_id):
    r = lark("GET", f"/open-apis/docx/v1/documents/{doc_id}/blocks", None)
    n = len(r.get("data", {}).get("items", []))
    if n <= 1:
        return
    lark("DELETE",
         f"/open-apis/docx/v1/documents/{doc_id}/blocks/{doc_id}/children",
         {"start_index": 1, "end_index": n})
    print(f"cleared {n-1} blocks", file=sys.stderr)


def write_blocks(doc_id, blocks, start_index=1):
    total = 0
    for i in range(0, len(blocks), 50):
        chunk = blocks[i:i+50]
        r = lark("POST",
                 f"/open-apis/docx/v1/documents/{doc_id}/blocks/{doc_id}/children",
                 {"children": chunk, "index": start_index + i})
        if r.get("code", -1) != 0:
            print(f"ERROR: {r.get('msg', r)}", file=sys.stderr)
            sys.exit(1)
        cnt = len(r.get("data", {}).get("children", []))
        total += cnt
        print(f"  batch {i//50+1}: {cnt} blocks", file=sys.stderr)
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="wiki URL or docx doc_id")
    ap.add_argument("--clear", action="store_true", help="clear before writing")
    ap.add_argument("-f", "--file", help="input file (default: stdin)")
    args = ap.parse_args()

    doc_id = resolve_doc_id(args.target)
    print(f"doc_id: {doc_id}", file=sys.stderr)

    src = open(args.file) if args.file else sys.stdin
    blocks = parse_md(src.read())
    print(f"parsed {len(blocks)} blocks", file=sys.stderr)

    if args.clear:
        clear_doc(doc_id)
        idx = 1
    else:
        idx = children_count(doc_id)

    total = write_blocks(doc_id, blocks, idx)
    print(f"done: {total} blocks → {doc_id}")


if __name__ == "__main__":
    main()
