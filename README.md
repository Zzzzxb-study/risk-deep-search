# Risk Deep Search (`deep-research`)

> 决策级深度搜索与研究技能（Decision-Grade Deep Research Playbook）

基于 Paul Klay（`@PaulKlayVC`）《how to become dangerously good at research (16 golden rules)》，并融合麦肯锡七步法、斯坦福横向阅读（Lateral Reading）、哈佛写作中心框架、斯坦福马提尼杯结构（Martini Glass）、*Correlated Errors in LLMs* 跨模型对抗批驳与 EMNLP *ALCE* 引用评估双指标构建。

**核心理念**：AI 天生擅长收集和摘要海量信息，但如果不加约束，往往把“看似合理的回音室噪音”包装成结论。本技能把**问题界定、预注册方法论、信源独立性溯源、2×2 幸存者偏差对照、替代解释反证、反转阈值测算与 ALCE 精准引用审计**设为硬门禁，在输出结论前先主动尝试推翻自己的假设。

---

## 三种运行模式

| 模式 | 适用场景 | 核心产出 |
| :--- | :--- | :--- |
| **模式 A：完整深度研究** | 行业/公司/技术深度调研、投资判断、重大战略决策 | 立项与预注册方法论 + 8 阶段完整决策报告（含反转阈值与数据附录） |
| **模式 B：研究审计模式** | 复核已有研究报告、BP 或其他 AI Deep Research 输出 | 16 条法则逐项排雷 + 信用评级 + 最小修补清单 |
| **模式 C：轻量深搜模式** | 单一问题快查、多方事实核实、技术方案对比 | 结论先行 + 独立信源谱系 + 反证检验 + ALCE 核验表 |

---

## 8 阶段工作流（覆盖 16 条黄金法则）

1. **阶段 0（Rule 1）**：界定真实问题与决策背景（谁用、做什么决策、为何此刻、现实约束与忽略边界）
2. **阶段 1（Rules 2–3）**：寻找“张力点”提炼非显而易见问题 + 按「影响度 × 可控度」剪枝
3. **阶段 2（Rule 8 · 硬门禁 Gate 1）**：看结果前先锁定样本标准、时间窗口、指标口径与缺失处理规则
4. **阶段 3（Rules 4–7）**：二/三级建图 $\rightarrow$ 一手取证 $\rightarrow$ 斯坦福横向阅读 $\rightarrow$ 信源独立性折叠（$N_{\text{indep}}$）$\rightarrow$ 双向引文深搜
5. **阶段 4（Rules 9–11 · 硬门禁 Gate 2）**：2×2 幸存者偏差对照矩阵 $\rightarrow$ 钢人化替代解释攻防 $\rightarrow$ 反转阈值（Switching Value）
6. **阶段 5（Rule 15）**：跨模型 / 独立子代理对抗审校（防同源误差，分歧回溯一手原数据）
7. **阶段 6（Rule 16 · 硬门禁 Gate 3）**：EMNLP ALCE 双指标引用审计（Citation Recall × Citation Precision）
8. **阶段 7（Rules 12–14）**：哈佛三步引言 + 主张/证据/含义分析（旧知引新知）+ 结论型标题与马提尼杯结构

---

## 目录结构

```text
.
├── README.md
├── SKILL.md                                  # 技能主入口指令
├── references/
│   ├── source-and-search-protocol.md         # Rules 4–7：分层取证、横向阅读、独立性与双向引文
│   ├── analysis-and-falsification.md         # Rules 8–11：预注册门禁、2×2 对照、反证与反转阈值
│   ├── ai-verification-and-audit.md          # Rules 15–16 & 模式 B：对抗审校与 ALCE 引用审计
│   └── writing-and-visualization.md          # Rules 12–14：哈佛引言、叙事流与马提尼杯结构
└── templates/
    ├── research-brief-template.md            # 研究立项书与预注册方法论模板
    ├── research-report-template.md           # 决策级深度研究报告模板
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

# 或安装到 Claude Code / 通用个人技能目录
git clone https://github.com/Zzzzxb-study/risk-deep-search.git ~/.agents/skills/deep-research
```

### 触发示例

- **模式 A（完整深研）**：「用 `deep-research` 模式 A 深度调研：当前国内环境下是否还能支持保险科技公司创业？」
- **模式 B（研究审计）**：「用 `deep-research` 模式 B 审计下面这份行业研报，检查是否存在同源引用、幸存者偏差与引用失真。」
- **模式 C（轻量深搜）**：「用 `deep-research` 模式 C 核查某开源框架在生产环境的性能基准与真实局限。」
