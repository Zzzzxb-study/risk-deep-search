# Risk Deep Search (`deep-research`)

> 通用深度搜索与研究技能（Deep Research Playbook）

基于 Paul Klay（`@PaulKlayVC`）《how to become dangerously good at research (16 golden rules)》，并融合麦肯锡七步法、斯坦福横向阅读（Lateral Reading）、哈佛写作中心框架、斯坦福马提尼杯结构（Martini Glass）、*Correlated Errors in LLMs* 跨模型对抗批驳与 EMNLP *ALCE* 引用评估双指标构建。

**核心定位**：默认以**客观求真的纯粹研究**为导向（不预设投资或商业决策目的），同时支持严格围绕**用户输入的特定研究目的**（学术综述、技术选型、政策评估、写作考据、产品或商业分析等）定制工作流。把**问题界定、预注册方法论、信源独立性溯源、2×2 对称样本对照、替代解释反证、失效边界测算与 ALCE 精准引用审计**设为硬门禁，在输出结论前先主动尝试推翻自己的假设。

---

## 三种运行模式

| 模式 | 适用场景 | 核心产出 |
| :--- | :--- | :--- |
| **模式 A：完整深度研究** | 系统性深度研究（默认为**纯粹研究/真相探寻**，或严格围绕**用户指定的研究目的**展开） | 立项与预注册方法论 + 8 阶段完整研究报告（含失效边界与数据探索附录） |
| **模式 B：研究审计模式** | 复核已有文章、学术综述、技术白皮书、行业报告或 AI Deep Research 输出 | 16 条法则逐项排雷 + 信用评级 + 最小修补清单 |
| **模式 C：轻量深搜模式** | 单一具体问题快查、多方事实核实、技术方案或观点对比 | 结论先行 + 独立信源谱系 + 反证检验 + ALCE 核验表 |

---

## 8 阶段工作流（覆盖 16 条黄金法则）

1. **阶段 0（Rule 1）**：锁定研究目的（默认纯粹研究 / 或按用户输入目的）与问题边界
2. **阶段 1（Rules 2–3）**：寻找“张力点”提炼非显而易见问题 + 按「解释力/影响度 × 可验证度」剪枝
3. **阶段 2（Rule 8 · 硬门禁 Gate 1）**：看结果前先锁定样本/文献标准、时间窗口、指标口径与缺失处理规则
4. **阶段 3（Rules 4–7）**：二/三级建图 $\rightarrow$ 一手取证 $\rightarrow$ 斯坦福横向阅读 $\rightarrow$ 信源独立性折叠（$N_{\text{indep}}$）$\rightarrow$ 双向引文深搜
5. **阶段 4（Rules 9–11 · 硬门禁 Gate 2）**：2×2 对称样本矩阵（含阴性/失败对照）$\rightarrow$ 钢人化替代解释攻防 $\rightarrow$ 结论失效边界/反转条件
6. **阶段 5（Rule 15）**：跨模型 / 独立子代理对抗审校（防同源误差，分歧回溯一手原数据）
7. **阶段 6（Rule 16 · 硬门禁 Gate 3）**：EMNLP ALCE 双指标引用审计（Citation Recall × Citation Precision）
8. **阶段 7（Rules 12–14）**：哈佛三步引言 + 主张/证据/含义分析（旧知引新知）+ 结论型标题与马提尼杯结构，支持一键导出 **HTML / Word（`.docx`） / PDF**

---

## 目录结构

```text
.
├── README.md
├── SKILL.md                                  # 技能主入口指令
├── scripts/
│   └── export_report.py                      # 一键导出单文件 HTML / Word (.docx) / A4 PDF
├── references/
│   ├── source-and-search-protocol.md         # Rules 4–7：分层取证、横向阅读、独立性与双向引文
│   ├── analysis-and-falsification.md         # Rules 8–11：预注册门禁、2×2 对照、反证与失效边界
│   ├── ai-verification-and-audit.md          # Rules 15–16 & 模式 B：对抗审校与 ALCE 引用审计
│   └── writing-and-visualization.md          # Rules 12–14：哈佛引言、叙事流、马提尼杯与多格式交付
└── templates/
    ├── research-brief-template.md            # 研究立项书与预注册方法论模板
    ├── research-report-template.md           # 深度研究报告模板
    └── research-audit-template.md            # 研究报告独立审计模板
```

---

## 安装与使用

### 方式 1：通过 `skills` CLI 安装

```bash
npx skills add Zzzzxb-study/risk-deep-search
```

### 方式 2：直接克隆到工作区或个人技能目录

```bash
# 安装到当前项目的 Antigravity / Agent 技能目录
git clone https://github.com/Zzzzxb-study/risk-deep-search.git .agents/skills/deep-research

# 或安装到个人全局技能目录
git clone https://github.com/Zzzzxb-study/risk-deep-search.git ~/.agents/skills/deep-research
```

### 触发示例

- **纯粹研究（模式 A 默认）**：「用 `deep-research` 模式 A 深度研究：为什么多智能体系统在长链路生产任务中的可靠性往往远低于基准测试表现？」
- **指定目的研究（模式 A 定制）**：「用 `deep-research` 模式 A 调研当前主流开源 RAG 检索引擎的真实延迟与召回边界——研究目的：为我团队的技术选型提供依据。」
- **研究审计（模式 B）**：「用 `deep-research` 模式 B 审计下面这份研究报告，检查是否存在同源引用、幸存者偏差与引用失真。」
- **轻量深搜（模式 C）**：「用 `deep-research` 模式 C 核查这篇论文关于某基准数据集的结论是否被后续研究复现或推翻。」

### 多格式报告导出（HTML / Word / PDF）

技能内置本地导出脚本（依赖 Python `markdown`、`beautifulsoup4`、`python-docx` 及系统 Chrome/Edge 或 Playwright，无需 Pandoc）：

```bash
python scripts/export_report.py <报告路径.md> --formats html,docx,pdf
```
