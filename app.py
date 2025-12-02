import streamlit as st
import pandas as pd
import numpy as np
from io import StringIO
import plotly.express as px
import plotly.graph_objects as go

# ============================================
# CONFIGURATION
# ============================================
# OpenAI Models
LLM_MODEL = "gpt-4o-mini"  # Fast and cost-effective

# Other options:
# LLM_MODEL = "gpt-4-turbo"  # Most capable
# LLM_MODEL = "gpt-3.5-turbo"  # Cheapest

# Page config
st.set_page_config(page_title="AI CSV Analyzer", layout="wide")


# ============================================
# HELPER FUNCTION FOR LLM CALLS
# ============================================
def call_llm(client, prompt, max_tokens=500):
    """Call OpenAI API"""
    response = client.chat.completions.create(
        model=LLM_MODEL,
        max_tokens=max_tokens,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    return response.choices[0].message.content.strip()


# Title
st.title("📊 AI-Powered CSV/Excel Analyzer")
st.write("Upload your data and get instant insights powered by AI")

# Sidebar for navigation
with st.sidebar:
    st.header("Navigation")
    page = st.radio("Select a task:",
                    ["📤 Upload & Preview",
                     "📈 Automatic Analysis",
                     "❓ Ask Questions",
                     "💡 Generate Insights"],
                    key="nav")

# Initialize session state to store dataframe
if 'df' not in st.session_state:
    st.session_state.df = None
if 'file_name' not in st.session_state:
    st.session_state.file_name = None

# ============================================
# PHASE 1: TASK 1 - FILE UPLOAD & PREVIEW
# ============================================

if page == "📤 Upload & Preview":
    st.header("Step 1: Upload Your Data")

    col1, col2 = st.columns([3, 1])

    with col1:
        uploaded_file = st.file_uploader(
            "Choose a CSV or Excel file",
            type=["csv", "xlsx", "xls"],
            help="Maximum file size: 200MB"
        )

    if uploaded_file is not None:
        try:
            # Read file based on type
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:  # Excel files
                df = pd.read_excel(uploaded_file)

            # Store in session state
            st.session_state.df = df
            st.session_state.file_name = uploaded_file.name

            # Success message
            st.success(f"✅ File '{uploaded_file.name}' uploaded successfully!")

            # File info
            st.subheader("📋 File Information")
            info_col1, info_col2, info_col3, info_col4 = st.columns(4)

            with info_col1:
                st.metric("Rows", df.shape[0])
            with info_col2:
                st.metric("Columns", df.shape[1])
            with info_col3:
                st.metric("File Size", f"{uploaded_file.size / 1024:.2f} KB")
            with info_col4:
                st.metric("Memory", f"{df.memory_usage(deep=True).sum() / 1024:.2f} KB")

            # Column info table
            st.subheader("🔍 Column Details")
            col_info = pd.DataFrame({
                'Column Name': df.columns,
                'Data Type': df.dtypes,
                'Non-Null Count': df.count(),
                'Null Count': df.isnull().sum(),
                'Unique Values': [df[col].nunique() for col in df.columns]
            })
            st.dataframe(col_info, width='stretch')

            # Data preview
            st.subheader("👀 Data Preview (First 10 Rows)")
            st.dataframe(df.head(10), width='stretch')

            # Show data types
            st.subheader("📊 Data Types Detected")
            dtype_counts = df.dtypes.value_counts()
            fig = px.pie(
                values=dtype_counts.values,
                names=dtype_counts.index.astype(str),
                title="Distribution of Data Types",
                hole=0.3
            )
            st.plotly_chart(fig, width='stretch')

        except Exception as e:
            st.error(f"❌ Error reading file: {str(e)}")
    else:
        st.info("👆 Upload a CSV or Excel file to get started")

# ============================================
# PHASE 1: TASK 2 - AUTOMATIC ANALYSIS
# ============================================

elif page == "📈 Automatic Analysis":
    if st.session_state.df is None:
        st.warning("⚠️ Please upload a file first (go to 'Upload & Preview')")
    else:
        df = st.session_state.df
        st.header(f"Automatic Analysis: {st.session_state.file_name}")

        # Tab layout for organized sections
        tab1, tab2, tab3, tab4, tab5 = st.tabs(
            ["📊 Summary Stats", "❓ Missing Data", "📈 Distributions", "🔗 Correlations", "⚠️ Outliers"]
        )

        # TAB 1: Summary Statistics
        with tab1:
            st.subheader("Statistical Summary")

            # Numeric columns summary
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                st.write("**Numeric Columns:**")
                stats_df = df[numeric_cols].describe().T
                st.dataframe(stats_df, use_container_width=True)
            else:
                st.info("No numeric columns found")

            # Categorical columns summary
            categorical_cols = df.select_dtypes(include=['object', 'category']).columns
            if len(categorical_cols) > 0:
                st.write("**Categorical Columns:**")
                for col in categorical_cols:
                    with st.expander(f"{col} (Top 10 values)"):
                        top_vals = df[col].value_counts().head(10)
                        st.bar_chart(top_vals)

        # TAB 2: Missing Data Analysis
        with tab2:
            st.subheader("Missing Data Analysis")

            missing_data = pd.DataFrame({
                'Column': df.columns,
                'Missing Count': df.isnull().sum(),
                'Missing %': (df.isnull().sum() / len(df) * 100).round(2)
            })
            missing_data = missing_data[missing_data['Missing Count'] > 0].sort_values('Missing %', ascending=False)

            if len(missing_data) > 0:
                st.dataframe(missing_data, width='stretch')

                # Visualization
                fig = px.bar(
                    missing_data,
                    x='Column',
                    y='Missing %',
                    title="Missing Data Percentage by Column",
                    color='Missing %',
                    color_continuous_scale='Reds'
                )
                st.plotly_chart(fig, width='stretch')
            else:
                st.success("✅ No missing data found!")

            # Duplicates check
            st.write("**Duplicate Rows:**")
            dup_count = df.duplicated().sum()
            st.metric("Total Duplicates", dup_count)
            if dup_count > 0:
                st.warning(f"⚠️ Found {dup_count} duplicate rows ({dup_count / len(df) * 100:.2f}% of data)")

        # TAB 3: Distributions
        with tab3:
            st.subheader("Data Distributions")

            numeric_cols = df.select_dtypes(include=[np.number]).columns

            if len(numeric_cols) > 0:
                col_to_plot = st.selectbox("Select a numeric column to visualize:", numeric_cols)

                col1, col2 = st.columns(2)

                with col1:
                    fig_hist = px.histogram(
                        df,
                        x=col_to_plot,
                        nbins=30,
                        title=f"Distribution of {col_to_plot}",
                        color_discrete_sequence=['#636EFA']
                    )
                    st.plotly_chart(fig_hist, use_container_width=True)

                with col2:
                    fig_box = px.box(
                        df,
                        y=col_to_plot,
                        title=f"Box Plot of {col_to_plot}",
                        color_discrete_sequence=['#EF553B']
                    )
                    st.plotly_chart(fig_box, use_container_width=True)
            else:
                st.info("No numeric columns available for distribution analysis")

        # TAB 4: Correlations
        with tab4:
            st.subheader("Correlation Analysis")

            numeric_cols = df.select_dtypes(include=[np.number]).columns

            if len(numeric_cols) > 1:
                # Correlation matrix
                corr_matrix = df[numeric_cols].corr()

                # Heatmap
                fig = go.Figure(data=go.Heatmap(
                    z=corr_matrix.values,
                    x=corr_matrix.columns,
                    y=corr_matrix.columns,
                    colorscale='RdBu',
                    zmid=0,
                    zmin=-1,
                    zmax=1
                ))
                fig.update_layout(title="Correlation Matrix Heatmap", height=600)
                st.plotly_chart(fig, use_container_width=True)

                # Strong correlations table
                st.write("**Strong Correlations (|r| > 0.7):**")
                strong_corr = []
                for i in range(len(corr_matrix.columns)):
                    for j in range(i + 1, len(corr_matrix.columns)):
                        corr_val = corr_matrix.iloc[i, j]
                        if abs(corr_val) > 0.7:
                            strong_corr.append({
                                'Column 1': corr_matrix.columns[i],
                                'Column 2': corr_matrix.columns[j],
                                'Correlation': round(corr_val, 3)
                            })

                if strong_corr:
                    st.dataframe(pd.DataFrame(strong_corr), use_container_width=True)
                else:
                    st.info("No strong correlations found")
            else:
                st.info("Need at least 2 numeric columns for correlation analysis")

        # TAB 5: Outlier Detection
        with tab5:
            st.subheader("Outlier Detection (IQR Method)")

            numeric_cols = df.select_dtypes(include=[np.number]).columns

            if len(numeric_cols) > 0:
                selected_col = st.selectbox("Select a column to check for outliers:", numeric_cols)

                # IQR calculation
                Q1 = df[selected_col].quantile(0.25)
                Q3 = df[selected_col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR

                outliers = df[(df[selected_col] < lower_bound) | (df[selected_col] > upper_bound)]

                st.metric("Outliers Detected", len(outliers))
                st.write(f"**Bounds:** [{lower_bound:.2f}, {upper_bound:.2f}]")

                if len(outliers) > 0:
                    st.warning(f"⚠️ Found {len(outliers)} outliers ({len(outliers) / len(df) * 100:.2f}% of data)")
                    st.dataframe(outliers, use_container_width=True)
                else:
                    st.success("✅ No outliers detected")
            else:
                st.info("No numeric columns available for outlier detection")

# ============================================
# PHASE 2: TASK 3 - NATURAL LANGUAGE Q&A
# ============================================

elif page == "❓ Ask Questions":
    if st.session_state.df is None:
        st.warning("⚠️ Please upload a file first (go to 'Upload & Preview')")
    else:
        df = st.session_state.df
        st.header(f"Ask Questions About: {st.session_state.file_name}")

        st.write("Ask any question about your data in natural language. The AI will analyze it and provide answers.")

        # Check if OpenAI key exists
        try:
            api_key = st.secrets.get("OPENAI_API_KEY", None)
        except:
            api_key = None

        if not api_key:
            st.warning("⚠️ OpenAI API key not configured.")
            with st.expander("📝 How to set up your API key:"):
                st.write("**Step 1:** Create `.streamlit/secrets.toml` file in your project folder")
                st.write("**Step 2:** Add your API key:")
                st.code("OPENAI_API_KEY = 'sk-...'")
                st.write("**Step 3:** Restart the Streamlit app")
                st.link_button("Get API Key from Anthropic", "https://console.anthropic.com/")
                st.link_button("Get API Key from OpenAI", "https://platform.openai.com/")
        else:
            # Question input
            user_question = st.text_area(
                "Enter your question:",
                placeholder="e.g., What is the average salary? Which department has the most employees? Show me growth trends...",
                height=100
            )

            col1, col2 = st.columns([3, 1])

            with col2:
                submit_btn = st.button("🔍 Analyze", type="primary")

            if submit_btn and user_question.strip():
                with st.spinner("🤖 Thinking..."):
                    try:
                        from openai import OpenAI

                        client = OpenAI(api_key=api_key)

                        # Get data summary for context
                        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
                        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

                        data_summary = f"""
Dataset Info:
- Shape: {df.shape[0]} rows, {df.shape[1]} columns
- Columns: {list(df.columns)}
- Numeric columns: {numeric_cols}
- Categorical columns: {categorical_cols}
- Data types: {dict(df.dtypes)}

Sample data (first 5 rows):
{df.head(5).to_string()}

Statistics:
{df.describe().to_string()}
"""

                        # Create prompt for query interpretation
                        prompt = f"""You are a data analyst. A user asked a question about their dataset.
Generate Python pandas code to answer this question.

IMPORTANT RULES:
1. Use 'df' as the DataFrame variable
2. Return ONLY valid Python code (no explanations before or after)
3. The code should extract/calculate the answer to the question
4. For aggregations, return a readable format (not just raw output)
5. End with a print() statement showing the result clearly

Dataset Context:
{data_summary}

User Question: {user_question}

Generate the pandas code:"""

                        # Get code from LLM
                        generated_code = call_llm(client, prompt, max_tokens=500)

                        # Remove markdown code blocks if present
                        if generated_code.startswith("```python"):
                            generated_code = generated_code[9:]
                        if generated_code.startswith("```"):
                            generated_code = generated_code[3:]
                        if generated_code.endswith("```"):
                            generated_code = generated_code[:-3]

                        st.subheader("📝 Generated Analysis Code")
                        st.code(generated_code, language="python")

                        # Execute the code safely
                        st.subheader("📊 Results")

                        # Create a safe execution environment
                        safe_dict = {
                            'df': df,
                            'pd': pd,
                            'np': np,
                            'len': len,
                            'sum': sum,
                            'max': max,
                            'min': min,
                            'round': round
                        }

                        # Capture output
                        from io import StringIO
                        import sys

                        old_stdout = sys.stdout
                        sys.stdout = StringIO()

                        try:
                            exec(generated_code, safe_dict)
                            output = sys.stdout.getvalue()
                            sys.stdout = old_stdout

                            if output:
                                st.write(output)
                            else:
                                st.info("Code executed but produced no output")

                        except Exception as e:
                            sys.stdout = old_stdout
                            st.error(f"❌ Error executing code: {str(e)}")

                        # Get AI explanation
                        explanation_prompt = f"""Based on this data question and analysis result, provide a brief, clear explanation.

Question: {user_question}
Code executed:
{generated_code}

Provide a 2-3 sentence explanation of what the data shows. Be specific and actionable."""

                        explanation = call_llm(client, explanation_prompt, max_tokens=300)

                        st.subheader("💬 Analysis Summary")
                        st.write(explanation)

                    except ImportError:
                        st.error("❌ Please install the OpenAI Python client: pip install openai")
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
            elif submit_btn:
                st.warning("⚠️ Please enter a question")

            # Example questions
            with st.expander("💡 Example Questions"):
                examples = [
                    "What's the average value in [column name]?",
                    "Which [category] has the highest [metric]?",
                    "Show me the top 5 [column] by [another column]",
                    "What's the trend over time?",
                    "Are there any correlations between [column1] and [column2]?",
                    "How many records have [condition]?"
                ]
                for ex in examples:
                    st.write(f"• {ex}")

# ============================================
# PHASE 2: TASK 4 - AI-POWERED INSIGHTS
# ============================================

elif page == "💡 Generate Insights":
    if st.session_state.df is None:
        st.warning("⚠️ Please upload a file first (go to 'Upload & Preview')")
    else:
        df = st.session_state.df
        st.header(f"AI-Generated Insights: {st.session_state.file_name}")

        st.write("Let AI analyze your data and generate actionable insights...")

        # Check if OpenAI key exists
        api_key = st.secrets.get("OPENAI_API_KEY", None)

        if not api_key:
            st.warning("⚠️ OpenAI API key not configured. Add it to .streamlit/secrets.toml")
        else:
            if st.button("🚀 Generate Insights", type="primary"):
                with st.spinner("🤖 Analyzing your data..."):
                    try:
                        from openai import OpenAI

                        client = OpenAI(api_key=api_key)

                        # Prepare comprehensive data summary
                        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
                        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()

                        # Calculate key statistics
                        stats_summary = df.describe().to_string()

                        # Missing data info
                        missing_info = df.isnull().sum()
                        missing_str = missing_info[missing_info > 0].to_string() if missing_info.sum() > 0 else "None"

                        # Correlation summary
                        corr_summary = ""
                        if len(numeric_cols) > 1:
                            corr_matrix = df[numeric_cols].corr()
                            strong_corrs = []
                            for i in range(len(corr_matrix.columns)):
                                for j in range(i + 1, len(corr_matrix.columns)):
                                    if abs(corr_matrix.iloc[i, j]) > 0.7:
                                        strong_corrs.append(
                                            f"{corr_matrix.columns[i]} <-> {corr_matrix.columns[j]}: {corr_matrix.iloc[i, j]:.2f}")
                            corr_summary = "\n".join(strong_corrs) if strong_corrs else "No strong correlations"

                        data_context = f"""
DATASET SUMMARY:
- Size: {df.shape[0]} rows, {df.shape[1]} columns
- Columns: {list(df.columns)}

NUMERIC COLUMNS: {numeric_cols}
CATEGORICAL COLUMNS: {categorical_cols}

KEY STATISTICS:
{stats_summary}

MISSING DATA:
{missing_str}

STRONG CORRELATIONS:
{corr_summary}

SAMPLE DATA (first 3 rows):
{df.head(3).to_string()}
"""

                        # Insight generation prompt
                        insight_prompt = f"""You are a business intelligence expert. Analyze this dataset and provide actionable insights.

{data_context}

Generate exactly 5 distinct insights in the following format:

**Insight 1: [Title]**
Finding: [What you discovered]
Implication: [Why it matters]
Recommendation: [What to do about it]

**Insight 2: [Title]**
Finding: [What you discovered]
Implication: [Why it matters]
Recommendation: [What to do about it]

Continue for Insights 3, 4, and 5.

Focus on:
- Patterns and trends
- Anomalies and outliers
- Correlations between variables
- Data quality issues
- Business opportunities"""

                        insight_response = client.messages.create(
                            model=LLM_MODEL,
                            max_tokens=1500,
                            messages=[
                                {"role": "user", "content": insight_prompt}
                            ]
                        )

                        insights = insight_response.content[0].text.strip()

                        st.subheader("🔍 Key Insights")
                        st.markdown(insights)

                        # Visualization recommendations
                        viz_prompt = f"""Based on this data structure, recommend 3-4 visualizations that would be most valuable:

Dataset columns: {list(df.columns)}
Data types: {dict(df.dtypes)}

For each recommendation, provide:
- Chart type
- Columns to visualize
- Why it would be useful

Format as a numbered list."""

                        viz_response = client.messages.create(
                            model=LLM_MODEL,
                            max_tokens=500,
                            messages=[
                                {"role": "user", "content": viz_prompt}
                            ]
                        )

                        viz_rec = viz_response.content[0].text.strip()

                        st.subheader("📊 Recommended Visualizations")
                        st.markdown(viz_rec)

                        # Anomaly detection prompt
                        anomaly_prompt = f"""Check this data for anomalies, inconsistencies, or data quality issues:

{data_context}

List any concerning patterns, outliers, or potential data problems. Be specific."""

                        anomaly_response = client.messages.create(
                            model=LLM_MODEL,
                            max_tokens=500,
                            messages=[
                                {"role": "user", "content": anomaly_prompt}
                            ]
                        )

                        anomalies = anomaly_response.content[0].text.strip()

                        st.subheader("⚠️ Data Quality & Anomalies")
                        st.markdown(anomalies)

                    except ImportError:
                        st.error("❌ Please install the OpenAI Python client: pip install openai")
                    except Exception as e:
                        st.error(f"❌ Error generating insights: {str(e)}")
                        st.write("Make sure your OpenAI API key is valid and you have sufficient credits.")