---
name: cold-chain-temperature-risk
description: 分析冷鏈運單溫控越界、感測缺漏與延誤，依授權 Power BI 來源提供可核對結果。
---
# 冷鏈溫控與配送風險分析
1. 確認使用者期間、運單與客戶篩選，不假設資料是即時的。
2. 透過 Agent Builder Fabric 能力僅查詢使用者有權的 Power BI 模型與報表。
3. 優先採用 Shipment Count、Excursion Shipments、Gap Shipments、Delayed Shipments、Observed Readings、Out of Range Readings 等模型 KPI。
4. 模擬門檻：讀值 <2°C 或 >8°C 即越界，至少一筆越界的運單即受影響；不能稱持續 300 秒事件。缺漏不能當 0°C；延遲由實際/預計抵達 UTC 比較。
5. 回覆 KPI／時間篩選／值／單位／來源／資料更新時間（若未知須註明）。不以 Ground Truth 偽裝線上查詢；不可宣稱品保放行或合法合規。
6. 無資料、無權限或查詢失敗時說明無法確認。技能不直接呼叫外部 API。
