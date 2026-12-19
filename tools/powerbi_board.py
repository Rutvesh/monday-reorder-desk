"""Ember: dark native report layout. The wallpaper is decorative; all data and controls are live."""
import shutil
from pathlib import Path

from tools.powerbi import data_visual, doc, field, lit, short

PAGES = ('Inventory overview', 'Shortage queue', 'Supply exposure', 'Item inspection')
PREFIX = 'item/report/definition/'
DESIGN = Path(__file__).resolve().parents[1]/'design'
# Ember tokens: dark navy surfaces, ember accents, ink text (contrast checked on each surface).
INK, INK2, MUTED, CHIP_INK, WHITE = '#F2F6FA', '#A8B9C9', '#7E93A6', '#0E141C', '#FFFFFF'
PANEL, CARD, HEAD, EDGE, FIELD = '#18222F', '#1B2738', '#1F2B3B', '#2A3A50', '#223045'
BRAND, DEEP, HOT = '#F26B4B', '#B8432A', '#FF8A6A'
# Validated dark categorical order (dataviz validator on #18222F: all checks pass).
BLUE, ORANGE, GREEN, GOLD, PINK, PURPLE, STEEL = '#3987e5', '#d95926', '#199e70', '#c98500', '#d55181', '#9085e9', '#5b8fb3'
# One filter-chip hue per dimension, always also identified by its text label.
FILTERS = {
    'Data source': ('Inventory', 'Data source', BLUE),
    'Buyer action': ('Inventory', 'Buyer action', GREEN),
    'On-time share (%)': ('Arrival assumption', 'On-time supply %', PURPLE),
    'Stock condition': ('Inventory', 'Stock condition', GOLD),
    'Product': ('Inventory', 'Find a product', PINK),
    'Bin': ('Inventory', 'Storage bin', STEEL),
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


def panel(visual, title=None, surface=PANEL, accent=None, title_bg=HEAD, title_fg=INK):
    frame=visual.setdefault('visualContainerObjects',{})
    frame.update(background=props(show=lit('true'),color=fill(surface),transparency=lit('0D')),
                 border=props(show=lit('true'),color=fill(accent or EDGE),radius=lit('6D'),width=lit('1D')))
    if title:
        frame['title']=props(show=lit('true'),text=q(title),fontFamily=q('Segoe UI Semibold'),fontSize=lit('11D'),
                             fontColor=fill(title_fg),background=fill(title_bg),titleWrap=lit('false'))
    return visual


def slicer(column):
    entity,title,chip=FILTERS[column]
    v=data_visual('slicer',entity,[column]); v['objects']={
        'data':props(mode=q('Dropdown')), 'header':props(show=lit('false')),
        'general':props(selfFilterEnabled=lit('true' if column in ('Product','Bin') else 'false')),
        'selection':props(singleSelect=lit('true' if column=='On-time share (%)' else 'false'),selectAllCheckboxEnabled=lit('false')),
        'items':props(fontColor=fill(INK),background=fill(FIELD),textSize=lit('11D'),fontFamily=q('Segoe UI'))}
    if column=='On-time share (%)':
        v['objects']['general'][0]['properties']['filter']={'filter':in_filter(entity,column,'50L')}
    if column in ('Data source','Buyer action','On-time share (%)'):
        v['syncGroup']={'groupName':'Ember '+column,'fieldChanges':True,'filterChanges':True}
    return panel(v,title,PANEL,chip,chip,CHIP_INK)


def card(measure, accent, text=False, size='22D'):
    v=data_visual('card','Inventory',[measure],measure=True)
    v['objects']={'labels':props(labelDisplayUnits=lit('1D'),fontSize=lit('12D' if text else size),
                                color=fill(INK),fontFamily=q('Segoe UI Semibold')),
                  'categoryLabels':props(show=lit('false' if text else 'true'),color=fill(INK2),fontSize=lit('10D'))}
    return panel(v,surface=CARD,accent=accent)


def button(label, action, dest=None, *, active=False, primary=False, tip=''):
    normal = BRAND if active else DEEP if primary else FIELD
    fg = CHIP_INK if active else WHITE
    hover = HOT if active else '#C9512F' if primary else '#2E4059'
    def state(name, **p): return {'selector':{'id':name},'properties':p}
    objects = {'text':[{'properties':{'show':lit('true')}},state('default',text=q(label),fontColor=fill(fg),fontFamily=q('Segoe UI Semibold'),fontSize=lit('11D'),horizontalAlignment=q('center'),verticalAlignment=q('middle'))],
               'icon': [state('default',shapeType=q('blank'))],
               'fill':[{'properties':{'show':lit('true')}},state('default',fillColor=fill(normal),transparency=lit('0D')),state('hover',fillColor=fill(hover),transparency=lit('0D'))],
               'outline':props(show=lit('false')),'shape':[state('default',roundEdge=lit('8L'))]}
    link={'show':lit('true'),'type':q(action),'tooltip':q(tip or label)}
    if dest:link[{'Drillthrough':'drillthroughSection','PageNavigation':'navigationSection','Bookmark':'bookmark'}[action]]=q(dest)
    if action=='Drillthrough':link.update(disabledTooltip=q('Select one SKU row first.'),enabledTooltip=q('Inspect the selected SKU.'))
    return {'visualType':'actionButton','objects':objects,'visualContainerObjects':{
        'visualLink':props(**link),'background':props(show=lit('false')),'visualHeader':props(show=lit('false'))}}


def bar_chart(entity, category, measure, title, accent=ORANGE, percent=False):
    def projection(k,kind):return {'field':field(entity,k,kind),'queryRef':entity+'.'+k,'active':True}
    vis={'visualType':'clusteredBarChart','drillFilterOtherVisuals':True,
         'query':{'queryState':{'Category':{'projections':[projection(category,'Column')]},'Y':{'projections':[projection(measure,'Measure')]}},
                  'sortDefinition':{'sort':[{'field':field(entity,measure,'Measure'),'direction':'Descending'}]}},
         'objects':{'legend':props(show=lit('false')),'dataPoint':props(defaultColor=fill(accent)),
                    'categoryAxis':props(showAxisTitle=lit('false'),labelColor=fill(INK2),fontSize=lit('10D'),maxMarginFactor=lit('52L')),
                    'valueAxis':props(showAxisTitle=lit('false'),labelColor=fill(MUTED),fontSize=lit('9D')),
                    'labels':props(show=lit('true')) if percent else props(show=lit('true'),labelDisplayUnits=lit('1D'),labelPrecision=lit('0D'))}}
    return panel(vis,title,accent=accent)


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
    return panel(vis,title,accent=accent)


def in_filter(entity, column, literal):
    return {'Version':2,'From':[{'Name':'i','Entity':entity,'Type':0}],'Where':[{'Condition':{'In':{
        'Expressions':[field(entity,column,alias=True)],'Values':[[{'Literal':{'Value':literal}}]]}}}]}


def threshold(key):
    return {'name':short(key),'field':field('Inventory','Threshold flag'),'type':'Categorical',
            'filter':in_filter('Inventory','Threshold flag','1L')}


def table(entity, keys, title, sort=None, widths=None, bars=None, bar_color=ORANGE, accent=None):
    v=data_visual('tableEx',entity,keys,sort=sort)
    objects={}
    if widths:
        objects['columnWidth']=[{'selector':{'metadata':entity+'.'+k},'properties':{'value':lit(str(w)+'D')}} for k,w in zip(keys,widths,strict=True)]
    if bars:
        objects['columnFormatting']=[{'selector':{'metadata':entity+'.'+k},'properties':{'dataBars':{
            'positiveColor':fill(bar_color),'negativeColor':fill(bar_color),'axisColor':fill(EDGE),
            'reverseDirection':lit('false'),'hideText':lit('false')}}} for k in bars]
    if objects:v['objects']=objects
    return panel(v,title,accent=accent)


def search_bookmark(base, page):
    # Drillthrough adds page filters. Clearing slicers alone leaves the last SKU in scope.
    name=short('new item search'); visuals={}
    for column in ('Product','Data source','Bin','On-time share (%)'):
        entity=FILTERS[column][0]; expression=field(entity,column); objects={'data':props(mode=q('Dropdown'))}
        if column=='On-time share (%)':objects['general']=props(filter={'filter':in_filter(entity,column,'50L')})
        visuals[short(PAGES[3]+'/filter '+column)]={'singleVisual':{'visualType':'slicer',
            'objects':{'merge':objects},'activeProjections':{'Values':[expression]}}}
    sku={'name':short('drill SKU context'),'type':'Categorical','expression':field('Inventory','SKU'),'howCreated':5}
    state={'version':'1.3','activeSection':page,'sections':{page:{'filters':{'byExpr':[sku]},'visualContainers':visuals}}}
    doc(base/'bookmarks/bookmarks.json',PREFIX+'bookmarksMetadata/1.0.0',items=[{'name':name}])
    doc(base/'bookmarks'/(name+'.bookmark.json'),PREFIX+'bookmark/2.0.0',name=name,displayName='New item search',
        options={'suppressDisplay':True},explorationState=state)
    return name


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
    ids=[short(p) for p in PAGES]; reset=search_bookmark(base,ids[3])
    doc(base/'pages/pages.json',PREFIX+'pagesMetadata/1.0.0',pageOrder=ids,activePageName=ids[0])
    resource={'expr':{'ResourcePackageItem':{'PackageName':'RegisteredResources','PackageType':1,'ItemName':'ember-canvas.png'}}}
    bg={'background':props(transparency=lit('0D'),image={'image':{'name':q('ember-canvas.png'),'url':resource,'scaling':q('Fit')}})}
    hints=('Six live KPIs, share-of-alert bars and the daily trend. Click a bar to cross-filter the board.',
           'Prioritize flagged SKUs and trace the outstanding purchase lines.',
           'Check supply exposure before placing another purchase order.',
           'Inspect stock, demand and supplier evidence for one product.')
    lines=('Data source','Buyer action','On-time share (%)')
    queue_lines=('Data source','Buyer action','On-time share (%)','Stock condition')
    for idx,name in enumerate(PAGES):
        page=base/'pages'/ids[idx]; page_obj={'name':ids[idx],'displayName':name,'displayOption':'FitToPage','width':1440,'height':810,'objects':bg};z=0
        def add(key,v,x,y,w,h,filters=None):
            nonlocal z
            ident=short(name+'/'+key);o={'name':ident,'position':dict(x=x,y=y,z=z,width=w,height=h,tabOrder=z),'visual':v};z+=1
            if filters:o['filterConfig']={'filters':filters}
            doc(page/'visuals'/ident/'visual.json',PREFIX+'visualContainer/2.0.0',**o);return ident
        def label(key,lines,x,y,w,h):return add(key,text_block(*lines),x,y,w,h)
        add('brand',text_block(('PURCHASING  /  WORKSPACE',9,WHITE,True),('Reorder Desk',21,WHITE,True),('Ember board',9,WHITE,False)),12,8,212,82)
        label('navigation label',[('WORKSPACE PAGES',9,WHITE,True)],12,88,214,30)
        for i,(title,target) in enumerate(zip(PAGES,ids,strict=True)):
            add('go to '+title,button(title,'PageNavigation',target,active=i==idx,tip='Open '+title),16,118+i*39,203,34)
        label('filters label',[('FILTER THIS VIEW',9,WHITE,True)],12,276,215,30)
        columns=lines if idx==0 else queue_lines if idx in (1,2) else ('Product','Data source','Bin','On-time share (%)')
        for j,col in enumerate(columns):add('filter '+col,slicer(col),16,308+j*78,203,72)
        clear=(button('New item search','Bookmark',reset,tip='Clear the selected SKU and search filters; restore 50% arrival') if idx==3 else
               button('Clear page slicers','ClearAllSlicers',tip='Clear the slicer selections on this page'))
        add('clear slicers',clear,16,626 if len(columns)>3 else 548,203,34)
        label('rail note',[('DATA NOTE',9,WHITE,True),('227 Microsoft sample SKUs',10,WHITE,False),('373 simulated textile SKUs',10,WHITE,False),('Arrival share is an assumption',10,WHITE,False)],12,690,214,84)
        label('title',[(name,27,WHITE,True),(hints[idx],11,WHITE,False)],254,10,880,88)
        label('period',[('SALES WINDOW',9,WHITE,True),('04–31 MAY 2016',13,WHITE,True)],1161,24,250,63)
        if idx==0:
            add('insight',card('Largest gap SKU',ORANGE,text=True),260,124,1155,36)
            kpi_strip(add,['SKUs checked','Threshold alerts','Gross target gap','Scenario gap','Open supply units','Units sold 28d'],
                      [BLUE,ORANGE,GOLD,GREEN,PURPLE,PINK],y=170,h=82,size='21D')
            action=add('action share',bar_chart('Inventory','Buyer action','Share of alerts (%)','Alerts by buyer action  /  share of flagged SKUs',ORANGE,percent=True),260,262,560,164,[threshold('overview action alerts')])
            trend=add('sales',line_chart('Daily invoiced units  /  4–31 May'),832,262,583,164)
            add('condition share',bar_chart('Inventory','Stock condition','Share of alerts (%)','Alerts by stock condition  /  share of flagged SKUs',GOLD,percent=True),260,436,377,172,[threshold('overview condition alerts')])
            add('supply by action',bar_chart('Inventory','Buyer action','Open supply units','Open supply units  /  by buyer action',GREEN),649,436,377,172)
            add('supply by source',bar_chart('Inventory','Data source','Open supply units','Open supply units  /  by data source',BLUE),1038,436,377,172)
            priority=add('priority products',table('Inventory',['SKU','Product','Buyer action','On hand','Gross gap','Scenario gap'],'Priority products  /  largest gross gap first','Gross gap',[60,400,230,120,140,140],bars=['Gross gap'],bar_color=ORANGE,accent=ORANGE),260,612,1155,160,[threshold('overview priority alerts')])
            page_obj['visualInteractions']=[{'source':action,'target':t,'type':'DataFilter'} for t in (priority,trend)]
            label('footer',[('Select a buyer-action bar to filter the product list and sales trend. An arrival share is an assumption, not an ETA.',10,MUTED,False)],256,780,1152,26)
        elif idx==1:
            page_obj['filterConfig']={'filters':[threshold('queue page alerts')]}
            kpi_strip(add,['Threshold alerts','Gross target gap','Scenario gap','Gap after all arrivals','Flagged open units'],
                      [ORANGE,GOLD,GREEN,BLUE,PURPLE],y=124,h=84)
            keys=['SKU','Product','Stock condition','On hand','Gross gap','Open PO units','Scenario gap','Buyer action']
            # Preserve the locally saved product-descending queue sort; the overview remains gap-ranked.
            queue=add('queue',table('Inventory',keys,'Flagged products  /  select a row to inspect its purchase lines','Product',[62,258,138,86,92,108,100,211],bars=['Gross gap','Scenario gap'],bar_color=ORANGE,accent=ORANGE),260,220,1155,304)
            po=['PO number','SKU','Order date','Ordered packs','Received packs','Units per pack','Open units']
            inbound=add('inbound',table('Outstanding supply',po,'Outstanding purchase lines  /  largest open lines first','Open units',[92,66,126,108,108,94,80],bars=['Open units'],bar_color=GREEN,accent=GREEN),260,536,760,236)
            label('drill explanation',[('ITEM EVIDENCE',9,BRAND,True),('Inspect one SKU',18,INK,True),('Select a product row, then open its stock, sales and supplier evidence.',11,INK2,False)],1032,536,383,112)
            add('drill to SKU',button('Inspect selected SKU','Drillthrough',ids[3],primary=True),1044,660,349,48)
            page_obj['visualInteractions']=[{'source':queue,'target':inbound,'type':'DataFilter'}]
            label('footer',[('Report buttons: Ctrl+click in Power BI Desktop edit mode. You can also right-click a SKU row and choose Drill through.',10,MUTED,False)],256,776,1152,28)
        elif idx==2:
            kpi_strip(add,['Stock on hand','Open supply units','Flagged open units','Open PO lines','Units sold 28d'],
                      [BLUE,ORANGE,GOLD,GREEN,PURPLE],y=124,h=84)
            add('supply by action',bar_chart('Inventory','Buyer action','Open supply units','Open supply units  /  by buyer action',GREEN),260,220,560,176)
            add('supply by source',bar_chart('Inventory','Data source','Open supply units','Open supply units  /  by data source',BLUE),832,220,583,176)
            po=['PO number','SKU','Order date','Ordered packs','Received packs','Units per pack','Open units']
            add('po exposure',table('Outstanding supply',po,'Purchase order lines  /  largest open exposure first','Open units',[92,66,126,108,108,94,80],bars=['Open units'],bar_color=GREEN,accent=GREEN),260,408,760,340)
            add('supply by condition',bar_chart('Inventory','Stock condition','Open supply units','Open supply units  /  by stock condition',GOLD),1032,408,383,168)
            label('exposure note',[('EXPOSURE NOTE',9,BRAND,True),('Open units are ordered, not received.',16,INK,True),('Open units count only the pack balance of open purchase lines. They are not on hand and carry no promised date; the arrival share stays an assumption.',11,INK2,False)],1032,588,383,160)
            label('footer',[('Figures cover every SKU in the current filter scope. Open PO lines are sorted by their largest open unit balance.',10,MUTED,False)],256,776,1152,28)
        else:
            f=short('drill SKU context');page_obj['filterConfig']={'filters':[{'name':f,'field':field('Inventory','SKU'),'type':'Categorical','howCreated':'Drillthrough'}]}
            page_obj['pageBinding']={'name':short('binding SKU'),'type':'Drillthrough','referenceScope':'Default','acceptsFilterContext':'Default','parameters':[{'name':short('parameter SKU'),'boundFilter':f,'fieldExpr':field('Inventory','SKU'),'asAggregation':False}]}
            add('selected product',card('Product in focus',ORANGE,text=True,size='15D'),260,124,1155,54)
            kpi_strip(add,['Stock on hand','Open supply units','Gross target gap','Scenario gap','Units sold 28d'],
                      [BLUE,ORANGE,GOLD,GREEN,PURPLE],y=190,h=80)
            add('sales',line_chart('Daily invoiced units  /  4–31 May'),260,282,670,226)
            add('stock checkpoints',table('Inventory',['SKU','Bin','Reorder level','Target stock'],'Stock checkpoints',widths=[88,92,138,132],accent=GOLD),942,282,473,226)
            po=['PO number','SKU','Order date','Ordered packs','Received packs','Units per pack','Open units']
            add('po lines',table('Outstanding supply',po,'Supplier evidence  /  order dates, not delivery promises',widths=[100,72,138,118,118,102,90],bars=['Open units'],bar_color=GREEN,accent=GREEN),260,520,760,232)
            label('arrival note',[('BUYER NOTE',9,BRAND,True),('Verify the ETA',18,INK,True),('Open units are not on hand. Confirm the delivery date before placing another order.',11,INK2,False)],1032,524,383,116)
            add('back',button('Back to previous view','Back',primary=True),1044,656,349,44)
            label('footer',[('New item search clears the previous SKU and restores 50% arrival. Without a product selection, figures cover the current scope.',10,MUTED,False)],256,776,1152,28)
        doc(page/'page.json',PREFIX+'page/2.0.0',**page_obj)
