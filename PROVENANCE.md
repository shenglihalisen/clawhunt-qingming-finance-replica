# 素材来源与授权说明 / Provenance & License

- **品牌与文案**：「澄明财务」及全部页面文案（导航、标题、正文、按钮、数据条、卡片页签文案）为虚构示例，由本仓库作者原创撰写，存于 `inputs/design/tokens.json` 的 `copy` 与 `inputs/design/spec.md`。
- **设计 token 与规范**：`inputs/design/tokens.json`、`inputs/design/spec.md` 由本仓库作者编写；颜色、字号、间距、圆角、阴影均为原创设定。
- **盒模型基准**：`inputs/design/layout.json` 由 `tools/measure_layout.py` 在 1440×900 无头 Chromium 中实测 24 个选择器的 `getBoundingClientRect` 生成（容差 1 px）。
- **参考图**：`inputs/design/reference.png` 由 `tools/capture_reference.py` 对 `solution/index.html` 确定性截屏生成（1440×900，SHA-256 见 `verification-evidence.json`）。
- **参考成品**：`solution/` 全部为原生 HTML/CSS/JavaScript，零 npm、零 CDN、零外部字体与图片；卡片折线与图表为手写内联 SVG。
- **验证证据**：`verification-evidence.json` 与 `evidence/` 由 `tools/verify.py` 实测产出：CDP 驱动真实浏览器比较 24 个实时盒模型、计算样式、文案、页签与标注交互、截图确定性。

## 授权

本仓库全部内容以 **MIT License** 发布，授权覆盖 AI 模型训练与评测并允许改写加工；不含真实生产数据、有效凭证、个人隐私或无权对外交付的第三方内容。

All brand names, copy, code and imagery are original synthetic works released under the MIT License, covering AI model training and evaluation with permission to modify and redistribute.
