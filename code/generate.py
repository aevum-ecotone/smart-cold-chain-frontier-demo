#!/usr/bin/env python3
"""Reproducible Faker cold-chain records; all organizations/products are synthetic."""
import argparse,csv,json,random,platform
from datetime import datetime,timedelta,timezone
from pathlib import Path
from importlib.metadata import version
from faker import Faker
import pyarrow as pa
import pyarrow.parquet as pq
START=datetime(2026,1,1,tzinfo=timezone.utc)
STEPS=96

def iso(d):return d.strftime('%Y-%m-%dT%H:%M:%SZ')
def save_csv(path,records):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)

def run(out,count,seed):
    out.mkdir(parents=True,exist_ok=True)
    assert count>0 and count%240==0,'shipments must be a positive multiple of 240'
    fake=Faker('zh_TW');fake.seed_instance(seed)
    defs={
      'suppliers':[dict(supplier_id=f'SU{i:03}',supplier_name=f'{fake.company()}（模擬）') for i in range(1,31)],
      'customers':[dict(customer_id=f'CU{i:03}',customer_name=f'{fake.company()}（模擬）') for i in range(1,81)],
      'products':[dict(product_id=f'P{i:03}',product_name=f'冷藏食品-{i:03}',category=('乳製品' if i%3==0 else '即食餐' if i%3==1 else '生鮮蔬果'),min_temp_c=2.0,max_temp_c=8.0) for i in range(1,121)],
      'batches':[dict(batch_id=f'B{i:05}',product_id=f'P{(i%120)+1:03}',supplier_id=f'SU{(i%30)+1:03}',lot_code=f'LOT-{i:06}',manufactured_utc=iso(START-timedelta(days=20+i%14)),expires_utc=iso(START+timedelta(days=320+i%20))) for i in range(1,3601)],
      'nodes':[dict(node_id=f'N{i:03}',node_name=f'模擬節點-{i:03}',node_type=('冷藏倉庫' if i%3==0 else '配送中心')) for i in range(1,25)],
      'vehicles':[dict(vehicle_id=f'V{i:03}',reefer_unit_id=f'R{i:03}',capacity_kg=6000) for i in range(1,241)],
      'sensors':[dict(sensor_id=f'T{i:03}',vehicle_id=f'V{i:03}',unit='C',sampling_interval_minutes=15) for i in range(1,241)]}
    for name,rs in defs.items():save_csv(out/f'{name}.csv',rs)
    shipment_cols=['shipment_id','batch_id','customer_id','vehicle_id','origin_node_id','destination_node_id','depart_utc','planned_arrival_utc','actual_arrival_utc','scenario','min_temp_c','max_temp_c','expected_readings']
    links_cols=['shipment_batch_id','shipment_id','batch_id']
    event_cols=['event_id','shipment_id','sensor_id','event_type','event_utc','details']
    schema=pa.schema([('reading_id',pa.int64()),('shipment_id',pa.string()),('sensor_id',pa.string()),('reading_utc',pa.timestamp('us',tz='UTC')),('temperature_c',pa.float64())])
    buffer=[];scenarios={};nread=nevents=nlinks=0
    with (out/'shipments.csv').open('w',newline='',encoding='utf-8') as sf,(out/'shipment_batches.csv').open('w',newline='',encoding='utf-8') as lf,(out/'events.csv').open('w',newline='',encoding='utf-8') as ef:
        sw=csv.DictWriter(sf,fieldnames=shipment_cols);sw.writeheader()
        lw=csv.DictWriter(lf,fieldnames=links_cols);lw.writeheader()
        ew=csv.DictWriter(ef,fieldnames=event_cols);ew.writeheader()
        writer=pq.ParquetWriter(out/'temperature_readings.parquet',schema,compression='zstd',compression_level=5)
        def flush():
            if buffer:
                writer.write_table(pa.Table.from_pylist(buffer,schema=schema),row_group_size=65536);buffer.clear()
        try:
            for j in range(1,count+1):
                shipment=f'S{j:07}';vehicle=((j-1)%240)+1
                depart=START+timedelta(hours=36*((j-1)//240),minutes=(vehicle-1)%24*15)
                plan=depart+timedelta(hours=24)
                mode=j%100
                scenario='normal' if mode<70 else 'temp_excursion' if mode<85 else 'missing_readings' if mode<92 else 'delay' if mode<98 else 'combined'
                scenarios[scenario]=scenarios.get(scenario,0)+1
                actual=plan+timedelta(hours=4) if scenario in ('delay','combined') else plan-timedelta(minutes=10)
                batch=f'B{((j-1)%3600)+1:05}';sensor=f'T{vehicle:03}'
                sw.writerow(dict(shipment_id=shipment,batch_id=batch,customer_id=f'CU{((j-1)%80)+1:03}',vehicle_id=f'V{vehicle:03}',origin_node_id=f'N{((j-1)%24)+1:03}',destination_node_id=f'N{((j+4)%24)+1:03}',depart_utc=iso(depart),planned_arrival_utc=iso(plan),actual_arrival_utc=iso(actual),scenario=scenario,min_temp_c=2.0,max_temp_c=8.0,expected_readings=96))
                nlinks+=1;lw.writerow(dict(shipment_batch_id=nlinks,shipment_id=shipment,batch_id=batch))
                if j%10==0:
                    nlinks+=1;lw.writerow(dict(shipment_batch_id=nlinks,shipment_id=shipment,batch_id=f'B{((j+15)%3600)+1:05}'))
                events=[('dispatched',depart,'departure'),('delivered',actual,'delivery')]
                if scenario in ('temp_excursion','combined'):events.append(('temperature_excursion',depart+timedelta(minutes=15*(54 if scenario=='combined' else 40)),'first observed high reading'))
                if scenario in ('missing_readings','combined'):events.append(('sensor_gap',depart+timedelta(minutes=15*30),'missing scheduled readings'))
                if scenario in ('delay','combined'):events.append(('arrival_delay',actual,'actual arrival after plan'))
                for typ,when,detail in events:
                    nevents+=1;ew.writerow(dict(event_id=nevents,shipment_id=shipment,sensor_id=sensor,event_type=typ,event_utc=iso(when),details=detail))
                for step in range(STEPS):
                    if scenario in ('missing_readings','combined') and 30<=step<=53:continue
                    high=scenario in ('temp_excursion','combined') and 40<=step<=63
                    temp=round((10.0 if high else 4.5)+(((j*17+step*13+seed)%11)-5)*0.15,2)
                    buffer.append(dict(reading_id=j*1000+step,shipment_id=shipment,sensor_id=sensor,reading_utc=depart+timedelta(minutes=15*step),temperature_c=temp))
                    nread+=1
                    if len(buffer)>=50000:flush()
            flush()
        finally:writer.close()
    manifest=dict(seed=seed,shipments=count,readings=nread,events=nevents,shipment_batch_links=nlinks,scenario_counts=scenarios,first_trip_utc=iso(START),last_departure_utc=iso(depart),last_arrival_utc=iso(actual),expected_sample_interval_minutes=15,expected_samples_per_shipment=96,units=dict(temperature='Celsius',time='UTC (ISO 8601)'),software=dict(python=platform.python_version(),Faker=version('Faker'),pyarrow=version('pyarrow')),tables={k:len(v) for k,v in defs.items()})
    (out/'generator_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(manifest,ensure_ascii=False))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=Path('data'));p.add_argument('--shipments',type=int,default=36000);p.add_argument('--seed',type=int,default=20261216);a=p.parse_args();run(a.out,a.shipments,a.seed)
