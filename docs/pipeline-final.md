# 测试流水线

```text
代码提交
   │
   ▼
[阶段1 接口测试]
   │ 输入：data/cases.json、config.json
   │ 输出：接口用例结果（passed/error）
   │ 失败 → 停止，写 run_summary.txt
   ▼
[阶段2 UI 测试]
   │ 输入：data/ui_cases.json、pages/todo_page.py
   │ 输出：UI 用例结果、失败 trace/截图
   │ 失败 → 停止，写 run_summary.txt
   ▼
[阶段3 生成报告]
   │ 输入：reports/result.json、run_meta.json
   │ 输出：reports/report.html
   │ 失败 → 停止
   ▼
[阶段4 质量门禁]
   │ 输入：result.json、config.json 的 min_pass_rate
   │ 输出：通过 / 拦截，写入 run_summary.txt
   ▼
结果：放行 或 阻断


