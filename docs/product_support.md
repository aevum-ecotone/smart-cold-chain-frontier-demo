# Microsoft 產品支援與架構邊界（2026-12-16 查核）

| 元件/能力 | 支援狀態與條件 | 本專案驗證 |
|---|---|---|
| Microsoft 365 Copilot Agent Builder | Configure: Name/Description/Instructions、Knowledge、Starter Prompts；可自 Describe 產生。Instructions 上限 8,000 字元；無必要「角色指定」語法。 | UI NOT RUN |
| Agent Builder Agent Skills | 可自然語言建立或上傳 ZIP；SKILL.md 頂層 YAML name/description；Agent 最多 8 skills、每 ZIP 最多 50 MB。 | 本機打包及靜態測試 PASS；租戶上傳 NOT RUN |
| Agent Builder Fabric IQ | GA，Work content → Fabric（部分顯示 Power BI），查詢登入者可存取的 Power BI 報表／Semantic Model，唯讀。 | 租戶 NOT RUN |
| Microsoft Fabric Semantic Model | 可用 Power BI Tabular 模型管理和 SQL endpoint / Import 或合適的 Direct Lake 管道。 | model.bim 模板可生成；live 部署 NOT RUN |
| Fabric Ontology | Preview，可從 Semantic Model 生成 Entity/Properties/Relationships/Metrics，手動補時序 binding；需 capacity、權限、租戶設定。 | 映射規格完成；live NOT RUN |
| Fabric Data Agent | 可依官方支援來源驗證 SQL/KQL/DAX；不能假設 semantic-bound ontology Data Agent 無限制。 | NOT RUN |
| Agent Builder A2A → Fabric Data Agent | 不能單憑 Builder 「新增 Agent 與技能」就判定可直接連線；此路徑不宣稱支援或完成。 | 未確認／未執行 |

Agent Builder Fabric 需要建置者及使用者適用的 Microsoft 365 Copilot Premium、既有 Power BI 授權與存取權、管理員允許 Agent Builder 及 Fabric data available in M365 Copilot。某些容量地理位置需要允許資料在美國或歐洲 Azure OpenAI 處理。Fabric IQ 不支援 Power BI paginated reports、dashboards、top-level apps；分享 Agent 不授予 Power BI 許可。需用兩種權限身分測 RLS/OLS。

官方文件：
- https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/agent-builder-build-agents
- https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/agent-builder-add-skills
- https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/declarative-agent-skills
- https://learn.microsoft.com/en-us/fabric/iq/connectors/agent-builder-overview
- https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-generate-from-semantic-models
- https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-create-relationship-types
- https://learn.microsoft.com/en-us/rest/api/fabric/articles/item-management/definitions/semantic-model-definition

以上來源描述產品能力，不代表本租戶授權/區域/權限已符合；其驗證須在實際環境完成。
