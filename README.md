# SentinelPK AI

SentinelPK AI is a Python and Streamlit web application built for multi-platform OSINT (Open Source Intelligence) analysis and automated sentiment classification. It provides a single dashboard to inspect structured media datasets, run sentiment predictions, and manage records using a local SQLite database.

## Features

- **Dataset Inspection:** Load, browse, and analyze structured media and video data from `videos_dataset.csv`.
- **Sentiment Classification:** Predict sentiment automatically using a pre-trained machine learning model (`sentiment_model.pkl`).
- **SQLite Integration:** Store and query structured records locally through `database.py`.
- **Dataset Generation:** Create or update structured sample data using `generate_dataset.py`.
- **Dark Theme UI:** Styled for readability and low eye strain via `.streamlit/config.toml`.

## Repository Structure

```text
SentinelPK_AI/
├── .streamlit/
│   └── config.toml         # Streamlit dark theme settings
├── app.py                  # Main application entry point
├── database.py             # SQLite connection and query logic
├── generate_dataset.py     # Script to generate dataset records
├── requirements.txt        # Required Python packages
├── sentiment_model.pkl     # Pre-trained sentiment model
├── videos_dataset.csv      # Dataset used by the dashboard
└── README.md               # Project documentation
