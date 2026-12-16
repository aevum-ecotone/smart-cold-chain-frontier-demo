# Enterprise Architecture Design Authority — 智慧冷鏈 Frontier MVP（2026-12-16）

## Executive summary / Decision

決策：🔴 Not Ready（指租戶端 E2E／生產營運），成熟度 Developing。核心商業目標是以合成數據驗證偏溫、缺測、延遲與批次追溯，主要使用者是物流、倉儲、品保與治理管理員；缺少真實租戶授權與 DAX/Agent 回答證據，不可視為上線就緒。

## Scorecard（各 0–5，自訂內部評分，非 Microsoft 官方量表）

Business 4；Experience 3；Agent architecture 3；Knowledge 4；AI 3；Integration 2；Security 2；Governance 2；Operations 2；Scalability 4；Maintainability 4；Responsible AI 4。合計 37/60 = 61.7/100；缺證視為低就緒，而非否定產品能力。

## Assessment pillars

- Business：以運輸異常、批次追溯決策為主；2–8°C 是 Demo 假設，現場需產品專屬門檻。
- Experience：Agent Builder Configure 的 Instructions、Starter Prompts、Skills 已設計，Try it 尚未實測。
- Agent：選 Microsoft 365 Copilot Agent Builder + Fabric IQ，不用 Copilot Studio 取代；A2A Data Agent 未證實。
- Knowledge：SQL/Delta→Power BI Semantic Model 作為數據真值；不要把百萬筆時序數據當 embedded docs。
- Integration：Power BI 第一路徑 GA，但 Ontology Preview、Data Agent 和 A2A 為獨立實測項。
- AI：明確未知、權限不足與查詢失敗的處理，禁止補估。
- Platform/Scalability：Parquet 分批寫入；租戶載入、refresh/容量/效能未測。
- Security & Governance：RLS/OLS、最小權限、cross-geo 和 Premium 授權需稽核。
- Operations：CI 的本機品質與模型契約 gate，Fabric runtime log／安全審計未建。
- Future：Schema 與 Agent Instructions 分離，Skill 以 ZIP 獨立維護，維持擴展性。

## Risks / anti-patterns / ADR

- Critical：把 Agent Builder Fabric 視為可直呼 Data Agent A2A → Demo 失真。ADR-01：先沿官方 Fabric IQ→Power BI GA 主路徑，Data Agent 設獨立試驗；收益是可驗證且不誤稱互通。
- High：RLS/OLS 與帳號授權未實測 → 可能越權。ADR-02：每位使用者 Entra/Power BI 身分唯讀及正反測試；收益是維持資料隔離。
- High：時序/事件 join 產生乘法重複 → KPI 偏高。ADR-03：每單 ShipmentHealth 彙總，Batch 由 TREATAS 驗證；收益是決策可信度。
- High：把所有食品門檻視為 2–8°C → 錯誤合規結論。ADR-04：標 Demo 假設，產品正式規則需品保核准。
- Medium：缺 capacity、cross-geo consent、refresh 與觀測紀錄 → 無法評估成本/可靠性。ADR-05：使用租戶 gate 收集 SKU/時間/查詢證據；收益是可治理、可稽核。

## Build readiness / prioritized actions

本機重現與測試資料可供開發驗證，但租戶端應先確認 capacity/region/授權與安全，依 `docs/live_acceptance.md` 依序執行 DAX、Ontology binding、Agent Builder Skill/Prompts 與兩身分授權測試。沒有實際輸出前所有 Tenant gate 維持 NOT RUN。決策維持 **🔴 Not Ready**。
