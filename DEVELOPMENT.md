# DEVELOPMENT.md — 目录架构与关键问题记录

本仓库是平面设计软件的实战技巧库：只收录真实环境验证过的做法，按软件分区，文档与配套脚本同仓。

## 项目概览

- 目标读者：需要查"这个界面/脚本到底怎么做"的自己与 AI 助手
- 解决什么问题：软件界面与旧教程差异大、踩过的坑容易忘；把验证结论固化成可检索的短页
- 不做什么：不做通用设计教程、不收录未验证操作、不写第二份软件官方文档

## 目录架构

```text
design-tips/
├── README.md            # 门面：软件索引（人）
├── AGENTS.md            # 生成：AI/维护者入口（路由 + 核心约束 + @rules）
├── DEVELOPMENT.md       # 本文件：架构、增长协议、关键问题
├── CHANGELOG.md         # 版本记录
├── docs/
│   ├── index.md         # 人工导航
│   ├── _template.md     # 新条目模板（frontmatter + 场景/做法/坑）
│   ├── _generated/      # 生成：索引、反链、踩坑索引，勿手改
│   ├── figma/           # 按软件分区
│   ├── illustrator/
│   └── after-effects/
├── rules/               # AI 细则：figma.md / illustrator.md / after-effects.md（从 AGENTS 拆出）
├── scripts/<软件>/      # 与文档配套的工具脚本
├── schema/              # taxonomy / frontmatter 契约 / sources / kit.lock
└── tools/repo-kit/      # 校验与生成器（由 update-repo-kit.ps1 安装）
```

**增长协议**

- 目录即命名空间：新条目放 `docs/<软件>/`，跨软件通用放 `docs/common/`（出现内容再建）。
- 单软件 `docs/<软件>/` ≤12 篇平铺；超出后按主题域开二级目录（如 `docs/illustrator/自动化/`）并补该目录 `索引.md`。
- 新增条目同步三处：`README.md` 软件表、`docs/index.md`、`AGENTS.md` 路由（`rules/` 里的 FAQ 同步）。
- 坑位策略：用文档内「坑」段 + `rules/<软件>.md` 总表，**不建独立 `kind: pitfall` 页**；
  因此 `docs/_generated/pitfalls.md` 当前为空表（生成器固定产出 5 件，保留即可）；
  当某软件坑位 ≥10 条且需要单独检索时再拆页。
- 知识流：单仓库的坑写在对应文档「坑」段或本文件；跨项目复用的，收尾时提炼到 knowledge-base 用户库。

## 关键问题与方案
### 问题：Lottie 展示页进度条拖动卡顿（2026-12-23）

**TL;DR**：`pointermove` 直接 seek + 中间动态用 SVG 每帧写 DOM + 进度条改 `left/width`，三件事叠在一起必掉帧；改 Canvas + rAF 合并 + `transform` + 按变化更新 DOM。

- 问题：三段式展示页播放、拖动进度条时中间动态与滑块明显滞后
- 根因：每次 `pointermove` 都触发 `goToAndStop`；中间动态用 SVG 逐帧改节点；进度条写 `left/width` 触发布局；读数、`aria-*` 每帧重写
- 解决：中间动态改 Canvas；`pointermove` 只记 `clientX`，用 rAF 合并后再 seek；进度条用 CSS 变量 `scaleX / translate3d`；只在帧号或阶段变化时更新文字与属性；按整数帧绘制、同帧不重复
- 预防：验收拖拽看连续帧号序列与 long task，不只看最终停在第几帧；详见 `docs/common/图标动效Lottie展示页.md`

### 问题：把末帧索引 40 当成「40 帧」（2026-12-23）

**TL;DR**：源 JSON 是 61 帧（0–60）；裁掉 20 个重复静止帧后是 41 帧（0–40），`/ 40` 只是末帧索引；最大关键帧 `t` 也会被同值关键帧带偏到 58/59。

- 问题：18 个图标页面统一显示末帧 40 / 总数 40，被误读为「每个 JSON 只有 40 帧」
- 根因：直接读 JSON 的 `ip=0, op=61, fr=60` 应为 61 帧；逐帧像素证明第 41–60 帧与第 40 帧完全一致，展示页把 `op` 裁到 41；文案没区分「末帧索引」与「帧数」
- 解决：正文与无障碍文案写「第 N 帧，共 41 帧」；裁剪依据写入脚本注释；源 JSON 保留 `op=61`，只裁页面内嵌数据
- 预防：末帧以逐帧像素差异为准，不信关键帧最大值；同时校验「裁剪末帧 = 源 `op-1` 帧」；详见 `docs/common/图标动效Lottie展示页.md`

### 问题：Lottie 图片序列在严格播放器里全空（2026-12-18）

**TL;DR**：顶层预合成层缺 `w`/`h`，lottie-web 按 0×0 渲染；补上即恢复。

- 问题：24 个交付 JSON 在自家播放器正常，在 lottie-web 里 60/60 帧全 0 像素
- 根因：`ty:0` 层未写 `w`/`h`（参考件写了，值等于画布）
- 解决：顶层层补 `w`/`h` = 画布尺寸；生成脚本与 `lottie_imgseq.py` 同步加断言
- 预防：交付前做"实播抽帧"，只做哈希对账会漏掉这类问题

### 问题：程序化 PNG 序列合成后整体放大 1.281 倍（2026-12-17）

**TL;DR**：已经换算到卡片坐标的帧，绝不能再套世界坐标相机。

- 问题：序列单看正常，合成的视频里特效偏大、右下被截
- 根因：世界层相机（1.281 倍 + 偏移）叠加到了已是目标画布坐标的 PNG 上
- 解决：输入帧即目标坐标时用恒等变换（`s=1, x=0, y=0`），只叠加不换算
- 预防：渲染前打印每层使用的相机与最终 bbox，与源帧 bbox 对比

### 问题：批量重出时脚本把目标帧目录清空（2026-12-17）

**TL;DR**：按"超出源帧数即删除"清理，源目录读空会把阈值变成 0。

- 问题：替换素材后重跑，输出的序列帧被删光
- 根因：清理阈值取源帧数，源目录为空/路径失效时阈值 = 0
- 解决：删除前断言源帧数 > 0，并先打印"将删除 N 个"；删除与渲染分两步
- 预防：误删先查回收站 `$Recycle.Bin\$R*`，源帧通常可整体取回

### 问题：Figma 编辑模式点文字不跳转（2026-08）

**TL;DR**：正确姿势是「Add links to text」，且必须先退出文字编辑态。

- 问题：给导航文字加链接后点击无反应
- 根因：仍在文字编辑态 / 链接没生效（无下划线）/ 按着 Ctrl
- 解决：双击选中字 → `Create link` → 粘贴画板链接 → 回车，退出编辑态再点
- 预防：认图标（回形针/链条）不认位置；详见 `docs/figma/编辑模式文字链接导航.md`

### 问题：AI 无头脚本永不开始，卡在 "File not found"（2026-10-30）

**TL;DR**：脚本必须与 Illustrator 同盘；跨盘触发模态阻塞。

- 问题：`-r script.jsx` 启动后日志一直没有 `done`
- 根因：跨盘路径触发模态 "File not found"，主线程被阻塞
- 解决：启动前把脚本暂存到 `%SystemDrive%\ai\jobs\`，同盘后再启动
- 预防：判据只看日志有无 `done`；该弹窗是噪音，不代表脚本失败

### 问题：SVG 顶层命名组加 `clip-path` → AI 导入后组名为空（2026-11-02）

**TL;DR**：收边不能写在 SVG 里，必须放到 JSX 用 `GroupItem.clipped`。

- 问题：按组名配对的图层全部 `moved:0`，命名层被当空壳删光
- 根因：AI 2026 导入带 `clip-path` 的顶层命名组后 `GroupItem.name` 丢失
- 解决：SVG 侧只留 id，画布收边在 `convert-to-ai.jsx` 中用裁剪组实现
- 预防：无头环境不用 `executeMenuCommand("Clipping Mask")`（必报 BKey 错）

### 问题：光效在 AI 里变白/丢失（2026-11-11）

**TL;DR**：模糊、投影、混合模式、实心遮罩要分别处理，不能统一替换成 PDF 位图。

- 问题：发光变死白亮斑、图标本体消失、光晕被洗淡
- 根因：`mix-blend-mode` 不在 SVG 导入范围内；投影位图只含阴影；PDF 的 blur 偏白
- 解决：模糊用浏览器渲染透明底图、投影叠回矢量主体、混合模式按组名补设、实心 mask 转 clipPath
- 预防：见 `docs/illustrator/svg还原分层AI.md` 结论先行 6/7 与坑⑬~⑰

### 问题：AE 脚本批量导入 SVG 失败，UI 却能导入（2026-11-24）

**TL;DR**：AE 2026 的 SVG 导入选项不等于脚本接口；脚本对 SVG 设置 `importAs = FOOTAGE/COMP` 会抛错，默认 `importFile` 返回 `null`。

- 问题：想用 ExtendScript 把 20 帧 SVG 按合成导入 AE，全部失败
- 根因：SVG 导入器在脚本接口下不支持 UI 的 footage/合成选项；`importAs` 赋值即抛错
- 解决：改用浏览器隔离渲染透明 PNG，再按语义分层组装
- 预防：先做导入探针再定路线；详见 `docs/after-effects/SVG导入AE分层.md` 坑①

## 历史沿革

- 2026-08：创建时定位「Figma 导航跳转技巧」；08-25 扩展为「Figma 使用技巧速查」。
- 2026-10-30：改造为多软件库 `design-tips`，docs 按软件分区，首个 Illustrator 主题入库。
- 2026-11-12：接入 repo-kit `knowledge` profile，统一页面契约与生成索引，AGENTS 拆出 `rules/`。
- 2026-11-24：新增 After Effects 分区与首个 AE 条目；CI 去掉 PR path 过滤，避免 required check 被跳过。
- 2026-12-08：升级 repo-kit 2.10.0 / 规范 3.0.0，重建生成物并回填盘点表。
- 2026-12-23：新增跨软件通用第 7 篇《图标动效 Lottie 展示页》，记录三段式评审页、帧数口径与拖动性能优化。

## 官方参考源

- Figma Add links to text：https://help.figma.com/hc/en-us/articles/360045942953
- Figma Move or edit comments：https://help.figma.com/hc/en-us/articles/360041547853
- Adobe Install and run scripts：https://helpx.adobe.com/in/illustrator/desktop/automate-visualize-data/automate-actions/install-and-run-scripts.html
- Adobe Import SVG files（After Effects）：https://helpx.adobe.com/after-effects/desktop/import-files/import-svg-files/import-svg-files.html
- After Effects Scripting Guide：https://ae-scripting.docsforadobe.dev/

## TODO

- Figma：原型连线跳转 / 板内 Overlay / Scroll To 验证后补录，并按同步规则更新索引。
- Illustrator：导出预设 / 脚本面板 / 颜色管理等主题验证后补录。
- After Effects：原生 SVG 合成导入（UI 路线）的批量还原度待验证；验证前页面标「暂未验证」。
- 收尾时把跨项目通用的坑（无头脚本、SVG→AI 分层）提炼到 knowledge-base 用户库。
