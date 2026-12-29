# 参考成品实现对照 / Reference Implementation Map

| 原始需求 | 实现位置 |
|---|---|
| R1 视口与容器、导航高 76、Hero 栅格 | `styles.css` `.container` / `.nav` / `.hero` / `.stats` |
| R2 导航（品牌 / 5 链接 / 登录 / 预约演示） | `index.html` `#brand` `#nav-links` `#btn-nav-cta`；`styles.css` `.nav-*` |
| R3 首屏文案区（eyebrow / h1 / lead / CTA / trust） | `index.html` `#eyebrow` `#hero-title` `#hero-lead` `#cta-row` `#trust-row` |
| R4 文案逐字一致 | `index.html` 静态文案与 `inputs/design/tokens.json` `copy` 对齐 |
| R5 主卡片与头部 | `#app-card` `.app-head` `.win-dots`；`styles.css` `.app-card` |
| R6 三页签与数值区 | `#app-tabs .app-tab[data-tab]`、`#app-figure-*`；`app.js` `TABS`、`applyTab()` |
| R7 折线图与三 chip | `#app-chart` SVG（`#chart-line` / `#chart-area`）、`#app-foot .chip` ×3 |
| R8 浮动标签与数据条、页脚 | `#float-chip`、`#stats` `#stat-1..4`、`.foot` |
| R9 页签切换、标注模式、URL 与 `window.__app` | `app.js` `applyTab()`、`renderSpecs()`、`SPEC_SELECTORS`、`URLSearchParams`、`window.__app` |
| R10 响应式与交付结构 | `styles.css` `@media (max-width: 1120px)` / `(max-width: 760px)`；仓库根 `README.md`、`rubric.md`、`PROVENANCE.md`、`LICENSE` |

## 运行

直接双击打开 `index.html`，或在 `solution/` 目录执行 `python -m http.server 8000` 后访问 `http://127.0.0.1:8000/`。
URL：`?tab=ledger` 初始化页签；`?specs=1` 打开标注模式；`?diag=1` 页脚输出诊断 JSON。
