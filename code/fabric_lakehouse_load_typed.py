"""Fabric PySpark notebook. Attach test Lakehouse; upload data/* and evidence/shipment_health.csv to Files/coldchain folders.
WARNING: overwrites cc_* tables. Fabric tenant execution NOT RUN.
"""
from pyspark.sql import functions as F
spark.conf.set('spark.sql.session.timeZone','UTC')
ROOT='Files/coldchain/data'
DT={'manufactured_utc','expires_utc','depart_utc','planned_arrival_utc','actual_arrival_utc','event_utc'}
INT={'sampling_interval_minutes','expected_readings','expected_samples','observed_samples','missing_samples','out_of_range_samples','has_temp_excursion','has_sensor_gap','is_delayed'}
DOUBLE={'min_temp_c','max_temp_c','capacity_kg','min_observed_c','max_observed_c'}
TABLES=['suppliers','customers','products','batches','nodes','vehicles','sensors','shipments','shipment_batches','events','shipment_health']
for name in TABLES:
    location=('Files/coldchain/evidence/shipment_health.csv' if name=='shipment_health' else f'{ROOT}/{name}.csv')
    frame=spark.read.option('header',True).option('inferSchema',False).csv(location)
    if name in ('events','shipment_batches'):
        key='event_id' if name=='events' else 'shipment_batch_id';frame=frame.withColumn(key,F.col(key).cast('long'))
    for field in frame.columns:
        if field in DT:frame=frame.withColumn(field,F.to_timestamp(field,"yyyy-MM-dd'T'HH:mm:ss'Z'"))
        elif field in INT:frame=frame.withColumn(field,F.col(field).cast('long'))
        elif field in DOUBLE:frame=frame.withColumn(field,F.col(field).cast('double'))
    frame.write.format('delta').mode('overwrite').option('overwriteSchema','true').saveAsTable(f'cc_{name}')
readings=spark.read.parquet(f'{ROOT}/temperature_readings.parquet')
readings=readings.withColumn('reading_utc',F.to_utc_timestamp('reading_utc','UTC'))
readings.write.format('delta').mode('overwrite').option('overwriteSchema','true').saveAsTable('cc_temperature_readings')
checks={'cc_shipments':36000,'cc_temperature_readings':3378240,'cc_events':84240,'cc_shipment_batches':39600,'cc_shipment_health':36000}
for table,expected in checks.items():
    actual=spark.table(table).count();assert actual==expected,f'{table}: {actual} != {expected}'
for field,expected in [('has_temp_excursion',6120),('has_sensor_gap',3240),('is_delayed',2880)]:
    actual=spark.table('cc_shipment_health').agg(F.sum(field)).first()[0]
    assert actual==expected,f'{field}: {actual} != {expected}'
print('Demo Delta load validated; semantic model / Agent Builder NOT deployed')
