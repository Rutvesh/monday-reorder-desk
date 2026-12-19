"""Independent Excel controls. The SQL sheet is used only for the comparison."""
from datetime import date
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation


def write_workbook(path, meta, src, result):
    wb = Workbook(); summary = wb.active; summary.title = 'Read me'
    sheets = {name: wb.create_sheet(name) for name in ['Check', 'Stock', 'Sales', 'PO lines', 'SQL']}
    stock, sales, pos, sql, checks = (sheets[n] for n in ['Stock','Sales','PO lines','SQL','Check'])

    def source_sheet(ws, records, fields):
        ws.append(fields)
        for row_num, row in enumerate(records, 2):
            ws.append([date.fromisoformat(row[k]) if k in ('day','order_day') else row[k] for k in fields])
            for col,k in enumerate(fields,1):
                if isinstance(row[k], str) and k not in ('day','order_day'):
                    ws.cell(row_num,col).data_type = 's'

    source_sheet(stock, src['stock'], ['sku','item','bin','on_hand','reorder_level','target_units','source'])
    source_sheet(sales, src['sales_daily'], ['sku','day','units'])
    source_sheet(pos, src['open_po_lines'], ['line_id','sku','po_id','order_day','ordered_outers','received_outers','units_per_outer'])
    pos['H1'] = 'open_units'
    for i in range(2,pos.max_row+1):
        pos[f'H{i}'] = f'=IF(D{i}<=\'Read me\'!$B$3,(E{i}-F{i})*G{i},0)'
    source_sheet(sql, result, ['sku','flagged','gross_gap','open_po_units','gap_if_all_arrive','sales_28d','source'])
    checks.append(['SKU','Product','Flag','Gross gap','Open PO units','If all arrive','28d sales','SQL comparison','Source','Scenario gap'])
    n, p, s = stock.max_row, max(2,pos.max_row), max(2,sales.max_row)
    for i in range(2,n+1):
        comparisons = ','.join(f'{col}{i}=VLOOKUP(A{i},SQL!$A$2:$F${sql.max_row},{j},FALSE)' for j,col in enumerate('CDEFG',2))
        checks.append([f'=Stock!A{i}', f'=Stock!B{i}', f'=--(Stock!D{i}<=Stock!E{i})',
                       f'=IF(C{i}=1,MAX(0,Stock!F{i}-Stock!D{i}),0)',
                       f"=SUMIF('PO lines'!$B$2:$B${p},A{i},'PO lines'!$H$2:$H${p})", f'=MAX(0,D{i}-E{i})',
                       f'=SUMIFS(Sales!$C$2:$C${s},Sales!$A$2:$A${s},A{i},Sales!$B$2:$B${s},">="&\'Read me\'!$B$2,Sales!$B$2:$B${s},"<="&\'Read me\'!$B$3)',
                       f'=IFERROR(IF(AND({comparisons}),"MATCH","CHECK"),"MISSING")', f'=Stock!G{i}', f"=MAX(0,D{i}-INT(E{i}*'Read me'!$B$17))"])
    for row in [('Monday Reorder Desk','Excel control workbook'),('First sales date',date.fromisoformat(meta['window_start'])),
                ('Last sales date',date.fromisoformat(meta['window_end'])),('Source SKUs',f'=COUNTA(Stock!A2:A{n})'),
                ('Threshold alerts',f'=SUM(Check!C2:C{n})'),('Gross gap (units)',f'=SUM(Check!D2:D{n})'),
                ('Gap if all open units arrive',f'=SUM(Check!F2:F{n})'),('SKU mismatches',f'=B4-COUNTIF(Check!H2:H{n},"MATCH")'),
                ('SQL output rows',f'=COUNTA(SQL!A2:A{sql.max_row})'),('Control status','=IF(AND(B8=0,B9=B4),"PASS","CHECK")'),
                ('How to audit','Filter Check to Flag = 1. Trace each SKU to Stock, Sales and PO lines.'),
                ('What this proves','Excel independently calculates five quantities per SKU, then compares to SQL.'),
                ('Buyer decision','Open units do not have a delivery date. Confirm ETA before placing a purchase.'),
                ('Sources','Microsoft WWI sample plus a separately labelled, simulated textile catalogue.'),
                ('Microsoft sample SKUs',f'=COUNTIF(Stock!G2:G{n},"Microsoft WWI")'),
                ('Simulated textile SKUs',f'=COUNTIF(Stock!G2:G{n},"Simulated textile")'),
                ('Assumed on-time share',0.5),('Scenario gap (units)',f'=SUM(Check!J2:J{n})')]:
        summary.append(row)
    widths = {'Read me':[32,88],'Check':[10,55,10,13,17,15,13,20,21,18], 'Stock':[10,55,12,14,17,16,21],
              'Sales':[10,18,13], 'PO lines':[13,10,13,18,19,20,19,16], 'SQL':[10,12,15,19,22,15,21]}
    for ws in wb:
        ws.freeze_panes = 'C2' if ws.title=='Check' else 'A2'
        ws.sheet_view.showGridLines = False
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.row_dimensions[1].height = 28
        if ws != summary:
            ws.auto_filter.ref = ws.dimensions
        for i,width in enumerate(widths[ws.title],1):
            ws.column_dimensions[get_column_letter(i)].width = width
        for cell in ws[1]:
            cell.font = Font(name='Calibri',size=11,bold=True,color='FFFFFF')
            cell.fill = PatternFill('solid',fgColor='194650')
            cell.alignment = Alignment(vertical='center')
    for i in [2,3]: summary[f'B{i}'].number_format = 'dd mmm yyyy'
    for i in range(11,15):
        summary[f'B{i}'].alignment=Alignment(wrap_text=True,vertical='center'); summary.row_dimensions[i].height=32
    checks.conditional_formatting.add(f'H2:H{n}',CellIsRule(operator='notEqual',formula=['"MATCH"'],fill=PatternFill('solid',fgColor='FFE2BD')))
    summary['B10'].font=Font(bold=True,color='194650',size=14)
    share=DataValidation(type='decimal',operator='between',formula1='0',formula2='1',allow_blank=False)
    share.showErrorMessage=True; share.errorTitle='Enter 0%–100%'; share.error='Enter an on-time share between 0% and 100%.'
    summary.add_data_validation(share);share.add(summary['B17']);summary['B17'].number_format='0%'
    summary['B17'].fill=PatternFill('solid',fgColor='DFEFEB')
    wb.calculation.fullCalcOnLoad=True
    wb.save(path)
