**RetailPulse: Exploring U.S. Retail Trends**

RetailPulse is an interactive data analytics project that uses monthly retail sales data from the U.S. Census Bureau's Monthly Retail Trade Survey (MRTS). The project collects data through the Census API, cleans and transforms it with Pandas, stores a validated snapshot in SQLite, and presents the results in a Dash dashboard with interactive Plotly charts.

* **Background and Purpose**

Retail sales change over time and can follow different seasonal patterns across industries. RetailPulse organizes public Census data into a dashboard that allows users to explore these patterns without writing Python or SQL queries.

The project is intended for students, educators, retail analysts, and other users interested in U.S. retail trends. It can support exploratory comparisons across retail categories, including comparisons of annual growth and holiday-season sales patterns.

* **Research Questions**  
1. How have monthly retail sales changed over time from 2017 to 2025?  
2. How do annual sales and year-over-year growth differ across the five selected retail industries?  
3. How does monthly seasonality vary by industry, and which industries show the largest median holiday sales uplift in November and December?  
* **Data Source**

This project uses the U.S. Census Bureau's Monthly Retail Trade Survey (MRTS).

- [ ] &nbsp;API endpoint: \`https\://api.census.gov/data/timeseries/eits/mrts\`  
- [ ] &nbsp;Study period: 2017–2025  
- [ ] &nbsp;Measure analyzed: monthly retail sales  
- [ ] &nbsp;Sales values: millions of nominal U.S. dollars  
- [ ] &nbsp;Seasonal adjustment: not seasonally adjusted

The pipeline requests data from the Census API one calendar year at a time. An API key is read from the \`CENSUS\_API\_KEY\` environment variable when rebuilding the database. Never place an API key directly in the source code or commit it to GitHub.

* **Project Structure**

\`\`\`text

RetailPulse/

├── assets/

│   ├── dashboard.png

│   └── style.css

├── data/

│   └── retailpulse.db

├── analytics.py

├── app.py

├── final\_project.ipynb

├── pipeline.py

├── [README.md](http://README.md)

└── requirements.txt

* `final_project.ipynb` documents the project workflow and analysis.  
* `pipeline.py` retrieves, validates, cleans, and stores Census data.  
* `analytics.py` queries the SQLite database and prepares analysis data.  
* `app.py` builds the Dash dashboard and its interactive charts.  
* `data/retailpulse.db` contains the included SQLite data snapshot.  
* `assets/style.css` contains the dashboard styling.  
* `assets/dashboard.png` is a screenshot of the working dashboard.  
* `requirements.txt` lists the Python dependencies.

## **Data Pipeline and Cleaning**

The project follows this workflow:

**Census API → Requests and JSON → Pandas → SQLite → SQL queries → Plotly and Dash**

The pipeline:

1. Uses Python's `requests` library to retrieve data from the Census API and checks HTTP responses.  
2. Parses the JSON response into Pandas DataFrames.  
3. Keeps relevant monthly sales records, converts dates and sales values to appropriate data types, and removes invalid observations and exact duplicates.  
4. Checks monthly coverage and detects conflicting duplicate values.  
5. Selects comparable industry categories from one classification cohort to avoid comparing overlapping legacy and successor categories.  
6. Writes the validated data and snapshot metadata to SQLite.

The SQLite database contains three related tables:

* `industries`: industry codes and names  
* `sales`: monthly sales observations, linked to industries by code  
* `snapshot`: data source and retrieval timestamp

The dashboard reads data from SQLite using SQL queries. It filters records by the selected industry categories and year range.

## **Dashboard**

The Dash application includes a category dropdown and a year-range slider. Changing either control updates the charts and status message. The dashboard also handles empty selections and filters with no matching records.

The four interactive Plotly charts are:

1. Monthly retail sales trends  
2. Annual sales by industry  
3. Median monthly seasonal index heatmap  
4. Holiday sales uplift compared with 2025 year-over-year sales growth

### Dashboard Screenshot

![RetailPulse dashboard](assets/dashboard.png)

## **Key Findings**

The included 2017–2025 SQLite snapshot contains 540 monthly observations across five retail industries, with 108 months per industry.

* Clothing and accessories had the largest median holiday sales uplift (+44.78%) and 2025 year-over-year sales growth of \+5.16%.  
* Health and personal care had the highest 2025 year-over-year sales growth (+7.61%) and the largest 2025 annual sales (\$472.27 billion), with a median holiday uplift of \+7.86%.  
* Electronics and appliances (+34.27%) and sporting goods, hobby, books and music (+34.10%) had similar median holiday sales uplift.

These results are descriptive comparisons based on the included data snapshot.

## **Installation and Local Setup**

Use Python 3.10 or newer. From the project root, create a virtual environment and install the dependencies:

```
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If the included database file exists at `data/retailpulse.db`, start the dashboard:

```
python app.py
```

Open `http://127.0.0.1:8050` in your browser.

### **Rebuilding the Database**

To retrieve fresh data and rebuild the database, provide a Census API key through an environment variable. The following Bash commands prompt for the key without displaying it as you type:

```
read -rsp "Census API key: " CENSUS_API_KEY
export CENSUS_API_KEY
python pipeline.py --start 2017 --end 2025
unset CENSUS_API_KEY
python app.py
```

A Census API key can be requested at [api.census.gov/data/key\_signup.html](https://api.census.gov/data/key_signup.html). Keep the key private and do not commit it to the repository.

## **Limitations**

This project analyzes monthly, industry-level sales data. It does not contain transaction-level purchases, company-specific sales, advertising expenditure, or inventory measures. The analysis cannot establish the causal effect of Black Friday, Cyber Monday, or individual companies' marketing campaigns.

Sales values are nominal and are not adjusted for inflation. The holiday uplift is a descriptive comparison of average November–December sales with average January–October sales; it should not be interpreted as the effect of a specific promotion.

```

```

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;
