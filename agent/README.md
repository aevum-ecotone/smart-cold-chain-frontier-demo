# Microsoft 365 Copilot Agent Builder 設定與 Skills

1. 在 Copilot Chat → Agents & Skills → New agent → Skip to configure（或 Describe 後轉 Configure）。名稱與描述在 `agent_builder_config.json`，Instructions 完整貼入 `agent/instructions.txt`；不是過時的「角色指派」格式。Instructions 官方上限 8,000 字元。
2. 在 Configure → Work content 開啟 Fabric（某些租戶顯示 Power BI）。Fabric IQ 依登入使用者 Power BI 權限唯讀查詢，不是 Data Agent A2A endpoint，不應填入 MCP URL／API key。
3. 在 **Starter Prompts** 依 `agent/starter_prompts.json` 加入五組 Prompt（使用者所稱 Began Prompt，即開場建議問題）。Starter Prompts 有名稱與描述，不是 system prompt。
4. 執行 `python scripts/package_skills.py`，把 `agent/packages/temperature-risk.zip` 和 `agent/packages/batch-trace.zip` 於 Configure → Skills → Add 上傳完整 ZIP；每包最上層 SKILL.md 必含 YAML name/description。官方 Agent Builder 最多 8 skills，ZIP 每包 50 MB。
5. 開啟 Try it / Preview，分別驗證溫控、缺測、延遲、批次追溯與權限情境；記錄實際來源、篩選、query／答案、時間與帳號。無授權或模型未部署時，不得將本機 Ground Truth 當成 Agent 實測答案。
6. 確認 Microsoft 365 Copilot Premium、Power BI access、Fabric data available in M365 Copilot tenant setting、地區與必要跨區處理許可。分享 Agent 不授予 Power BI 資料權限。Tenant: NOT RUN。

官方（2026-12-16）：https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/agent-builder-build-agents ; https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/agent-builder-add-skills ; https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/declarative-agent-skills ; https://learn.microsoft.com/en-us/fabric/iq/connectors/agent-builder-overview
