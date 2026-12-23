# P2 安全自查记录

## .gitignore
- 已忽略：`.venv/`、`reports/`、`*.log`、`.env`、`config.local.json`、`run.jsonl`、`__pycache__/` 等。
- `git status` 不再列出这些运行产物和本地配置。

## 配置拆分
- `config.json`：公共配置，可提交。
- `config.local.json`：本机专属配置，不提交，代码优先读取 local 并覆盖公共项。
- 删除 `config.local.json` 后脚本仍能运行，使用 `config.json` 默认值。

## 泄密自查
- 使用 `git log -p` 检查历史，未发现真实 API Key / Token / Password。
- 代码中仅出现 `min_pass_rate`、`base_url` 等非敏感配置；
- 未发现 `.env`、`config.local.json` 中的敏感内容被提交。
- 结论：当前仓库未发现密钥泄露。

## 原则
- 密钥放环境变量或 CI Secrets，不提交到代码仓库。
- 如果误提交，立即吊销/轮换密钥，并使用 `git filter-repo` 或 BFG 清理历史。