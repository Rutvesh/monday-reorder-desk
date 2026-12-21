"""Ember: dark native report layout. The wallpaper is decorative; all data and controls are live."""
import shutil
from pathlib import Path

from tools.powerbi import data_visual, doc, field, lit, short

PAGES = ('Inventory overview', 'Shortage queue', 'Supply exposure', 'Item inspection')
PREFIX = 'item/report/definition/'
DESIGN = Path(__file__).resolve().parents[1]/'design'
# Ember tokens: one dark slate ground, neutral ink, gold = gap, teal = supply; red/amber/green = urgency.
INK, INK2, MUTED, WHITE = '#E9EEF3', '#96A4B3', '#67747F', '#FFFFFF'
GROUND, PANEL, CARD, HEAD, EDGE, FIELD = '#10151C', '#151C26', '#19212C', '#1B2430', '#26323F', '#1E2833'
GOLD, TEAL = '#E0A63F', '#58A39B'
RED, AMBER, GREEN = '#E5484D', '#E0A63F', '#3FB950'
ORANGE = PINK = PURPLE = BRAND = GOLD
BLUE = STEEL = TEAL
FILTERS = {
    'Data source': ('Inventory', 'Data source'),
    'Buyer action': ('Inventory', 'Buyer action'),
    'On-time share (%)': ('Arrival assumption', 'On-time supply %'),
    'Stock condition': ('Inventory', 'Stock condition'),
    'Product': ('Inventory', 'Find a product'),
    'Bin': ('Inventory', 'Storage bin'),
}
TIPS = {
    'SKUs checked': 'Every stock row in the current filter scope (all 600 SKUs, not only flagged ones). Unit: SKUs.',
    'Threshold alerts': 'SKUs with on hand at or below the reorder level. Unit: SKUs.',
    'Gross target gap': 'Units missing to reach target stock on flagged SKUs: max(0, target stock - on hand). Unit: units, not money.',
    'Scenario gap': 'Units still short if the chosen share of open PO units arrives on time: per SKU max(0, gross gap - floor(open units x share / 100)), then summed. Assumption, not an ETA.',
    'Gap after all arrivals': 'Units still short if every open PO unit arrives: max(0, gross gap - open units) per SKU, then summed. Unit: units.',
    'Open supply units': 'Units on open purchase lines: (ordered packs - received packs) x units per pack. Ordered, not yet received. Unit: units.',
    'Units sold 28d': 'Invoiced units for 4-31 May 2016 inclusive (28 days). Historical sample, not a demand forecast. Unit: units.',
    'Stock on hand': 'On-hand units across every SKU in the filter scope. Unit: units.',
    'Open PO lines': 'Count of open purchase order lines in scope. Unit: lines.',
    'Flagged open units': 'Open supply units on SKUs at or below their reorder level. Unit: units.',
    'Critical alerts': 'Flagged SKUs out of stock or with under 7 days of cover: on hand / (28-day sales / 28). Unit: SKUs.',
    'Attention alerts': 'Flagged SKUs that are not critical (7 or more days of cover, or no recent sales). Unit: SKUs.',
    'Healthy SKUs': 'SKUs above reorder level. Unit: SKUs.',
    'Purchase now units': 'Gross gap on flagged SKUs with no open PO (buyer action: Review purchase). These need a new order. Unit: units.',
    'Flagged coverage (days)': 'Days of cover on flagged SKUs: on-hand units x 28 / 28-day sales. Unit: days.',
    'Not received lines': 'Open PO lines with zero packs received. Unit: lines.',
    'Partly received lines': 'Open PO lines with some but not all packs received. Unit: lines.',
}


def q(text):
    return lit("'" + text.replace("'", "''") + "'")


def fill(hexcode):
    return {'solid': {'color': q(hexcode)}}


def props(**values):
    return [{'properties': values}]


def text_block(*lines):
    paragraphs = [{'textRuns': [{'value': text, 'textStyle': {
        'fontFamily': 'Segoe UI', 'fontSize': f'{size}pt', 'fontWeight': 'bold' if bold else 'normal', 'color': color}}]}
        for text, size, color, bold in lines]
    return {'visualType':'textbox', 'objects':{'general':props(paragraphs=paragraphs)},
            'visualContainerObjects':{'background':props(show=lit('false')), 'visualHeader':props(show=lit('false'))}}


def panel(visual, title=None, surface=PANEL, accent=None, title_bg=None, title_fg=INK, tip=None):
    frame=visual.setdefault('visualContainerObjects',{})
    frame.update(background=props(show=lit('true'),color=fill(surface),transparency=lit('0D')),
                 border=props(show=lit('true'),color=fill(accent or EDGE),radius=lit('8D'),width=lit('1D')))
    if title:
        t=dict(show=lit('true'),text=q(title),fontFamily=q('Segoe UI Semibold'),fontSize=lit('11D'),
               fontColor=fill(title_fg),titleWrap=lit('false'))
        if title_bg:t['background']=fill(title_bg)
        frame['title']=props(**t)
    return visual


def slicer(column):
    entity,title=FILTERS[column]
    v=data_visual('slicer',entity,[column]); v['objects']={
        'data':props(mode=q('Dropdown')), 'header':props(show=lit('false')),
        'general':props(selfFilterEnabled=lit('true' if column in ('Product','Bin') else 'false')),
        'selection':props(singleSelect=lit('true' if column=='On-time share (%)' else 'false'),selectAllCheckboxEnabled=lit('false')),
        'items':props(fontColor=fill(INK),background=fill(FIELD),textSize=lit('11D'),fontFamily=q('Segoe UI'))}
    if column=='On-time share (%)':
        v['objects']['general'][0]['properties']['filter']={'filter':in_filter(entity,column,'50L')}
    if column in ('Data source','Buyer action','On-time share (%)'):
        v['syncGroup']={'groupName':'Ember '+column,'fieldChanges':True,'filterChanges':True}
    return panel(v,title,PANEL,title_fg=INK2,tip='Clear this filter with the eraser icon on the right of the box.')


def card(measure, accent, text=False, size='22D'):
    v=data_visual('card','Inventory',[measure],measure=True)
    v['objects']={'labels':props(labelDisplayUnits=lit('1D'),fontSize=lit('12D' if text else size),
                                color=fill(INK),fontFamily=q('Segoe UI Semibold')),
                  'categoryLabels':props(show=lit('false' if text else 'true'),color=fill(INK2),fontSize=lit('10D'))}
    return panel(v,surface=CARD,accent=accent,tip=TIPS.get(measure))


def bar_chart(entity, category, measure, title, accent=ORANGE, percent=False, tip=None):
    def projection(k,kind):return {'field':field(entity,k,kind),'queryRef':entity+'.'+k,'active':True}
    vis={'visualType':'clusteredBarChart','drillFilterOtherVisuals':True,
         'query':{'queryState':{'Category':{'projections':[projection(category,'Column')]},'Y':{'projections':[projection(measure,'Measure')]}},
                  'sortDefinition':{'sort':[{'field':field(entity,measure,'Measure'),'direction':'Descending'}]}},
         'objects':{'legend':props(show=lit('false')),'dataPoint':props(defaultColor=fill(accent)),
                    'categoryAxis':props(showAxisTitle=lit('false'),labelColor=fill(INK2),fontSize=lit('10D'),maxMarginFactor=lit('52L')),
                    'valueAxis':props(showAxisTitle=lit('false'),labelColor=fill(MUTED),fontSize=lit('9D')),
                    'labels':props(show=lit('true')) if percent else props(show=lit('true'),labelDisplayUnits=lit('1D'),labelPrecision=lit('0D'))}}
    return panel(vis,title,accent=accent,tip=tip)


def line_chart(title, accent=BLUE):
    entity,key,measure='Daily sales','Day','Invoiced units'
    def projection(k,kind):return {'field':field(entity,k,kind),'queryRef':entity+'.'+k,'active':True}
    vis={'visualType':'lineChart','drillFilterOtherVisuals':True,
         'query':{'queryState':{'Category':{'projections':[projection(key,'Column')]},'Y':{'projections':[projection(measure,'Measure')]}},
                  'sortDefinition':{'sort':[{'field':field(entity,key,'Column'),'direction':'Ascending'}]}},
         'objects':{'legend':props(show=lit('false')),'dataPoint':props(defaultColor=fill(accent)),
                    'categoryAxis':props(showAxisTitle=lit('false'),labelColor=fill(INK2),fontSize=lit('10D'),axisType=q('Scalar')),
                    'valueAxis':props(showAxisTitle=lit('false'),labelColor=fill(MUTED),fontSize=lit('9D')),
                    'markers':props(show=lit('true')),
                    'labels':props(show=lit('false'))}}
    return panel(vis,title,accent=accent,tip='Units invoiced per day, 4-31 May 2016. Hover a point for the exact units.')


def in_filter(entity, column, literal):
    return {'Version':2,'From':[{'Name':'i','Entity':entity,'Type':0}],'Where':[{'Condition':{'In':{
        'Expressions':[field(entity,column,alias=True)],'Values':[[{'Literal':{'Value':literal}}]]}}}]}


def threshold(key):
    return {'name':short(key),'field':field('Inventory','Threshold flag'),'type':'Categorical',
            'filter':in_filter('Inventory','Threshold flag','1L')}


def table(entity, keys, title, sort=None, widths=None, bars=None, bar_color=ORANGE, accent=None, tip=None):
    v=data_visual('tableEx',entity,keys,sort=sort)
    objects={}
    if widths:
        objects['columnWidth']=[{'selector':{'metadata':entity+'.'+k},'properties':{'value':lit(str(w)+'D')}} for k,w in zip(keys,widths,strict=True)]
    if bars:
        objects['columnFormatting']=[{'selector':{'metadata':entity+'.'+k},'properties':{'dataBars':{
            'positiveColor':fill(bar_color),'negativeColor':fill(bar_color),'axisColor':fill(EDGE),
            'reverseDirection':lit('false'),'hideText':lit('false')}}} for k in bars]
    objects['total']=props(totals=lit('false'))
    v['objects']=objects
    return panel(v,title,accent=accent,tip=tip)


def kpi_strip(add, measures, accents, y, h, size='22D', x=260, gap=12):
    w=(1155-gap*(len(measures)-1))//len(measures)
    for i,(m,a) in enumerate(zip(measures,accents,strict=True)):
        add('kpi '+m,card(m,a,size=size),x+i*(w+gap),y,w,h)


def write_board(report):
    base=report/'definition';assets=report/'StaticResources/RegisteredResources';assets.mkdir(parents=True,exist_ok=True)
    items=[]
    for name,kind in [('ember-canvas.png','Image'),('ember-theme.json','CustomTheme')]:
        shutil.copyfile(DESIGN/name,assets/name);items.append({'name':name,'path':name,'type':kind})
    doc(base/'version.json',PREFIX+'versionMetadata/1.0.0',version='2.0.0')
    doc(base/'report.json',PREFIX+'report/2.0.0',themeCollection={'customTheme':{'name':'ember-theme.json','reportVersionAtImport':'5.54','type':'RegisteredResources'}},
        resourcePackages=[{'name':'RegisteredResources','type':'RegisteredResources','items':items}])
    ids=[short(p) for p in PAGES]
    doc(base/'pages/pages.json',PREFIX+'pagesMetadata/1.0.0',pageOrder=ids,activePageName=ids[0])
    resource={'expr':{'ResourcePackageItem':{'PackageName':'RegisteredResources','PackageType':1,'ItemName':'ember-canvas.png'}}}
    bg={'background':props(transparency=lit('0D'),image={'image':{'name':q('ember-canvas.png'),'url':resource,'scaling':q('Fill')}})}
    hints=('Historical demo: 600 SKUs, 4-31 May 2016. Click a bar to filter; hover a KPI for its definition.',
           'Prioritize by urgency: Critical first, then largest gap. Trace open purchase lines below.',
           'Check committed supply before ordering again. No supplier or promised date is in the extract.',
           'Inspect stock, demand and purchase evidence for one product.')
    lines=('Data source','Buyer action','On-time share (%)')
    queue_lines=('Data source','Buyer action','On-time share (%)','Stock condition')
    po=['PO number','SKU','Order date','PO status','Ordered packs','Received packs','Units per pack','Open units']
    po_w=[86,54,96,100,86,84,66,80]
    for idx,name in enumerate(PAGES):
        page=base/'pages'/ids[idx]; page_obj={'name':ids[idx],'displayName':name,'displayOption':'FitToPage','width':1440,'height':810,'objects':bg};z=0
        def add(key,v,x,y,w,h,filters=None):
            nonlocal z
            ident=short(name+'/'+key);o={'name':ident,'position':dict(x=x,y=y,z=z,width=w,height=h,tabOrder=z),'visual':v};z+=1
            if filters:o['filterConfig']={'filters':filters}
            doc(page/'visuals'/ident/'visual.json',PREFIX+'visualContainer/2.0.0',**o);return ident
        def label(key,lines,x,y,w,h):return add(key,text_block(*lines),x,y,w,h)
        add('brand',text_block(('PURCHASING  /  WORKSPACE',9,GOLD,True),('Reorder Desk',21,WHITE,True),('Ember board',9,INK2,False)),16,10,208,82)
        label('navigation label',[('WORKSPACE PAGES',9,MUTED,True)],16,94,208,24)
        label('filters label',[('FILTER THIS VIEW',9,MUTED,True)],16,168,208,24)
        columns=lines if idx==0 else queue_lines if idx in (1,2) else ('Product','Data source','Bin','On-time share (%)')
        for j,col in enumerate(columns):add('filter '+col,slicer(col),16,196+j*80,208,72)
        label('rail note',[('DATA NOTE',9,MUTED,True),('Historical demo window',10,INK2,False),('4-31 May 2016 sales',10,INK2,False),('227 Microsoft sample SKUs',10,INK2,False),('373 simulated textile SKUs',10,INK2,False),('Not in extract: supplier, ETA, price, lead time',10,INK2,False),('Arrival share is an assumption',10,INK2,False)],16,560,208,140)
        label('title',[(name,27,WHITE,True),(hints[idx],11,INK2,False)],260,10,880,88)
        label('period',[('HISTORICAL DEMO · SALES WINDOW',9,GOLD,True),('04–31 MAY 2016',13,WHITE,True)],1164,24,250,63)
        if idx==0:
            add('insight',card('Priority focus',GOLD,text=True,size='11D'),260,120,1155,30)
            kpi_strip(add,['SKUs checked','Threshold alerts','Gross target gap','Scenario gap','Open supply units','Units sold 28d'],
                      [TEAL,GOLD,GOLD,TEAL,TEAL,GOLD],y=154,h=76,size='21D')
            action=add('action share',bar_chart('Inventory','Buyer action','Share of alerts (%)','Alerts by buyer action  /  share of flagged SKUs',GOLD,percent=True,tip='Share of flagged SKUs by buyer action. Click a bar to filter the KPI row, table and trend. Hover for exact values.'),260,236,560,150,[threshold('overview action alerts')])
            trend=add('sales',line_chart('Daily invoiced units  /  4–31 May 2016'),832,236,583,150)
            add('condition share',bar_chart('Inventory','Stock condition','Share of alerts (%)','Alerts by stock condition  /  share of flagged SKUs',GOLD,percent=True,tip='Share of flagged SKUs by stock condition. Click a bar to filter.'),260,394,377,150,[threshold('overview condition alerts')])
            add('supply by action',bar_chart('Inventory','Buyer action','Open supply units','Flagged open supply units  /  by buyer action',TEAL,tip='Open units ordered, not received, on flagged SKUs only, split by buyer action.'),649,394,377,150,[threshold('overview supply alerts')])
            add('supply by source',bar_chart('Inventory','Data source','Open supply units','Open supply units  /  by data source',TEAL,tip='All open units ordered, not received, split by data source. Unit: units.'),1038,394,377,150)
            priority=add('priority products',table('Inventory',['SKU','Product','Urgency','Stock coverage (days)','Reorder level','On hand','Gross gap','Scenario gap','Buyer action'],
                'Priority products  /  Critical first, then largest gap',[('Urgency','Ascending'),('Gross gap','Descending')],[54,318,88,96,82,72,88,98,259],bars=['Gross gap','Scenario gap'],bar_color=GOLD,accent=GOLD,
                tip='Flagged SKUs in urgency order: Critical (out of stock or under 7 days cover) first, then Attention, each by largest gross gap. Units.'),260,552,1155,190,[threshold('overview priority alerts')])
            page_obj['visualInteractions']=[{'source':action,'target':t,'type':'DataFilter'} for t in (priority,trend)]
            add('active filters',card('Active filters',TEAL,text=True,size='10D'),260,746,1155,20)
            label('footer',[('KPI DEFINITIONS: SKUS CHECKED = stock rows in scope · THRESHOLD ALERTS = on hand ≤ reorder level · GROSS TARGET GAP = target − on hand for flagged SKUs · SCENARIO GAP = per SKU max(0, gross gap − floor(open units × arrival share ÷ 100)), then summed · OPEN SUPPLY UNITS = ordered, not received · UNITS SOLD 28D = invoiced 4–31 May 2016. All gaps in units, not money.',7.5,MUTED,False),
                            ('Scenario assumes that share of open PO units arrives on time, never a date. Hover charts for exact values. Reset filters: set every slicer to All / 50%.',7.5,MUTED,False),
                            ('URGENCY: 1 · Critical = out of stock or under 7 days cover · 2 · Attention = flagged · 3 · Healthy = above reorder level. Accent cards: red Critical, amber Attention, gold/teal support.',7.5,MUTED,False)],260,762,1152,44)
        elif idx==1:
            page_obj['filterConfig']={'filters':[threshold('queue page alerts')]}
            kpi_strip(add,['Critical alerts','Attention alerts','Purchase now units','Scenario gap','Flagged open units','Flagged coverage (days)'],
                      [RED,AMBER,GOLD,TEAL,TEAL,GOLD],y=124,h=84,size='20D')
            keys=['SKU','Product','Urgency','Stock coverage (days)','Stock condition','On hand','Reorder quantity','Open PO units','Gross gap','Buyer action']
            queue=add('queue',table('Inventory',keys,'Flagged products  /  Critical first, then largest gap  ·  right-click a SKU and choose Drill through → Item inspection',[('Urgency','Ascending'),('Gross gap','Descending')],[54,218,86,96,118,64,86,84,90,259],bars=['Gross gap'],bar_color=GOLD,accent=GOLD,
                tip='Flagged SKUs in urgency order. Stock coverage (days) = on hand x 28 / 28-day sales. Reorder quantity = gross gap (units).'),260,216,1155,300)
            inbound=add('inbound',table('Outstanding supply',po,'Outstanding purchase lines  /  largest open lines first','Open units',po_w,bars=['Open units'],bar_color=TEAL,accent=TEAL,
                tip='Open PO lines in the current SKU selection. PO status: Not received (0 packs received) or Partly received. No ETA is in the extract.'),260,524,760,222)
            label('drill explanation',[('ITEM EVIDENCE',9,GOLD,True),('Inspect one SKU',18,WHITE,True),('Select a product row, then right-click its SKU and choose Drill through → Item inspection.',11,INK2,False),('No supplier name, promised date or lead time exists in the source extract.',10,INK2,False)],1032,524,383,168)
            page_obj['visualInteractions']=[{'source':queue,'target':inbound,'type':'DataFilter'}]
            add('active filters',card('Active filters',TEAL,text=True,size='10D'),260,750,1155,22)
            label('footer',[('KPI UNITS: CRITICAL = out of stock or under 7 days cover · ATTENTION = flagged, not critical · PURCHASE NOW = gross gap on flagged SKUs with no open PO (units to order) · SCENARIO GAP = gap at the chosen arrival share · FLAGGED OPEN UNITS = ordered, not received (units) · COVERAGE = on-hand units × 28 / 28-day sales (days).',8,MUTED,False),
                            ('Urgency order: 1 · Critical (out of stock or under 7 days cover) then 2 · Attention. Click a column header to sort. Use the page tabs at the bottom to move between views.',8,MUTED,False)],260,774,1152,32)
        elif idx==2:
            kpi_strip(add,['Stock on hand','Open supply units','Flagged open units','Open PO lines','Not received lines','Partly received lines','Units sold 28d'],
                      [GOLD,TEAL,TEAL,TEAL,RED,AMBER,GOLD],y=124,h=84,size='17D')
            add('supply by action',bar_chart('Inventory','Buyer action','Open supply units','Flagged open supply units  /  by buyer action',TEAL,tip='Open units ordered, not received, on flagged SKUs only, split by buyer action.'),260,216,560,172,[threshold('exposure action alerts')])
            add('supply by source',bar_chart('Inventory','Data source','Open supply units','Open supply units  /  by data source',TEAL,tip='All open units ordered, not received, split by data source. Unit: units.'),832,216,583,172)
            add('po exposure',table('Outstanding supply',po,'Purchase order lines  /  largest open exposure first','Open units',po_w,bars=['Open units'],bar_color=TEAL,accent=TEAL,
                tip='Every open PO line in scope. PO status: Not received (0 packs received) or Partly received; overdue cannot be derived because no ETA exists.'),260,396,760,340)
            add('supply by condition',bar_chart('Inventory','Stock condition','Open supply units','Open supply units  /  by stock condition (all SKUs)',TEAL,tip='Open units by stock condition across all SKUs, including healthy ones.'),1032,396,383,160)
            label('exposure note',[('DATA NOT IN SOURCE',9,GOLD,True),('Supplier name / performance: not extracted — need supplier on each PO line.',10,INK2,False),('Expected arrival (ETA): not extracted — order date is not a promise.',10,INK2,False),('Overdue POs: need promised date to compare.',10,INK2,False),('Inventory value: no price or currency in source.',10,INK2,False),('Lead time: no promised dates in source.',10,INK2,False),('Open units are ordered, not received.',10,INK2,False)],1032,566,383,172)
            add('active filters',card('Active filters',TEAL,text=True,size='10D'),260,742,1155,22)
            label('footer',[('Open PO lines sorted by largest open unit balance. PO STATUS: Not received = zero packs received · Partly received = some packs received. Unit: units unless labelled lines.',8,MUTED,False),
                            ('KPI UNITS: STOCK ON HAND and OPEN SUPPLY UNITS are units · OPEN PO LINES, NOT RECEIVED and PARTLY RECEIVED are lines · UNITS SOLD 28D = invoiced units 4–31 May 2016.',8,MUTED,False)],260,770,1152,32)
        else:
            f=short('drill SKU context');page_obj['filterConfig']={'filters':[{'name':f,'field':field('Inventory','SKU'),'type':'Categorical','howCreated':'Drillthrough'}]}
            page_obj['pageBinding']={'name':short('binding SKU'),'type':'Drillthrough','referenceScope':'Default','acceptsFilterContext':'Default','parameters':[{'name':short('parameter SKU'),'boundFilter':f,'fieldExpr':field('Inventory','SKU'),'asAggregation':False}]}
            add('selected product',card('Product in focus',GOLD,text=True,size='15D'),260,124,1155,54)
            kpi_strip(add,['Stock on hand','Open supply units','Gross target gap','Scenario gap','Units sold 28d'],
                      [TEAL,TEAL,GOLD,TEAL,GOLD],y=190,h=80)
            add('sales',line_chart('Daily invoiced units  /  4–31 May 2016'),260,282,670,226)
            add('stock checkpoints',table('Inventory',['SKU','Bin','Urgency','Stock coverage (days)','Reorder level','Target stock'],'Stock checkpoints',[('Urgency','Ascending')],widths=[54,64,86,96,86,80],accent=TEAL,tip='Stock position for this SKU. Urgency: Critical (out of stock or under 7 days cover), Attention, Healthy. Coverage in days.'),942,282,473,226)
            add('po lines',table('Outstanding supply',po,'Purchase evidence  /  order dates, not delivery promises','Order date',po_w,bars=['Open units'],bar_color=TEAL,accent=TEAL,tip='Open PO lines for this SKU, newest order first. PO status derives from received packs. No supplier, ETA or lead time exists in the extract.'),260,520,760,222)
            label('arrival note',[('BUYER NOTE',9,GOLD,True),('Verify the ETA',18,WHITE,True),('Open units are not on hand. Confirm the delivery date before placing another order. Supplier and ETA are not in the source extract.',11,INK2,False)],1032,520,383,124)
            label('footer',[('Units: stock, gaps and sales are sellable units. Priority: Critical = out of stock or under 7 days cover; Attention = other flagged; Healthy = above reorder level. Clear a slicer with its eraser icon; shared slicers sync across pages.',8,MUTED,False),
                            ('Without a product selection, figures cover the current filter scope. Reorder quantity equals gross gap for a flagged SKU; confirm open supply first.',8,MUTED,False)],260,774,1152,32)
        doc(page/'page.json',PREFIX+'page/2.0.0',**page_obj)
