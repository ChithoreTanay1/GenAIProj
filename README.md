# AI-Powered Customer Data Analyzer

📋 **Project Overview**

- **Project Name:** Customer Intelligence Analyzer
- **Dataset:** customers-10000.csv (10,000 customer records)
- **Purpose:** Automated analysis of customer contact and demographic data for CRM and marketing insights
- **Technology:** Python, Pandas, AI-Powered Prompt Engineering

## 📊 Dataset Structure

### Basic Information

| Attribute | Value |
|-----------|-------|
| Records | 10,000 customer entries |
| Format | CSV (Comma-Separated Values) |
| Data Type | Categorical data only |

### Column Definitions

| Column Name | Data Type | Description | Business Use |
|-------------|-----------|-------------|--------------|
| Customer Id | String | Unique identifier | Customer tracking, deduplication |
| First Name | String | Customer's first name | Personalization, segmentation |
| Last Name | String | Customer's last name | Personalization, segmentation |
| Company | String | Company/organization | B2B analysis, account-based marketing |
| City | String | Customer's city | Geographic targeting, regional analysis |
| Country | String | Customer's country | International market analysis |
| Phone 1 | String | Primary phone number | Contact strategy, data quality |
| Phone 2 | String | Secondary phone number | Contact redundancy, data quality |
| Email | String | Email address | Digital marketing, communication |
| Website | String | Company/personal website | Online presence, lead qualification |

## 🚀 Quick Start Guide

### Installation Requirements

```bash
# Required packages
pip install pandas numpy matplotlib seaborn
```

### Basic Usage

```python
import pandas as pd

# Load the dataset
df = pd.read_csv('customers-10000.csv')

# Quick data overview
print(f"Dataset shape: {df.shape}")
print(f"\nColumn names: {list(df.columns)}")
print(f"\nData types:\n{df.dtypes}")
```

## 🎯 Analysis Capabilities

### 1. Geographic Analysis

```python
# Top countries by customer count
top_countries = df['Country'].value_counts().head(10)

# City distribution for specific country
uk_customers = df[df['Country'] == 'United Kingdom']['City'].value_counts()
```

### 2. Company Relationship Analysis

```python
# Companies with most customer contacts
company_concentration = df['Company'].value_counts().head(20)

# Customers per company statistics
customers_per_company = df.groupby('Company').size().describe()
```

### 3. Contact Information Quality

```python
# Data completeness analysis
completeness_report = {
    'Phone 1': df['Phone 1'].notnull().mean() * 100,
    'Phone 2': df['Phone 2'].notnull().mean() * 100,
    'Email': df['Email'].notnull().mean() * 100,
    'Website': df['Website'].notnull().mean() * 100
}
```

### 4. Customer Segmentation

```python
# Segment by country groups
segment_counts = df.groupby('Country').size().reset_index(name='Count')

# Add segment categories
segment_counts['Segment'] = pd.cut(
    segment_counts['Count'], 
    bins=[0, 100, 500, 1000, float('inf')],
    labels=['Small', 'Medium', 'Large', 'Enterprise']
)
```

## 🤖 AI Prompt System

### Prompt 1: Query Interpretation

**Purpose:** Convert natural language questions to Python code

```python
"""
You are a customer relationship management (CRM) analyst. 
Generate Python pandas code to answer business questions about this customer database.

Available customer attributes (all categorical):
- Customer Id, First Name, Last Name, Company, City, Country, Phone 1, Phone 2, Email, Website

IMPORTANT RULES:
1. Use 'df' as the DataFrame variable
2. Return ONLY valid Python code
3. Handle missing/null values appropriately
4. Format outputs for business readability

User Question: {user_question}
"""
```

**Example Questions:**
- "Show top 5 countries by customer count"
- "What percentage of customers have complete contact information?"
- "Which companies have the most customer records?"

### Prompt 2: Insight Generation

**Purpose:** Generate strategic business insights

```python
"""
You are a CRM Strategy Analyst. Analyze this customer dataset and generate actionable insights.

Generate 5 insights focusing on:
1. Geographic Distribution & Market Analysis
2. Company & B2B Relationship Analysis  
3. Customer Contact Information Analysis
4. Customer Segmentation Opportunities
5. Data Quality & Enrichment Opportunities

Format each insight with specific data examples and clear business actions.
"""
```

### Prompt 3: Visualization Recommendations

**Purpose:** Suggest appropriate visualizations

```python
"""
Recommend 3-4 visualizations for this customer database.

Available Columns: {columns}

For each recommendation, provide:
- Chart Type (bar, heatmap, treemap, etc.)
- X-axis/Y-axis variables
- Business question it answers
- Why it's valuable for CRM/marketing
"""
```

## 📈 Common Analysis Scripts

### Basic Customer Profile Report

```python
def generate_customer_report(df):
    """Generate comprehensive customer database report"""
    
    report = {
        'Total Customers': df['Customer Id'].nunique(),
        'Countries Represented': df['Country'].nunique(),
        'Cities Represented': df['City'].nunique(),
        'Unique Companies': df['Company'].nunique(),
        'Data Completeness (%)': {
            'Email': df['Email'].notnull().mean() * 100,
            'Phone 1': df['Phone 1'].notnull().mean() * 100,
            'Website': df['Website'].notnull().mean() * 100
        },
        'Top 5 Countries': df['Country'].value_counts().head(5).to_dict(),
        'Top 5 Cities': df['City'].value_counts().head(5).to_dict()
    }
    
    return report
```

### Geographic Market Analysis

```python
def analyze_geographic_markets(df, top_n=10):
    """Analyze customer distribution by geography"""
    
    # Country analysis
    country_stats = df['Country'].value_counts()
    country_summary = {
        'Top Countries': country_stats.head(top_n),
        'Customer Concentration': (country_stats.head(5).sum() / len(df)) * 100,
        'International Coverage': f"{country_stats.shape[0]} countries"
    }
    
    # City analysis within top country
    top_country = country_stats.index[0]
    top_cities = df[df['Country'] == top_country]['City'].value_counts()
    
    return {
        'Country Analysis': country_summary,
        f'Top Cities in {top_country}': top_cities.head(10)
    }
```

## 🔍 Data Quality Checks

### Standard Data Quality Report

```python
def data_quality_report(df):
    """Generate data quality assessment"""
    
    report = {
        'Missing Values': df.isnull().sum().to_dict(),
        'Duplicate Customer IDs': df['Customer Id'].duplicated().sum(),
        'Unique Values per Column': {col: df[col].nunique() for col in df.columns},
        'Most Common Values': {
            col: df[col].value_counts().head(3).to_dict() 
            for col in ['Country', 'City', 'Company']
        }
    }
    
    # Calculate completeness percentages
    completeness = {}
    for column in ['Email', 'Phone 1', 'Phone 2', 'Website']:
        if column in df.columns:
            completeness[column] = f"{df[column].notnull().mean() * 100:.1f}%"
    
    report['Completeness Metrics'] = completeness
    
    return report
```

### Email Validation and Domain Analysis

```python
def analyze_email_patterns(df):
    """Extract and analyze email domains"""
    
    # Extract domain from email
    df['Email_Domain'] = df['Email'].str.extract(r'@([\w.]+)')
    
    domain_analysis = {
        'Total Domains': df['Email_Domain'].nunique(),
        'Top 10 Domains': df['Email_Domain'].value_counts().head(10).to_dict(),
        'Business Domains': df['Email_Domain'].str.contains('\.(com|org|net|edu)$').sum(),
        'Personal Domains': df['Email_Domain'].str.contains('gmail|yahoo|hotmail|outlook').sum()
    }
    
    return domain_analysis
```

## 📊 Visualization Templates

### 1. Geographic Distribution Map

```python
import matplotlib.pyplot as plt

def plot_country_distribution(df, top_n=15):
    """Bar plot of top countries by customer count"""
    country_counts = df['Country'].value_counts().head(top_n)
    
    plt.figure(figsize=(12, 6))
    country_counts.plot(kind='bar', color='steelblue')
    plt.title(f'Top {top_n} Countries by Customer Count')
    plt.xlabel('Country')
    plt.ylabel('Number of Customers')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.show()
```

### 2. Data Completeness Dashboard

```python
def plot_data_completeness(df):
    """Visualize completeness of contact information"""
    completeness = {
        'Phone 1': df['Phone 1'].notnull().mean() * 100,
        'Phone 2': df['Phone 2'].notnull().mean() * 100,
        'Email': df['Email'].notnull().mean() * 100,
        'Website': df['Website'].notnull().mean() * 100
    }
    
    plt.figure(figsize=(10, 6))
    plt.bar(completeness.keys(), completeness.values(), color=['green', 'blue', 'orange', 'red'])
    plt.title('Contact Information Completeness')
    plt.ylabel('Percentage Complete (%)')
    plt.ylim(0, 100)
    
    # Add value labels
    for i, v in enumerate(completeness.values()):
        plt.text(i, v + 1, f'{v:.1f}%', ha='center')
    
    plt.tight_layout()
    plt.show()
```

## 🎨 Sample Analysis Workflow

### Step 1: Initial Assessment

```python
# Load and inspect data
df = pd.read_csv('customers-10000.csv')
print(f"Dataset loaded: {len(df)} records")

# Basic statistics
print(f"Countries: {df['Country'].nunique()}")
print(f"Cities: {df['City'].nunique()}")
print(f"Companies: {df['Company'].nunique()}")
```

### Step 2: Geographic Analysis

```python
# Top markets analysis
top_markets = df['Country'].value_counts().head(10)
print(f"Top 10 markets account for {top_markets.sum()/len(df)*100:.1f}% of customers")
```

### Step 3: Contact Quality Assessment

```python
# Contact completeness
contact_fields = ['Phone 1', 'Email', 'Website']
completeness = {field: df[field].notnull().mean() * 100 for field in contact_fields}

for field, percent in completeness.items():
    print(f"{field}: {percent:.1f}% complete")
```

### Step 4: Generate Insights Report

```python
# Create comprehensive report
report = {
    'Market Analysis': {
        'Primary Markets': top_markets.head(3).to_dict(),
        'Market Diversity': df['Country'].nunique()
    },
    'Customer Profile': {
        'Total Records': len(df),
        'With Company Affiliation': df['Company'].notnull().sum(),
        'International Reach': f"{df['Country'].nunique()} countries"
    },
    'Data Quality': completeness,
    'Recommendations': [
        "Focus on top 3 markets for targeted campaigns",
        "Prioritize email collection for incomplete records",
        "Segment by company size for B2B outreach"
    ]
}
```

## ⚠️ Troubleshooting Guide

| Issue | Solution |
|-------|----------|
| Memory Error with large operations | Use `df.info(memory_usage='deep')` to check memory. Consider sampling for initial analysis. |
| Missing column errors | Verify column names: `print(list(df.columns))`. Column names are case-sensitive. |
| Duplicate Customer IDs | Check with: `df['Customer Id'].duplicated().sum()` and deduplicate if necessary. |
| Slow performance with groupby | Consider using `.agg()` with specific functions instead of multiple operations. |
| Visualization not showing | Ensure `plt.show()` is called or use `%matplotlib inline` in Jupyter notebooks. |

### Data Cleaning Functions

```python
def clean_customer_data(df):
    """Standard cleaning for customer data"""
    
    # Remove duplicates based on Customer Id
    df_clean = df.drop_duplicates(subset=['Customer Id'], keep='first')
    
    # Standardize country names (example)
    country_mapping = {'USA': 'United States', 'UK': 'United Kingdom'}
    df_clean['Country'] = df_clean['Country'].replace(country_mapping)
    
    # Clean whitespace
    string_columns = df_clean.select_dtypes(include=['object']).columns
    for col in string_columns:
        df_clean[col] = df_clean[col].str.strip()
    
    return df_clean
```
