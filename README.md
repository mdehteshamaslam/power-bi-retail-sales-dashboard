# Retail Sales Analysis Dashboard — Power BI

An end-to-end, beginner-friendly Business Intelligence portfolio project that turns a deliberately messy retail sales CSV into a cleaned, modeled and interactive report. The project demonstrates the complete data analytics lifecycle: data generation, data profiling, ETL, data modeling, DAX, data visualization, quality assurance, interpretation and publication.

**Analysis period:** January–December 2025 | **Currency:** Indian rupees (INR) | **Data type:** Synthetic retail transaction data

**[Explore the live interactive dashboard](https://mdehteshamaslam.github.io/power-bi-retail-sales-dashboard/)** · [Download project files](https://github.com/mdehteshamaslam/power-bi-retail-sales-dashboard/archive/refs/heads/main.zip)

![Retail sales dashboard preview](assets/dashboard-preview.png)

> **Important:** Every order in this project is artificially generated for learning. The data does not represent an existing retailer, customer, financial statement or market survey. The image is a static preview of the web dashboard, not a screenshot from native Power BI Desktop.

## Contents

- [1. Project background and objectives](#1-project-background-and-objectives)
- [2. Data source and generation](#2-data-source-and-generation)
- [3. Data dictionary](#3-data-dictionary)
- [4. Data cleaning and transformation](#4-data-cleaning-and-transformation)
- [5. Data model and relationships](#5-data-model-and-relationships)
- [6. DAX calculations and KPI definitions](#6-dax-calculations-and-kpi-definitions)
- [7. Dashboard design and interaction](#7-dashboard-design-and-interaction)
- [8. Findings and interpretation](#8-findings-and-interpretation)
- [9. Data validation and testing](#9-data-validation-and-testing)
- [10. Repository structure](#10-repository-structure)
- [11. How to run and reproduce the project](#11-how-to-run-and-reproduce-the-project)
- [12. Limitations and future improvements](#12-limitations-and-future-improvements)

## 1. Project background and objectives

Imagine a retail business selling electronics, fashion, home goods and accessories through both online and physical retail channels across India. Order-level information is collected in a CSV file, but the raw data contains duplicate orders, missing values, inconsistent text and invalid numeric/date values. Simply adding the original sales figures would produce misleading results.

This project solves that problem by first making the data reliable, then using a simple Power BI model to answer common business questions:

- How much **net revenue and gross product profit** did the business generate?
- What was the number of unique orders, total units sold, and average order value?
- Which product categories, regions and individual products contribute the most revenue?
- How do sales and profit change from month to month?
- How do online and store-based retail sales compare?
- How does selecting a month, a region, a category or a channel change the report's KPIs?

The intended audience is a sales manager or business analyst who wants to monitor performance without manually calculating statistics from a spreadsheet.

### Tools and skills demonstrated

| Tool | Purpose |
|---|---|
| Python 3 | Reproducible generation of mock transactions, independent data cleaning and reconciliation |
| CSV | Portable input and output files |
| Power Query (M) | Extract, clean, transform and load transaction and date data |
| Power BI Desktop / PBIP | Semantic model, relationships and editable report definitions |
| DAX | Context-aware measures and time-intelligence calculations |
| HTML, CSS and JavaScript | Interactive browser companion using the exact same cleaned dataset |
| Git / GitHub | Source control, documentation and portfolio publication |

## 2. Data source and generation

### Where did we obtain the data?

The source is **not Kaggle, an external API, or a real company database**. The dataset was generated specifically for this project by [scripts/generate.py](scripts/generate.py) using Python's standard library, so that it can be freely reproduced without exposing confidential information.

- Raw source: [data/orders_raw.csv](data/orders_raw.csv).
- Clean data: [data/orders_clean.csv](data/orders_clean.csv).
- Generation method: deterministic pseudorandom generation with seed **2025**.
- Granularity: one transaction row represents one order with one product and a quantity of units.
- Date coverage: orders in every month of 2025; dates selected from days 1–28 of each month.
- Geographic coverage: North, South, East and West; missing region values become Unknown during cleaning.
- Sales channels: Online and Retail.
- Products: eight items spread across four categories.
- Raw records: **424**, including intentionally injected data-quality issues.

### Generation logic

The script creates 29 orders in January, 30 in February, and so on, adding one order each month until 40 in December. This creates **414 valid base orders**. Products and regions are sampled from weighted lists; quantity is a random integer between 1 and 5, and discounts are chosen from 0%, 5%, 10%, 15% or 20%. Each order is assigned a unique sequential ID such as `ORD-0001`.

The catalog uses fixed illustrative unit prices and costs, which make it possible to compute transaction-level revenue and profit.

| Category | Product | Unit price (₹) | Unit cost (₹) |
|---|---|---:|---:|
| Electronics | Headphones | 2,499 | 1,450 |
| Electronics | Smart Watch | 4,999 | 3,350 |
| Home | Desk Lamp | 1,299 | 710 |
| Home | Storage Set | 899 | 490 |
| Fashion | Sneakers | 1,999 | 1,080 |
| Fashion | Backpack | 1,599 | 850 |
| Accessories | Water Bottle | 699 | 290 |
| Accessories | Phone Case | 499 | 170 |

To reproduce realistic data-cleaning challenges, the generator deliberately adds the following defects:

- Four region values with inconsistent capitalization or spaces, three category values with the same issue, and two channel values with extra spaces and lowercase text.
- Two valid orders with a blank region.
- Six repeated orders copied from the original records.
- Four entirely new, invalid records: one with zero quantity, one with an invalid date, one missing a price, and one with an impossible 120% discount.

The original file is preserved so that anyone reviewing the portfolio can independently inspect the source and reproduce each transformation. Because the data is generated, the trends are illustrative and the increase in monthly order volume is partly built into the source design.

## 3. Data dictionary

### Raw Sales table

| Field | Data type after cleaning | Definition / rule |
|---|---|---|
| OrderID | Text | Unique transaction ID; required and trimmed |
| OrderDate | Date | Order date in ISO format (YYYY-MM-DD); required |
| Region | Text | North, South, East, West or Unknown |
| Category | Text | Electronics, Fashion, Home or Accessories |
| Product | Text | Product sold; standardized to title case |
| Channel | Text | Online or Retail |
| Quantity | Whole number | Number of units purchased; greater than zero |
| UnitPrice | Fixed decimal / currency | Selling price per unit before discount; positive |
| UnitCost | Fixed decimal / currency | Product cost per unit; non-negative |
| DiscountPct | Number | Discount expressed in percentage points (0–100) |

### Derived transaction columns

| Field | Calculation | Meaning |
|---|---|---|
| SalesAmount | Quantity × UnitPrice × (1 − DiscountPct / 100) | Net sales after discount, rounded to 2 decimals |
| CostAmount | Quantity × UnitCost | Total product cost for the order |
| ProfitAmount | SalesAmount − CostAmount | Gross product profit, before other operating expenses |

### Calendar table

| Field | Description |
|---|---|
| Date | Unique date across the entire calendar year 2025 |
| Year | Four-digit year |
| MonthNumber | Month index from 1 to 12, used to sort month names |
| Month | Abbreviated month name |
| YearMonth | YYYY-MM label, used for time-series sorting |

## 4. Data cleaning and transformation

### Step 1 — Import and examine the data

In Power BI Desktop, select **Home → Get data → Text/CSV**, choose the raw CSV, review the preview, then select **Transform Data** to open Power Query Editor. Rename the query to `Sales`.

Review data types, column distribution and column quality before implementing the transformation. In this project's source-controlled Power Query, the CSV content is embedded using Base64 so that refresh does not require a machine-specific file path. Base64 is just a transport encoding, not encryption. The original CSV is supplied separately, and the query can be adapted to read a local file through `File.Contents`.

The complete M code is available at [power-query/Sales.pq](power-query/Sales.pq). The table below documents the actual applied steps.

| Query step | Operation | Why it is needed |
|---|---|---|
| Input / Source | Decode CSV and parse it using comma delimiter, UTF-8 encoding and CSV quoting | Load the file reliably |
| Headers | Promote the first row into named column headers | Prevent headers being treated as data |
| TextClean | Trim IDs, trim text, standardize letter case, fill missing dimensions with Unknown | Prevent categories such as North and " north " from appearing separately |
| SafeTypes | Parse dates using yyyy-MM-dd; convert numeric fields using safe try/otherwise operations | Turn invalid values into null instead of crashing refresh |
| ValidRows | Reject missing order keys, invalid dates, nonpositive quantity/price, negative cost and discount outside 0–100 | Prevent erroneous transactions from distorting totals |
| UniqueOrders | Buffer the valid input and remove repeated OrderID values | Avoid double-counting; keep the first valid row per ID |
| Sales | Compute net sales after discount | Revenue measure |
| Cost | Calculate total product cost | Profitability analysis |
| Profit | Subtract total product cost from net sales | Profitability analysis |

### Step 2 — Standardize categorical text

The raw file contains labels representing the same business category in different forms. Instead of keeping them as separate groups, the transformation applies trimming and title casing.

| Example order | Raw field and value | Clean value | Reason |
|---|---|---|---|
| ORD-0006 | Region = " north " | North | Remove spaces and normalize capitalization |
| ORD-0010 | Category = " HOME " | Home | Standardize category labels |
| ORD-0071 | Channel = " online " | Online | Group channels consistently |
| ORD-0032 | Region = blank | Unknown | Retain valid financial facts rather than discarding the order |

Missing dimension values are handled separately from invalid transaction values. An order with an unknown region can still contribute valid revenue and profit. Dropping it would bias the totals. The two Unknown-region orders contribute ₹12,074.25 in net sales.

### Step 3 — Convert types and remove invalid transactions

Dates are parsed as date values; quantity is a whole number; prices and costs are numeric currency; discount is numeric. A failed conversion produces a null, which is subsequently rejected when the field is required. These are the four deliberately invalid records:

| Order ID | Issue | Resolution |
|---|---|---|
| BAD-01 | Quantity = 0 | Remove: a recorded sale must have a positive quantity |
| BAD-02 | OrderDate = "bad date" | Remove: unparseable date cannot be correctly placed on the calendar |
| BAD-03 | UnitPrice is blank | Remove: net sales cannot be calculated reliably |
| BAD-04 | DiscountPct = 120 | Remove: the discount falls outside the valid 0–100% range |

We do **not** replace unknown prices with zero or invent transaction dates; either would create false business figures.

### Step 4 — Identify and remove duplicates

`OrderID` is the transaction key because every generated order represents a single product order. There are six repeated IDs containing identical rows (e.g., ORD-0013 is copied). After rejecting invalid transactions, use `Table.Distinct` on OrderID to keep one row per valid order.

This is appropriate for this dataset's stated granularity. A real multi-item order table may contain several legitimate rows per order and would require an order-line key or a composite key instead.

### Step 5 — Create calculated transaction fields

For example, ORD-0013 records three pairs of sneakers at ₹1,999 each, with a 20% discount and unit cost ₹1,080:

- Gross list-price sales = 3 × 1,999 = **₹5,997.00**
- Net sales = 5,997 × (1 − 20/100) = **₹4,797.60**
- Total product cost = 3 × 1,080 = **₹3,240.00**
- Gross product profit = 4,797.60 − 3,240 = **₹1,557.60**

This ensures the financial measures incorporate discounts and costs, rather than multiplying unit price alone or incorrectly averaging individual margins.

### Step 6 — Reconcile cleaned data

| Quality check | Before | After |
|---|---:|---:|
| Input rows | 424 | 414 |
| Invalid rows | 4 | 0 |
| Duplicate rows beyond the first occurrence | 6 | 0 |
| Valid unique orders | 414 | 414 |
| Blank region | 2 | 0 |
| Unknown region | 0 | 2 |

**Row reconciliation:** 424 raw rows − 4 invalid records − 6 duplicates = **414 clean rows**. The retention rate is approximately 97.64%.

The independent Python transformation produces the cleaned CSV, including the calculated columns. The results are recorded in [data/quality_report.json](data/quality_report.json) and [data/summary.json](data/summary.json). In Desktop, inspect the Power Query steps, then select **Close & Apply**.

## 5. Data model and relationships

This project uses a simple two-table dimensional model, suitable for a beginner project.

```text
Calendar (365 rows)                  Sales (414 rows)
-------------------                  ----------------
Date  [unique, 1]  ────────────────> OrderDate  [many, *]
Year                                 OrderID
MonthNumber                          Region, Category, Product, Channel
Month                                Quantity, UnitPrice, UnitCost, DiscountPct
YearMonth                            SalesAmount, CostAmount, ProfitAmount
```

- **Fact table:** Sales contains transactions, numeric amounts and categorical attributes.
- **Date dimension:** Calendar contains a continuous date sequence from 1 January to 31 December 2025. It contains 365 unique dates, including days without orders.
- **Relationship:** Sales[OrderDate] joins Calendar[Date] as many-to-one, with a single-direction filter from Calendar to Sales.
- **Storage:** Both tables use Import mode.
- **Time analysis:** Calendar month and year-month fields provide a chronological timeline. The time-intelligence measures use Calendar[Date] so that prior-month comparisons work in an appropriate month context.
- **In Desktop:** Mark Calendar as the date table using its Date column; set Month to sort by MonthNumber.

Why separate Calendar? A continuous date dimension provides consistent period definitions and enables time intelligence even if the transaction table has missing dates. For a larger project, separate Product, Region and Channel dimensions could extend this to a fuller star schema.

The calendar M code is in [power-query/Calendar.pq](power-query/Calendar.pq). The model is stored in [RetailSales.SemanticModel/model.bim](RetailSales.SemanticModel/model.bim).

## 6. DAX calculations and KPI definitions

DAX measures calculate dynamically within filter context. They aggregate only the records that match selected months, regions, categories or channels. Use **Modeling → New measure** to create each expression individually.

```dax
Total Sales = SUM(Sales[SalesAmount])

Total Profit = SUM(Sales[ProfitAmount])

Total Orders = DISTINCTCOUNT(Sales[OrderID])

Profit Margin = DIVIDE([Total Profit], [Total Sales], 0)

Units Sold = SUM(Sales[Quantity])

Average Order Value = DIVIDE([Total Sales], [Total Orders], 0)

Previous Month Sales =
    CALCULATE([Total Sales], DATEADD('Calendar'[Date], -1, MONTH))

MoM Sales Growth =
    DIVIDE([Total Sales] - [Previous Month Sales], [Previous Month Sales])
```

| Measure | Business meaning |
|---|---|
| Total Sales | Sum of discounted transaction revenue |
| Total Profit | Sum of revenue less direct product cost |
| Total Orders | Distinct order count; protects against accidental repeated order IDs |
| Profit Margin | Total profit divided by total revenue; a weighted overall margin rather than mean of row margins |
| Units Sold | Total product quantity |
| Average Order Value | Average net revenue per unique order |
| Previous Month Sales | Total sales for dates shifted back one month |
| MoM Sales Growth | Relative change in sales vs. prior month; blank where there is no usable prior period |

The DIVIDE function avoids divide-by-zero errors. The previous-month and growth measures are intended for month-level analysis; January 2025 has no December 2024 data, so no growth comparison is available for that month. Display percentage measures using percentage formatting and currency measures in INR.

The full measure list is in [dax/measures.dax](dax/measures.dax).

## 7. Dashboard design and interaction

The report is designed as a 16:9 **Retail Sales Overview** page for fast interpretation. Rather than filling a page with unrelated charts, it places the most important KPIs first, then explanatory charts and a product-level detail table.

| Visual / component | Field or measure | Why it matters |
|---|---|---|
| KPI card: Total Sales | [Total Sales] | Revenue generated |
| KPI card: Total Profit | [Total Profit] | Direct product profitability |
| KPI card: Total Orders | [Total Orders] | Transaction volume |
| KPI card: Profit Margin | [Profit Margin] | Revenue efficiency |
| Monthly sales line chart | Calendar[YearMonth], [Total Sales] | Reveals peaks, dips and movement over time |
| Category sales bar chart | Sales[Category], [Total Sales] | Highlights category mix and top categories |
| Region sales column chart | Sales[Region], [Total Sales] | Compares market contributions |
| Product performance table | Product, sales, profit and units | Shows individual product performance |
| Four slicers | Month, Region, Category, Channel | Enables interactive analysis |

The web companion, [docs/index.html](docs/index.html), recreates these analytical views using HTML, CSS, JavaScript and embedded cleaned data ([docs/data.js](docs/data.js)). It supports coordinated filters, reset controls and exporting selected rows to CSV. It is a separate interactive web implementation, not a Power BI Service embed. It is published on [GitHub Pages](https://mdehteshamaslam.github.io/power-bi-retail-sales-dashboard/) from the `docs/` folder of the main branch.

**Example analysis:** Set Region to South, Category to Electronics and Channel to Online. The cards and visual groups should reflect only matching orders. Reset the filters to return to the full-year overview.

## 8. Findings and interpretation

### Full-year performance

| KPI | Result |
|---|---:|
| Net sales | ₹21,25,333.05 |
| Total product cost | ₹13,67,260.00 |
| Gross product profit | ₹7,58,073.05 |
| Profit margin | 35.67% |
| Unique orders | 414 |
| Units sold | 1,276 |
| Average order value | ₹5,133.65 |

The dataset demonstrates that a business can achieve ₹21.25 lakh in net sales while retaining about ₹7.58 lakh after direct product cost. Note that the model does not include taxes, freight, overhead, returns or other operating expenses, so this is **not net business profit**.

### Category performance

| Category | Sales (₹) | Profit (₹) | Orders |
|---|---:|---:|---:|
| Electronics | 11,39,919.80 | 3,33,169.80 | 121 |
| Fashion | 5,47,461.95 | 2,18,871.95 | 104 |
| Home | 2,60,265.15 | 1,03,625.15 | 81 |
| Accessories | 1,77,686.15 | 1,02,406.15 | 108 |

Electronics generates around **53.6% of overall revenue**, making it the leading category. Accessories accounts for substantially less revenue despite having 108 orders, illustrating the effect of lower item prices. Accessories' margin is approximately 57.6%, while Electronics' margin is about 29.2%; a revenue ranking is therefore not the same as a profitability ranking.

### Regional performance

| Region | Sales (₹) |
|---|---:|
| South | 6,71,930.15 |
| North | 6,64,196.05 |
| West | 4,59,851.90 |
| East | 3,17,280.70 |
| Unknown | 12,074.25 |

South narrowly leads North in sales, by ₹7,734.10. North and South together contribute roughly 62.9% of net sales. The Unknown group remains visible for data-quality tracking instead of concealing missing information.

### Products, months and channels

- **Smart Watch** is the highest-revenue individual product at ₹6,29,374.10, followed by Headphones at ₹5,10,545.70. Headphones, however, generated ₹1,82,845.70 profit versus Smart Watch's ₹1,50,324.10.
- **November** has the highest monthly sales, ₹2,19,870.80, followed by December at ₹2,13,855.70. March is lowest at ₹1,00,949.50.
- **Online sales** total ₹11,11,107.50 across 206 orders, compared with **Retail** sales of ₹10,14,225.55 across 208 orders. Online's higher revenue despite slightly fewer orders demonstrates the importance of evaluating order value as well as order volume.

### Illustrative recommendations

In an actual retail business, these findings would prompt further analysis of Electronics inventory availability, high-margin Accessories promotions, product-level profitability, underperforming regions and online channel order value. They would **not** justify real strategic decisions by themselves: this is a synthetic dataset with predefined products, costs, sampling weights and monthly order counts.

## 9. Data validation and testing

The project uses two independent representations of the transformation: the Power Query M source and a Python cleaner. The Python outputs serve as reconciliation targets for Power BI Desktop.

Run [scripts/validate.py](scripts/validate.py) to check:

- The raw and cleaned counts match the quality report.
- Order IDs in clean data are unique.
- Calculated sales, cost and profit reconcile row-by-row.
- Overall KPIs reconcile with the expected values.
- Report and model JSON are validly formatted; references, field bindings and canvas bounds are consistent.
- Embedded data used by the web companion matches the cleaned source.

Run [scripts/test-dashboard.js](scripts/test-dashboard.js) using Node.js to test dashboard KPI calculation, filter updates, reset behavior and product grouping.

**Verification scope:** These local checks passed. The published browser dashboard was also opened and tested: selecting South, Electronics and Online returned 20 orders; resetting the filters restored 414 orders and the full-year KPIs. Power BI Desktop (Windows) was not available in the build environment, so native report rendering, model refresh and native DAX execution must be verified on first open. The PBIP is supplied as editable source and a [manual build guide](BUILD_GUIDE.md) is included as a fallback. No native PBIX file or hosted Power BI Service report is claimed.

## 10. Repository structure

```text
power-bi-retail-sales-dashboard/
├── README.md
├── BUILD_GUIDE.md
├── RetailSales.pbip                    # Power BI Project entry point
├── RetailSales.Report/                 # Editable PBIR report page and visuals
├── RetailSales.SemanticModel/          # Model, partitions and calculations
├── assets/
│   ├── dashboard-preview.png
│   └── retail-theme.json
├── data/
│   ├── orders_raw.csv                  # Messy original input
│   ├── orders_clean.csv                # Clean independent output
│   ├── quality_report.json             # Reconciliation results
│   └── summary.json                    # KPI and grouped summaries
├── power-query/
│   ├── Sales.pq
│   └── Calendar.pq
├── dax/
│   └── measures.dax
├── docs/
│   ├── index.html                      # Interactive web dashboard
│   └── data.js                         # Embedded clean data
└── scripts/
    ├── generate.py                     # Recreate data and project source
    ├── validate.py                     # Validate data and project metadata
    ├── test-dashboard.js               # Validate dashboard logic
    └── preview.py                      # Generate static dashboard preview
```

## 11. How to run and reproduce the project

### Option A — Open the report in Power BI Desktop

1. Use GitHub **Code → Download ZIP** and extract the entire repository; preserve its folder hierarchy.
2. Install a current version of Power BI Desktop on Windows.
3. Open `RetailSales.pbip`. If your Desktop version requires it, enable Power BI Project / enhanced report format support in Options → Preview features and restart.
4. Refresh the data, check the model relationship and ensure Calendar is marked as a date table.
5. Verify the full-year KPI values against [data/quality_report.json](data/quality_report.json).
6. Test slicers and charts. For the supplied custom palette, select View → Themes → Browse for themes and import `assets/retail-theme.json`.
7. To create a standard single-file report, save as PBIX in Desktop.

If the Desktop version does not open the externally authored project, follow the beginner [BUILD_GUIDE.md](BUILD_GUIDE.md) to build it from the included CSV, M queries, DAX expressions and chart field mappings.

### Option B — Explore the interactive web dashboard

Visit the [live dashboard](https://mdehteshamaslam.github.io/power-bi-retail-sales-dashboard/) or open `docs/index.html` in a browser after downloading the repository, keeping `docs/data.js` beside it. The web companion has no external libraries or account requirement. On GitHub Pages, the same files can be served from the main branch's `/docs` folder.

### Option C — Generate and validate from scratch

Run the following commands from the repository directory:

```bash
python scripts/generate.py
python scripts/validate.py
node scripts/test-dashboard.js
```

The generator uses Python 3's standard library. The browser logic test requires Node.js; the optional static preview generator requires Matplotlib. The deterministic generation seed ensures the same mock input and metrics are reproducible.

### Publication

GitHub stores the source, documentation and HTML dashboard companion. Native Power BI reports are not executed by GitHub Pages; publishing a native report online requires Power BI Desktop/Service and applicable workspace permissions. The web dashboard is provided so portfolio visitors can explore the same synthetic data without opening Power BI.

## 12. Limitations and future improvements

- Synthetic data is useful for learning but cannot establish real market demand or company performance.
- One order contains only one product. A production model should use order-line grain and document its keys.
- Date coverage is limited to one year; year-over-year analysis is not supported.
- Product cost is the only cost modeled. Taxes, returns, delivery charges, inventory, marketing spend and overhead are excluded.
- A more advanced model could separate product, region and channel dimensions, add customer segments using privacy-safe data, maintain an error log and incorporate row-level security where appropriate.
- A future release could include multi-year data, drill-through pages, comparison to sales targets, incremental refresh and Power BI Service publication.

### Learning resources

- [Microsoft Learn: Power BI Desktop Projects](https://learn.microsoft.com/power-bi/developer/projects/projects-overview)
- [Report folder structure](https://learn.microsoft.com/power-bi/developer/projects/projects-report)
- [Semantic model folder structure](https://learn.microsoft.com/power-bi/developer/projects/projects-dataset)
- [Power Query M language](https://learn.microsoft.com/powerquery-m/)
- [DAX reference](https://learn.microsoft.com/dax/)

These are documentation references for the tools and project structure, **not sources of the retail transaction data**.

---

This project demonstrates a reproducible analytical workflow — from imperfect source data to validated business KPIs and an interactive retail dashboard.
