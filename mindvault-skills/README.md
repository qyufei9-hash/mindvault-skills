<div align="center">

# MindVault Skills

**让 AI Agent 更好地存储、记忆和搜索信息。**

*An open-source collection of skills for file storage, persistent memory, and information retrieval in AI agents.*

</div>

---

## 项目介绍 · Overview

MindVault Skills 是一个面向 AI Agent 的开源技能集合，旨在让 AI 不只会回答问题，也能有条理地保存文件、管理跨会话记忆，并在需要时快速找回已有的信息。

本项目将不同能力拆分为独立、可组合的 Skill。开发者可以按需使用其中某一项能力，也可以将多个 Skill 与自己的 Agent 工作流结合。

## 功能目录 · Skill Categories

| 分类 | 目标 | 典型用途 |
| --- | --- | --- |
| **Storage · 文件存储** | 规范保存、分类和管理文件 | 将生成的文档、模型、代码等归档到指定位置 |
| **Memory · 记忆管理** | 保存、查找、更新持续使用的上下文 | 管理用户偏好、项目进度、决策与长期知识 |
| **Search · 智能检索** | 根据任务需求找到已有文件和相关信息 | 按文件名、关键词或内容进行查找与召回 |

> 上表描述项目定位和目标。实际可用功能以仓库内各 Skill 的 `SKILL.md` 及其测试结果为准。

## 已收录技能 · Available Skills

- [Asset Save Router](skills/storage/asset-save-router/)：通用意图驱动文件归档：扫描、分类并推荐文档、代码、设计资产及其他文件的已有保存目录，经确认后保存。

## 目录与技能说明 · Repository Layout

建议以分类组织独立 Skill。下面是目录组织示例，并不代表当前已完成的文件清单：

```text
mindvault-skills/
├── README.md
├── LICENSE
├── skills/
│   ├── storage/
│   │   └── <skill-name>/
│   │       └── SKILL.md
│   ├── memory/
│   │   └── <skill-name>/
│   │       └── SKILL.md
│   └── search/
│       └── <skill-name>/
│           └── SKILL.md
└── docs/
```

每项 Skill 的说明应包含用途、触发条件、操作流程、依赖及限制；有需要时可以附上脚本、参考资料和示例。

## 使用方法 · Getting Started

1. 下载或克隆本仓库。
2. 在功能目录中选择所需的 Skill，阅读对应的 `SKILL.md`。
3. 根据所用 Agent 的 Skill 加载方式安装，检查该 Skill 的依赖和权限要求。
4. 在测试文件夹中先验证功能，再用于真实项目。

不同 Agent 对 Skills 的支持和安装方式可能不同，请以具体客户端及 Skill 说明为准。

## 设计原则 · Design Principles

- **模块化**：每个 Skill 聚焦一类明确任务，便于独立使用和扩展。
- **本地优先**：优先使用用户明确指定的存储位置，不将用户的私人数据上传至公开仓库。
- **可控**：需要读取、写入、覆盖、移动或删除文件时，遵守用户授权及 Agent 的权限策略。
- **可检索**：通过清晰的文件结构、命名和元数据，让保存的信息可以被再次找到。
- **可维护**：记录使用方法与适用边界，避免依赖未说明的私有配置或隐藏状态。

## 隐私与安全 · Privacy & Safety

本仓库面向公开分享 Skill 源码及说明。请勿提交真实聊天记录、私人记忆、个人文件、API Key、访问令牌或其他敏感凭据。测试应使用脱敏或虚构数据。

运行 Skill 前，请阅读其操作权限；对覆盖、删除及向外部服务发送信息等操作，应保留符合用户授权范围的确认机制。

## 参与贡献 · Contributing

欢迎通过 Issue 提出功能建议与问题反馈，通过 Pull Request 贡献新 Skill 或改进现有 Skill。

提交新 Skill 时，建议提供：

- 一个清晰的名称及独立的 `SKILL.md`。
- 安装要求、操作示例与适用场景。
- 安全边界、已知限制及可复现的测试。
- 不包含真实用户数据或敏感凭据的示例文件。

## 许可证 · License

本项目采用 MIT 许可证，详见 [LICENSE](LICENSE)。

---

**MindVault Skills** · Store with structure. Remember with context. Retrieve with purpose.
