# ERP Sales Intelligence & AI Analytics System

An end-to-end data analytics and AI project built around synthetic SAP Business One-style sales data. The system combines Python-based data processing, SQL analytics, Power BI reporting, and a Gemini-powered AI assistant to support business intelligence and sales analysis.

## Project Overview

This project demonstrates how ERP sales data can be transformed into meaningful business insights using data analytics and generative AI.

The workflow covers data generation, data cleaning, analysis, dashboard reporting, and natural-language interaction with sales data.

## Key Features

- **Data Processing:** Cleaned and transformed sales data using Python and Pandas.
- **Data Analysis:** Generated customer, product, regional, and monthly sales reports.
- **Business Intelligence:** Power BI dashboard for sales performance analysis.
- **AI Assistant:** Gemini-powered assistant that accepts natural-language business questions.
- **Natural Language to SQL:** Converts user questions into SQL queries and retrieves relevant results.
- **Interactive Interface:** Streamlit application for exploring sales data and interacting with the AI assistant.

## Technology Stack

| Area | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Database / Querying | SQL, SQLite |
| Visualization | Power BI |
| Generative AI | Google Gemini API |
| AI Framework | LangChain |
| Application Interface | Streamlit |
| Version Control | Git, GitHub |

## Application Screenshots

### Power BI Sales Analytics Dashboard

![Power BI Dashboard](screenshots/power-bi-dashboard.png)

### Gemini AI Sales Assistant

![AI Assistant](screenshots/ai-assistant.png)


## Project Workflow

1. Generate synthetic SAP Business One-style sales data.
2. Clean and process the dataset using Python.
3. Perform sales analysis and generate CSV reports.
4. Build a Power BI dashboard to visualize business performance.
5. Connect the Gemini API to an AI assistant.
6. Convert natural-language questions into SQL queries.
7. Execute read-only queries against the sales dataset and generate explanations.

## Example Business Questions

The AI assistant can answer questions such as:

- Which customer generated the highest sales?
- Which product generated the highest profit?
- What are the total sales by region?
- Which month had the highest sales?

## Dataset

The project uses synthetic sales data created for demonstration and portfolio purposes.

- Original dataset: 1,000 records.
- Cleaned dataset: 985 records.
- Includes customer, product, region, quantity, pricing, sales, cost, and profit information.

**Note:** The dataset does not contain confidential company or customer information and is not extracted from a live SAP system.

## Project Structure

```text
ERP-Sales-Intelligence/
│
├── Data/
│   └── sales_data.csv
│
├── reports/
│   ├── cleaned_sales_data.csv
│   ├── customer_analysis.csv
│   ├── monthly_analysis.csv
│   ├── product_analysis.csv
│   └── regional_analysis.csv
│
├── src/
│   ├── ai_assistant.py
│   ├── app.py
│   └── data_analysis.py
│
├── sql/
├── .gitignore
├── requirements.txt
└── README.md
```

## Run the Application Locally

### 1. Clone the repository

```bash
git clone https://github.com/SiddharthSir/ERP-Sales-Intelligence.git
cd ERP-Sales-Intelligence
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment (Windows PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the Gemini API key

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_api_key
```

Never upload your `.env` file or expose your API key publicly.

### 6. Run the Streamlit application

```bash
python -m streamlit run src/app.py
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:8501
```

## Project Objective

The objective is to demonstrate practical skills across ERP-oriented data analysis, business intelligence, Python development, SQL querying, and AI integration.

This project is intended as a portfolio demonstration using synthetic SAP Business One-style data.

## Author

**Siddharth Pandey**

SAP Business One Functional Consultant | Data Analytics | AI-Integrated ERP Solutions

[GitHub Profile](https://github.com/SiddharthSir)