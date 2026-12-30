# CHANGELOG.md

所有值得记录的变化都列在这里。

## [0.16.0] - 2026-12-30

### 新增（跨软件通用第 8 篇）
- `docs/common/视频叠加层无缝循环.md` —— 循环视频上叠程序化图层（雨丝 / 粒子）：叠加层写成 `t mod T` 纯函数（每滴周期数取整，改任何参数仍严格循环）、预览由 `requestVideoFrameCallback` 的 `meta.mediaTime` 驱动（不用 `currentTime`）、导出逐帧 seek + 同帧号渲染 + 内联编码器（h264-mp4-encoder 或 WebCodecs + webm-muxer）、循环自检两数验收（首尾逐像素最大差 0、接缝步进 ×1.01）；含 4 坑：回绕错一帧、暂停拖进度条旧帧、保存副本双份 base64、底片体积决定单文件大小。
- `README.md` 跨软件通用表 7 → 8 篇、`docs/index.md` 导航、`DEVELOPMENT.md` 关键问题与历史沿革、`schema/agents.template.md` 基线行同步；生成索引由 `generate.py --write` 重建。

### 验证
- `check_repo.py --root .`、`generate.py --root . --check`、`update-repo-kit.ps1 -Check` 通过；结论来自单文件雨层编辑器（`雨雾静寂-程序化雨.html`）与 `procedural-drawing-lab` 的 `procedural-rain` 实测。

## [0.15.0] - 2026-12-29

### 新增（跨软件通用第 7 篇）
- `docs/common/图标动效Lottie左右舵与几何改造.md` —— 已交付 Lottie 图标 JSON 的批量再加工：以设计稿 PDF 矢量坐标为唯一真源，按根层 `ks` + 父链/组 `tr`/预合成偏移建立 canvas↔comp 映射；柱体高度只拉长中间直段（端点 ±h2、圆角控制点 ±(h2−corner) 整体平移），并同步补偿预合成裁剪框（`ks.p.y` 平移 + `h` 抬高）；斜线/镂空按 PDF 重写（可见 4.0 / 镂空 8.0）；右舵按右舵 PDF 重算 12 段闭合路径与多层偏移（不简单镜像），独立命名 `RTL-<左舵原文件名>.json`、常规/海外分目录；trim path `s/e` 关键帧改从下往上、首帧非零起可见并断言图层数量；附 diff/几何/裁剪/颜色/预览探针清单与 7 坑。
- `README.md`、`docs/index.md` 跨软件通用表同步（6 篇 → 7 篇）；`DEVELOPMENT.md` 历史沿革补一行。

## [0.14.1] - 2026-12-18

### 修正（0.14.0 遗漏）
- 顶层层必须写 `w`/`h`（= 画布尺寸）。实测缺这两个字段时，24 个交付 JSON 在 lottie-web 里逐帧全 0 像素（自家播放器正常），补上后 22/24 通过、另 2 个为素材本身空帧。字段二分结论：仅补 `w`/`h` 即可恢复；单独补 `u`、内层 `sc`/`completed`、内联 `layers`、`ks` 形状、资源顺序均无效，而给顶层层加 `cl`+`sc`+`completed` 会让 lottie-web 抛错。
- `scripts/common/lottie_imgseq.py`：生成时写入顶层 `w`/`h`；`verify` 增加该项断言。
- `docs/common/图片序列Lottie打包.md`：结构块补 `w`/`h`；新增"实播验收"步骤与坑⑤（哈希全对但画面全空）。
- `DEVELOPMENT.md`：追加对应关键问题。

## [0.14.0] - 2026-12-17

### 新增（跨软件通用第 6 篇）
- `docs/common/图片序列Lottie打包.md` —— 逐帧 PNG（粒子/落叶/雨丝这类形状层表达不了的）→ 单文件自包含 Lottie 的字段清单与对账方法：assets 为 N 个 `t:"seq"` 图片资源 + 1 个 `sequence_0` 预合成，每帧 `ip=i / op=i+1` 各占一帧、不用关键帧；根层 `ty:0` 引用预合成、`p/a` 取画布中心；`p` 放 data URI、`u` 留空串。以 30fps、38~85 帧、1750×580 与 486×502 两档车机卡片跑通（对照件 59 帧 996×218）。附 4 坑：坐标重复变换（放大 1.281）、非整画布顶对齐、覆盖中 mp4 截断、按数量清理误删。
- `scripts/common/lottie_imgseq.py` —— `pack` 打包 + `verify` 逐帧 SHA256 对账（已在 60 帧实材上跑通，并对上既有交付件）。
- `DEVELOPMENT.md` 关键问题追加 2 条（坐标重复变换、按数量清理误删）。
- `README.md`、`docs/index.md` 跨软件通用表同步（5 篇 → 6 篇）。

## [0.13.0] - 2026-12-11

### 新增（跨软件通用第 5 篇，源仓 wiper-lottie-icons 方法论迁入）
- `docs/common/图标动效Lottie交付规范.md` —— 从私有仓 `wiper-lottie-icons` 迁入的交付期工程约定：图层结构（8 子层挂单一 `控制` 空对象，缩放/平移只改一层，避免父子双重变换；蒙版层与被裁层必须同变换）；可移植性白名单（只用形状层/预合成/空对象/sh/fl/st/gr/tt=1，禁文本/表达式/位图/渐变/特效，文字由 UI 层叠加）；命名与版本（`图标名_颜色_YYYYMMDD.json`，定稿另存副本、工作文件保持原名）；配色（白版深拷贝改色，蒙版层保持不透明）；预览页与交付目录（原生 fr 播放、不放调试页）。含 3 条前端/脚本坑（flex 压扁、垂直居中顶部裁、Python 占位符）。
- `docs/common/图标动效Lottie验收.md` —— 补入本次实测结果表（居中坐标、四边余量、36 帧结构深相等 + 最大像素差 0、墨迹 20,413~23,819 px、31~33 个不同画面、md5 一致）与设计稿四宫格基准数据；正文补指向交付规范页的链接。
- `docs/common/图标动效Lottie制作.md` —— 正文补指向交付规范页的链接。
- `README.md`、`docs/index.md` 跨软件通用表同步（4 篇 → 5 篇）。

## [0.12.0] - 2026-12-11
### 新增（跨软件通用第 3、4 篇）
- `docs/common/图标动效Lottie画布与速度.md` —— 图标集共用方形画布（边长 = 图标中心到动画最远外伸 ×2）并各自居中；
  速度只写在根 `fr`（改速度等比放慢、不碰关键帧）；子合成 `fr` 不参与播放；`op` 左闭右开（f36 空白）。
  以 125×125 / fr=29 / 1.241s 的后雨刮、后雨刮洗涤（白/黑）跑通。
- `docs/common/图标动效Lottie验收.md` —— 无头渲染求墨迹包围盒做 4 倍测量（黑版白底 / 白版深底阈值不同）；
  36 帧网格逐像素比对“交付文件 = 页面播放”；墨迹像素护栏（防空白假通过）；同抗锯齿条件比对；
  首尾帧闭合（f35 对 f0）；交付副本 md5 核对。
- `docs/index.md`、`README.md` 跨软件通用表同步（2 篇 → 4 篇）；《图标动效 Lottie 制作》补 `related` 互链。

## [0.11.0] - 2026-12-08
### 维护（机器层升级）
- repo-kit 2.7.0 → 2.10.0，`spec_version` 2.1.3 → 3.0.0（knowledge-base 单项目规范 v3）。
- `schema/taxonomy.json` 词表版本同步 2.10.0；`generate.py --write` 重建生成物（仅 AGENTS 词表版本行变化）。
- 安装器换成 2.10.0（2.9.1 起修复 BOM；安装器不自我分发，按上游说明覆盖后重跑刷新锁哈希）。
- `docs/index.md` 补 `last_reviewed`；三查 PASS（REPO / GENERATE / KIT LOCK）。

## [0.10.0] - 2026-12-08
### 新增（跨软件通用第 2 篇）
- `docs/common/图标动效Lottie制作.md` —— 图标 SVG → HTML 调帧基准页 → Lottie JSON 的完整链路：
  按部件拆分、坐标系换算、5 段环线克隆、预合成单 Alpha 蒙版（替代逐元素遮罩）、
  线性插值 + 保持帧（防中段漂移）、逐帧 1:1 验收（0–36 全帧）、白/黑配色变体与内嵌预览。
  以 86×86 / 36 帧 @60fps 的后雨刮洗涤图标（白/黑）跑通。含 6 条坑。
- README 跨软件通用表、`docs/index.md` 同步（1 篇 → 2 篇）。

## [0.9.0] - 2026-11-24
### 新增（After Effects 分区）
- `docs/after-effects/SVG导入AE分层.md` —— 20 帧 5120×1600 Figma SVG → 语义分层 → AE 合成：
  浏览器隔离渲染透明 PNG、按 x 空隙拆簇、裁透明边、锚点居中、文本层还原；
  像素 diff + 墨量比验收（01 帧 mean 0.4777/255、>8 像素 0.2857%，其余 19 帧 mean 0.068–0.680）。
- `rules/after-effects.md` —— 判断入口（脚本 ≠ UI、`<text>` 计数、轨道遮罩、锚点顺序、hard-light 隔离残差）。
- 结构：`schema/taxonomy.json` topics 增加 `after-effects`；README 软件索引、`docs/index.md`、
  `schema/agents.template.md` 路由、`DEVELOPMENT.md` 目录树与关键问题同步。

### 修复
- CI：`.github/workflows/repo-check.yml` 移除 PR `paths` 过滤。path-filtered workflow 被跳过时
  required check 会保持 Pending；原配置缺 `scripts/**`、`requirements.txt`，可能阻塞 PR。
- 账实：AGENTS 基线更新到 `6661240`（kit 2.7.0 / 规范 2.1.3）；补记 2026-11-17 迁移。

## 2026-11-17 · 文档维护：taxonomy 迁移 frontmatter_exempt（kit 2.7.0 / 规范 2.1.3）

本节补记此前未入 CHANGELOG 的两次维护，不改条目内容。

- `c7a20e9`：taxonomy 的四种豁免写法收敛为 `frontmatter_exempt{names,paths}`；kit 升到 2.7.0、规范 2.1.3。
- `6661240`：迁移后重新生成 AGENTS/llms 的词表版本，修复 CI `GENERATE CHECK`。
- 验收：2026-11-24 在当前仓复跑 `REPO CHECK: PASS`、`GENERATE CHECK: PASS`。

## 2026-11-16 · 文档维护：升级 repo-kit 2.5.3 / 规范 2.1.2

本节不改条目内容，不产生版本号。

- 重装 kit：`schema/kit.lock.json` 写入 `v2.5.3 / spec 2.1.2`
- `schema/taxonomy.json`：`DEVELOPMENT.md` / `CHANGELOG.md` 纳入扫描（此前不在 `include`，等于从未被检查）
- 验收：`REPO CHECK: PASS`（ERROR=0、WARN=0）、`GENERATE CHECK: PASS`

## [0.8.0] - 2026-11-12
### 新增（首个跨软件通用条目）
- `docs/common/动图WebP无缝循环.md` —— 把"填满即重置"的动图 WebP 改成**数学上无缝**的循环：
  探针（RIFF/ANMF 读真实帧时长 + 亚像素拟合环径/描边 + 分层取色）→ SDF 重画
  （整数圈 × 整数伸缩周期，后缘不倒退）→ 接缝验收（接缝 1.01× 普通帧步长）。含 6 条坑。
- `scripts/common/loop_webp.py` —— 单文件三子命令 `probe` / `make` / `check`，依赖仅 Pillow + NumPy；
  `scripts/common/README.md` 作薄索引，命令与判据只在文档页维护。
- 结构：`docs/common/` 与 `scripts/common/` 首次落地（增长协议预留的跨软件分区）；
  README 软件索引、`docs/index.md` 导航、`schema/agents.template.md` 路由同步更新。

## [0.7.1] - 2026-11-12
### 复核修正
- 规则收敛到单一位置：`DEVELOPMENT.md`「目录架构」是同步规则唯一权威；README 改为指向，AGENTS 核心约束、`docs/index.md`、`docs/_template.md` 不再复述细则。
- 明确坑位策略（总表，不建独立 `kind: pitfall` 页）；`docs/_generated/pitfalls.md` 无 pitfall 页时为空表，保留不删。
- 恢复 README 小标题原文 `scripts/<软件>/`（去掉多余的 HTML 转义）。

## [0.7.0] - 2026-11-12
### 文档维护（接入 repo-kit knowledge profile）
- 机器层：`tools/repo-kit/`（check/generate）、`schema/`（taxonomy、frontmatter 契约、sources、kit.lock）、
  `requirements.txt`、`.github/workflows/repo-check.yml`；验收命令与 CI 对齐 knowledge-base 单项目规范。
- 页面契约：6 篇文档补标准 frontmatter（id/title/type/kind/status/owner/source/last_reviewed），
  移除自定义「软件/关联/验证日期/状态」四字段，适用范围与验证环境下移到正文首行。
- 结构：新增 `docs/index.md`（人工导航）、`docs/_template.md`（新条目模板）、`docs/_generated/`（生成索引/反链/踩坑索引）。
- AGENTS：改为由 `schema/agents.template.md` 生成，正文细则拆到 `rules/figma.md`、`rules/illustrator.md`，并加文档基线行。
- README / DEVELOPMENT：README 只做门面与索引（修正 Illustrator 篇数、frontmatter 字段描述）；
  DEVELOPMENT 改为「概览 → 目录架构 → 关键问题与方案」三段，增长协议收敛到一处。

## [0.6.0] - 2026-11-11
### 新增
- `scripts/illustrator/build_layered.py` —— **通用版分层 SVG 构建器**（首选）。相对 `build_layered_svg.py`
  的手写映射，改为自动识别：pattern 填充→`<image>`（按 `use` 变换精确落位）、
  filter 模糊组→光效位图、filter 投影组→阴影位图+矢量主体、`<mask>` 实心矩形→等效 `clipPath`、
  `mix-blend-mode`→`id="blend-<mode>"` 命名组。换稿只改顶部 CONFIG（路径 / 图层名 / 区域阈值）。
- `scripts/illustrator/render_glow.py` —— 把单个 `<filter>` 组用无头 Edge 渲染成**透明底 2x PNG**
  （`--default-background-color=00000000` + 按 filter 的 x/y/w/h 裁切），比 PDF 栅格图更贴近 SVG 外观。
- `convert-to-ai.jsx`：新增 **blendingMode 还原**（按 `blend-*` 组名设 `BlendModes.SOFTLIGHT` /
  `COLORDODGE` 等）——Figma 的发光层常用 `mix-blend-mode`，AI 导入 SVG 不认这个 CSS 属性。
- `verify-layers.jsx`：dump 每项 `blendingMode`，便于核验光效混合模式是否落到对象上。

### 实测坑（已写入主文档坑⑬~⑰ / AGENTS 关键坑8-9）
- **`mix-blend-mode` 不处理 → 灯光变成死白亮斑**：单独渲染该层位图时混合模式仍生效，
  对着透明底做 soft-light 会把颜色拉满（实测同一点 38→170）。渲染位图时必须剥掉，导入后再补设。
- **投影类 `*_d` filter 的 PDF 位图只含阴影**：整组替换会让图标本体消失 → 阴影在下、矢量主体叠上。
- **模糊光效用 PDF 那张会偏白**：一片光晕被洗淡（最大色差 130+）→ 改用本机浏览器渲染同组后降到 36。
- **`<mask>` 是实心矩形时不能直接删**：会露出本来被裁掉的一段发光路线 → 转等效 `clipPath`。
- **一次 AI 会话只能开一个 SVG**：`doc.close()` 后再 `app.open` 第二个必报 `error 271` → 一稿一启动。
- 带中文图层名的 `.jsx` 必须存成**带 UTF-8 BOM**，否则 ExtendScript 按 ANSI 读、组名对不上。

### 实测数据（第 3 份真实设计稿：2560×1440 车载 HMI，两状态各一份）
- 分层 SVG vs 原 SVG（无头 Edge 渲染）：平均色差 0.40/255，色差>8 像素 0.03%~0.06%。
- AI 导出 PNG vs 原 SVG：平均色差 0.61/255，色差>8 像素约 0.67%（集中在文字/图标抗锯齿边缘）。

## [0.5.0] - 2026-11-02
### 新增
- convert-to-ai.jsx：**画布收边步骤**（`CANVAS_CLIP=true` 默认开）——移完图层后把每层内容收进
  "画板矩形剪切组"（`GroupItem.clipped`），超出画布的对象（背景出血 2~5px、渐变矩形溢出等
  Figma 导出常态）被裁回画布内；不裁像素、随时可逆。第 2 份真实设计稿实测：5/5 层
  clipRect=2560×1440，画板内保真度与位图重编码本底一致。
- verify-layers.jsx：新增每层裁剪蒙版核验输出（`CLIP` 行，clipRect 应=画板尺寸）。
### 实测坑（已写入主文档坑⑪⑫ / AGENTS 关键坑6）
- **SVG 顶层命名组加 `clip-path` → AI 2026 导入后 `GroupItem.name` 变空**，按名配对图层全挂
  （moved:0，命名层被当空壳删光）→ 收边必须放 JSX 做，SVG 侧只留 id。
- **无头环境 `executeMenuCommand("Clipping Mask")` 必报 `1112237433 ('BKey')`** →
  用 `GroupItem.clipped` 代替（组内 ≥2 对象、裁切框置组内最上层）。

## [0.4.0] - 2026-10-30
### 新增
- Illustrator 第 2 篇：docs/illustrator/无头脚本自动化速查.md —— 零弹窗跑通 JSX 的完整方法论：
  零弹窗三个必要条件（安全警告开关 / **脚本与 AI 同盘** / 不走"打开文件"逻辑）、三条启动通道对比、
  标准工作流四步、退出码对照、排错速查表、脚本必备要素。
- scripts/illustrator/template-job.jsx —— 空白任务模板（配置区 + 日志 + try/catch + app.quit）。
### 修复
- run-ai-headless.ps1：启动前把任务脚本**暂存到 Illustrator 所在盘**（%SystemDrive%\ai\jobs\）。
  实测跨盘路径会触发模态 "File not found" 并阻塞主线程（不点掉弹窗脚本永不开始）；
  同盘后实测零弹窗、16s 跑完真实转换，产物 md5 不变。
### 已知限制
- AI 2026 build 30 **不执行 Startup Scripts**（安装成功但派发器未被执行）→ 该通道仅留作其他版本备选。

## [0.3.0] - 2026-10-30
### 改造（Breaking）
- 仓库更名：figma-navigation-tips → **design-tips**，定位升级为「平面设计软件实战技巧库」。
- 结构分区：`docs/figma/`（原 4 篇迁入）、`docs/illustrator/`、`docs/common/`（预留）；
  脚本按 `scripts/<软件>/` 分区。旧链接 GitHub 自动重定向。
- 新增增长协议（DEVELOPMENT.md）：双入口索引同步、单软件 ≤12 篇平铺阈值、frontmatter 元数据、只收验证内容。

### 新增
- 新软件线 Illustrator：主题 1「SVG 还原为带分层的 AI」（docs/illustrator/svg还原分层AI.md）——
  扁平 SVG + 同名 PDF → 可编辑带图层 .ai 的完整流水线（pattern 失真修复 / PDF 位图抽取 /
  命令感知 path 解析 / 无头脚本转换 / 像素级验证）。
- 配套脚本 scripts/illustrator/：build_layered_svg.py（分层 SVG 构建器）、
  convert-to-ai.jsx（无头转换）、verify-layers.jsx（图层结构核验）。

## [0.2.0] - 2026-08-25
### 新增
- 仓库定位扩展为 「Figma 使用技巧速查」（原仅导航跳转）。
- 新增主题3：评论排布技巧（docs/figma/评论排布技巧.md）——评论贴太近会自动叠成"簇"，错误位摆放 + 拉开间距可分散，无原生关闭开关。

## [0.1.0] - 2026-08-25
### 新增
- 首个版本：整理 Figma 文档内"导航 / 跳转"技巧，含主题索引表与 2 个已验证主题独立文档。
- 核心结论：编辑模式内做跳转用**文字链接（Add links to text）**，快速定位用 `Ctrl+/` / 左栏 / Section。
- 原则：只收录实际用过并验证过的做法；原型连线、Overlay/Scroll To、连线治理等未验证，暂不收录（见 DEVELOPMENT.md TODO）。
