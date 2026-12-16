# RetailPulse: Exploring U.S. Retail Trends

**Course:** HUDM 5001 – Final Project  
**Authors:** Yingqian Shao & Christy Yan  
**Institution:** Teachers College, Columbia University  
**Study Period:** 2017–2025

## Project Overview

RetailPulse is an interactive data analytics project that explores U.S. retail sales trends, annual growth, and seasonal purchasing patterns using monthly data from the U.S. Census Bureau's Monthly Retail Trade Survey (MRTS).

The project collects data through the Census API, cleans and transforms it using Pandas, stores validated records in a SQLite database, and presents the results through an interactive Dash dashboard powered by Plotly.

By comparing five retail categories across nine years, RetailPulse helps users understand how retail sales evolve over time and which categories experience the strongest holiday-season sales uplift.

## Background and Motivation

Inspired by the holiday shopping season and Black Friday, we became interested in understanding whether different retail categories experience similar seasonal sales patterns.

Although the holiday season is often associated with increased consumer spending, the magnitude of this increase may vary considerably across retail categories.

RetailPulse provides an accessible way to explore these differences through interactive visualizations without requiring users to write Python or SQL queries.

The project is designed for retail planners, business analysts, students, educators, and other users interested in understanding U.S. retail trends.

## Research Questions

1. How have monthly retail sales changed across selected U.S. retail categories from 2017 to 2025?

2. How do annual sales and year-over-year sales growth differ across the five selected retail categories?

3. How does monthly seasonality vary across retail categories, and which categories experience the largest median holiday sales uplift in November and December?

## Data Source

This project uses publicly available monthly retail sales data from the U.S. Census Bureau's Monthly Retail Trade Survey (MRTS).

| Attribute | Description |
|---|---|
| Data provider | U.S. Census Bureau |
| Dataset | Monthly Retail Trade Survey (MRTS) |
| API endpoint | [Census MRTS API](https://api.census.gov/data/timeseries/eits/mrts) |
| Study period | January 2017 – December 2025 |
| Data frequency | Monthly |
| Measure analyzed | Retail sales |
| Unit | Millions of nominal U.S. dollars |
| Seasonal adjustment | Not seasonally adjusted |
| Number of retail categories | 5 |
| Observations per category | 108 |
| Total observations | 540 |

The data pipeline retrieves records from the Census API one calendar year at a time.

Non-seasonally adjusted sales are used to preserve seasonal fluctuations and investigate holiday-related sales patterns.

A Census API key is required when rebuilding the database. The key is accessed through the `CENSUS_API_KEY` environment variable and should never be committed to the repository.

The included SQLite database allows users to run the dashboard without obtaining an API key.

### Selected Retail Categories

- Clothing and accessories
- Electronics and appliances
- Furniture and home furnishings
- Health and personal care
- Sporting goods, hobby, books and music

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Requests | API requests and data retrieval |
| JSON | API response processing |
| Pandas | Data cleaning, transformation, and aggregation |
| SQLite | Relational database storage |
| SQL | Data retrieval and filtering |
| Plotly | Interactive data visualization |
| Dash | Web application development and callbacks |
| HTML and CSS | Dashboard structure and visual styling |
| Google Colab | Development, analysis, and testing |
| GitHub | Version control and project documentation |

## Project Structure

```text
RetailPulse/
├── assets/
│   ├── dashboard.png
│   └── style.css
├── data/
│   └── retailpulse.db
├── .gitignore
├── analytics.py
├── app.py
├── final_project.ipynb
├── pipeline.py
├── README.md
└── requirements.txt
```

| File | Description |
|---|---|
| `final_project.ipynb` | Documents the project workflow, exploratory analysis, visualizations, testing, and conclusions. |
| `pipeline.py` | Retrieves, cleans, validates, and stores Census data. |
| `analytics.py` | Executes SQL queries and prepares data for analysis. |
| `app.py` | Builds the interactive Dash application and defines its callbacks. |
| `data/retailpulse.db` | Contains the validated SQLite database snapshot. |
| `assets/style.css` | Defines the dashboard layout and visual styling. |
| `assets/dashboard.png` | Provides a screenshot of the working dashboard. |
| `requirements.txt` | Lists the required Python dependencies. |
| `.gitignore` | Excludes unnecessary local and temporary files from version control. |
| `README.md` | Provides project documentation and setup instructions. |

## Project Architecture

RetailPulse follows a modular data processing and visualization workflow.

```mermaid
flowchart LR
    A[Census MRTS API] --> B[Requests and JSON]
    B --> C[Pandas]
    C --> D[SQLite Database]
    D --> E[SQL Queries]
    E --> F[Dash and Plotly]
```

The architecture separates data collection, data processing, database management, analytical queries, and dashboard development.

### 1. Data Collection

The project uses Python's `requests` library to retrieve monthly retail sales data from the Census API.

The data collection process includes:

- Requesting data for each calendar year.
- Checking HTTP responses.
- Processing JSON responses.
- Handling request failures and invalid responses.
- Combining yearly records into a unified dataset.

### 2. Data Cleaning and Transformation

Pandas is used to prepare the raw API responses for analysis.

The cleaning and validation process includes:

- Selecting relevant retail sales records.
- Converting date and sales variables into appropriate data types.
- Checking for missing, invalid, and nonpositive sales values.
- Identifying and removing exact duplicate records when present.
- Detecting conflicting duplicate observations.
- Checking monthly data coverage.
- Selecting comparable retail categories from a consistent classification cohort.
- Organizing the cleaned data for database storage.

The resulting dataset contains 540 monthly observations across five retail categories.

### 3. Database Storage

The cleaned dataset is stored in a SQLite relational database.

The database contains three tables.

| Table | Purpose |
|---|---|
| `industries` | Stores retail industry codes and category names. |
| `sales` | Stores monthly sales observations associated with retail industry codes. |
| `snapshot` | Stores data source and retrieval metadata. |

The database structure supports consistent data organization, efficient querying, and reproducible analysis.

### 4. SQL Queries and Analytics

The `analytics.py` module retrieves data from SQLite using parameterized SQL queries.

It supports:

- Retrieving available retail categories.
- Identifying the available year range.
- Filtering records by selected categories.
- Filtering records by selected years.
- Returning monthly sales observations for visualization.

### 5. Interactive Visualization

The processed data is presented through a Dash web application using interactive Plotly charts.

Users can explore retail trends by changing category selections and year ranges.

## Interactive Dashboard

The dashboard is developed using Dash, including `dash.html` and `dash.dcc`, with custom CSS styling.

It contains a descriptive header, a dedicated filter panel, a status message, and four interactive visualizations arranged in a structured grid.

### Interactive Controls

| Control | Function |
|---|---|
| Category Dropdown | Allows users to select one or multiple retail categories. |
| Year Range Slider | Allows users to adjust the analysis period. |

### Interactive Visualizations

| Visualization | Purpose |
|---|---|
| Monthly Retail Sales Trends | Compares monthly sales trends across selected retail categories. |
| Year-over-Year Sales Growth | Compares annual sales growth across categories for the latest selected year when the previous year is available. |
| Monthly Seasonality Heatmap | Identifies recurring seasonal sales patterns across retail categories. |
| Holiday Opportunity Matrix | Compares median holiday sales uplift with year-over-year sales growth. Bubble size represents annual sales. |

### Dashboard Interactivity and Callbacks

The dashboard uses the `@app.callback` decorator to connect user inputs to visualization outputs.

When a user changes the category dropdown or year-range slider, the application queries the SQLite database and updates the corresponding charts and status message.

The callback handles multiple inputs and updates multiple outputs simultaneously.

The application also handles edge cases, including:

- Empty category selections.
- Filters with no matching records.
- Insufficient year coverage for year-over-year growth calculations.

When the selected data is insufficient, the dashboard displays an informative message rather than crashing.

### Dashboard Screenshot

![RetailPulse Interactive Dashboard](assets/dashboard.png)

## Analytical Metrics

### Annual Sales Growth

Year-over-year sales growth measures the percentage change in total annual sales compared with the previous year.

```text
Annual Sales Growth (%)
= (Current Year Sales − Previous Year Sales)
  / Previous Year Sales × 100
```

### Monthly Seasonality Index

The monthly seasonality index compares each month's sales with the average monthly sales of the same calendar year.

```text
Monthly Seasonality Index
= Monthly Sales / Average Monthly Sales of the Same Year × 100
```

An index of 100 represents the annual monthly average. Values above 100 indicate above-average monthly sales.

The heatmap displays the median seasonal index across the selected years.

### Holiday Sales Uplift

Holiday sales uplift measures the percentage difference between average monthly sales during November and December and average monthly sales during January through October.

```text
Holiday Sales Uplift (%)
= (Average Nov–Dec Sales − Average Jan–Oct Sales)
  / Average Jan–Oct Sales × 100
```

The median holiday uplift across the selected years is used to summarize typical holiday-season performance.

## Key Findings

The included 2017–2025 SQLite snapshot contains 540 monthly observations across five retail categories, with 108 observations per category.

### Median Holiday Sales Uplift

| Retail Category | Median Holiday Uplift |
|---|---:|
| Clothing and accessories | +44.78% |
| Electronics and appliances | +34.27% |
| Sporting goods, hobby, books and music | +34.10% |
| Furniture and home furnishings | +12.70% |
| Health and personal care | +7.86% |

### Finding 1. Clothing Leads Holiday Sales Uplift

Clothing and accessories recorded the largest median holiday sales uplift at **44.78%**, alongside year-over-year sales growth of **5.16%** in 2025.

This suggests that clothing sales exhibit particularly strong holiday-season patterns among the five selected categories.

### Finding 2. Health and Personal Care Leads Annual Growth

Health and personal care recorded the highest year-over-year sales growth in 2025 at **7.61%** and the largest annual sales at approximately **$472.27 billion**.

However, its median holiday sales uplift was only **7.86%**, the lowest among the five categories.

### Finding 3. Similar Holiday Patterns Across Two Categories

Electronics and appliances and sporting goods, hobby, books and music experienced similar median holiday sales uplift, at **34.27%** and **34.10%**, respectively.

These findings illustrate that annual growth and holiday-season sales uplift capture different dimensions of retail performance.

## Installation and Local Setup

### Prerequisites

- Python 3.10 or newer
- pip
- Git, if cloning the repository

### Step 1. Download the Project

Clone the repository using the following commands:

```bash
git clone https://github.com/ys4080-dot/RetailPulse.git
cd RetailPulse
```

Alternatively, download the repository as a ZIP file from GitHub, extract it, and open a terminal in the project folder.

### Step 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 3. Activate the Virtual Environment

**macOS / Linux**

```bash
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
.venv\Scripts\Activate.ps1
```

### Step 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5. Run the Dashboard

The repository includes a SQLite database snapshot at `data/retailpulse.db`.

No Census API key is required to run the dashboard using this snapshot.

```bash
python app.py
```

### Step 6. Open the Dashboard

Open the following address in your web browser:

[http://127.0.0.1:8050](http://127.0.0.1:8050)

Use the category dropdown and year-range slider to explore the interactive visualizations.

To stop the application, press `Ctrl + C` in the terminal.

## Rebuilding the Database (Optional)

Users who wish to retrieve Census data again and rebuild the SQLite database will need a Census API key.

A key can be requested through the following website:

[Request a Census API Key](https://api.census.gov/data/key_signup.html)

The following Bash commands prompt for the API key without displaying it as it is entered.

```bash
read -rsp "Census API key: " CENSUS_API_KEY
echo
export CENSUS_API_KEY

python pipeline.py --start 2017 --end 2025

unset CENSUS_API_KEY
```

After successfully rebuilding the database, restart the dashboard.

```bash
python app.py
```

**Security Note:** Never include an actual API key in source code, notebook outputs, screenshots, or GitHub commits.

## Google Colab Notebook

The complete project workflow is documented in `final_project.ipynb`.

The notebook includes:

- Project background and research questions.
- API data collection.
- Data cleaning and transformation using Pandas.
- SQLite database construction.
- SQL queries and data validation.
- Exploratory data analysis.
- Interactive Plotly visualizations.
- Dash application development.
- Dashboard interactivity and callback testing.
- Key findings and conclusions.

[Open the Final Project in Google Colab](https://colab.research.google.com/drive/1uulJutDwFKOiv8hqnlHSgqPBX_r1rBdW?usp=sharing)

To reproduce the complete data collection workflow in Google Colab:

1. Open the notebook and save a copy to Google Drive.
2. Add a valid Census API key to Colab Secrets using the name `CENSUS_API_KEY`.
3. Grant the notebook access to the secret.
4. Run the notebook cells sequentially from beginning to end.
5. Follow the dashboard launch instructions provided in the notebook.

## Testing and Validation

The project includes data validation and filter testing to support reliable dashboard performance.

Examples of SQL filter checks for the clothing and accessories category include:

| Test Case | Expected Result |
|---|---|
| Single-year selection (2025) | 12 monthly records |
| Two-year selection (2024–2025) | 24 monthly records |
| Full study period (2017–2025) | 108 monthly records |
| Year range with no matching data (2030–2031) | 0 records |

Additional dashboard validation includes checking that:

- All four charts load successfully.
- Category selections update the visualizations.
- Changes to the year range update the corresponding results.
- Empty selections display an informative message.
- Insufficient data does not cause the application to crash.

## Limitations

This project has several limitations.

- The analysis covers five selected retail categories and does not represent the entire U.S. retail sector.
- The dataset contains monthly industry-level sales rather than individual transactions or company-level sales.
- Sales values are nominal and are not adjusted for inflation.
- The analysis does not include inventory, advertising expenditure, or individual product prices.
- Monthly data cannot isolate the effects of specific shopping events such as Black Friday or Cyber Monday.
- Historical seasonal patterns do not guarantee future retail performance.

Holiday sales uplift is a descriptive measure of seasonal sales differences. It cannot establish the causal impact of a particular promotion or marketing campaign.

## Conclusion

RetailPulse demonstrates how public economic data can be transformed into an interactive analytical application through API integration, data cleaning, relational database management, and data visualization.

The results highlight meaningful differences between annual retail growth and holiday-season sales patterns.

Clothing and accessories experienced the strongest median holiday uplift, while health and personal care recorded the highest annual sales growth in 2025 among the selected categories.

These findings suggest that retail planners may benefit from considering both seasonal sales patterns and longer-term growth when evaluating retail categories.

## Team Contributions

| Team Member | Main Contributions |
|---|---|
| Yingqian Shao | Google Colab notebook development, API integration, data cleaning, SQLite database construction, dashboard development, debugging, and final poster and presentation revisions. |
| Christy Yan | Initial poster design, presentation slide development, independent code testing, and project review. |

Both team members contributed to topic selection, research design, interpretation of findings, and the refinement of the final project.

## Repository

[RetailPulse GitHub Repository](https://github.com/ys4080-dot/RetailPulse)

## Acknowledgments

We acknowledge the U.S. Census Bureau for providing publicly accessible retail sales data through the Monthly Retail Trade Survey.

This project was developed as part of HUDM 5001 at Teachers College, Columbia University.
