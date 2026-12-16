# 原始資料字典與鍵值關係（3,542,414 列合成資料）

所有名稱與 company 為 Faker 產生的合成值。所有 `*_utc` 表示 UTC 時間，`temperature_c`、`min_temp_c`、`max_temp_c` 為攝氏溫度。此處每一實體的完整欄位與型別定義以 `semantic/model_contract.json::tables[].columns` 為準，實際匯入依 `code/fabric_lakehouse_load_typed.py`。

- `Suppliers`（30，PK supplier_id）供應商；`Customers`（80，PK customer_id）客戶；`Products`（120，PK product_id）產品與 min/max 溫度區間。
- `Batches`（3,600，PK batch_id，FK product_id→Products、supplier_id→Suppliers）產品批次、製造/到期 UTC。
- `Nodes`（24，PK node_id）起點與終點；`Vehicles`（240，PK vehicle_id）冷凍設備與重量容量；`Sensors`（240，PK sensor_id，FK vehicle_id→Vehicles）一車一感測器，跨運單重用。
- `Shipments`（36,000，PK shipment_id，FK customer_id→Customers、vehicle_id→Vehicles、origin_node_id/destination_node_id→Nodes、batch_id→Batches）每筆一運單，包含預計與實際抵達 UTC、合成 scenario。
- `ShipmentBatches`（39,600，PK shipment_batch_id，FK shipment_id→Shipments、batch_id→Batches）一運單對多批次橋接，避免只透過主要 batch_id 推斷完整追溯。
- `Events`（84,240，PK event_id，FK shipment_id→Shipments、sensor_id→Sensors）離站、到貨、偏溫、缺測、延遲事件；讀值級越界不是 300 秒持續事件。
- `TemperatureReadings`（3,378,240，PK reading_id，FK shipment_id→Shipments、sensor_id→Sensors）每筆觀測 reading_utc、temperature_c；Parquet 內 timestamp[us,UTC]。
- `ShipmentHealth`（36,000，PK/FK shipment_id→Shipments）由觀測值產生的單運單累計 KPI：expected_samples、observed_samples、missing_samples、out_of_range_samples、min/max observed C、各種二元風險標記。

```mermaid
erDiagram
  SUPPLIERS ||--o{ BATCHES : supplies
  PRODUCTS ||--o{ BATCHES : of
  BATCHES ||--o{ SHIPMENT_BATCHES : linked
  SHIPMENTS ||--o{ SHIPMENT_BATCHES : linked
  CUSTOMERS ||--o{ SHIPMENTS : receives
  VEHICLES ||--o{ SHIPMENTS : transports
  VEHICLES ||--o{ SENSORS : carries
  NODES ||--o{ SHIPMENTS : origin_or_destination
  SHIPMENTS ||--o{ EVENTS : has
  SENSORS ||--o{ EVENTS : emits
  SHIPMENTS ||--o{ TEMPERATURE_READINGS : records
  SENSORS ||--o{ TEMPERATURE_READINGS : measures
  SHIPMENTS ||--|| SHIPMENT_HEALTH : summarizes
```

原始關係不是全部 Power BI active 關係：模型需避免多條 filter path，依 `semantic/model_contract.json` 指定 active/ inactive；Ontology 中原點與目的地角色也分別命名。
