import streamlit as st
import pandas as pd
import plotly.express as px
import duckdb
import os


st.set_page_config(page_title="JobTech Data Warehouse Dashboard", layout="wide")


st.markdown("""
    <style>
    .block-container {padding-top: 1rem;}
    h1, h2, h3 {color: #F4F4F4;}
    body {background-color: #0E1117; color: #E0E0E0;}
    </style>
""", unsafe_allow_html=True)

st.title("JobTech Data Warehouse Dashboard")
st.caption("Visar jobbannonser från Data Warehouse (DuckDB)")


DB_PATH = os.getenv("DUCKDB_PATH", "data_warehouse/job_ads_pipeline.duckdb")

def get_data():
    try:

        possible_paths = [
            DB_PATH,
            "data_warehouse/job_ads_pipeline.duckdb",
            "/mnt/data/job_ads_pipeline.duckdb",
            "job_ads_pipeline.duckdb",
            "/app/data_warehouse/job_ads_pipeline.duckdb"
        ]
        
        db_file = None
        for p in possible_paths:
            if os.path.exists(p):
                db_file = p
                break
        
        if not db_file:
            st.error(f"Kunde inte hitta databasfilen. Sökte i: {possible_paths}")
            return pd.DataFrame()

        con = duckdb.connect(db_file, read_only=True)
        
        query = """
            SELECT DISTINCT
                f.title as Titel,
                e.employer as Arbetsgivare,
                l.municipality as Kommun,
                o.occupation_field as Yrkesområde
            FROM fact_job_ads f
            LEFT JOIN dim_occupation o ON f.occupation_key = o.occupation_key
            LEFT JOIN dim_location l ON f.location_key = l.location_key
            LEFT JOIN dim_employer e ON f.employer_key = e.employer_key
        """
        
        df = con.execute(query).df()
        con.close()
        return df
    except Exception as e:
        st.error(f"Fel vid inläsning av data: {e}")
        return pd.DataFrame()


if st.button(" Uppdatera data"):
    st.rerun()


df = get_data()

if not df.empty:

    st.metric(label="Totalt antal unika annonser", value=len(df))


    col1, col2 = st.columns(2)

    with col1:
        st.subheader("1. Fördelning per yrkesområde")
        

        yrke_df = df.groupby("Yrkesområde").size().reset_index(name="Antal")
        
        fig1 = px.bar(
            yrke_df,
            x="Yrkesområde", y="Antal", color="Yrkesområde",
            text="Antal", 
            title="Antal jobb per yrkesområde", 
            template="plotly_dark"
        )
        fig1.update_traces(textposition='outside')
        # Dölj legend om den tar för mycket plats
        fig1.update_layout(showlegend=False) 
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.subheader("2. Topp 10 kommuner")
        

        kommun_df = df["Kommun"].value_counts().head(10).reset_index()
        kommun_df.columns = ["Kommun", "Antal"]
        kommun_df = kommun_df.sort_values("Antal", ascending=True)
        
        fig2 = px.bar(
            kommun_df, 
            y="Kommun", x="Antal", 
            orientation="h",
            text="Antal", 
            title="Kommuner med flest jobb (Logaritmisk skala)", 
            template="plotly_dark",
            color="Antal",
            color_continuous_scale="Viridis",
            
            log_x=True 
        )
        
        fig2.update_traces(textposition='outside', textfont_size=12)
        fig2.update_layout(coloraxis_showscale=False) # Döljer färgskalan för renare look
        st.plotly_chart(fig2, use_container_width=True)


    col3, col4 = st.columns(2)

    with col3:
        st.subheader("3. Största arbetsgivare")
        
        employer_df = df["Arbetsgivare"].value_counts().head(10).reset_index()
        employer_df.columns = ["Arbetsgivare", "Antal"]
        employer_df = employer_df.sort_values("Antal", ascending=True)
        
        fig3 = px.bar(
            employer_df, 
            y="Arbetsgivare", x="Antal", 
            orientation="h",
            text="Antal", 
            title="Topp 10 största arbetsgivare", 
            template="plotly_dark",
            color="Antal", 
            color_continuous_scale="Blues"
        )
        fig3.update_traces(textposition='outside')
        fig3.update_layout(coloraxis_showscale=False)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.subheader("4. Hetaste kombinationerna")
        
        combo_df = (
            df.groupby(["Yrkesområde", "Kommun"])
            .size()
            .reset_index(name="Antal")
            .sort_values("Antal", ascending=False)
            .head(15) # Topp 15 för att inte göra det grötigt
        )
        
        fig4 = px.bar(
            combo_df, 
            x="Kommun", y="Antal", 
            color="Yrkesområde",
            title="Var finns jobben? (Topp 15)", 
            template="plotly_dark",
            barmode='group'
        )
        st.plotly_chart(fig4, use_container_width=True)


    with st.expander("Visa rådata (Tabell)"):
        st.dataframe(df, use_container_width=True)

else:
    st.info("Ingen data kunde laddas. Kontrollera att pipelinen har körts och skapat databasen.")