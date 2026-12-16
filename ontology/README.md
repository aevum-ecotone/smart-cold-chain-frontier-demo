# Fabric Ontology（Preview）可重建實體規格

`entity_model.json` 逐一列出 12 種 Entity Types、來源資料表、主鍵、所有來源屬性、15 種命名關係、Shipment–Batch mapping table、Sensor 溫度時序繫結；與 `semantic/model_contract.json` 的 14 項 KPI 對齊。JSON 為本案實作映射與驗收規格，不是 Ontology REST 匯入格式或已建立租戶物件。

1. 先建立並刷新 Power BI Semantic Model。確認 Fabric 容量、Ontology Preview、Users can create ontology items / Fabric items 允許，以及模型 Read + Build。
2. 從 Semantic Model 使用 Generate Ontology，核對並依 entity_model.json 補齊 Entity types / Properties / Metrics / Relationships。
3. Relationship type 設定 `origin`/`target` 及 `origin_key`/`target_key`；Shipment→Batch 多對多以 `cc_shipment_batches` 當 mapping table，mapping keys 分別是 `shipment_id` 和 `batch_id`。Origin Node 與 Destination Node 必須分開命名。
4. `Sensor` 的 time series 需手動 binding 到 Lakehouse `cc_temperature_readings`：Sensor.sensor_id=reading.sensor_id，timestamp=reading_utc，properties 包含 temperature_c、reading_id、shipment_id。感測器跨多筆運單重用，檢索時需同時限制 shipment_id／時間，不能只選 sensor。
5. 實際 UI 驗證每類屬性、雙向 trace query、關係基數與 metrics；未執行的項目不得宣稱成功。

Ontology 從 Semantic Model 生成仍為 Preview，時序不自動繫結，且與 Data Agent 的 semantic-bound ontology 存取有已知限制；Agent Builder 的 Fabric IQ 主路徑不以 Ontology A2A 取代。租戶端 NOT RUN。

Microsoft Learn（2026-12-16）：https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-generate-from-semantic-models ; https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-create-relationship-types ; https://learn.microsoft.com/en-us/fabric/iq/ontology/how-to-create-entity-types
