# 端到端重現與資料驗收

1. 依根目錄 README 安裝 Python 3.12.16、Faker 38.2.0、pyarrow 25.0.1，固定 20261216 seed，生成資料並執行 45 條獨立檢查、build_mart、兩包 Skills、semantic model 生成器。
2. 依 `semantic/README.md` 取得 Fabric workspace、SKU/region，建立 Lakehouse 上傳 CSV/Parquet/health，附加 Notebook 執行 typed load，再在 Power BI Tabular tool 產生/設定來源/發布模型。執行 `semantic/validation.dax` 對照 Ground Truth 與時間維度。
3. 依 `ontology/README.md` 以 Preview 自 Semantic Model 生成 Entity types，補 15 關聯與 time series；以真實 Query 核對所有 key 和數值。
4. 依 `agent/README.md` 在 Microsoft 365 Copilot Agent Builder Configure 填入 Name/Description/Instructions，開啟 Work content Fabric，上傳兩個 ZIP Skills，加入 5 個 Starter Prompts。Try it 問 6,120 受影響運單、3,240 缺漏、2,880 延遲以及 B00016 追溯，但只有來源查詢實際成功才能認列 PASS。
5. 依 `docs/live_acceptance.md` 保存 Tenant/使用者/時間/來源/實際答案/RLS/OLS 證據。管理員需核可 Fabric/Power BI 存取、M365 Copilot Premium、跨區資料設定。Agent Builder 直接 A2A→Fabric Data Agent 保持 UNCONFIRMED，另行研究不能冒充成功。

本專案受版本控管的是可重現的 source/config/tests，3,542,414 筆資料按命令產生、不把大量 Parquet 納入 Git。這是重現成本與 Git checkout 的取捨，CI 需在 GitHub Actions 真正跑過後才可宣稱 CI PASS。
