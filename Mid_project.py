
import streamlit as st
import pandas as pd 
import plotly.express as px 

st.set_page_config(page_title='E-Commerce Dashboard', layout='wide')

df = pd.read_csv('Sales Cleaned.csv')

df['total_sales'] = df['quantity'] * df['unitprice']
df['invoicedate'] = pd.to_datetime(df['invoicedate'], format='%d/%m/%Y %H:%M')
df['month_name'] = df['invoicedate'].dt.month_name()
df['year'] = df['invoicedate'].dt.year
df['day_name'] = df['invoicedate'].dt.day_name()

# Sidebar Filters
with st.sidebar:
    st.header('Filters')

    min_year = int(df['year'].min())
    max_year = int(df['year'].max())

    year_range = st.slider('Year', min_year, max_year, (min_year, max_year))

    month = st.selectbox('Select month', ['All'] + list(df['month_name'].unique()))
    country = st.selectbox('Select Country', ['All'] + list(df['country'].unique()))
    category = st.selectbox('Select Category', ['All'] + list(df['category'].unique()))
    paymentmethod = st.selectbox('Select Payment Method', ['All'] + list(df['paymentmethod'].unique()))
    saleschannel = st.selectbox('Select Channel', ['All'] + list(df['saleschannel'].unique()))

# Filtering
fdf = df.copy()

fdf = fdf[(fdf['year'] >= year_range[0]) & (fdf['year'] <= year_range[1])]

if month != 'All':
    fdf = fdf[fdf['month_name'] == month]

if country != 'All':
    fdf = fdf[fdf['country'] == country]

if category != 'All':
    fdf = fdf[fdf['category'] == category]

if paymentmethod != 'All':
    fdf = fdf[fdf['paymentmethod'] == paymentmethod]

if saleschannel != 'All':
    fdf = fdf[fdf['saleschannel'] == saleschannel]

# Metrics
Total_Orders = int(fdf['description'].count())
Total_Quantity = int(fdf['quantity'].sum())
Total_Sales = int(fdf['totalsales'].sum())

Sales_online = int(fdf[fdf['saleschannel'] == 'Online']['totalsales'].sum())
instore = int(fdf[fdf['saleschannel'] == 'In-store']['totalsales'].sum())

# Tabs
tab1, tab2, tab3 = st.tabs(['Overview', 'Insights', 'Shipping Analysis'])

with tab1:
    st.subheader("Performance breakdown")
    # Metrics Display
    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric('Total orders', f'{Total_Orders:,}')
    col2.metric('Total Quantity Sold', f'{Total_Quantity:,}')
    col3.metric('Total Sales', f'${Total_Sales:,}')
    col4.metric('Online Sales', f'${Sales_online:,}')
    col5.metric('In-store Sales', f'${instore:,}')

    # Donut Charts
    d1 = px.pie(fdf, names='returnstatus', hole=0.7, title='Return Status Distribution')
    d2 = px.pie(fdf, names='paymentmethod', hole=0.7, title='Payment Method')
    d3 = px.pie(fdf, names='orderpriority', hole=0.7, title='Order Priority')

    col1, col2, col3 = st.columns(3)

    with col1:
        st.plotly_chart(d1, use_container_width=True)

    with col2:
        st.plotly_chart(d2, use_container_width=True)

    with col3:
        st.plotly_chart(d3, use_container_width=True)

    st.subheader("Sales Trending")
    # Monthly Sales Trend
    monthly_sales = fdf.groupby(
        pd.Grouper(key='invoicedate', freq='MS')
    )['total_sales'].sum().reset_index()

    fig1 = px.line(
        monthly_sales,
        x='invoicedate',
        y='total_sales',
        title='Monthly Sales Trend',
        line_shape='spline'
    )

    fig1.update_traces(fill='tozeroy')

    # Heatmap
    def format_number(x):
        if x >= 1_000_000:
            return f"{x/1_000_000:.1f}M"
        elif x >= 1_000:
            return f"{x/1_000:.1f}K"
        else:
            return f"{x:.0f}"

    month_order = {
        'January':1,'February':2,'March':3,'April':4,
        'May':5,'June':6,'July':7,'August':8,
        'September':9,'October':10,'November':11,'December':12
    }

    pivot = fdf.pivot_table(
        index='year',
        columns='month_name',
        values='total_sales',
        aggfunc='sum'
    )

    pivot = pivot.reindex(
        sorted(pivot.columns, key=lambda x: month_order[x]),
        axis=1
    )
    #performance pivot
    pivot_growth = pivot.pct_change(axis=1) * 100

    pivot_growth = pivot_growth.round(1)

    styled_table = pivot_growth.style.map(
        lambda x: 'color: green' if x > 0 else 'color: red'
    ).format("{:.1f}%")

    #Pivot Heatmap
    pivot1 = pivot.apply(lambda col: col.map(format_number))

    fig2 = px.imshow(
        pivot,
        text_auto='.2s',
        color_continuous_scale='YlOrRd',
        title="Monthly Sales Heatmap"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        st.plotly_chart(fig2, use_container_width=True)
    st.subheader("Category Sales & Returns")
    col1,col2=st.columns(2)
    fig3=px.treemap(fdf,path=['category'],values='total_sales',title='Total Orders by Category')
    fig4=px.histogram(fdf,x='category',color='returnstatus',title='Category returns')
    with col1:
        st.plotly_chart(fig3, use_container_width=True)
    with col2:
        st.plotly_chart(fig4, use_container_width=True)
    st.subheader("Performance improvement")
    st.dataframe(styled_table)
with tab2:
    top10product=fdf.groupby(['description'])['total_sales'].sum().reset_index().sort_values('total_sales',ascending=False)
    topcountry=fdf.groupby(['country'])['total_sales'].sum().reset_index().sort_values('total_sales',ascending=False)
    fig1=px.bar(top10product,x='description',y='total_sales',title='Top 10 Products')
    fig2=px.bar(topcountry,x='country',y='total_sales',title='Top 10 Country')
    topcategory=fdf.groupby(['category'])['total_sales'].sum().reset_index().sort_values('total_sales',ascending=False)
    fig3=px.pie(topcategory,names='category',values='total_sales',title='Category Sales')
    col1,col2=st.columns(2)
    with col1:
        st.plotly_chart(fig1,use_container_width=True)
    with col2:
        st.plotly_chart(fig3,use_container_width=True)

    st.plotly_chart(fig2,use_container_width=True)

