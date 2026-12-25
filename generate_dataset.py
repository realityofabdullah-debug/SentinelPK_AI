import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)
N = 150000

platforms = ["YouTube", "Instagram", "Facebook", "TikTok"]
categories = [
    "Pro-Pakistan",
    "Anti-Pakistan (Propaganda)",
    "Neutral",
    "Obscene/NSFW"
]
topics = [
    "Kashmir", "Economy", "Defense", "Politics",
    "CPEC", "Elections", "Sports", "Culture", "Fake News"
]

sample_texts = {
    "Pro-Pakistan": [
        "Pakistan zindabad proud of our brave armed forces",
        "Great progress on CPEC and economic growth in Pakistan",
        "Love Pakistan culture and positive global image"
    ],
    "Anti-Pakistan (Propaganda)": [
        "Fake propaganda campaign against Pakistan defense forces",
        "Misleading rumors spreading hatred and instability",
        "Coordinated bot network pushing anti-state narrative"
    ],
    "Neutral": [
        "Daily news update on weather and local sports match",
        "Discussion on upcoming cricket series schedule",
        "Educational video about technology and AI trends"
    ],
    "Obscene/NSFW": [
        "Inappropriate adult content flagged by moderation",
        "Explicit spam clip reported by multiple users",
        "NSFW misleading clickbait video removed alert"
    ]
}

cat_probs = [0.40, 0.25, 0.25, 0.10]
chosen_cats = np.random.choice(categories, size=N, p=cat_probs)
chosen_platforms = np.random.choice(platforms, size=N)
chosen_topics = np.random.choice(topics, size=N)

texts = np.empty(N, dtype=object)
for cat in categories:
    mask = chosen_cats == cat
    texts[mask] = np.random.choice(sample_texts[cat], size=mask.sum())

start_date = datetime(2025, 1, 1)
days_offset = np.random.randint(0, 720, size=N)
dates = [(start_date + timedelta(days=int(d))).strftime("%Y-%m-%d") for d in days_offset]

sentiment_score = np.where(
    chosen_cats == "Pro-Pakistan",
    np.random.uniform(60, 99, N),
    np.where(
        chosen_cats == "Neutral",
        np.random.uniform(40, 60, N),
        np.random.uniform(5, 39, N)
    )
).round(2)

bot_risk = np.where(
    chosen_cats == "Anti-Pakistan (Propaganda)",
    np.random.uniform(60, 99, N),
    np.where(
        chosen_cats == "Obscene/NSFW",
        np.random.uniform(50, 90, N),
        np.random.uniform(5, 45, N)
    )
).round(2)

df = pd.DataFrame({
    "Video_ID": [f"VID_{i+1:06d}" for i in range(N)],
    "Date": dates,
    "Platform": chosen_platforms,
    "Category": chosen_cats,
    "Topic": chosen_topics,
    "Text": texts,
    "Sentiment_Pct": sentiment_score,
    "Bot_Risk_Score": bot_risk,
    "Views": np.random.randint(500, 500000, size=N)
})

df.to_csv("videos_dataset.csv", index=False)
print(f"Done! {len(df)} records saved to videos_dataset.csv")