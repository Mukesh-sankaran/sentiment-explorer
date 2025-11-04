# streamlit_app.py

import streamlit as st
import requests
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt

st.set_page_config(page_title="AI Sentiment Analyzer", page_icon="🤖", layout="wide")

API_URL = "http://127.0.0.1:5000/predict"

# --- Sidebar ---
st.sidebar.header("⚙️ Configuration")
st.sidebar.markdown("Adjust app settings:")
dark_mode = st.sidebar.checkbox("🌙 Dark Mode", value=True)
show_wordcloud = st.sidebar.checkbox("☁️ Show Word Cloud", value=True)

st.markdown(
    f"""
    <style>
        body {{
            background-color: {'#111111' if dark_mode else '#FFFFFF'};
            color: {'#EAEAEA' if dark_mode else '#000000'};
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Title ---
st.title("🤖 AI-Powered Sentiment Analyzer")
st.markdown("Analyze emotions in text using a **Transformer-based model (DistilBERT)** fine-tuned for sentiment classification.")

text_input = st.text_area("📝 Enter text for analysis:", height=150)

if st.button("🔍 Analyze"):
    if not text_input.strip():
        st.warning("Please enter some text to analyze.")
    else:
        try:
            response = requests.post(API_URL, json={"text": text_input})
            if response.status_code == 200:
                data = response.json()
                label = data["label"]
                score = data["score"]

                col1, col2 = st.columns([2, 3])

                with col1:
                    st.subheader("Prediction")
                    st.markdown(f"**Label:** :blue[{label}]")
                    st.markdown(f"**Confidence:** `{score*100:.2f}%`")

                    # Gauge chart
                    fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=score * 100,
                        title={'text': f"{label.upper()}"},
                        gauge={'axis': {'range': [0, 100]},
                               'bar': {'color': 'royalblue' if label == 'POSITIVE' else 'red'}}
                    ))
                    st.plotly_chart(fig, use_container_width=True)

                with col2:
                    st.subheader("Confidence Visualization")
                    fig = go.Figure([
                        go.Bar(
                            x=[label],
                            y=[score * 100],
                            marker_color='green' if label == "POSITIVE" else 'red'
                        )
                    ])
                    fig.update_layout(yaxis_range=[0, 100], title="Model Confidence (%)")
                    st.plotly_chart(fig, use_container_width=True)

                if show_wordcloud:
                    st.subheader("Word Cloud")
                    wc = WordCloud(width=600, height=400, background_color='black' if dark_mode else 'white').generate(text_input)
                    fig, ax = plt.subplots()
                    ax.imshow(wc, interpolation='bilinear')
                    ax.axis("off")
                    st.pyplot(fig)

            else:
                st.error("Error from API: " + response.text)

        except Exception as e:
            st.error(f"Failed to connect to API: {e}")

st.markdown("---")
st.caption("🚀 Built with Flask + Podman + Streamlit | Powered by Hugging Face Transformers")
