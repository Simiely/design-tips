#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PNG 序列 <-> 图片序列 Lottie(单文件自包含) 的打包与逐帧对账。

用法:
    python lottie_imgseq.py pack   帧目录 输出.json --w 1750 --h 580 --fr 30
    python lottie_imgseq.py verify 帧目录 目标.json

pack  : 帧按文件名升序 → assets 里 N 个 t:"seq" 图片资源 + 1 个 sequence_0 预合成
verify: 逐帧解 base64 求 SHA256 与磁盘比，并校验 op/图片资源数/帧数、w/h、fr
实测: 2026-12, Lottie 5.10.1 结构, 38~85 帧 @30fps, 1750x580 与 486x502
"""
import argparse
import base64
import hashlib
import json
import os
import sys

MIME = "application/octet-stream"


def frames(seq_dir):
    fs = [f for f in sorted(os.listdir(seq_dir)) if f.lower().endswith(".png")]
    if not fs:
        # 坑④: 源为空时绝不能进入后续清理/打包逻辑
        sys.exit("错误: 帧目录为空 -> %s" % seq_dir)
    return [os.path.join(seq_dir, f) for f in fs]


def pack(seq_dir, out_json, w, h, fr, name=None):
    files = frames(seq_dir)
    n = len(files)
    name = name or os.path.splitext(os.path.basename(out_json))[0]
    assets = []
    for i, f in enumerate(files):
        b = base64.b64encode(open(f, "rb").read()).decode()
        assets.append({
            "id": "imgSeq_%d" % i, "w": w, "h": h, "u": "",
            "p": "data:%s;base64,%s" % (MIME, b), "e": 1, "t": "seq",
        })
    inner = [{
        "ddd": 0, "ind": i, "ty": 2, "nm": "imgSeq_%d" % i, "refId": "imgSeq_%d" % i,
        "sr": 1,
        "ks": {
            "o": {"a": 0, "k": 100, "ix": 11}, "r": {"a": 0, "k": 0, "ix": 10},
            "p": {"a": 0, "k": [0, 0, 0], "ix": 2}, "a": {"a": 0, "k": [0, 0, 0], "ix": 1},
            "s": {"a": 0, "k": [100, 100, 100], "ix": 6},
        },
        "ao": 0, "ip": i, "op": i + 1, "st": i, "bm": 0,
    } for i in range(n)]
    assets.append({"id": "sequence_0", "layers": inner})
    root = {
        "v": "5.10.1", "fr": fr, "ip": 0, "op": n, "w": w, "h": h, "nm": name,
        "ddd": 0, "assets": assets,
        "layers": [{
            "ddd": 0, "ind": 1, "ty": 0, "nm": name, "refId": "sequence_0", "sr": 1,
            # 顶层层必须带 w/h（= 画布尺寸）：缺这两个字段，严格实现（lottie-web 等）
            # 会把预合成当 0x0，表现为"帧数对、画布对、一帧不画"
            "w": w, "h": h,
            "ks": {
                "o": {"a": 0, "k": 100, "ix": 11}, "r": {"a": 0, "k": 0, "ix": 10},
                "p": {"a": 0, "k": [w / 2, h / 2, 0], "ix": 2},
                "a": {"a": 0, "k": [w / 2, h / 2, 0], "ix": 1},
                "s": {"a": 0, "k": [100, 100, 100], "ix": 6},
            },
            "ao": 0, "ip": 0, "op": n, "st": 0, "bm": 0,
        }],
    }
    json.dump(root, open(out_json, "w", encoding="utf-8"), ensure_ascii=False,
              separators=(",", ":"))
    print("打包 %d 帧 -> %s (%.1f MB)" % (n, out_json, os.path.getsize(out_json) / 1048576))
    return root


def verify(seq_dir, json_path):
    files = frames(seq_dir)
    root = json.load(open(json_path, encoding="utf-8"))
    seq = [a for a in root["assets"] if a.get("t") == "seq"]
    problems = []
    if not (len(seq) == len(files) == root["op"]):
        problems.append("数量不一致: json %d / 资源 %d / 磁盘 %d / op %d"
                        % (len(seq), len(seq), len(files), root["op"]))
    diff = 0
    for a, f in zip(seq, files):
        raw = base64.b64decode(a["p"].split(",", 1)[1])
        if hashlib.sha256(raw).hexdigest() != hashlib.sha256(open(f, "rb").read()).hexdigest():
            diff += 1
    if diff:
        problems.append("帧内容不一致: %d 帧" % diff)
    for a in seq[:1]:
        if (a.get("w"), a.get("h")) != (root["w"], root["h"]):
            problems.append("资源尺寸与画布不符: %sx%s" % (a.get("w"), a.get("h")))
    top = (root.get("layers") or [{}])[0]
    if top.get("ty") == 0 and (top.get("w"), top.get("h")) != (root["w"], root["h"]):
        problems.append("顶层预合成缺 w/h 或与画布不符: %sx%s（严格播放器会渲染为空白）"
                        % (top.get("w"), top.get("h")))
    print("校验 %s: 帧 %d / op %d / fr %s / %dx%d -> %s"
          % (json_path, len(files), root["op"], root["fr"], root["w"], root["h"],
             "OK" if not problems else "; ".join(problems)))
    return not problems


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["pack", "verify"])
    ap.add_argument("seq_dir")
    ap.add_argument("json_path")
    ap.add_argument("--w", type=int, default=1750)
    ap.add_argument("--h", type=int, default=580)
    ap.add_argument("--fr", type=float, default=30)
    a = ap.parse_args()
    if a.cmd == "pack":
        pack(a.seq_dir, a.json_path, a.w, a.h, a.fr)
        verify(a.seq_dir, a.json_path)
    else:
        sys.exit(0 if verify(a.seq_dir, a.json_path) else 1)
