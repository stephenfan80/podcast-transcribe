# STT 修正词典

每次转录完成后，将新发现的错误词补充到对应分区。

**置信度标记：**
- ✅ 已确认正确（出现多次或用户校对过）
- ⚠️ 上下文依赖（同一词在不同语境下含义不同，必须结合语境判断）
- ❓ 待用户校对（不确定，已标注推测理由）

---

## 通用词（所有播客适用）

| STT 原始识别 | 修正后 | 置信度 | 判断依据 |
|------------|--------|:------:|---------|
| AZN / AZNZ / 安珍 | Agent | ✅ | AI 自主任务上下文，base 模型高频错误 |
| SARS / 撒斯 | SaaS | ✅ | 软件商业模式讨论 |
| 扣的 / 考核扣的 / 柯丁震 | Claude Code | ✅ | AI 编程工具上下文 |
| OpenCloud / Open Cloud | Claude Code | ⚠️ | 需确认上下文提到 Anthropic/Opus/Skills |
| Mannus / Minus | Manus | ✅ | 知名 AI Agent 产品 |
| Bunner Karl / Mann Karl / Kerser | Cursor | ✅ | AI 编程 IDE |
| Cold Rabbit | CodeRabbit | ✅ | AI 代码 review 工具 |
| Practive / Practice Agent | Proactive Agent | ✅ | AI 主动性讨论 |
| CodeN / 扣电 | Coding | ✅ | 编程能力 |
| CLA / 拉椅丁 | CLI | ✅ | 命令行工具 |
| 透明脑架 / 透明 | 开源（open source） | ⚠️ | 需看上下文 |
| Open Club / Open课 | 开源 或 具体产品名 | ⚠️ | 不要默认改成 Claude Code，先看语境 |
| 归谷 / GUI谷 | 硅谷（Silicon Valley） | ✅ | 地名 |
| Linear / Ninia | Linear | ✅ | 项目管理工具 |
| Answer Epic / Andropy / Andy | Anthropic | ✅ | AI 公司名 |
| OPS / Ops | Opus | ✅ | Claude 模型系列（如 "Opus 4.5"） |
| Sonyer | Sonnet | ✅ | Claude 模型系列 |
| 克拉拉 | Claude | ✅ | AI 模型名 |
| 麦塔 | Meta | ✅ | 公司名 |
| 偷肯 / 头肯 / 偷客 | Token | ✅ | AI Token 消耗 |
| 全线 | 权限 | ✅ | Permissions，企业安全上下文 |
| CAM | CRM | ✅ | Customer Relationship Management |
| 无线画布 | 无限画布 | ✅ | Infinite Canvas |
| 报词 | 爬虫 | ✅ | Crawler/Bot |
| 杀核 | 沙盒 | ✅ | Sandbox |
| 省核 | 生成 | ✅ | Generation，AI 生成上下文 |
| 叠待 / 跌在 | 迭代 | ✅ | Iteration |
| 压保 | 押宝 | ✅ | Bet on |
| 自顾 | 自雇 | ✅ | Self-employed |
| 百里 / 百龄 | 白领 | ✅ | White collar |
| 勞耿 / 老耿 | 老梗 | ✅ | Old joke/meme |
| 我们可到（反复出现） | AI Coworker / Operator | ⚠️ | 产品品类名，需看上下文判断 |
| 留存 / 流存 | 留存 | ✅ | Retention（字形近似） |
| 舒服 Junior | Super Junior | ✅ | 韩国男团名（玩笑语境） |

---

## AI / 模型训练专题

| STT 原始识别 | 修正后 | 置信度 | 判断依据 |
|------------|--------|:------:|---------|
| 迪普麦 / 迪普 Mind / DeepMine | DeepMind | ✅ | Google DeepMind |
| 谷歌迪普 | Google DeepMind | ✅ | 同上 |
| 强化学 / 强化 | 强化学习（Reinforcement Learning） | ✅ | AI 训练方法 |
| RLHF / RLF / 人反馈 | RLHF | ✅ | 人类反馈强化学习 |
| RLVF / 可验证奖励 / 验证奖励 | RLVF（Verifiable Feedback） | ✅ | 可验证奖励强化学习 |
| 合成数 | 合成数据（Synthetic Data） | ✅ | 数据生成方法 |
| 预训练 / 预练 | 预训练（Pretraining） | ✅ | 模型训练阶段 |
| 微调 / 微词 | 微调（Fine-tuning） | ✅ | 模型训练阶段 |
| 大魔型 / 大末型 | 大模型（LLM） | ✅ | AI 模型规模讨论 |
| Sweepon / SWE邦 / SWE碰 / 三维苯 | SWE-bench | ✅ | 代码能力评测基准 |
| 哈奈斯 / Harness框 / harnessed | Harness | ✅ | Agent 脚手架框架 |
| 思维链 / 推理链 | Chain of Thought（CoT） | ✅ | LLM 推理方法 |
| 内化 / 内化思维 | CoT 内化（Internalizing CoT） | ✅ | 把推理链整合进模型训练 |
| 感知门 / 感知闸 | Sentience Gate | ✅ | AGI 定义讨论（感知/意识阈值） |
| 代码补全 / 补全 | 代码补全（Code Completion） | ✅ | 编程 AI 功能 |

---

## 待用户校对 ❓

> 以下条目不确定，记录原始识别、推测值和首次出现的上下文，等待校对后移入上方表格。

| STT 识别 | 推测值 | 上下文描述 | 首次出现 |
|---------|--------|-----------|---------|
| （暂无） | | | |

---

## 维护记录

| 日期 | 新增条目 | 来源播客 |
|------|---------|---------|
| 2026-03-24 | 初始建档，从 SKILL.md 整合 + DeepMind 播客新增词条 | 谷歌DeepMind研究员揭秘Coding模型炼制之道 |
