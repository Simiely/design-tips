---
id: docs.common.image-sequence-lottie
title: 图片序列 Lottie：PNG 帧打包成单文件 JSON 的字段清单与逐帧校验
summary: 逐帧渲染的 PNG 序列 → 自包含 Lottie：assets 放 N 个 t:"seq" 图片资源 + 1 个 sequence_0 预合成，每帧 ip=i/op=i+1；交付前用 SHA256 逐帧对账。
type: how-to
kind: standard
status: active
owner: "@simiely"
tier: normal
topics: [design, automation]
source_type: doc
source: docs/index.md
last_reviewed: 2026-12-17
related: []
---
# 图片序列 Lottie：PNG 帧打包成单文件 JSON 的字段清单与逐帧校验

> 适用环境：Lottie 5.10.1 结构 + Python 3 / Pillow 渲染管线；2026-12 用 30fps、38~85 帧、1750×580 与 486×502 两档车机卡片跑通（对照件为甲方提供的 `晕车.json`，59 帧 / 996×218）。

## 场景

- 动效由程序逐帧渲染成 PNG（粒子、落叶、雨丝这类无法用形状层表达的），要按 Lottie 交付给播放端。
- 要求**单文件自包含**：JSON 里带图，不依赖外链目录，拷走一个文件就能播。
- 需要能证明"JSON 里的第 N 帧 == 磁盘上的第 N 帧"，而不是肉眼看着像。

## 做法

### 结构：N 个图片资源 + 1 个序列预合成

根层只有一个 `ty:0` 预合成层，指向 `sequence_0`；`sequence_0` 里是 N 个逐帧显示的图片层。

```text
layers[0]      ty:0  refId:"sequence_0"  ip:0 op:N
               w/h = 画布宽高（必须写，见坑⑤）  ks.p/a = [w/2, h/2, 0]
assets[0..N-1] 图片资源  id:"imgSeq_i"  t:"seq"  e:1  w/h  u:""  p:"data:application/octet-stream;base64,…"
assets[N]     预合成    id:"sequence_0"  layers:[ N 个 ty:2 ]
   └─ 第 i 层： refId:"imgSeq_i"  ip:i  op:i+1  st:i  sr:1  bm:0
                ks: p=[0,0]  a=[0,0]  s=[100,100]  r=[0]  o=[100]
```

- 帧切换靠 `ip/op` 各占一帧，**不用关键帧**；`op` 左闭右开，总 `op` = 帧数。
- 图片放 `p` 的 data URI、`u` 留空串即可自包含（对照件写 `images/` 也只是占位，实际不读盘）。
- 根 `fr` 是唯一速度字段；根与**顶层层**都要写 `w/h`（整数，等于画布）；`ip:0`。
- 顶层层 `cl`/`sc`/`completed` 可不写：实测加上 `cl`+`sc`+`completed` 反而让 lottie-web 抛错。

### 生成与对账

1. 渲染帧按 `名字_000.png` 三位补零排序，顺序即播放顺序。
2. 打包：逐帧 base64 内嵌，`op` 取帧数。
3. **对账**：对每个 `assets[i].p` 解 base64 求 SHA256，与磁盘同名 PNG 比；同时校验 `op == 图片资源数 == 磁盘帧数`、根与顶层层 `w/h`、`fr`。
4. **实播**：哈希对账只证明"图放对了"，不证明"能播"。用 lottie-web（canvas 渲染器）把容器设成素材原生尺寸，**逐帧**统计 `alpha>8` 的像素数；正常素材应呈现"两头淡、中间重"的曲线，全程为 0 即结构有问题。
4. 一个模式有多套序列（前/后景）时，每套一个 JSON，各自对账；隐藏不用的那套**留盘但不打包**。

脚本：[lottie_imgseq.py](../../scripts/common/lottie_imgseq.py)（打包 + 对账一条命令）。

## 坑

### ① 帧已是卡片坐标，又套了一次世界相机 → 整体放大 1.281 倍

- 症状：序列单独看正常，合成视频里特效放大、右/下边缘被截。
- 根因：管线的"世界坐标层"相机（1.281 倍 + 偏移）被套到了**已经换算到卡片坐标**的 PNG 上。
- 规避：凡输入帧已是目标画布坐标，一律用恒等变换（`s=1, x=0, y=0`），只做叠加不做换算。

### ② 帧尺寸比画布矮（1750×570 vs 1750×580）不能缩放

- 症状：改了尺寸后车与特效错位 10px 量级。
- 根因：拿"填满画布"去缩放，等于同时改了比例与原点。
- 规避：**顶对齐补透明**（`alpha_composite(im, (0, 0))` 到画布），比对墨迹 bbox 上沿确认未位移。

### ③ 覆盖输出 mp4 时被播放器占用 → 文件截断

- 症状：`p.stdin.write` 抛 `OSError: [Errno 22] Invalid argument`，目标文件变小或打不开。
- 根因：目标文件被占用，ffmpeg 起不来，管道断开。
- 规避：先写 `_new.mp4`，校验通过再 `os.replace`；替换失败就提示关播放器，不要原地覆盖。

### ⑤ 顶层预合成层缺 `w`/`h` → 哈希全对、画面全空

- 症状：JSON 能被解析，`op`/`w`/`h`/帧数都对，但严格实现（lottie-web 等）渲染出来一帧都没有；自定义播放器却正常。
- 根因：`ty:0` 预合成层没写 `w`/`h`，严格实现拿不到预合成尺寸，按 0×0 处理。
- 排查手法：逐帧统计不透明像素；再做单项字段二分（一次只加一个字段），实测"仅补顶层 `w/h`"即可恢复，其它字段（`u`、`sc`、`completed`、内联 `layers`、`ks` 形状、资源顺序）单独加都无效。
- 规避：生成时就把顶层层 `w/h` 写成画布尺寸；`verify` 里加断言。

### ④ 批量清理按"超出帧数删除"，源为空时把目标全删

- 症状：换素材后重出，目标帧目录被清空。
- 根因：阈值取源帧数，源目录读失败/为空 → 阈值 0 → 全删。
- 规避：删除前先断言 `源帧数 > 0`，并把"将删除 N 个文件"打进日志；删除动作与渲染分开两步。
