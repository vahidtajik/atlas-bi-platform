from pathlib import Path
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET
root=Path('report')
params={'Start':('DateTime','2016-05-01','Start date'),'Stop':('DateTime','2016-06-01','End date (exclusive)'),'Customer':('Integer','0','Customer ID (0 for all)')}
cols=['CustomerKey','CustomerName','Invoices','Sales','Profit']
widths=[.6,3.2,.8,1.3,1.3]
def text(name,v,style='',fmt='',pos=''):
    number=f'<Format>{fmt}</Format><TextAlign>Right</TextAlign>' if fmt else ''
    return f'<Textbox Name="{name}"><CanGrow>true</CanGrow><Paragraphs><Paragraph><TextRuns><TextRun><Value>{escape(v)}</Value><Style><FontFamily>Arial</FontFamily><FontSize>9pt</FontSize></Style></TextRun></TextRuns></Paragraph></Paragraphs>{pos}<Style>{style}{number}<VerticalAlign>Middle</VerticalAlign><PaddingLeft>4pt</PaddingLeft><PaddingRight>4pt</PaddingRight></Style></Textbox>'
def row(n,values):
    style=['#97D7CD','#F1F6F8','#CDE3EB'][n]
    cells=''
    for i,v in enumerate(values):
        fmt='N2' if i>2 and n else 'N0' if i==2 and n else ''
        t=text('T'+str(n)+str(i),v,f'<BackgroundColor>{style}</BackgroundColor>',fmt)
        cells+='<TablixCell><CellContents>'+t+'</CellContents></TablixCell>'
    return '<TablixRow><Height>0.24in</Height><TablixCells>'+cells+'</TablixCells></TablixRow>'
rows=row(0,['ID','Customer','Invoices','Net sales','Gross profit'])+row(1,['=Fields!'+x+'.Value' for x in cols])+row(2,['','Total']+['=Sum(Fields!'+x+'.Value)' for x in cols[2:]])
fields=''.join(f'<Field Name="{k}"><DataField>{k}</DataField></Field>' for k in cols)
qp=''.join(f'<QueryParameter Name="@{k}"><Value>=Parameters!{k}.Value</Value></QueryParameter>' for k in params)
rp=''.join(f'<ReportParameter Name="{k}"><DataType>{t}</DataType><DefaultValue><Values><Value>{v}</Value></Values></DefaultValue><Prompt>{label}</Prompt></ReportParameter>' for k,(t,v,label) in params.items())
cw=''.join(f'<TablixColumn><Width>{w}in</Width></TablixColumn>' for w in widths)
pos='<Height>0.33in</Height><Width>7.2in</Width>'
heading=text('Title','= "ATLAS   /   Customer sales     " & Format(Parameters!Start.Value,"yyyy-MM-dd") & "  to  " & Format(DateAdd("d",-1,Parameters!Stop.Value),"yyyy-MM-dd") & "   /   Source currency excl. tax"',pos=pos)
foot=text('Footer','= "WWI   /   Microsoft sample data                                     " & Globals!PageNumber & " of " & Globals!TotalPages',pos=pos)
xml=f"""<Report xmlns="http://schemas.microsoft.com/sqlserver/reporting/2008/01/reportdefinition">
<DataSources><DataSource Name="Atlas"><ConnectionProperties><DataProvider>SQL</DataProvider><ConnectString>Data Source=.\\SQL2022;Initial Catalog=AtlasSalesDW</ConnectString><IntegratedSecurity>true</IntegratedSecurity></ConnectionProperties></DataSource></DataSources>
<DataSets><DataSet Name="Clients"><Query><DataSourceName>Atlas</DataSourceName><QueryParameters>{qp}</QueryParameters><CommandText>{escape((root/'customers.sql').read_text())}</CommandText></Query><Fields>{fields}</Fields></DataSet></DataSets>
<Body><ReportItems><Tablix Name="ClientSales"><TablixBody><TablixColumns>{cw}</TablixColumns><TablixRows>{rows}</TablixRows></TablixBody>
<TablixColumnHierarchy><TablixMembers>{'<TablixMember />'*len(cols)}</TablixMembers></TablixColumnHierarchy>
<TablixRowHierarchy><TablixMembers><TablixMember><KeepWithGroup>After</KeepWithGroup><RepeatOnNewPage>true</RepeatOnNewPage></TablixMember><TablixMember><Group Name="Details" /></TablixMember><TablixMember><KeepWithGroup>Before</KeepWithGroup></TablixMember></TablixMembers></TablixRowHierarchy>
<DataSetName>Clients</DataSetName><Height>0.72in</Height><Width>7.2in</Width></Tablix></ReportItems><Height>0.75in</Height></Body><Width>7.2in</Width>
<Page><PageHeader><Height>0.4in</Height><PrintOnFirstPage>true</PrintOnFirstPage><PrintOnLastPage>true</PrintOnLastPage><ReportItems>{heading}</ReportItems></PageHeader>
<PageFooter><Height>0.4in</Height><PrintOnFirstPage>true</PrintOnFirstPage><PrintOnLastPage>true</PrintOnLastPage><ReportItems>{foot}</ReportItems></PageFooter>
<PageHeight>11.7in</PageHeight><PageWidth>8.3in</PageWidth><LeftMargin>0.5in</LeftMargin><RightMargin>0.5in</RightMargin><TopMargin>0.45in</TopMargin><BottomMargin>0.45in</BottomMargin></Page>
<ReportParameters>{rp}</ReportParameters><Language>en-US</Language></Report>"""
doc=ET.fromstring(xml)
ET.register_namespace('',doc.tag.split('}')[0][1:])
ET.indent(doc)
ET.ElementTree(doc).write(root/'Customers.rdl',encoding='utf-8',xml_declaration=True)
