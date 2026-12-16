---
name: cold-chain-batch-trace
description: 追溯冷鏈產品批次及相關運單，避免橋接表重複計算，依使用者權限回答。
---
# 批次追溯與風險關聯
1. 先確認 batch_id、shipment_id、lot_code 或 SKU，避免猜測主鍵。
2. 使用 Fabric 授權來源透過 Batch → ShipmentBatches → Shipments → ShipmentHealth 追溯，使用 DISTINCTCOUNT 去重運單。
3. 使用模型中的 Batch Related Shipments 與 Batch Excursion Shipments（TREATAS），不要假定單向關聯會自動把批次篩選傳到所有事實表。
4. 交付批次、產品、運單、越界情況與篩選/來源；不得因單次越界推定整批不合格。
5. 缺資料或無權限時明確說明，不能以合成資料生成公式反推權限外明細。
