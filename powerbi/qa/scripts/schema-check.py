from pathlib import Path
import sys,json
from referencing import Resource,Registry
from referencing.jsonschema import DRAFT7
from jsonschema import Draft7Validator
s,r=map(Path,sys.argv[1:]);url='https://developer.microsoft.com/json-schemas/';reg=Registry()
for f in (s/'fabric').rglob('*.json'):
 try:reg=reg.with_resource(url+f.relative_to(s).as_posix(),Resource.from_contents(json.loads(f.read_text(encoding='utf-8-sig')),default_specification=DRAFT7))
 except (ValueError,TypeError):pass
count=0
for f in r.rglob('*'):
 if not f.is_file() or f.suffix not in ('.json','.pbip','.pbir','.pbism') or 'StaticResources' in f.parts:continue
 j=json.loads(f.read_text(encoding='utf-8-sig'));
 if '$schema' not in j:continue
 v=Draft7Validator({'$ref':j['$schema']},registry=reg);errors=list(v.iter_errors(j));
 if errors:raise ValueError(f'{f.relative_to(r)} {errors[0].json_path}: {errors[0].message}')
 count+=1
print('Validated against Microsoft schemas:',count,'files')
