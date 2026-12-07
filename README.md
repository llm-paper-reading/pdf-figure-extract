

<p align="center">
  <a href="docs/flow.svg"><img src="docs/flow.svg" alt="全流程：左侧为 4 个 PDF 原文页面，右侧为对应的 SVG 抽取结果" width="1000"></a>
</p>

# pdf-figure-extract


**从 PDF 中抽取插图、表格、公式、算法伪代码及任意框选区域为 SVG / PNG**

[![Claude Skill](https://img.shields.io/badge/Claude-Code%20Skill-blueviolet)](https://code.claude.com/docs/en/skills)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-10b981)](https://agentskills.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

矢量内容输出 **SVG**（推荐），位图内容输出 **PNG**；也支持用 `--clip` 框选任意区域。遵循 [Agent Skills 开放规范](https://agentskills.io)，可安装到 Claude Code、Codex、Cursor、Cline、Gemini CLI 等客户端。

## 1. 能抽取什么


| # | 类型 | 典型内容 | 定位方式 | 示例 |
|---|---|---|---|---|
| 1 | Figure | 架构图、流程图、曲线图等 | 自动识别 `Figure N:` 图注 | <a href="docs/comparison/flash-attention-figure1.svg" title="点击查看抽取结果，来源：FlashAttention"><img src="docs/comparison/flash-attention-figure1.svg" alt="Figure 示例，来自 FlashAttention" height="24"></a> |
| 2 | Table | 实验结果表、消融表等 | `--clip` 指定区域 | <a href="docs/examples/ppo-table1.svg" title="点击查看抽取结果，来源：PPO"><img src="docs/examples/ppo-table1.svg" alt="Table 示例，来自 PPO" height="24"></a> |
| 3 | Algorithm | 算法伪代码 | `--clip` 指定区域 | <a href="docs/examples/ppo-algorithm1.svg" title="点击查看抽取结果，来源：PPO"><img src="docs/examples/ppo-algorithm1.svg" alt="Algorithm 示例，来自 PPO" height="24"></a> |
| 4 | Formula | 单条或连续多条公式 | `--clip` 指定区域 | <a href="docs/examples/ppo-formulas-3-4.svg" title="点击查看抽取结果，来源：PPO"><img src="docs/examples/ppo-formulas-3-4.svg" alt="公式示例，来自 PPO" height="24"></a> |
| — | 其他 | 其他图形、组合内容、特殊排版区域 | `--clip` | — |

Figure 有统一图注，可以自动锚定；其余内容用 `--clip` 框选，**不限类型**——表格、公式、算法伪代码之外的任意矩形区域都可以抽取，包含表头、框线与缩进，不包含图注。所有类型都支持 SVG / PNG 与自动背景。

<details>
<summary><sub>抽取命令（可选，点击展开）</sub></summary>

```bash
curl -sL -o ppo.pdf "https://arxiv.org/pdf/1707.06347"

# Algorithm 1（第 5 页）
python "$SKILL_DIR/scripts/extract_svg.py" ppo.pdf 5 1 ppo-algorithm1.svg --clip "60,455,535,600"

# Table 1（第 6 页；上界要留出表头）
python "$SKILL_DIR/scripts/extract_svg.py" ppo.pdf 6 1 ppo-table1.svg --clip "165,370,430,547"

# 公式 (3)(4)（第 2 页；合并为一个 SVG，右侧编号不包含在 clip 内）
python "$SKILL_DIR/scripts/extract_svg.py" ppo.pdf 2 3 ppo-formulas-3-4.svg --clip "185,446,410,509"
```

</details>

## 2. 主要优势

<table>
<tr>
<td align="center">
<a href="docs/comparison/flashattn_banner.jpg"><img src="docs/comparison/flashattn_banner.jpg" alt="原 JPG" height="120"></a><br>
<sub>👎 原 JPG：1650×645，315 KB（点击看原图）</sub>
</td>
<td align="center">
<img src="docs/comparison/flash-attention-figure1.svg" alt="本技能抽取的 SVG" height="120"><br>
<sub>👍 本技能 SVG：160 KB（约原图 51%），矢量可缩放</sub>
</td>
</tr>
</table>

- **不止 Figure**：架构图、流程图、表格、算法伪代码、公式都能抽；
- **矢量优先**：矢量内容输出 SVG，任意缩放不失真，体积通常也更小；
- **裁切准确且可质检**：以 `Figure N:` 图注为锚点排除图注与正文，PNG 提取后检查四边墨迹，异常以退出码 3 报 WARN；
- **背景自动适配**：默认 `auto`，论文深色底保留、否则补白底，也可强制 `white` / `transparent`；
- **纯本地可复现**：不联网、不上传 PDF，外部命令以 argv 列表调用、不经 shell，可写进 CI。

## 3. 安装

需要 Node.js 22.20+，会按检测到的客户端自动安装：

```bash
npx skills add llm-paper-reading/pdf-figure-extract
```

### 依赖

| 依赖 | 用途 | 安装 |
|---|---|---|
| Python 3.10+ | 运行脚本 | — |
| [PyMuPDF](https://pymupdf.readthedocs.io/) | PDF 解析、渲染 | `pip install pymupdf pillow numpy` |
| [poppler](https://poppler.freedesktop.org/) | `pdftocairo` SVG 转换 | macOS: `brew install poppler` |
| [librsvg](https://gitlab.gnome.org/GNOME/librsvg) | `rsvg-convert`（仅 SVG 边界检查） | macOS: `brew install librsvg` |

脚本以 macOS / Linux 为主；Windows 建议使用 WSL 并安装 poppler、librsvg，确保 `pdftocairo`、`rsvg-convert` 在 `PATH` 中。

## 4. 使用

安装后对 agent 说「从论文抽取 Figure 2」即可自动触发；也可直接调脚本（脚本位于本 skill 目录的 `scripts/` 下）：

```bash
cd /tmp && mkdir work && cd work
curl -sL -o paper.pdf "https://arxiv.org/pdf/2205.14135"

# 换成你的安装路径
SKILL_DIR=~/.claude/skills/pdf-figure-extract

# 矢量图 → SVG（推荐，任意缩放不失真）
python "$SKILL_DIR/scripts/extract_svg.py" paper.pdf 2 1 fig1.svg

# 仅当图中本身是照片 / 扫描位图时用 PNG（自动注入 1.2% 边距，颜色跟随背景；放大受像素限制）
python "$SKILL_DIR/scripts/extract_fig.py" paper.pdf 6 2 fig2.png

# 双栏页 / 特殊图注（Figure 1 |、Fig. 1: 等）→ 显式矩形（pt）
# 例：vLLM 论文第 5 页右栏的 Figure 5
curl -sL -o vllm.pdf "https://arxiv.org/pdf/2309.06180"
python "$SKILL_DIR/scripts/extract_svg.py" vllm.pdf 5 5 fig5.svg --clip "318,40,560,168"

# 批量边界检查（PNG / JPG / SVG / 目录）
python "$SKILL_DIR/scripts/check_border.py" path/to/images/
```

自动锚定只支持 `Figure N:` 图注；表格、算法伪代码和公式用 `--clip` 指定区域（示例见第 1 节），此时 `<fig>` 位置参数仍需提供但会被忽略，统一填 `1`。`--background` 默认 `auto`：论文自带深色底时保留，否则补白底；`transparent` 保持透明。

`extract_fig.py` 与 `check_border.py` 会在四边墨迹比例超阈值（0.3%）时以退出码 3 报 WARN；`extract_svg.py` 负责渲染与裁剪，SVG 边界用 `check_border.py` 复检。

## 5. 工作原理

1. **caption 锚定**：以 `Figure N:` 图注文本行 bbox 为锚点，向「上」合并 image/vector 块并集作为图区，硬停在 caption 之前；表格、算法伪代码与公式用 `--clip` 跳过这一步；
2. **安全边距**：PNG 模式注入 1.2% 边距（颜色跟随背景）后自检四边；SVG 模式检查 caption 命中与输出文件大小，边界用 `check_border.py` 复检；
3. **背景感知**：边界检查以四角颜色估计背景，深色主题图不误报；`auto` 在论文自带深色底时保留，否则补白底。

详细设计、已知坑与对策见 [skills/pdf-figure-extract/SKILL.md](skills/pdf-figure-extract/SKILL.md)。

## 6. 解决的常见抽图问题

- ✂️ **贴边裁剪**：顶部/底部文字被切一半、坐标轴没截全；
- 📰 **混入杂质**：论文自带 caption、正文段落、页眉被裁进图里；
- 🔗 **双栏误判**：把另一栏的图或正文并进同一张图；
- ❌ **图 404**：只写了引用、没产出文件。

## 7. 不适用

- 网页 / 博客截图来源（非 PDF）：贴边只能重新截图；
- 跨页图：需手工处理。

## 8. 目录结构

```text
pdf-figure-extract/
├── plugin.json                  # 通用 Agent Plugins 清单
├── .claude-plugin/              # Claude Code 插件与 marketplace 清单、图标
├── skills/pdf-figure-extract/   # 技能本体（SKILL.md + scripts + Codex 元数据）
├── docs/comparison/             # 效果对比素材与说明
├── docs/examples/               # 表格 / 算法伪代码等额外示例
├── docs/pages/                  # 流程图左侧的 PDF 整页渲染
├── docs/flow.svg                # 全流程图（PDF 页面 → 抽取结果）
├── tools/                       # 开发工具：流程图构建、背景画廊
├── .github/workflows/ci.yml     # CI：测试、plugin 校验、跨工具发现
├── tests/                       # 单元、回归、CLI、README 冒烟、打包校验
├── install.sh                   # 源码安装（软链 / 复制到各 agent 目录）
└── AGENTS.md                    # 给仓库内编码 agent 的约定
```

## 9. License

代码与文档采用 [MIT](LICENSE)。

`docs/comparison/`、`docs/examples/` 与 `docs/pages/` 中的图片来自论文，版权归原作者：FlashAttention 图形复制自 BSD-3-Clause 官方仓库，PPO 图形按 arXiv 非独占许可使用，整页页面渲染同样来自 arXiv PDF，均不在 MIT 许可范围内。详见 [docs/comparison/README.md](docs/comparison/README.md)、[docs/examples/README.md](docs/examples/README.md) 与 [docs/pages/README.md](docs/pages/README.md)。
