# 验收 Rubric · 澄明财务 2026 产品官网首页（设计稿像素级复刻）

> 每项均为可判定「是 / 否」的达标条件；复验命令 `python tools/verify.py`。

## 视觉 V1–V5

| ID | 判定条件 | 验证位置 |
|---|---|---|
| V1 | 1440×900 下 24 个设计选择器的 `getBoundingClientRect` 与 `inputs/design/layout.json` 偏差均 ≤ 1 px | `verify.py` box checks ×24 |
| V2 | 1440×900 整页截图与 `inputs/design/reference.png` 相似度 ≥ 0.995 | `verify.py` reference similarity |
| V3 | 关键颜色与 token 一致：body 背景 `rgb(11,18,32)`、主按钮 `rgb(91,140,255)`、导航底边 `rgb(36,52,79)` | `verify.py` colour checks |
| V4 | 字号与规范一致：h1 56px、lead 17px、导航链接 13.5px；h1 两行渐变文字完整 | `verify.py` typography checks |
| V5 | 390 / 768 / 1440 三档视口无横向溢出；390 px 下导航链接隐藏 | `verify.py` viewport checks |

## 功能 F1–F6

| ID | 判定条件 | 验证位置 |
|---|---|---|
| F1 | 默认页签「概览」：数值 `¥2,480,600`、页签 active=overview、折线首点 `0,104` | `verify.py` default tab check |
| F2 | 点击「流水」→ 数值 `¥318,200`、label `今日待对账流水`、active=ledger、折线首点 `0,60`、首个 chip `1,274 笔` | `verify.py` ledger check |
| F3 | 点击「报表」→ 数值 `¥1,044,800`、首个 chip 标签 `进项发票`；点回「概览」恢复默认 | `verify.py` report / restore checks |
| F4 | 点击 `#btn-specs` → `#spec-layer .spec-box` 数量 = 24（= layout 选择器数），按钮文案变「隐藏标注」，标签含 `#hero-title`；再点清空并恢复「显示标注」 | `verify.py` spec overlay checks |
| F5 | `?tab=ledger&specs=1&diag=1` 同时生效且 `diag` JSON 可解析（`tab/specs/boxes/scrollWidth/innerWidth/errors`） | `verify.py` URL / diag checks |
| F6 | 控制台错误 0；资源全部来自 `127.0.0.1`；无 `package.json` / `node_modules` / 外部资源目录 | `verify.py` console / resource checks |

## 定量 Q1–Q6

| ID | 判定条件 | 验证位置 |
|---|---|---|
| Q1 | `layout.json` 覆盖全部 24 个选择器且每项含 `x, y, w, h`；`tolerance_px = 1.0` | `verify.py` layout structure check |
| Q2 | 24 个盒模型的 `x/y/w/h` 最大偏差 ≤ 1.00 px（逐项断言，汇总于 `verification-evidence.json`） | `verify.py` box checks |
| Q3 | 文案逐字一致：标题「让每一笔账，都看得清去向。」、lead 起始句、`免费试用 30 天`、`预约演示`、四个数据值 `3,200+ / ¥1,280 亿 / 99.99% / 42%` | `verify.py` copy checks |
| Q4 | `tokens.json` 的 colors 与 CSS 变量一致；页面主色板为 9 个 token（bg/panel/card/text/muted/dim/accent/mint/line） | `verify.py` tokens check |
| Q5 | 确定性：同一状态两次加载 1440×900 截图 SHA-256 完全一致 | `verify.py` determinism check |
| Q6 | `python tools/verify.py` 末行 `ALL CHECKS PASSED (n/n)` | `verification-evidence.json` |

## 反向检查

- 若任一盒模型偏差 > 1 px、颜色/字号与 token 不符，视觉项判否。
- 若页签切换后数值、折线、chip 未同步更新，或标注框数量与设计选择器数不等，功能项判否。
- 若页面依赖外链字体、CDN、外部图片或第三方库，判否。
- 若参考图与参考成品截图不一致，或 `layout.json` 由复验脚本临时改写、验证脚本以硬编码期望代替实测 `getBoundingClientRect`，判否。
