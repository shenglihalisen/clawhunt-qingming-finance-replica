# 澄明财务 2026 产品官网首页 — Visual Coding 题包（参考设计复刻 · 设计稿像素级复刻 · 困难）

中文 | English below

一道完整的 Visual Coding 创意编程评测题：给定设计规范（`inputs/design/spec.md`）、设计 token（`inputs/design/tokens.json`）、24 个关键元素的盒模型基准（`inputs/design/layout.json`，容差 1 px）与 1440×900 参考成品截图（`inputs/design/reference.png`），用原生 HTML/CSS/JS 像素级复刻「澄明财务」官网首屏，并实现三页签卡片与「标注模式」。

四部分齐全：**原始需求**（`task/brief.md`）· **输入素材**（`inputs/`）· **参考成品**（`solution/`）· **验收 rubric**（`rubric.md`）。编号 #05202，场景「参考设计复刻 · 设计稿像素级复刻 · 困难」。

## 验收标准 → 文件映射

| 验收标准 | 对应文件 | 说明 |
|---|---|---|
| 1. 四部分齐全，放一个仓库 | `task/brief.md` · `inputs/` · `solution/` · `rubric.md` | 本 README 顶部即入口 |
| 2. 参考成品干净环境可启动运行、与需求逐条对应 | `solution/index.html` + `styles.css` + `app.js` + `solution/README.md` 的 R1–R10 对照表 | 零依赖静态页：`python -m http.server 8080 --directory solution` 或直接双击 `index.html` |
| 3. rubric 对视觉 / 功能 / 定量各有可判定条件 | `rubric.md` | 视觉 V1–V5、功能 F1–F6、定量 Q1–Q6 + 反向检查 |
| 4. 素材来源与授权（覆盖训练并允许改写） | `PROVENANCE.md` · `LICENSE` | 全部自建 / 自生成；MIT |
| 5. 属指定场景与题型、不与其他单重复 | `task/brief.md` 第 1 行 · 本 README | 「设计稿像素级复刻」24 盒模型 1px 容差 + 参考图比对 + 三页签 + 标注模式；编号 #05202 |

## 目录结构

```
qingming-finance-replica/
├─ README.md                    本文件（中英双语）
├─ task/brief.md                原始需求 R1–R10，三轮演进
├─ inputs/design/
│  ├─ spec.md                   设计规范（栅格 / 颜色 / 字体 / 组件 / 交互 / 响应式）
│  ├─ tokens.json               颜色、字号、间距、圆角、阴影、文案
│  ├─ layout.json               24 个设计选择器的 x/y/w/h 基准（1440×900，容差 1 px）
│  └─ reference.png             1440×900 参考成品截图
├─ solution/                    零依赖参考成品
│  ├─ index.html                导航 / 首屏 / 主卡片 / 浮动标签 / 数据条 / 页脚 / 标注层
│  ├─ styles.css                设计 token 落地、精确像素尺寸、两档响应式
│  ├─ app.js                    三页签数据与切换、标注模式、`window.__app`
│  └─ README.md                 R1–R10 需求 → 实现对照
├─ tools/
│  ├─ measure_layout.py         实测量取 24 盒模型 → layout.json
│  ├─ capture_reference.py      重拍参考图（CDP，1440×900）
│  └─ verify.py                 验收脚本（逐盒 1px 比对 + 颜色/字号/文案 + 页签/标注交互 + 截图比对）
├─ evidence/                    截图 shot_390 / 768 / 1440
├─ rubric.md                    评分器（V / F / Q 三表 + 反向检查）
├─ PROVENANCE.md · LICENSE      来源、授权、MIT
└─ verification-evidence.json   自动验收实测输出
```

## 关键指标

- 1440×900 视口、1248 px 容器、24 个关键元素盒模型（1 px 容差）
- 9 个颜色 token、13 级字号体系、2 档响应式断点（1120 / 760）
- 三页签数据（概览 / 流水 / 报表）：数值、delta、折线 `points`、面积 `d`、三 chip 同步切换
- 标注模式：一键为 24 个设计选择器绘制红框并标注 `selector W×H`
- 一键复验：`python tools/verify.py`（末行 `ALL CHECKS PASSED (n/n)`）

## 关键实测数字 / Key Measured Results

| 项 / Metric | 实测 / Measured |
|---|---|
| 一键复验 / Verification | `ALL CHECKS PASSED (85/85)` |
| 盒模型对齐 / Box accuracy | `24 / 24` 选择器通过，实测最大偏差 `0.00 px`（容差 1 px） |
| 参考图相似度 / Reference similarity | `1.0000`（阈值 ≥ 0.995） |
| 确定性截图 / Deterministic SHA-256 | `e6ada95c38c59d1f…`（两次加载完全一致） |
| 三档视口 / Viewports | 390 / 768 / 1440 px 均无横向溢出 |

## 复现

```bash
python tools/measure_layout.py     # 实测量取盒模型 → inputs/design/layout.json
python tools/capture_reference.py  # 重拍参考图
python tools/verify.py             # 完整验收（需 Python 3 + Pillow + websocket-client + Chromium）
```

## 来源与授权

品牌「澄明财务」、文案、页面代码与参考图均为本仓库原创（虚构产品），无外部素材、无第三方库。MIT 许可，授权覆盖 AI 模型训练与评测并允许改写加工；详见 `PROVENANCE.md` 与 `LICENSE`。

---

## English

A complete Visual Coding "Reference Design Replication · Pixel-perfect Design Replica" task package:

1. **Original brief**: `task/brief.md` (R1–R10, three rounds of evolution)
2. **Inputs**: `inputs/design/spec.md`, `tokens.json`, `layout.json` (24 element boxes at 1440×900, 1 px tolerance) and `reference.png`
3. **Reference implementation**: `solution/` (zero-dependency vanilla HTML/CSS/JS; open `index.html` directly) with `solution/README.md` mapping requirements to code
4. **Rubric**: `rubric.md` (V1–V5 / F1–F6 / Q1–Q6 + negative checks)

Highlights: a pixel-exact replica of the 澄明财务 hero page — 24 key elements verified against measured boxes within 1 px, exact colours, type sizes and copy from the token set; an interactive app card with three tabs (overview / ledger / report) switching figure, delta, chart polyline, area path and chips; a "spec overlay" toggle that outlines all 24 design elements with size labels; reproducible URLs (`?tab=`, `?specs=1`, `?diag=1`) and a `window.__app` self-check API; deterministic screenshots and a ≥ 0.995 reference match.

All brand, copy, code and imagery are original synthetic works. MIT licence covering AI training and evaluation with permission to modify; see `PROVENANCE.md` and `LICENSE`.
