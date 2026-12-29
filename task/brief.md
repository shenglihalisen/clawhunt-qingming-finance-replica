# 原始需求 · 澄明财务 2026 产品官网首页（设计稿像素级复刻）

> Visual Coding 题包 · 场景「参考设计复刻」· 子题「设计稿像素级复刻」· 难度：困难 · 编号 #05202
>
> 本题是一道**评测题**：给出设计规范（`inputs/design/spec.md`）、设计 token（`inputs/design/tokens.json`）、24 个关键元素的盒模型基准（`inputs/design/layout.json`）与参考成品截图（`inputs/design/reference.png`，1440×900），要求用原生 HTML/CSS/JS **像素级复刻**「澄明财务」官网首页首屏，并把三个交互状态与「标注模式」一并做对。`solution/` 为通过全部 rubric 的标准答案，`rubric.md` 为评分器。需求分三轮演进（R1–R10）。

## 背景（委托方口吻）

「澄明财务」的品牌站设计稿定稿了，前端外包交出来的页面「看着差不多」，可设计总监一比对：字号差 2px、按钮矮 4px、卡片整体偏了 6px、第二行标题的渐变也没了。现在要求按设计规范逐像素重做首屏，并且把设计师常用的「标注模式」（一键显示每个元素的红框和尺寸）做进页面，方便终验时逐项打勾。

## 第一轮需求（v1 · 栅格、导航与首屏文案）

- **R1 视口与容器**：设计视口 `1440×900`；容器宽 `1248px` 居中（左右各 96px）；顶部导航高 `76px`、底边 1px `#24344f`；Hero 两列 `600px + 1fr`、列距 `48px`、上内边距 56、下内边距 40；数据条 4 等分、上边框 1px、上内边距 26。
- **R2 导航**：品牌（30×30 渐变圆角方块 + 「澄明财务」17px + `NORTHSTAR` 10px 字距 0.18em）；5 个链接「产品 / 方案 / 客户故事 / 定价 / 文档」（13.5px、间距 28px）；右侧「登录」与「预约演示」按钮（高 38、圆角 10、`#5b8cff` 底 `#061024` 字）。
- **R3 首屏文案区**：eyebrow 胶囊（高 30、圆角 999、6px 薄荷绿圆点 + 「新版本 · 2026 智能财务云」）；h1 两行「让每一笔账，」/「都看得清去向。」（56px / 700 / 行高 1.18 / 字距 −0.5，第二行 90° 渐变 `#6ea8ff → #47e0b8` 文字）；lead 17px / 行高 1.72 / 宽 520；CTA 行（主按钮「免费试用 30 天」高 46 圆角 12；次按钮「观看 2 分钟演示」带 22px 圆形播放图标）；trust 行三段（已服务 3,200+ 企业 · 等保三级 · ISO 27001）。
- **R4 页面文案逐字一致**：全部文案以 `tokens.json` 的 `copy` 与 `spec.md` 为准，不得改写。

## 第二轮需求（v2 · 主卡片、图表与数据条）

- **R5 主卡片 `#app-card`**：相对 hero-visual 绝对定位 `left:56, top:4`，宽 520、圆角 20、`#111b2e` 底 + 1px `#24344f` 边、阴影 `0 30px 80px rgba(0,0,0,.45)`；头部三色窗口点（8px `#ff5f57` / `#febc2e` / `#28c840`）+ 「澄明财务 · 工作台」+ 右对齐 `2026-12`。
- **R6 卡片页签与数值区**：`#app-tabs` 三页签「概览 / 流水 / 报表」（12.5px、圆角 7、激活 `#1a2942` 底 `#cfe0ff` 字）；数值区 label 12.5 / value 34（700）/ delta 12.5 薄荷绿；默认「概览」显示 `¥2,480,600`、`+12.4% 环比`。
- **R7 折线图与三 chip**：`#app-chart` 为 `viewBox 0 0 480 140` 的内联 SVG（显示 480×140，3 条 `#1c2b45` 网格线 y=35/70/105，面积 `rgba(91,140,255,.14)`，折线 2.5px `#5b8cff` 圆角连接）；`#app-foot` 三 chip（`#0b1220` 底、1px `#1c2b45` 边、圆角 10、内边距 8×10，k 11px / v 14px）。概览 / 流水 / 报表三组数据（数值、delta、折线 points、三 chip 文案）见 `spec.md` §5 与 `solution/app.js` 的 `TABS`。
- **R8 浮动标签与数据条**：`#float-chip` 相对 hero-visual `left:0, top:432`、宽 214、圆角 14、`#16233a` 底 + 1px `#2b4265` 边、「自动对账率 99.2%」+「本月已完成 1,284 张凭证」；数据条 4 项（`3,200+` / `¥1,280 亿` / `99.99%` / `42%`，值 30px 700、标签 13px）；页脚两段 12px `#6f819f`。

## 第三轮需求（v3 · 交互、标注模式与交付）

- **R9 交互、盒模型对齐与自检**：页签点击即时切换（数值、delta、折线 `points` / 面积 `d`、三 chip、激活态）；`#btn-specs` 切换标注模式——为 `spec.md` 列出的 24 个选择器各画一个红框（固定定位层，`pointer-events:none`）并标注 `selector W×H`，按钮文案在「显示标注 / 隐藏标注」间切换；支持 `?tab=`、`?specs=1`、`?diag=1`；暴露 `window.__app`（`tabs / selectors / state / setTab / toggleSpecs / diag`）。**1440×900 下 24 个元素的实时 `getBoundingClientRect` 与 `inputs/design/layout.json` 的差不得超过 1px**。
- **R10 响应式与交付结构**：`≤1120px` 单列、`≤760px` 隐藏导航链接并适配（h1 38px、数据条 2 列、卡片 100%）；390/768/1440 无横向滚动。公开仓库含中英双语 `README.md`、`LICENSE`、`PROVENANCE.md`、`task/brief.md`、`inputs/design/`（spec.md、tokens.json、layout.json、reference.png）、`solution/`（原生实现 + 对照表）、`rubric.md`、`tools/measure_layout.py`、`tools/capture_reference.py`、`tools/verify.py`、`evidence/`、`verification-evidence.json`。零依赖、无外链、无外部字体与图片；品牌与文案为虚构原创，MIT 授权覆盖 AI 训练与评测并允许改写。

## 验收标准映射

| 平台验收标准 | 对应交付 |
|---|---|
| 1. 四部分齐全，放一个目录/仓库 | `task/brief.md`、`inputs/`、`solution/`、`rubric.md` |
| 2. 参考成品干净环境可运行，与原始需求逐条对应 | `solution/index.html`（直接双击或静态服务），`solution/README.md` 需求→实现对照表 |
| 3. rubric 对视觉、功能、定量结果各有可判定（是/否）条件 | `rubric.md` V1–V5 / F1–F6 / Q1–Q6 |
| 4. 附素材来源与授权说明 | `PROVENANCE.md`、`LICENSE` |
| 5. 属指定场景与题型，不与其他单重复 | 「设计稿像素级复刻」：24 个盒模型 1px 容差 + 参考图逐像素比对 + 三页签 + 标注模式，编号 #05202 |
