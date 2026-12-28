
import streamlit as st
import pandas as pd

from test_groq_generation import complete_workflow, schema
from test_sql_execution import execute_sql


# -----------------------------------
# Cached SQL Generation
# -----------------------------------

@st.cache_data(ttl=300, show_spinner=False)
def generate_sql_cached(question, database_schema):

    return complete_workflow.invoke({
        "schema": database_schema,
        "question": question
    })


# -----------------------------------
# Streamlit Page Configuration
# -----------------------------------

st.set_page_config(
    page_title="Text-to-SQL Generator",
    page_icon="🗄️",
    layout="wide"
)


# -----------------------------------
# Application Interface
# -----------------------------------

st.title("🗄️ Text-to-SQL Generator")

st.write(
    "Convert natural language questions into "
    "SQL queries using AI."
)


# -----------------------------------
# Display Database Schema
# -----------------------------------

with st.expander("View Database Schema"):
    st.code(schema, language="text")


# -----------------------------------
# User Input
# -----------------------------------

question = st.text_area(
    "Enter your question:",
    placeholder="Example: Show all customers from Hyderabad",
    max_chars=1000
)


# -----------------------------------
# Generate SQL Button
# -----------------------------------

if st.button("Generate SQL", type="primary"):

    cleaned_question = " ".join(question.split())

    if not cleaned_question:

        st.warning("Please enter a question.")

    else:

        try:

            # Step 1: Generate SQL using cached workflow

            with st.spinner("Analyzing your question..."):

                workflow_result = generate_sql_cached(
                    cleaned_question,
                    schema
                )

            # Step 2: Check question classification

            if "sql" not in workflow_result:

                status = workflow_result.get(
                    "status",
                    "UNSUPPORTED"
                )

                message = workflow_result.get(
                    "message",
                    "Unable to process your question."
                )

                if status == "AMBIGUOUS":
                    st.warning(message)

                else:
                    st.error(message)

            else:

                # Step 3: Display classification

                st.success("Question classified as VALID.")

                # Step 4: Display analysis results

                with st.expander("View Query Analysis"):

                    st.subheader("Query Intent")

                    st.write(
                        workflow_result["analysis"]["intent"]
                    )

                    st.subheader("Required Tables")

                    st.write(
                        workflow_result["analysis"]["tables"]
                    )

                    st.subheader("Columns and Conditions")

                    st.write(
                        workflow_result["analysis"]["columns"]
                    )

                # Step 5: Display generated SQL

                sql_query = workflow_result["sql"]

                st.subheader("Generated SQL Query")

                st.code(sql_query, language="sql")

                # Step 6: Execute SQL using execution cache

                with st.spinner("Validating and executing SQL..."):

                    report = execute_sql(
                        sql_query,
                        cleaned_question
                    )

                # Display cache status

                if report["cache_hit"]:
                    st.info("Execution result retrieved from cache.")
                else:
                    st.caption("Execution result generated from database.")

                # Step 7: Display execution report

                st.subheader("Execution Report")

                st.write(
                    "**Validation Status:**",
                    report["validation_status"]
                )

                st.write(
                    "**Execution Status:**",
                    report["execution_status"]
                )

                # Step 8: Display results

                if report["execution_status"] == "SUCCESS":

                    st.success("SQL executed successfully.")

                    if report["row_count"] > 0:

                        df = pd.DataFrame(
                            report["results"],
                            columns=report["columns"]
                        )

                        st.subheader("Query Results")

                        st.dataframe(
                            df,
                            use_container_width=True
                        )

                        st.success(
                            f'{report["row_count"]} record(s) found.'
                        )

                    else:

                        st.info(
                            "Query executed successfully. "
                            "No records found."
                        )

                elif report["execution_status"] == "REJECTED":

                    st.error("SQL query rejected by the validator.")

                    st.write(
                        "**Reason:**",
                        report["error"]
                    )

                else:

                    st.error("SQL execution failed.")

                    st.write(
                        "**Error:**",
                        report["error"]
                    )

        except Exception as error:

            st.error(f"An error occurred: {error}")
