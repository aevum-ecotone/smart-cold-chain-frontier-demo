"""Schema and agent package contracts (local static tests, NOT tenant runtime)."""
import csv,json,unittest,sys
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
class ContractTest(unittest.TestCase):
 def setUp(self):
    self.m=json.loads((ROOT/'semantic/model_contract.json').read_text())
    self.o=json.loads((ROOT/'ontology/entity_model.json').read_text())
 def test_schema(self):
    self.assertEqual(12,len(self.m['tables']))
    for name,x in self.m['tables'].items():
        source=x['source'].removeprefix('cc_')
        if source=='temperature_readings':
            import pyarrow.parquet as pq
            cols=pq.ParquetFile(ROOT/'data/temperature_readings.parquet').schema_arrow.names
        else:
            path=ROOT/('evidence/shipment_health.csv' if source=='shipment_health' else f'data/{source}.csv')
            with path.open(encoding='utf-8') as f:cols=next(csv.reader(f))
        self.assertEqual(cols,list(x['columns']),name)
        self.assertIn(x['pk'],cols)
 def test_relationships_and_dax(self):
    self.assertEqual(14,len(self.m['measures']))
    for r in self.m['relationships']:
        self.assertIn(r['from_column'],self.m['tables'][r['from_table']]['columns'])
        self.assertIn(r['to_column'],self.m['tables'][r['to_table']]['columns'])
        self.assertEqual('single',r['cross_filter'])
    self.assertTrue(any(r['to_column']=='origin_node_id' and not r['active'] for r in self.m['relationships']))
    self.assertTrue(any(r['to_column']=='destination_node_id' and r['active'] for r in self.m['relationships']))
    self.assertFalse(any(r['from_table']=='Batches' and r['to_table']=='Shipments' for r in self.m['relationships']))
 def test_model_script(self):
    sys.path.insert(0,str(ROOT/'semantic'));from build_model import build
    model=build(self.m,'placeholder.sql.fabric.microsoft.com','placeholder')['model']
    self.assertEqual(12,len(model['tables']))
    self.assertEqual(len(self.m['relationships']),len(model['relationships']))
    self.assertEqual(14,len(next(t for t in model['tables'] if t['name']=='Shipments')['measures']))
 def test_ontology(self):
    e={x['name']:x for x in self.o['entity_types']};self.assertEqual(12,len(e))
    self.assertEqual(15,len(self.o['relationships']))
    for item in e.values():
        self.assertEqual(set(item['properties'].split()),set(self.m['tables'][item['table']]['columns']))
    for r in self.o['relationships']:
        self.assertIn(r['origin_key'],e[r['origin']]['properties'].split())
        self.assertIn(r['target_key'],e[r['target']]['properties'].split())
    self.assertEqual('reading_utc',self.o['timeseries'][0]['timestamp'])
 def test_agent(self):
    cfg=json.loads((ROOT/'agent/agent_builder_config.json').read_text());prompts=json.loads((ROOT/'agent/starter_prompts.json').read_text())
    self.assertTrue(cfg['configure']['work_content']['Fabric']);self.assertGreaterEqual(len(prompts),4)
    for name in ('temperature-risk','batch-trace'):
        with ZipFile(ROOT/f'agent/packages/{name}.zip') as z:
            text=z.read('SKILL.md').decode();self.assertTrue(text.startswith('---\nname: '));self.assertIn('\ndescription: ',text)
if __name__=='__main__':unittest.main()
