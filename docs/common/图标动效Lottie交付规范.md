---
id: docs.common.icon-motion-lottie-delivery
title: 图标动效 Lottie 交付规范：图层结构、白名单、命名与配色
summary: 一批 Lottie 图标交付客户端前的工程约定：空对象统一变换、蒙版与被裁层同变换、可移植性白名单、文件命名与版本、配色深拷贝、预览页与交付目录规则。
type: how-to
kind: standard
status: active
owner: "@simiely"
tier: normal
topics: [design, automation]
source_type: doc
source: docs/index.md
last_reviewed: 2026-12-11
related:
  - docs.common.icon-motion-lottie:see-also
  - docs.common.icon-motion-lottie-canvas-speed:see-also
  - docs.common.icon-motion-lottie-verify:see-also
---
# 图标动效 Lottie 交付规范：图层结构、白名单、命名与配色

> 适用环境：Lottie Web / iOS / Android / Skottie 多端播放；2026-12 用 125×125、fr=29 的车机图标（后雨刮 / 后雨刮洗涤，白黑两版）跑通。
> 制作链路见 [图标动效 Lottie 制作](图标动效Lottie制作.md)；画布与速度见 [画布与速度](图标动效Lottie画布与速度.md)；像素级验收见 [像素级验收](图标动效Lottie验收.md)。

## 场景

- 一批图标 Lottie 要交付客户端 / 前端，图层怎么搭、用什么元素、怎么命名才不出歧义，需要落成可复用的工程约定。
- 同一批图标要出多套配色、多份历史版本，交付目录里混进调试页会让客户看到与文件不符的效果。
- 用 Python 生成预览页、在浏览器里核对效果时，前端布局与生成方式各有固定坑。

## 做法

### 一、图层结构：一个空对象统一变换

- 后雨刮 9 层：车窗框 / 雨刮片（旋转）/ 轴点 / 雨滴×5（依次出现 t=11/13/15/25/27）/ `控制` 空对象。8 个子层全部挂在空对象下——**缩放或平移只改空对象一层**，避免父子双重变换。
- 后雨刮洗涤 6 层：车窗框 / 雨刮器 / 玻璃裁切（`td=1`）+ 竖线组（`tt=1`）/ 顶部裁切（`td=1`）+ 环线组（`tt=1`）。
- 两个 alpha 蒙版（`tt=1`）分别裁竖线与环线；**蒙版层与被裁层必须同一套变换**，否则裁切边界相对内容漂移。

### 二、可移植性白名单

- 只用：形状层 / 预合成 / 空对象 / 路径 `sh` / 填充 `fl` / 描边 `st` / 组 `gr` / alpha 蒙版 `tt=1`。
- 禁用：文本层、表达式、位图、渐变、特效。**文字由 UI 层自己叠，不进 Lottie**——否则跨端字体与排版不可控。

### 三、命名与版本

- 文件名：`图标名_颜色_YYYYMMDD.json`。
- 定稿后另存带日期的副本，**工作文件保持原名**（预览页读取工作文件），历史版本不被覆盖。

### 四、配色

- 黑版填充 `#1A1A1B`（k = 0.102, 0.102, 0.1059）；白版由黑版**深拷贝改色**，填充与描边一律 `#FFFFFF`（1,1,1,1），结构与时间轴零改动。
- 蒙版层颜色不影响裁切（alpha 蒙版只看透明度），但保持不透明，避免个别渲染器按颜色合成。

### 五、预览页与交付目录

- 预览页必须用文件自带的 `fr` 原生播放（`goToAndPlay(0)`），不自建时间轴——自建时间轴会与文件速度脱节（本例差 2.5 倍，见 [画布与速度](图标动效Lottie画布与速度.md)）。
- 交付目录**不放带调试面板的页面**，防止客户打开后看到与文件不符的速度与参数。

## 坑

- **预览页卡片被压扁 / 图标文字溢出**：`.row{display:flex}` 不加 `flex-wrap`，卡片默认 `flex-shrink:1`，窗口一窄（含浏览器放大）就被压扁。修法：`flex:0 0 260px` + `flex-wrap:wrap` + 断点。
- **`body{justify-content:center}` 顶部被裁且滚不上去**：内容高于视口时垂直居中会把顶部截掉、无法回滚。修法：外层容器用 `margin:auto`，内容超高时自动退化为顶部对齐。
- **Python 生成页面留裸变量名**：`模板 % ("__A__","__B__")` 之后再用 `str.replace('"__A__"', …)` 填值——占位符在格式化时已带上引号语义，`replace` 匹配不到，浏览器报 ReferenceError。修法：生成 JS 用字符串拼接，不走占位符。

> 落库前按 [DEVELOPMENT](../../DEVELOPMENT.md)「目录架构」的同步规则更新索引；只收真实环境验证过的内容。
