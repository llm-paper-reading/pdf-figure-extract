# 原文整页 SVG

本目录保存 `docs/flow.svg` 左侧展示的整页 PDF 渲染，由 poppler 的 `pdftocairo` 生成。文字已转为路径，不依赖查看端的字体。

| 文件 | 论文 | 页面 | 对应抽取结果 |
|---|---|---|---|
| `flashattention-p2.svg` | FlashAttention，[arXiv:2205.14135](https://arxiv.org/abs/2205.14135) | 2 | Figure 1 |
| `ppo-p2.svg` | PPO，[arXiv:1707.06347](https://arxiv.org/abs/1707.06347) | 2 | 公式 (3)(4) |
| `ppo-p5.svg` | PPO | 5 | Algorithm 1 |
| `ppo-p6.svg` | PPO | 6 | Table 1 |

## 生成命令

```bash
curl -sL -o fa.pdf https://arxiv.org/pdf/2205.14135
pdftocairo -svg -f 2 -l 2 fa.pdf flashattention-p2.svg

curl -sL -o ppo.pdf https://arxiv.org/pdf/1707.06347
pdftocairo -svg -f 2 -l 2 ppo.pdf ppo-p2.svg
pdftocairo -svg -f 5 -l 5 ppo.pdf ppo-p5.svg
pdftocairo -svg -f 6 -l 6 ppo.pdf ppo-p6.svg
```

`pdftocairo` 属于 poppler（macOS 可用 `brew install poppler` 安装）。论文重排版后，页面尺寸与坐标可能变化，需要重新生成并调整 `tools/build_flow.py` 中的 `clip`。

重新生成流程图：

```bash
python tools/build_flow.py
```

`build_flow.py` 会把本目录的页面与 `docs/comparison/`、`docs/examples/` 中的抽取结果内联进 `docs/flow.svg`，并重写元素 id 以避免冲突；输出是自包含的 SVG，可直接在 GitHub README 中显示。

## 版权

页面内容来自上述论文，版权归原作者所有，按 arXiv 非独占许可使用，不在仓库根目录 MIT 许可范围内。如权利人希望移除相关素材，请开 issue 说明。
