#!/usr/bin/env python3
"""Build one-row-per-shipment serving mart from source readings, not labels."""
import argparse,csv,collections
from pathlib import Path
import pyarrow.parquet as pq

def run(data,evidence):
    evidence.mkdir(parents=True,exist_ok=True)
    with (data/'shipments.csv').open(encoding='utf-8',newline='') as f:ships={s['shipment_id']:s for s in csv.DictReader(f)}
    sums=collections.defaultdict(lambda:[0,0,None,None])
    for batch in pq.ParquetFile(data/'temperature_readings.parquet').iter_batches(batch_size=100000):
        for sid,t in zip(batch.column('shipment_id').to_pylist(),batch.column('temperature_c').to_pylist()):
            v=sums[sid];v[0]+=1;v[1]+=int(t<2 or t>8)
            v[2]=t if v[2] is None else min(v[2],t);v[3]=t if v[3] is None else max(v[3],t)
    fields=['shipment_id','batch_id','customer_id','vehicle_id','origin_node_id','destination_node_id','depart_utc','planned_arrival_utc','actual_arrival_utc','expected_samples','observed_samples','missing_samples','out_of_range_samples','min_observed_c','max_observed_c','has_temp_excursion','has_sensor_gap','is_delayed']
    with (evidence/'shipment_health.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for sid,s in ships.items():
            n,exc,low,high=sums[sid];expected=int(s['expected_readings'])
            w.writerow(dict(shipment_id=sid,batch_id=s['batch_id'],customer_id=s['customer_id'],vehicle_id=s['vehicle_id'],origin_node_id=s['origin_node_id'],destination_node_id=s['destination_node_id'],depart_utc=s['depart_utc'],planned_arrival_utc=s['planned_arrival_utc'],actual_arrival_utc=s['actual_arrival_utc'],expected_samples=expected,observed_samples=n,missing_samples=max(0,expected-n),out_of_range_samples=exc,min_observed_c=low,max_observed_c=high,has_temp_excursion=int(exc>0),has_sensor_gap=int(n<expected),is_delayed=int(s['actual_arrival_utc']>s['planned_arrival_utc'])))
    print('Created shipment_health.csv rows',len(ships))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('data'));p.add_argument('--evidence',type=Path,default=Path('evidence'));a=p.parse_args();run(a.data,a.evidence)
