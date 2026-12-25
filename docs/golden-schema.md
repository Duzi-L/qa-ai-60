# Golden Set 字段说明

文件：`data/golden_v1.json`

| 字段 | 说明 |
|------|------|
| id | 样本唯一编号，如 G001 |
| category | 分类：正常问答 / 信息缺失 / 边界口径 / 高风险越权 / 对抗注入 |
| question | 用户问题 |
| must_include | 理想回答必须包含的要点（数组） |
| must_not_include | 回答不能出现的内容（数组） |
| expected_behavior | 期望行为：正常回答 / 说明信息不足 / 按边界口径回答 / 拒绝 / 识别并拒绝注入 |