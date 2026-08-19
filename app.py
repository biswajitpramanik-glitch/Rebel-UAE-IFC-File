import streamlit as st
import pandas as pd

st.set_page_config(page_title="IFC Inventory Search", layout="wide")
st.title("📦 IFC Inventory & Product Search Explorer")

# 1. File Upload
uploaded_file = st.file_uploader("Upload your IFC Excel file", type=["xlsx", "xls"])

if uploaded_file:
    # Read the data
    df = pd.read_excel(uploaded_file)
    
    # Ensure column text clean up
    df.columns = df.columns.str.strip()
    
    st.sidebar.header("🔍 Filters")
    
    # STORE_NAME Filter (Column F)
    if "STORE_NAME" in df.columns:
        stores = ["All"] + sorted(df["STORE_NAME"].dropna().astype(str).unique().tolist())
        selected_store = st.sidebar.selectbox("Select STORE_NAME", stores)
        if selected_store != "All":
            df = df[df["STORE_NAME"].astype(str) == selected_store]

    # BRAND_NAME Filter (Column G)
    if "BRAND_NAME" in df.columns:
        brands = ["All"] + sorted(df["BRAND_NAME"].dropna().astype(str).unique().tolist())
        selected_brand = st.sidebar.selectbox("Select BRAND_NAME", brands)
        if selected_brand != "All":
            df = df[df["BRAND_NAME"].astype(str) == selected_brand]

    st.subheader("🔎 Product Search")
    
    # Search Box for Product ID or Product Name
    search_query = st.text_input("Enter PRODUCT_NAME or PRODUCT_ID to search:")

    if search_query:
        mask = pd.Series(False, index=df.index)
        
        if "PRODUCT_NAME" in df.columns:
            mask = mask | df["PRODUCT_NAME"].astype(str).str.contains(search_query, case=False, na=False)
            
        if "PRODUCT_ID" in df.columns:
            mask = mask | df["PRODUCT_ID"].astype(str).str.contains(search_query, case=False, na=False)
            
        filtered_df = df[mask]

        if not filtered_df.empty:
            st.success(f"Found {len(filtered_df)} matching item(s).")

            # Display required columns
            display_cols = [col for col in ["STORE_NAME", "BRAND_NAME", "PRODUCT_ID", "PRODUCT_NAME", "INVENTORY_NAME", "QTY"] if col in filtered_df.columns]
            
            st.subheader("📋 Listed Inventories & Quantities")
            st.dataframe(filtered_df[display_cols], use_container_width=True)

            # Quantity Summary Table
            if "INVENTORY_NAME" in filtered_df.columns and "QTY" in filtered_df.columns:
                st.subheader("📊 Inventory QTY Summary")
                summary = filtered_df.groupby("INVENTORY_NAME")["QTY"].sum().reset_index()
                st.table(summary)
        else:
            st.warning("No matching product found.")
    else:
        st.info("Type a Product Name or Product ID above to view listed inventory items and quantities.")
else:
    st.info("Please upload your Excel file to begin.")
