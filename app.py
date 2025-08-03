import streamlit as st
from utils import explain_stock_move

st.set_page_config(page_title="Why Did The Stock Move?", layout="centered")

st.title("📈 Stock Movement Explainer")
company_name = st.text_input("Enter company name (e.g., Apple, Tesla):")

if st.button("Explain"):
    with st.spinner("Analyzing..."):
        result = explain_stock_move(company_name)
        st.write(f"### 📅 Date: {result['date']}")
        st.write(f"### 📉 Price Move: {result['pct_change']}%")
        st.write("### 📰 News Headlines:")
        for h in result["headlines"]:
            st.markdown(f"- {h}")
        st.write("### 💡 Explanation:")
        st.write(result["explanation"])


# # 1. 📈 Price + Volume subplot
# st.subheader("📊 Price & Volume (Past 7 Days)")

# from plotly.subplots import make_subplots

# # Create subplots: 2 rows, shared x-axis
# fig = make_subplots(
#     rows=2, cols=1,
#     shared_xaxes=True,
#     vertical_spacing=0.05,
#     row_heights=[0.7, 0.3],
#     subplot_titles=(f"{company_name} Price", "Volume Traded"),
# )

# # Row 1: Price
# fig.add_trace(go.Scatter(
#     x=hist.index,
#     y=hist['Close'],
#     mode='lines+markers',
#     name='Close Price',
#     line=dict(color='royalblue')
# ), row=1, col=1)

# # Row 2: Volume
# fig.add_trace(go.Bar(
#     x=hist.index,
#     y=hist['Volume'],
#     name='Volume',
#     marker_color='lightgray'
# ), row=2, col=1)

# # Layout
# fig.update_layout(
#     height=500,
#     showlegend=False,
#     template="plotly_white",
#     xaxis_title="Date",
#     yaxis_title="Price",
#     xaxis2_title="Date",
#     yaxis2_title="Volume",
# )
# st.plotly_chart(fig, use_container_width=True)


# import plotly.graph_objects as go
# import yfinance as yf

# # 1. 📈 Stock price trend chart
# st.subheader("📈 Stock Price (Past 7 Days)")

# ticker = yf.Ticker(company_name)
# hist = ticker.history(period="7d")

# fig = go.Figure()
# fig.add_trace(go.Scatter(
#     x=hist.index,
#     y=hist['Close'],
#     mode='lines+markers',
#     line=dict(color='royalblue'),
#     name='Close Price'
# ))
# fig.update_layout(
#     xaxis_title="Date",
#     yaxis_title="Price ($)",
#     title=f"{company_name} Closing Price (7 Days)",
#     template="plotly_white"
# )
# st.plotly_chart(fig, use_container_width=True)


# # 2. 📊 Reddit sentiment gauge
# st.subheader("🧭 Reddit Sentiment Score")

# gauge = go.Figure(go.Indicator(
#     mode="gauge+number+delta",
#     value=result["reddit_score"],
#     delta={"reference": 0},
#     title={'text': "Sentiment Score"},
#     gauge={
#         'axis': {'range': [-1, 1]},
#         'bar': {'color': "darkblue"},
#         'steps': [
#             {'range': [-1, -0.1], 'color': 'red'},
#             {'range': [-0.1, 0.1], 'color': 'gray'},
#             {'range': [0.1, 1], 'color': 'green'}
#         ]
#     }
# ))
# st.plotly_chart(gauge, use_container_width=True)
