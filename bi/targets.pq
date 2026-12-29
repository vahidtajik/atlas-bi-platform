(Input as binary) as table =>
let
    Headers = Table.PromoteHeaders(Csv.Document(Input,[Delimiter=",",Encoding=65001])),
    Long = Table.UnpivotOtherColumns(Headers,{"Year"},"Month","Target"),
    Typed = Table.TransformColumnTypes(Long,{{"Target",type number}},"en-US"),
    Months = Table.AddColumn(Typed,"MonthKey",each Date.ToText(Date.FromText("01-" & [Month] & "-" & [Year],[Format="dd-MMM-yyyy",Culture="en-US"]),"yyyy-MM"),type text),
    Result = Table.SelectColumns(Months,{"MonthKey","Target"})
in
    if Table.RowCount(Table.Distinct(Result,{"MonthKey"})) <> Table.RowCount(Result) then error "Duplicate period" else Result
