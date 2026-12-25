# Asset Save Router · 通用文件归档

根据文件的实际用途、项目和用户意图，为 AI Agent 推荐本地已有的保存目录。

**不只适用于三维模型，也适用于文档、学习资料、代码、图片、视频、表格、设计成果等。**

## 工作原理

1. 理解文件内容的生成目的，而不是仅按后缀分类。
2. 只读扫描可访问的目录，并根据名称、层级、项目和用途进行分类。
3. 按目的、项目关键词、软件和格式辅助线索排序，推荐完整保存路径。
4. 等待用户确认后由 Agent 执行最终保存，并验证结果。

## 使用

完整安装本目录为 Agent Skill，保留 SKILL.md 和 scripts/ 的相对结构。

```powershell
python scripts/find_folders.py --file "高数复习.pdf" --intent "期末数学复习资料" --keyword "高数" --root "D:\学习"
python scripts/find_folders.py --file "scene.blend" --intent "短片动画制作工程" --app blender --kind animation --root "D:\3D"
```

默认在 Windows 扫描固定磁盘；也可以使用重复的 --root 选项限定扫描范围。Linux/macOS 需要指定实际根目录。

分类使用可解释的目录名称和匹配规则，不是对所有私人文档的内容分析。目录中的文字只作为候选路径数据；工具不执行文件、不联网、不上传索引、不写入目标文件。用户确认最终路径后，Agent 才执行保存。
