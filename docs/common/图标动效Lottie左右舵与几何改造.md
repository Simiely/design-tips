---
id: docs.common.icon-motion-lottie-rtl-geometry
title: 图标动效 Lottie：左右舵与几何批量改造（柱高、斜线、动效方向）
summary: 已交付 Lottie 图标 JSON 的脚本化再加工：以 PDF 矢量为基准换算 comp 坐标，柱体只拉长中间段保圆角、同步补偿预合成裁剪框，按右舵 PDF 重建而非镜像，trim 方向关键帧从下往上，右舵独立命名 RTL-<原名>.json。
type: how-to
kind: standard
status: active
owner: "@simiely"
tier: normal
topics: [design, automation]
source_type: doc
source: docs/index.md
last_reviewed: 2026-12-29
related:
  - docs.common.icon-motion-lottie:see-also
  - docs.common.icon-motion-lottie-canvas-speed:see-also
  - docs.common.icon-motion-lottie-delivery:see-also
  - docs.common.icon-motion-lottie-verify:see-also
---
# 图标动效 Lottie：左右舵与几何批量改造（柱高、斜线、动效方向）

> 适用环境：已有 Lottie JSON（形状层 + 预合成 + matte 镂空 + trim path），用 Node 脚本批量改写；2026-12 对一批车机系统动态图标（5 柱体 + 斜线/镂空、扫入动效）跑通。
> 制作链路见 [图标动效 Lottie 制作](图标动效Lottie制作.md)；交付约定见 [交付规范](图标动效Lottie交付规范.md)；像素级验收见 [像素级验收](图标动效Lottie验收.md)。

## 场景

- 设计稿校正后，已交付的 Lottie 图标要**批量**对齐新几何（例：5 根柱体高度、斜线端点与线宽按设计稿 PDF 统一），且**两端圆角形状不能变**。
- 同一图标要出**左右舵**两套：常规（左舵）与「海外」（右舵）各自独立 JSON，右舵命名 `RTL-<左舵原文件名>.json`。
- 动效方向要改（例：按摩/信号柱从**下往上**依次扫入），且首帧必须完整显示、不能先消失。
- 手工拖点不可行（几十个文件 × 多层嵌套预合成），需要每一步可批量校验。

## 做法

### 一、先定唯一真源：PDF 矢量基准 + canvas↔comp 映射

- 全部目标值取自设计稿 PDF 在画布坐标系（例 74×74）的矢量：斜线起止点、可见线宽 **4.0**、镂空带宽 **8.0**、各柱中心 x / 柱顶 / 柱底、柱半宽 `3.3034`、平顶半宽 `1.1763`、圆角段长。不靠目测像素。
- 由根层 `ks.s/p/a` 建立双向映射，再递归累加**层自身 `(p−a)` + 父链 + 组内 `tr` 链 + 所属预合成在 wrapper 层的偏移**：

```js
const S = root.ks.s.k[0] / 100;
const canvasToComp = c => [A[0] + (c[0] - P[0]) / S, A[1] + (c[1] - P[1]) / S];
const compToCanvas = c => [P[0] + (c[0] - A[0]) * S, P[1] + (c[1] - A[1]) * S];
```

- 路径顶点写入统一 `r3(x) = Math.round(x * 1000) / 1000`；写回前把绝对坐标型顶点转成相对 `a`/`p`，避免格式与尾数误差。

### 二、改柱高：只拉伸中间直段，圆角段整体跟随

```js
const h2 = Hc / S / 2;                 // 目标半高（comp 空间）
const oldH2 = Math.max(...v.map(p => Math.abs(p[1])));
const corner = 2;
const newV = v.map(p => {
  const ay = Math.abs(p[1]);
  const ny = Math.abs(ay - oldH2) < 0.01
    ? (p[1] < 0 ? -h2 : h2)                 // 端点移到新半高
    : (p[1] < 0 ? -(h2 - corner) : (h2 - corner)); // 圆角控制点与端点保持 corner 距离
  return [r3(p[0]), r3(ny + dy)];           // dy 把中心对齐到 (top+bottom)/2
});
```

- 端点与圆角贝塞尔控制点只做**整段平移**（端点到 ±h2、控制点到 ±(h2−corner)），切线/圆角形状 1:1 保留，只有中间直段变长。
- **预合成裁剪补偿（嵌套预合成内必做）**：先把新路径换算到预合成坐标求 `minY/maxY`：
  - `minY < 0.05` → `shift = 0.2 − minY`，把内容层 / 预合成引用层 / `td=1` 蒙版层的 `ks.p.y` 同步平移 `shift`（互相抵消，视觉位置不变）；
  - `ceil(maxY + shift + 0.5) > hBox` → 同步抬高 `compLayer.h / masked.h / pre.h`，否则拉长后的柱体被旧裁剪框切掉（只增不缩）。

### 三、斜线与镂空：按 PDF 1:1 重写

- 可见斜线组与各预合成内的 matte 层（`td=1`）分别按**各自局部偏移**把 canvas 目标端点换算到局部坐标写回 `sh.ks.k.v`；描边宽写 `st.w = widthCanvas / S`（可见 4.0、镂空 8.0）。
- 镂空线若嵌在多层预合成里，偏移要逐层累加：`innerTr.p + (outerTr.p − outerTr.a) + matte.ks.p + compLayer.ks.p`，漏一层就整体错位。

### 四、右舵（RTL）：按坐标重算，不简单镜像

- 右舵不是左舵水平翻转：数字/柱序/斜线对称关系都变，**镜像只用于对照验收**。按右舵 PDF 重新生成：
  - 5 根柱各生成闭合 12 段路径：`FLAT` 平顶 + 对称圆角贝塞尔段 + 中间直段 `H − 3.5588×2`；经 `barCenterCanvas()` 累加 inner/outer/layer/masked/comp 五级平移后 `compToCanvas` 换算回局部坐标再 `/S`；控制柄按切线方向 `c1−p`、`c2−p` 存相对 handle。
  - 可见斜线 + matte 线按右舵 PDF 端点与局部偏移重写。
- 交付结构：常规（左舵）与「海外」（右舵）两个文件夹；右舵独立文件命名 `RTL-<左舵原文件名>.json`。
- 常见做法是先保留一份 `windows.__RTL` / `window.__LOTTIE` 内嵌预览数据：脚本改独立 JSON 时，用括号匹配定位内嵌 JSON 结束位置同步替换，不要用正则跨层误伤。

### 五、动效方向：trim path 关键帧（从下往上 + 首帧可见）

```js
// 从下往上扫入；首帧 start 取 3~6 而非 0/100，避免首帧整段消失
const K1S = [[0, 6], [18, 95]];  const K1E = [[0, 90], [18, 95]];
const K2S = [[2, 3], [26, 4], [40, 6]];  const K2E = [[2, 3], [26, 95], [40, 90]];
```

- 只改 `ty:"tm"` 的 `s/e` 关键帧时间 `t` 与 `s[0]`；改前断言目标图层数量（如 `1-` 层 3 个、`2-` 层 3 个、每组恰 1 个 `tm`），数量不符直接抛错，防静默改错文件。
- 同步补丁到：左舵 JSON、`RTL-*` JSON、内嵌预览 HTML 数据块；差异与预览逐帧核对。

### 六、校验探针（每步批量跑）

| 探针 | 查什么 |
|---|---|
| 数值 diff（改前/改后） | 变化只落在目标柱体/斜线，精度以 0.001 容差对齐 |
| 几何不变量 | 静止帧柱顶/柱底/中心/画布宽高等于 PDF 基准；圆角段顶点与控制柄未被改形 |
| 裁剪/域检查 | 各层包围盒不超出预合成裁剪框（验证 `h` 补偿生效） |
| 颜色 diff | 配色无漂移 |
| 预览逐帧截图 | 动态方向（从下往上）、首帧完整、上下过冲幅度与确认过的参考一致；包围盒量测 |

批量顺序：先 1 个文件跑通全部探针 → 批量 → 全量复跑探针 + 截图 → 再交付。

## 坑

1. **只改路径 `p.y`，忘了 matte/预合成**：柱体长高后超出旧预合成裁剪框被切，或 `td=1` 蒙版层没同步 shift 导致镂空整体偏移。改路径时必须同时算预合成 `minY/maxY` 并补偿 `ks.p.y` 与 `h`。
2. **绝对/相对顶点混写**：Lottie 路径顶点可能是绝对坐标或相对 `a`/`p` 形式，直接改 `v` 会把整条路径甩飞；统一转相对后再写回。
3. **把左舵镜像当右舵**：透视/柱序/斜线关系全错；必须用右舵 PDF 基准重算，镜像只做验收对照。
4. **浮点数尾数不统一**：每次写入不统一 `r3()` 四舍五入，后续 diff 误报、跨工具显示抖动；所有输出坐标统一 3 位小数。
5. **trim 首帧从 0/100 起**：首帧元素消失或扫入方向反了；按确认过的参考写非零起始（3/4/6），并用逐帧截图核对方向与过冲。
6. **只改独立 JSON 不改内嵌数据**：预览页仍显示旧动效，误以为补丁没生效；JSON 与内嵌脚本块必须同一脚本一起改并计数断言。
7. **靠猜坐标/手工拖点**：没有 PDF 矢量基准时退化按参考图测点，精度与可复现性都会下降；PDF 基准表（柱顶/底、斜线端点、线宽、圆角）应写成常量集中维护，换批图标只换基准表。

## 相关

- 制作：[图标动效 Lottie 制作](图标动效Lottie制作.md)
- 画布与速度：[图标动效 Lottie：画布与速度](图标动效Lottie画布与速度.md)
- 交付规范：[图标动效 Lottie 交付规范](图标动效Lottie交付规范.md)
- 验收：[图标动效 Lottie：像素级验收](图标动效Lottie验收.md)
