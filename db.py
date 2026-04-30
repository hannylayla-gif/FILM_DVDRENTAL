import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text

@st.cache_resource
def get_engine():
    """Create and cache the database engine."""
    engine = create_engine(
        "postgresql+psycopg2://postgres:1234@localhost:5432/dvdrental"
    )
    return engine

@st.cache_data(ttl=300)
def run_query(sql: str) -> pd.DataFrame:
    """Run a SQL query and return a DataFrame. Results cached for 5 minutes."""
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql(text(sql), conn)
    return df
