---
id: docs.common.icon-motion-lottie-review-page
title: 图标动效 Lottie 本地对比确认页：file:// 加载、内嵌结论与写回分享
summary: 离线 HTML 图标对比/确认页：Lottie JSON 包成 JS 绕开 file:// 跨域、结论内嵌 HTML 作默认值、改动经 marks.js + showDirectoryPicker 写回分享；含点击不播放、区块间距、缓存盖默认等坑。
type: how-to
kind: note
status: active
owner: "@simiely"
tier: normal
topics: [design, automation]
source_type: doc
source: docs/index.md
last_reviewed: 2026-12-21
related: []
---
# 图标动效 Lottie 本地对比确认页：file:// 加载、内嵌结论与写回分享

> 适用环境：Chrome / Edge 桌面（Windows、macOS 表现一致）；Safari / Firefox 可查看播放、不能写回目录。2026-12 用 80 个 Lottie（30 组截图确认 + 50 组推断补充）跑通。
> 左右适配的判定与改法见 [左右适配](图标动效Lottie左右适配.md)。

## 场景

- 把一批图标的原版 / 右侧版做成离线 HTML，发给设计、产品、开发在各自电脑双击打开就能看、能播放、能标注「需要做 / 不需要做」，标注结果还能回传给其他人。

## 做法

### 一、file:// 下加载 Lottie：JSON 包成 JS

- 浏览器在 `file://` 下用 `fetch` / XHR 读本地 `.json` 会被跨域拦截；把每个 JSON 包成 `window.__LOTTIE=window.__LOTTIE||{};window.__LOTTIE[i]={...};`（RTL 用 `window.__RTL`），页面动态 `<script src="lottie/0180.js">` 加载后 `lottie.loadAnimation({animationData: JSON.parse(JSON.stringify(...))})`。
- 交付目录固定：两个 HTML + `lottie/` + `lottie_rtl/` + `marks.js`，全部相对路径、无外网依赖，整个文件夹压缩发送即可。

### 二、结论内嵌进 HTML 本身

- 每条数据带 `nd`（`need` / `noneed`）与 `k`（`full` / `seq` / `part` / `none`），页面 `DEF_NEED` / `DEF_KINDS` 直接读 DATA：即使缺少 `marks.js`、对方浏览器无缓存，打开也是正确结果。
- 下拉只保留「需要做 / 不需要做」；镜像方式徽标点击循环切换；改动只重绘本卡、不重排（刷新后才重排）。

### 三、分享写回：marks.js + showDirectoryPicker

- 分享载体是 `marks.js`（`window.__SAVED__={need:{...},kind:{...}}`）；页面合并顺序：localStorage → `window.__SAVED__` → 内嵌默认。
- 顶部「绑定保存目录（之后自动保存）」用 `showDirectoryPicker({mode:'readwrite'})` 一次授权，之后改动 700ms 防抖写回；写前先读旧 `marks.js` 合并，避免两页互相覆盖。仅 Chrome / Edge 桌面可用（`file://` 属安全上下文），Safari / Firefox 提示换浏览器，不影响查看与播放。
- 默认语义变更时把 localStorage 键升版（如 `b31_need_v1` → `b31_need_v2`），旧缓存自动作废，不会盖住新默认值。

## 坑

- **点卡片不播放**：动画实例按 `RMAP[data-rk]` 索引；若 `data-rk` 挂在 `.t` 上而 `draw()` 从 `.an` 取 key，键为 `undefined`，播放找不到实例。修法：`draw(box, data, rk)` 显式传 key，`data-rk` 留在 `.t`。
- **区块间距不生效**：`.sec:first-child{margin-top:...}` 会命中每个区块（每个 `.sec` 都是其 wrapper 的首元素），把上边距全部覆盖。修法：间距放到外层 `.secwrap{margin-top:120px}` + `.secwrap:first-child{margin-top:10px}`。
- **只改 HTML 别人仍看旧结果**：标注存在本机 localStorage，不随 HTML 走；要么写进 `marks.js`，要么内嵌为 HTML 默认值（见上）。需要从浏览器里应急捞回标注时：`Local Storage/leveldb` 的 `.ldb` 是 Snappy 压缩块，需解析 SSTable 后解压，值前缀 `1` 为 UTF-16LE、其余按 8bit 文本。
- **无头验证帧号恒为 0**：见 [左右适配](图标动效Lottie左右适配.md) 坑④（`--virtual-time-budget` 不推进 rAF，需真实时间 CDP）。

> 落库前按 [DEVELOPMENT](../../DEVELOPMENT.md)「目录架构」的同步规则更新索引；只收真实环境验证过的内容。
