# 示例知识库（fixture）

> **本目录所有文档均为虚构的演示资料。** 机型「LM-Demo」、软件「Studio-Demo」及全部参数、步骤、清单都是为了演示 skill 流程编写的占位内容，不代表任何真实 xTool 产品。
>
> 真实使用时，请在 `config/source_registry.yaml` 里把 `internal-kb` 指向你们的知识库目录，本目录只服务于 `examples/` 下的四个离线示例。

每份文档头部有 frontmatter：`title`、`updated`、`doc_type`、`fixture: true`。
`collect_sources.py` 会把 `title` 当文档标题，`updated` 只是给人看的，脚本记录的是文件修改时间。

| 文件 | 服务的示例 |
|---|---|
| machines/LM-Demo_快速上手指南.md | machine_training、service_troubleshooting |
| machines/LM-Demo_材料参数表_胶合板.md | machine_training |
| unboxing/LM-Demo_包装清单.md | product_unboxing |
| unboxing/LM-Demo_卖点与不可声称事项.md | product_unboxing |
| service/LM-Demo_排障_作业中不出光.md | service_troubleshooting |
| software/Studio-Demo_导入图片与设置图层_v2.3.md | software_tutorial、machine_training |
| sop/复用素材与拍摄通用要求.md | 全部 |
