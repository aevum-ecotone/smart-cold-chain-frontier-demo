# 分層驗收：已實測與待租戶執行

| Test ID | 層次 | 驗收查詢／作業 | 期望 | 狀態 | 執行證據 |
|---|---|---|---|---|---|
| T-01 | Faker | 固定 seed=20261216，36000 運單 | 3,542,414 列 | 本機 PASS | 原始 ZIP evidence/test_summary.json 45/45 |
| T-02 | Ground Truth | 運單數 | 36,000 | 本機 PASS | 獨立 validate.py 的 Ground Truth |
| T-03 | Ground Truth | 越界讀值與運單 | 136,800／6,120 | 本機 PASS | 獨立 validate.py |
| T-04 | Ground Truth | 缺漏運單/延遲運單 | 3,240／2,880 | 本機 PASS | 獨立 validate.py |
| T-05 | Semantic Model | DAX validation.dax | 36,000/3,378,240/77,760/136,800/6,120/3,240/2,880 | NOT RUN | `[待填：模型 ID／DAX 結果／UTC／使用者]` |
| T-06 | Ontology | Entity/Property/Relationship/Metric/binding | 12 types, 15 relations + time series；實測需逐一核對 | NOT RUN | `[待填：Ontology UI、查詢與實際輸出]` |
| T-07 | Agent Builder | 勾選 Fabric，問總運單 | 若有權限並接對模型回 36,000；否則說明無法確認 | NOT RUN | `[待填：Try it transcript 與來源]` |
| T-08 | Agent Skills | 上傳兩個 ZIP，測溫控與批次 | 正確載入、引用已授權來源與 KPI | NOT RUN | `[待填：技能清單截圖與 Try it]` |
| T-09 | Starter Prompts | 五組開場提示 | 顯示可點擊的名稱與描述 | NOT RUN | `[待填：Configure / 新對話截圖]` |
| T-10 | Security | 受限／授權使用者各問同批次 | RLS/OLS 範圍不同，不洩漏 | NOT RUN | `[待填：兩帳號的回答和權限清單]` |
| T-11 | Fabric Data Agent | 查 Semantic Model 或可用來源 | 須額外實測 SQL/DAX 路徑 | NOT RUN | `[待填：資料來源、查詢、結果]` |
| T-12 | A2A | Agent Builder 直接呼叫 Fabric Data Agent | 不預設支援；需官方路徑與真正呼叫 trace | UNCONFIRMED | `[待填：官方／產品證據]` |

所有租戶端驗收必須記錄日期（UTC）、使用者、workspace、region、SKU、授權、模型/Ontology/Agent ID、問句、查詢、實際輸出、Ground Truth、是否 PASS 與失敗原因。不要把本機 KPI 當作 Fabric 查詢的實際輸出。
