let
    First = #date(2025,1,1),
    Last = #date(2025,12,31),
    Dates = List.Dates(First, Duration.Days(Last-First)+1, #duration(1,0,0,0)),
    Calendar = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),
    Typed = Table.TransformColumnTypes(Calendar,{{"Date",type date}}),
    Year = Table.AddColumn(Typed,"Year",each Date.Year([Date]),Int64.Type),
    MonthNumber = Table.AddColumn(Year,"MonthNumber",each Date.Month([Date]),Int64.Type),
    Month = Table.AddColumn(MonthNumber,"Month",each Date.ToText([Date],"MMM","en-US"),type text),
    YearMonth = Table.AddColumn(Month,"YearMonth",each Date.ToText([Date],"yyyy-MM","en-US"),type text)
in
    YearMonth
