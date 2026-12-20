# Build the report yourself — beginner walkthrough
Use this as a practical learning exercise or if your Power BI Desktop version does not open the generated PBIP.

## 1. Import raw CSV using Power Query
Open Power BI Desktop, choose **Home → Get data → Text/CSV**, select `data/orders_raw.csv` then **Transform Data**. Rename the query to `Sales`. Open **Advanced Editor** and paste the complete contents of `power-query/Sales.pq`. For an external file instead of the embedded sample, replace the Input line with e.g. `Input = File.Contents("C:\\Users\\yourname\\Downloads\\orders_raw.csv"),` using your actual path.

Step through Applied Steps:
1. Source / Headers: parse columns and promote headers.
2. TextClean: trim strings, proper case selected dimensions, fill blank dimensions as Unknown.
3. SafeTypes: convert dates and numeric columns; bad input becomes null.
4. ValidRows: filter blanks and out-of-range values.
5. UniqueOrders: deduplicate valid rows by OrderID, after buffering.
6. Sales / Cost / Profit: add currency columns.

Verify 414 rows and no duplicate OrderID. Power Query profiling can show errors, empty values and distributions. Select **Close & Apply**.

## 2. Create the Calendar table
Choose Home → Transform data → New Source → Blank Query. Rename it `Calendar`; in Advanced Editor paste `power-query/Calendar.pq`. Close & Apply. Confirm the Calendar Date column is Date and uniquely populated. In Model view create a many-to-one relationship Sales[OrderDate] → Calendar[Date] with single-direction filtering. Select Calendar, mark as date table using Date, and set Calendar[Month] to sort by Calendar[MonthNumber].

## 3. Create DAX measures
Right-click Sales in the Fields pane → New measure. Paste one expression from `dax/measures.dax` at a time. Format Total Sales, Total Profit and Average Order Value as ₹ currency, Profit Margin and MoM Sales Growth as percentages, and counts as whole numbers. Previous Month Sales and MoM are intended for a month-level selection or visual. Blank previous-month sales should mean no comparable prior period.

## 4. Design the report
Set canvas to 16:9. Import `assets/retail-theme.json` from the View ribbon. Use a simple grid with consistent margins.

| Visual | Field wells |
|---|---|
| Cards × 4 | Total Sales; Total Profit; Total Orders; Profit Margin |
| Line chart | X-axis Calendar[YearMonth]; Y-axis Total Sales; sort oldest to newest |
| Clustered bar chart | Y-axis Category; X-axis Total Sales; sort descending |
| Clustered column chart | X-axis Region; Y-axis Total Sales |
| Table | Product, Total Sales, Total Profit, Units Sold |
| Slicers × 4 | Calendar[Month], Sales[Region], Sales[Category], Sales[Channel] |

Set chart titles and ensure slicers filter the charts and cards. Add a clear page heading if desired. Enable data labels where legible. See the browser preview as a visual reference (it is not a screenshot of native Power BI).

## 5. Test and interpret
- Remove all filters; compare cards against data/quality_report.json.
- Select South, then Electronics; ensure cards and all charts change.
- Clear slicers. Test a month selection. Sort the product table by Total Sales.
- Explain the top category, top product, and highest revenue region. Distinguish synthetic sample insights from real business findings.

## 6. Save and publish
Save the project locally as PBIP (for Git) or PBIX (for sharing with Desktop). On GitHub upload the repository folder contents, keeping report and semantic model siblings. To enable the HTML companion, use Pages → Deploy from a branch → main → /docs. For a native Power BI interactive report, publish from Power BI Desktop to your own Power BI Service workspace; it is separate from GitHub and sharing depends on workspace/tenant permissions.
