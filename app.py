# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud
import zipfile

# ------------------------
# Load data from ZIP
# ------------------------
@st.cache_data
def load_data():
    zip_path = "metadata.csv.zip"  # Update this path if different
    with zipfile.ZipFile(zip_path, 'r') as z:
        with z.open("metadata.csv") as f:
            df = pd.read_csv(f, low_memory=False)
    # Clean and prepare
    df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
    df['year'] = df['publish_time'].dt.year
    df['abstract_word_count'] = df['abstract'].fillna("").apply(lambda x: len(x.split()))
    return df.dropna(subset=['title', 'publish_time'])

df = load_data()

# ------------------------
# App Layout
# ------------------------
st.title("CORD-19 Data Explorer")
st.write("Explore COVID-19 research papers interactively")

# ------------------------
# Interactive Widgets
# ------------------------
year_min, year_max = int(df['year'].min()), int(df['year'].max())
year_range = st.slider("Select year range:", year_min, year_max, (2020, 2021))

# Optional: filter by journal
journals = st.multiselect("Select journals:", df['journal'].dropna().unique()[:20])

# Filter data based on selection
filtered = df[(df['year'] >= year_range[0]) & (df['year'] <= year_range[1])]
if journals:
    filtered = filtered[filtered['journal'].isin(journals)]

# ------------------------
# Display Sample Data
# ------------------------
st.write("### Sample of filtered data")
st.dataframe(filtered.head())

# ------------------------
# Visualizations
# ------------------------

# Publications over time
st.write("### Publications Over Time")
year_counts = filtered['year'].value_counts().sort_index()
fig, ax = plt.subplots()
year_counts.plot(kind='bar', ax=ax)
ax.set_xlabel("Year")
ax.set_ylabel("Number of Publications")
st.pyplot(fig)

# Top journals
st.write("### Top Journals")
top_journals = filtered['journal'].value_counts().head(10)
fig, ax = plt.subplots()
top_journals.plot(kind='barh', ax=ax)
ax.invert_yaxis()
ax.set_xlabel("Number of Publications")
st.pyplot(fig)

# Word cloud of titles
st.write("### Word Cloud of Paper Titles")
titles_text = " ".join(filtered['title'].dropna().tolist())
wc = WordCloud(width=800, height=400, background_color="white").generate(titles_text)
fig, ax = plt.subplots(figsize=(10,5))
ax.imshow(wc, interpolation='bilinear')
ax.axis('off')
st.pyplot(fig)

# Paper counts by source
st.write("### Paper Counts by Source")
top_sources = filtered['source_x'].value_counts().head(10)
fig, ax = plt.subplots()
top_sources.plot(kind='bar', ax=ax)
ax.set_ylabel("Number of Papers")
st.pyplot(fig)
