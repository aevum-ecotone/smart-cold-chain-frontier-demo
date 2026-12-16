# 智慧冷鏈 Frontier Demo MVP — Microsoft 365 Copilot Agent Builder

本專案的核心資料規模為 3,542,414 筆合成資料（36,000 筆運單、3,378,240 筆溫度讀值等），Python 3.12.16、Faker 38.2.0、pyarrow 25.0.1、seed=20261216。本機原始資料品質 45/45 項檢核通過；Microsoft Fabric、Ontology 與 Agent Builder 租戶端 **尚未部署或驗證**。

工作路徑：Faker → Fabric Lakehouse Delta tables → Power BI Semantic Model → Microsoft 365 Copilot Agent Builder `Work content: Fabric`（部分介面稱 Power BI）。Fabric Ontology (Preview) 為獨立設計與租戶驗證路徑；Agent Builder 直接 A2A 呼叫 Fabric Data Agent **尚未證實**。

## 可重現命令

```bash
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python code/generate.py --out data --shipments 36000 --seed 20261216
python code/validate.py --data data --evidence evidence
python code/build_mart.py --data data --evidence evidence
python scripts/package_skills.py
python -m unittest discover -s tests -p 'test_*.py' -v
python semantic/build_model.py --server '<LAKEHOUSE_SQL_ENDPOINT>' --database '<LAKEHOUSE_SQL_DATABASE>'
```

大資料檔須由生成器重建，不列入 git：`data/*.csv`、`data/*.parquet`。資料均屬模擬，不可代表真實溫控法規或品保放行。模型產生的 `model.bim` 需在支援 TOM/TMSL 的 Power BI 工具部署，未宣稱直接用 JSON 匯入 Agent Builder。

配置位置：`semantic/` 包含 12 表模型契約、14 KPI、關聯和 model.bim 生成；`ontology/` 包含 12 類實體、關係與時序繫結；`agent/` 包含 Configure Instructions、Starter Prompts（使用者所稱 Began Prompt）與兩組 SKILL.md；`code/` 包含 Faker 生成、資料檢查、集計和 Fabric notebook；`docs/` 說明建置、限制與官方來源。

技術依據（2026-12-16）：https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/agent-builder-build-agents ; https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/agent-builder-add-skills ; https://learn.microsoft.com/en-us/fabric/iq/connectors/agent-builder-overview ; https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-generate-from-semantic-models
