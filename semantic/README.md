# Fabric Power BI Semantic Model 實體實作與部署邊界

`model_contract.json` 是完整 12 張表／欄位／型別、14 條關聯、14 項 Measure 的契約。`build_model.py` 會輸出 Import-mode TMSL model.bim，供支援 JSON TMSL／TOM 的 Power BI 編輯工具匯入與部署；**沒有聲稱在 Fabric 租戶驗證該 JSON 已能直接匯入成功**。

1. 執行 README 生成與驗證 3542414 筆，再執行 build_mart.py；資料檔未追蹤 git，需重新產生。
2. 在 Fabric 測試 Lakehouse `Files/coldchain/data/` 放 CSV／Parquet，`Files/coldchain/evidence/` 放 shipment_health.csv。附加 Notebook 執行 `code/fabric_lakehouse_load_typed.py`（會覆寫 `cc_*` Delta tables），先確認 UTC session 與資料型別。
3. 在 Lakehouse SQL analytics endpoint 取得 server/database，執行 `python semantic/build_model.py --server '<endpoint>' --database '<database>'` 產生 model.bim；在支援 TOM/TMSL 的模型工具設定 Import credentials，確認關聯的作用狀態與單向篩選。發佈後刷新模型。
4. 在 DAX Query View 執行 `semantic/validation.dax`，比較本機 Ground Truth：Shipments 36000，Observed 3378240，Expected 3456000，Missing 77760，Out of Range 136800，Excursion Shipments 6120，Gap Shipments 3240，Delayed Shipments 2880。標記執行使用者、workspace、模型、UTC 和數值。
5. 批次追溯有多對多橋接表 ShipmentBatches；Measures 使用 TREATAS，禁止直接將批次與運單、ShipmentHealth 所有關聯打開雙向篩選。Nodes 同時代表起迄點，預設 destination active、origin inactive；Sensors→Readings/Event 的關聯為 inactive，避免 Vehicle/Shipment 多條篩選路徑。
6. 部署後測 RLS/OLS 與使用者 Power BI 授權。所有 Fabric/SQL/Tabular 模型實際執行均 **NOT RUN**。

Microsoft Learn（查核 2026-12-16）：https://learn.microsoft.com/en-us/rest/api/fabric/articles/item-management/definitions/semantic-model-definition ; https://learn.microsoft.com/en-us/fabric/data-engineering/lakehouse-sql-analytics-endpoint ; https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-how-to
