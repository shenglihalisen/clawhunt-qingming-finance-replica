# 验收自查 / Acceptance checklist · 澄明财务 2026 官网首屏（设计稿像素级复刻）

场景：参考设计复刻 · 设计稿像素级复刻 · 困难 · 题包目录：本仓库根 · 参考成品入口：`solution/index.html`

## 五条验收标准逐条对照

| 验收标准 | 对应物 | 自检方式 |
|---|---|---|
| 1. 四部分齐全，放一个目录/仓库 | `task/brief.md` · `inputs/` · `solution/` · `rubric.md` | 见 README 的结构说明 |
| 2. 参考成品干净环境可运行、与需求逐条对应 | `solution/index.html`（零依赖、无外链、无外部字体/图片） | 双击 `solution/index.html`；`?tab=ledger`、`?specs=1`（标注模式） |
| 3. rubric 视觉/功能/定量各有可判定条件 | `rubric.md` 的 V1–V5 / F1–F6 / Q1–Q6 + 反向检查 | 每条都有断言名 |
| 4. 素材来源与授权（覆盖训练、允许改写） | `PROVENANCE.md` · `LICENSE`（MIT） | 无外部素材 |
| 5. 属指定场景与题型、不与其他单重复 | `task/brief.md` 首段写明场景与编号 | 与前次/同批题材不重 |

## 一键复验

```bash
python tools/verify.py    # 末行必须是 ALL CHECKS PASSED (95/95)
```

当前实测：**95/95** 条断言全部通过（详见 `verification-evidence.json`）。

## 内容深度（可核对的事实）

- 1440×900 下 24 个选择器实时 `getBoundingClientRect` 与 `layout.json` 最大偏差 0.00 px（容差 1 px）
- 参考截图相似度 1.0000；三页签切换（数值/delta/折线/面积/chip）与标注模式 24 个红框全断言
- 9 色 token、13 级字号、两档响应式断点；确定性截图 SHA 一致
- 标注模式实时量取不可写死坐标

## 已知边界

见 README 的「已知边界」小节；不影响上述验收条款。
