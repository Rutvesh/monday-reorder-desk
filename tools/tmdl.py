"""Write the semantic model as TMDL so the Desktop-saved project definition stays in step with model.bim."""
import json
import re
import shutil
from uuid import NAMESPACE_URL, uuid5

def uid(s):
    return str(uuid5(NAMESPACE_URL,'monday-reorder-desk/'+s))


SIMPLE = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*$')


def name(text):
    return text if SIMPLE.match(text) else "'" + text.replace("'", "''") + "'"


def write_tmdl(model_dir, model):
    definition = model_dir/'definition'
    tables_dir = definition/'tables'
    if tables_dir.exists():
        shutil.rmtree(tables_dir)
    tables_dir.mkdir(parents=True)
    definition.mkdir(parents=True, exist_ok=True)
    query_order = ['Inventory', 'Outstanding supply', 'Daily sales', 'Arrival assumption']
    for annotation in model.get('annotations', []):
        if annotation['name'] == 'PBI_QueryOrder':
            query_order = json.loads(annotation['value'])
    for table in model['tables']:
        lines = [f'table {name(table["name"])}', f'\tlineageTag: {table["lineageTag"]}', '']
        for measure in table.get('measures', []):
            lines.append(f'\tmeasure {name(measure["name"])} = {measure["expression"]}')
            if measure.get('formatString'):
                lines.append(f'\t\tformatString: {measure["formatString"]}')
            lines.append(f'\t\tlineageTag: {measure.get("lineageTag") or uid(table["name"]+"/"+measure["name"])}')
            lines.append('')
        for column in table['columns']:
            lines.append(f'\tcolumn {name(column["name"])}')
            lines.append(f'\t\tdataType: {column["dataType"]}')
            if column.get('formatString'):
                lines.append(f'\t\tformatString: {column["formatString"]}')
            lines.append(f'\t\tlineageTag: {column["lineageTag"]}')
            lines.append(f'\t\tsummarizeBy: {column.get("summarizeBy", "none")}')
            lines.append(f'\t\tsourceColumn: {column["sourceColumn"]}')
            lines.append('')
        for partition in table['partitions']:
            lines.append(f'\tpartition {name(partition["name"])} = m')
            lines.append(f'\t\tmode: {partition["mode"]}')
            lines.append(f'\t\tsource = {partition["source"]["expression"][0]}')
            lines.append('')
        (tables_dir/f'{table["name"]}.tmdl').write_text('\n'.join(lines), encoding='utf-8')
    rel = []
    for relation in model.get('relationships', []):
        rel.append(f'relationship {relation["name"]}')
        rel.append(f'\tfromColumn: {name(relation["fromTable"])}.{name(relation["fromColumn"])}')
        rel.append(f'\ttoColumn: {name(relation["toTable"])}.{name(relation["toColumn"])}')
        rel.append('')
    (definition/'relationships.tmdl').write_text('\n'.join(rel), encoding='utf-8')
    document = ['model Model', '\tculture: ' + model.get('culture', 'en-US'), '\tdefaultPowerBIDataSourceVersion: powerBI_V3',
                '\tsourceQueryCulture: en-US', '\tdataAccessOptions', '\t\tlegacyRedirects', '\t\treturnErrorValuesAsNull', '',
                f'annotation PBI_QueryOrder = {json.dumps(query_order, separators=(",", ":"))}', '',
                'annotation __PBI_TimeIntelligenceEnabled = 1', '', 'annotation PBI_ProTooling = ["DevMode"]', '']
    document += [f'ref table {name(t["name"])}' for t in model['tables']]
    (definition/'model.tmdl').write_text('\n'.join(document) + '\n', encoding='utf-8')
    (definition/'database.tmdl').write_text('database\n\tcompatibilityLevel: 1601\n', encoding='utf-8')
