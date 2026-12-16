# 冷鏈業務情境與 MVP 驗收

本 Demo 以食品冷藏運送示例（全部是合成資料）呈現供應商、產品、批次、物流節點、冷凍車、感測器、運單、事件與時序的全鏈關聯。主要對象：物流主管、品保、倉儲管理者與治理管理員。

四個核心場景：① 偏溫：某運單是否有至少一筆溫度 `<2` 或 `>8 °C` 的讀值；② 連線缺測：96 筆預期讀值是否不足；③ 到貨延誤：actual_arrival_utc 是否大於 planned_arrival_utc；④ 跨批次追溯：指定 B00016 使用 ShipmentBatches 取得所有關聯運單及其異常。

驗收：對 36,000 筆運單應有溫控影響 6,120 件、缺測 3,240 件、延遲 2,880 件、越界讀值 136,800 筆。分母及篩選脈絡須與當次查詢一致，不能將單次越界當作連續 300 秒或法律違規；不可因缺測認為 0°C。

資料是 2026-01-01 起的模擬運輸，不代表目前正在運行的配送車隊。產業來源：WHO temperature monitoring（https://www.who.int/publications/i/item/WHO-IVB-15.04）、FDA sanitary transportation（https://www.fda.gov/food/food-safety-modernization-act-fsma/fsma-final-rule-sanitary-transportation-human-and-animal-food）、GS1 EPCIS（https://www.gs1.org/standards/epcis）。本示範沒有宣稱完整符合食品、醫藥或 GS1 法規/標準。
