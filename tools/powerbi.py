"""Generate an editable Power BI project with an offline, embedded import snapshot."""
import base64
import hashlib
import json
import zlib
from uuid import NAMESPACE_URL, uuid5

SCHEMAS = 'https://developer.microsoft.com/json-schemas/fabric/'
INV = {'sku':'SKU','item':'Product','bin':'Bin','on_hand':'On hand','reorder_level':'Reorder level',
       'target_units':'Target stock','sales_28d':'28-day sales','open_pos':'Open POs','open_po_units':'Open PO units',
       'source':'Data source','flagged':'Threshold flag','gross_gap':'Gross gap','gap_if_all_arrive':'Gap if all arrive','decision':'Buyer action',
       'stock_coverage_days':'Stock coverage (days)','priority_level':'Priority level','stockout_risk':'Stockout risk',
       'reorder_qty':'Reorder quantity','priority_order':'Priority order'}
PO = {'line_id':'Line ID','sku':'SKU','po_id':'PO number','order_day':'Order date','ordered_outers':'Ordered packs',
      'received_outers':'Received packs','units_per_outer':'Units per pack'}
DAILY = {'sku':'SKU','day':'Day','units':'Units'}
SHARE = {'pct':'On-time share (%)'}
MEASURES = {'SKUs checked':"COUNTROWS('Inventory')",'Threshold alerts':"SUM('Inventory'[Threshold flag])",
            'Gross target gap':"SUM('Inventory'[Gross gap])",'Gap after all arrivals':"SUM('Inventory'[Gap if all arrive])",
            'Scenario gap':"VAR Pct = SELECTEDVALUE('Arrival assumption'[On-time share (%)], 50) RETURN SUMX('Inventory', MAX(0, 'Inventory'[Gross gap] - INT('Inventory'[Open PO units] * Pct / 100)))"}


MEASURES.update({'Stock on hand':"SUM('Inventory'[On hand])", 'Open supply units':"SUM('Inventory'[Open PO units])"})
MEASURES.update({
    'Units sold 28d':"SUM('Inventory'[28-day sales])",
    'Open PO lines':"COUNTROWS('Outstanding supply')",
    'SKUs with open supply':"COUNTROWS(FILTER('Inventory', 'Inventory'[Open POs] > 0))",
    'Flagged open units':"CALCULATE([Open supply units], 'Inventory'[Threshold flag] = 1)",
    'Largest gap SKU':"VAR T = TOPN(1, FILTER(ALLSELECTED('Inventory'), 'Inventory'[Threshold flag] = 1), 'Inventory'[Gross gap], DESC) "
                      "RETURN IF(ISEMPTY(T), \"No flagged SKUs in this view\", \"Largest gap: SKU \" & CONCATENATEX(T, 'Inventory'[SKU], \", \") "
                      "& \" · \" & FORMAT(MAXX(T, 'Inventory'[Gross gap]), \"#,##0\") & \" units · \" & CONCATENATEX(T, 'Inventory'[Product], \", \"))",
    'Share of alerts (%)':"VAR Total = CALCULATE(SUM('Inventory'[Threshold flag]), ALL('Inventory'[Buyer action]), ALL('Inventory'[Stock condition])) "
                           "RETURN DIVIDE(SUM('Inventory'[Threshold flag]), Total)",
    'Critical alerts':"CALCULATE([Threshold alerts], 'Inventory'[Priority level] = \"Critical\")",
    'Attention alerts':"CALCULATE([Threshold alerts], 'Inventory'[Priority level] = \"Attention\")",
    'Healthy SKUs':"CALCULATE([SKUs checked], 'Inventory'[Priority level] = \"Healthy\")",
    'Out of stock SKUs':"CALCULATE([Threshold alerts], 'Inventory'[Stockout risk] = \"Out of stock\")",
    'Flagged coverage (days)':"VAR Sales = CALCULATE(SUM('Inventory'[28-day sales]), 'Inventory'[Threshold flag] = 1) "
                              "RETURN DIVIDE(CALCULATE(SUM('Inventory'[On hand]), 'Inventory'[Threshold flag] = 1) * 28, Sales)",
    'Purchase now units':"CALCULATE([Gross target gap], 'Inventory'[Buyer action] = \"Review purchase\")",
    'Not received lines':"CALCULATE(COUNTROWS('Outstanding supply'), 'Outstanding supply'[PO status] = \"Not received\")",
    'Partly received lines':"CALCULATE(COUNTROWS('Outstanding supply'), 'Outstanding supply'[PO status] = \"Partly received\")",
    'Priority focus':"VAR T = TOPN(1, FILTER(ALLSELECTED('Inventory'), 'Inventory'[Threshold flag] = 1), 'Inventory'[Priority order], ASC, 'Inventory'[Gross gap], DESC, 'Inventory'[SKU], ASC) "
                     "RETURN IF(ISEMPTY(T), \"No flagged SKUs in this view\", "
                     "\"TOP PRIORITY · SKU \" & CONCATENATEX(T, 'Inventory'[SKU], \", \") & \" · \" & CONCATENATEX(T, 'Inventory'[Priority level], \", \") "
                     "& \" · gap \" & FORMAT(MAXX(T, 'Inventory'[Gross gap]), \"#,##0\") & \" units · open \" & FORMAT(MAXX(T, 'Inventory'[Open PO units]), \"#,##0\") "
                     "& \" · \" & CONCATENATEX(T, 'Inventory'[Buyer action], \", \") & \" · cover \" "
                     "& CONCATENATEX(T, IF(ISBLANK('Inventory'[Stock coverage (days)]), \"no recent sales\", FORMAT('Inventory'[Stock coverage (days)], \"0.0\") & \" days\"), \", \") "
                     "& \" · \" & CONCATENATEX(T, 'Inventory'[Product], \", \"))",
    'Active filters':"VAR SrcFilter = IF(ISFILTERED('Inventory'[Data source]), CONCATENATEX(VALUES('Inventory'[Data source]), 'Inventory'[Data source], \", \"), \"all\") "
                     "VAR ActFilter = IF(ISFILTERED('Inventory'[Buyer action]), CONCATENATEX(VALUES('Inventory'[Buyer action]), 'Inventory'[Buyer action], \", \"), \"all\") "
                     "VAR CondFilter = IF(ISFILTERED('Inventory'[Stock condition]), CONCATENATEX(VALUES('Inventory'[Stock condition]), 'Inventory'[Stock condition], \", \"), \"all\") "
                     "VAR PrioFilter = IF(ISFILTERED('Inventory'[Priority level]), CONCATENATEX(VALUES('Inventory'[Priority level]), 'Inventory'[Priority level], \", \"), \"all\") "
                     "RETURN \"ACTIVE FILTERS · Data source: \" & SrcFilter & \" · Buyer action: \" & ActFilter & \" · Stock condition: \" & CondFilter & \" · Priority: \" & PrioFilter "
                     "& \" · On-time share: \" & SELECTEDVALUE('Arrival assumption'[On-time share (%)], 50) & \"%\""})
PERCENT_MEASURES = {'Share of alerts (%)'}
DECIMAL_MEASURES = {'Flagged coverage (days)'}


def uid(s):
    return str(uuid5(NAMESPACE_URL,'monday-reorder-desk/'+s))


def short(s):
    return hashlib.sha256(s.encode()).hexdigest()[:20]


def write(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(body,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def doc(path, schema, **values):
    write(path, {'$schema': SCHEMAS+schema+'/schema.json', **values})


def table(name, fields, rows):
    text = {'item','bin','decision','order_day','source','day','priority_level','stockout_risk'}
    real = {'stock_coverage_days'}
    kind = lambda k: 'dateTime' if k=='day' else 'string' if k in text else 'double' if k in real else 'int64'
    cols = [{'name':v,'dataType':kind(k),'sourceColumn':v,'summarizeBy':'none','lineageTag':uid(name+'/'+v)} for k,v in fields.items()]
    for col in cols:
        if col['dataType']=='dateTime':col['formatString']='d MMM'
        elif col['dataType']=='double':col['formatString']='0.00'
    values = [[r[k] for k in fields] for r in rows]
    # Desktop's Enter Data format; import ISO sales dates as dates for a continuous trend axis.
    codec = zlib.compressobj(level=9, wbits=-15)
    raw = json.dumps(values,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    data = base64.b64encode(codec.compress(raw)+codec.flush()).decode('ascii')
    labels = ', '.join(json.dumps(v) for v in fields.values())
    types = ', '.join('{"'+v+'", '+('type date' if k=='day' else 'type text' if k in text else 'type number' if k in real else 'Int64.Type')+'}' for k,v in fields.items())
    m = [f'Table.TransformColumnTypes(Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("{data}", BinaryEncoding.Base64), Compression.Deflate)), {{{labels}}}), {{{types}}}, "en-US")']
    return {'name':name,'lineageTag':uid(name),'columns':cols,'partitions':[{'name':name,'mode':'import','source':{'type':'m','expression':m}}]}


def field(name, key, kind='Column', alias=False):
    return {kind:{'Expression':{'SourceRef':{'Source':'i'} if alias else {'Entity':name}},'Property':key}}


def lit(value):
    return {'expr':{'Literal':{'Value':value}}}


def data_visual(kind,name,keys,measure=False,title=None,sort=None):
    props=[{'field':field(name,k,'Measure' if measure or (name=='Inventory' and k in MEASURES) else 'Column'),'queryRef':name+'.'+k,'nativeQueryRef':k} for k in keys]
    visual={'visualType':kind,'query':{'queryState':{'Values':{'projections':props}}},'drillFilterOtherVisuals':True}
    if sort:
        order = sort if isinstance(sort, (list, tuple)) else [(sort, 'Descending')]
        visual['query']['sortDefinition']={'sort':[{'field':field(name,k),'direction':d} for k,d in order]}
    if title:
        visual['visualContainerObjects']={'title':[{'properties':{'show':lit('true'),'text':lit("'"+title+"'")}}]}
    return visual


def write_project(root, rows, orders, meta, days, history):
    label='Monday Reorder Desk'; report=root/(label+'.Report'); model=root/(label+'.SemanticModel')
    from tools.powerbi_board import PAGES, write_board
    prior_pages=report/'definition/pages/pages.json'
    if prior_pages.exists() and json.loads(prior_pages.read_text(encoding='utf-8-sig')).get('pageOrder') != [short(p) for p in PAGES]:
        raise FileExistsError('This destination contains another report layout. Build with --out into a fresh folder.')
    doc(root/(label+'.pbip'),'pbip/pbipProperties/1.0.0',version='1.0',artifacts=[{'report':{'path':report.name}}],settings={'enableAutoRecovery':True})
    doc(report/'definition.pbir','item/report/definitionProperties/2.0.0',version='4.0',datasetReference={'byPath':{'path':'../'+model.name}})
    doc(model/'definition.pbism','item/semanticModel/definitionProperties/1.0.0',version='1.0',settings={})
    # A cold parallel import can report a cyclic reference even for independent embedded tables.
    doc(model/'.pbi/editorSettings.json','item/semanticModel/editorSettings/1.0.0',parallelQueryLoading=False)
    inventory=table('Inventory',INV,rows); purchases=table('Outstanding supply',PO,orders)
    purchases['columns'].append({'name':'Open units','dataType':'int64','sourceColumn':'Open units',
        'summarizeBy':'none','lineageTag':uid('Outstanding supply/Open units')})
    purchases['columns'].append({'name':'PO status','dataType':'string','sourceColumn':'PO status',
        'summarizeBy':'none','lineageTag':uid('Outstanding supply/PO status')})
    pexpr=purchases['partitions'][0]['source']['expression'][0]
    purchases['partitions'][0]['source']['expression']=['Table.AddColumn(Table.AddColumn('+pexpr+', "Open units", each ([Ordered packs] - [Received packs]) * [Units per pack], Int64.Type), "PO status", each if [Received packs] = 0 then "Not received" else "Partly received", type text)']
    daily=table('Daily sales', DAILY, [dict(sku=sku, day=dt, units=v) for sku, vals in history.items() for dt,v in zip(days,vals,strict=True)])
    daily['measures']=[{'name':'Invoiced units','expression':"SUM('Daily sales'[Units])",'formatString':'#,0'}]
    assumption=table('Arrival assumption',SHARE,[{'pct':p} for p in (0,25,50,75,100)])
    # A source-derived category, not a DAX calculated object that needs a separate processing pass.
    inventory['columns'].append({'name':'Stock condition','dataType':'string','sourceColumn':'Stock condition',
        'summarizeBy':'none','lineageTag':uid('Inventory/Stock condition')})
    inventory['columns'].append({'name':'Urgency','dataType':'string','sourceColumn':'Urgency',
        'summarizeBy':'none','lineageTag':uid('Inventory/Urgency')})
    expr=inventory['partitions'][0]['source']['expression'][0]
    expr='Table.AddColumn('+expr+', "Stock condition", each if [On hand] = 0 then "Out of stock" else if [On hand] < [Reorder level] then "Below reorder" else if [On hand] = [Reorder level] then "At reorder" else "Above reorder", type text)'
    inventory['partitions'][0]['source']['expression']=['Table.AddColumn('+expr+', "Urgency", each if [Priority level] = "Critical" then "1 · Critical" else if [Priority level] = "Attention" then "2 · Attention" else "3 · Healthy", type text)']
    inventory['measures']=[{'name':k,'expression':v,'formatString':'0.0%' if k in PERCENT_MEASURES else '0.0' if k in DECIMAL_MEASURES else '#,0','lineageTag':uid('measure/'+k)} for k,v in MEASURES.items()]
    inventory['measures'].append({'name':'Product in focus','expression':"IF(HASONEVALUE('Inventory'[SKU]), SELECTEDVALUE('Inventory'[Product]), \"Select a product or drill through from the queue\")",'lineageTag':uid('measure/Product in focus')})
    model_doc={'name':label,'compatibilityLevel':1601,'model':{'culture':'en-US','sourceQueryCulture':'en-US',
        'defaultPowerBIDataSourceVersion':'powerBI_V3','tables':[inventory,purchases,daily,assumption],
        'relationships':[{'name':uid('sku relationship'),'fromTable':'Outstanding supply','fromColumn':'SKU','toTable':'Inventory','toColumn':'SKU'},
                         {'name':uid('sale sku'),'fromTable':'Daily sales','fromColumn':'SKU','toTable':'Inventory','toColumn':'SKU'}],
        'annotations':[{'name':'PBI_QueryOrder','value':'["Inventory","Outstanding supply","Daily sales","Arrival assumption"]'}]}}
    write(model/'model.bim',model_doc)
    from tools.tmdl import write_tmdl
    write_tmdl(model,model_doc['model'])
    write_board(report)
