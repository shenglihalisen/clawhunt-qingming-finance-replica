# 澄明财务 2026 官网首屏

![首屏截图](evidence/shot_1440.png)

![768px](evidence/shot_768.png) · ![390px](evidence/shot_390.png)


「澄明财务」官网首页首屏的静态复刻。设计稿按 1440×900 出图，24 个关键元素的坐标、尺寸、颜色、字号都量了出来，放在 `inputs/design/layout.json` 里，容差 1 px。页面另外带一张能切页签的产品卡（概览 / 流水 / 报表）和一个「标注模式」——点一下就给这 24 个元素画红框、标尺寸。

## 怎么看

双击 `solution/index.html`，或者 `cd solution && python -m http.server 8000`。

- `?tab=ledger`：打开时停在「流水」页签
- `?specs=1`：打开就进标注模式
- `?diag=1`：页脚输出诊断 JSON

## 里面有什么

- `task/brief.md` —— 需求书（三轮）
- `inputs/design/spec.md` —— 栅格、颜色、字号、组件规格、交互；`tokens.json` 是设计 token 与文案
- `inputs/design/layout.json` —— 24 个元素在 1440×900 下的盒模型基准；`reference.png` 是参考截图
- `solution/` —— `index.html` + `styles.css` + `app.js`
- `rubric.md`、`tools/verify.py`

## 实测

| 项 | 结果 |
|---|---|
| `python tools/verify.py` | 95/95 |
| 24 个选择器实时 `getBoundingClientRect` vs `layout.json` | 最大偏差 0.00 px（容差 1 px） |
| 参考截图相似度 | 1.0000 |
| 三个页签 / 标注模式 / URL 参数 | 全部通过 |
| 两次加载 1440×900 截图 | SHA 一致（59396139…） |
| 视口 | 390 / 768 / 1440 无横向滚动 |

## 说明

- 盒子是 `tools/measure_layout.py` 在 1440×900 无头浏览器里实测出来的，不是手填的。
- 标注模式不写死坐标，每次打开都实时量（`getBoundingClientRect`）。
- 页签切换的是卡片里的数值、delta、折线 `points`、面积 `d` 和三枚 chip；三组数据都在 `app.js` 的 `TABS` 里。
- 「澄明财务」是虚构品牌，文案为原创。

> 逐条验收自查：[ACCEPTANCE.md](ACCEPTANCE.md)

## 已知边界

- 1 px 盒模型基准绑定 1440×900 视口；其他宽度按响应式断点重排，不再逐项比对。
- 标注模式的红框是实时量的视口位置，页面滚动后需要重新打开一次。
- 品牌、文案均为虚构示例。

## 授权

MIT。详见 `PROVENANCE.md`。

---

**English.** A pixel-level replica of the 澄明财务 landing hero at 1440×900: nav, headline with gradient text, CTAs, a working product card with three tabs, a floating badge and a stats strip. 24 elements are checked against `inputs/design/layout.json` within 1 px, and a spec-overlay toggle outlines all of them with size labels. `python tools/verify.py` runs 95 checks. The brand and copy are fictional and original; MIT.
