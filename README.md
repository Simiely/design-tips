# design-tips — 平面设计软件实战技巧库

平面设计软件（Figma / Illustrator / After Effects / …）实操技巧速查，**按软件分区**。
内容经官方文档核实 + 实际验证，每篇含 **场景 → 做法 → 坑**。只收验证过的内容。

## 入口

- [docs/index.md](docs/index.md) — 人工导航（全量页面见 [生成索引](docs/_generated/index.md)）
- [AGENTS.md](AGENTS.md) — AI / 维护者入口：软件路由、关键坑、命令
- [DEVELOPMENT.md](DEVELOPMENT.md) — 目录架构、增长协议与关键问题记录
- [CHANGELOG.md](CHANGELOG.md) — 版本历史

## 软件索引

### 跨软件通用（8 篇）→ docs/common/

| # | 主题 | 一句话 |
|---|---|---|
| 1 | [动图 WebP 无缝循环重制](docs/common/动图WebP无缝循环.md) | "填满即重置"的动图 → 数学上无缝的循环：探针反推环径/描边/配色，SDF 重画，接缝量化验收（1.01× 普通帧步长） |
| 2 | [图标动效 Lottie 制作](docs/common/图标动效Lottie制作.md) | 图标 SVG → 调帧 HTML 基准页 → Lottie JSON：按部件拆分、预合成单 Alpha 蒙版、保持帧防漂移，逐帧 1:1 验收 |
| 3 | [图标动效 Lottie：画布与速度](docs/common/图标动效Lottie画布与速度.md) | 图标集共用方形画布（边长 = 图标中心到动画最远外伸 ×2）各自居中；速度只写在根 `fr`，子合成 `fr` 不参与，op 左闭右开 |
| 4 | [图标动效 Lottie：像素级验收](docs/common/图标动效Lottie验收.md) | 无头渲染求墨迹包围盒做 4 倍测量；36 帧网格逐像素比对“交付文件 = 页面播放”；先验墨迹数量再谈 0 差异 |
| 5 | [图标动效 Lottie：交付规范](docs/common/图标动效Lottie交付规范.md) | 空对象统一变换、蒙版与被裁层同变换；可移植性白名单；命名与版本、配色深拷贝；预览页与交付目录规则 |
| 6 | [图片序列 Lottie 打包](docs/common/图片序列Lottie打包.md) | 逐帧 PNG → 单文件 Lottie：N 个 `t:"seq"` 图片资源 + `sequence_0` 预合成，每帧 ip/op 各占一帧；SHA256 逐帧对账，含坐标重复变换等 4 坑 |
| 7 | [图标动效 Lottie：左右舵与几何批量改造](docs/common/图标动效Lottie左右舵与几何改造.md) | 已有 JSON 脚本化再加工：PDF 基准 + comp 坐标换算；柱体只拉长中间段保圆角、补偿预合成裁剪框；右舵按坐标重建而非镜像，命名 `RTL-<原名>.json`；trim 方向关键帧从下往上、首帧可见 |
| 8 | [视频叠加层无缝循环](docs/common/视频叠加层无缝循环.md) | 循环视频上叠程序化雨层：叠加层写成 `t mod T` 纯函数、预览用 rVFC `mediaTime` 驱动、导出逐帧同帧号；循环自检首尾逐像素差 0、接缝步进 ×1.01 |

### Figma（4 篇）→ docs/figma/

| # | 主题 | 一句话 |
|---|---|---|
| 1 | [编辑模式：文字链接导航](docs/figma/编辑模式文字链接导航.md) | 给文字加链接指向"本文件画板/页面"，编辑模式下点击直接跳，不用进原型 |
| 2 | [编辑模式：快速定位](docs/figma/编辑模式快速定位.md) | `Ctrl+/` 输名字跳 / 左栏点击跳 / Section 做目录 / `Shift+2` 缩放定位 |
| 3 | [评论排布](docs/figma/评论排布技巧.md) | 评论贴太近会自动叠成"簇"，无关闭开关，错位摆放拉开间距即可分散 |
| 4 | [导航速查](docs/figma/导航速查.md) | 导航/跳转完整汇总 |

### Illustrator（2 篇）→ docs/illustrator/

| # | 主题 | 一句话 |
|---|---|---|
| 1 | [SVG 还原为带分层的 AI](docs/illustrator/svg还原分层AI.md) | 扁平 SVG + 同名 PDF → 可编辑带图层 .ai：pattern 失真修复 / 位图抽取 / 光效按类型处理 / 无头转换 + 画布收边 + 像素级验证 |
| 2 | [无头脚本自动化速查](docs/illustrator/无头脚本自动化速查.md) | 一条命令让 Illustrator 跑 JSX 脚本、零弹窗零点击：同盘暂存规则 / 安全警告开关 / 三条启动通道 / 排错速查 |

### After Effects（1 篇）→ docs/after-effects/

| # | 主题 | 一句话 |
|---|---|---|
| 1 | [Figma SVG 导入 AE 分层](docs/after-effects/SVG导入AE分层.md) | 20 帧 5120×1600 SVG → 语义分层、透明边裁切、居中锚点、文本层还原；像素 diff + 墨量比验收 |

## 脚本 scripts/<软件>/

- `scripts/common/`：跨软件通用 —— 动图 WebP 探针 / 无缝循环重制 / 接缝验收
  `loop_webp.py`（单文件三子命令，依赖仅 Pillow + NumPy）。说明见
  [scripts/common/README.md](scripts/common/README.md)。
- `scripts/illustrator/`：分层 SVG 构建器（通用版 `build_layered.py` 自动识别 pattern/filter/mask/混合模式 +
  命令感知 path 解析 + 按区域分组；`build_layered_svg.py` 为首份稿的手写参考实现）+ 光效透明底渲染
  `render_glow.py` + AI 无头转换 JSX + 图层结构核验 JSX。逐脚本说明见
  [scripts/illustrator/README.md](scripts/illustrator/README.md)。

## 维护规则

写新条目或改动结构前，先读 [DEVELOPMENT.md](DEVELOPMENT.md)「目录架构」的同步规则与 [AGENTS.md](AGENTS.md) 的核心约束；规则只在那里维护，本页不重复。

## 校验

```bash
python -m pip install -r requirements.txt
python tools/repo-kit/check_repo.py --root .
python tools/repo-kit/generate.py --root . --check
pwsh tools/update-repo-kit.ps1 -Check
```
