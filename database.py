import streamlit as st
import mysql.connector
import certifi


def get_connection():

    connection = mysql.connector.connect(
        host=st.secrets["MYSQL_HOST"],
        port=int(st.secrets["MYSQL_PORT"]),
        user=st.secrets["MYSQL_USER"],
        password=st.secrets["MYSQL_PASSWORD"],
        database=st.secrets["MYSQL_DATABASE"],
        ssl_ca=certifi.where(),
        ssl_verify_cert=True
    )

    return connection