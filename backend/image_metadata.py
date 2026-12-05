import os
import csv
from PIL import Image
from sklearn.cluster import KMeans
import numpy as np
from transformers import CLIPProcessor, CLIPModel
from textblob import TextBlob
import pandas as pd

model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

themes = [
    "skyscrapers", "street art", "historic buildings", "bridges", "city skyline", "industrial", "forest", "mountains",
    "beach", "desert", "waterfalls", "lakes", "fields / meadows", "nightlife", "sunset / sunrise", "neon lights",
    "foggy", "golden hour", "snowy scenes", "street performers", "market scenes", "fashion", "crowds", "cafes / restaurants",
    "brick walls", "graffiti", "glass / mirrors", "rustic wood", "concrete", "minimalist aesthetic"
]

def classify_theme(image_path):
    image = Image.open(image_path).convert("RGB")
    inputs = processor(text=themes, images=image, return_tensors="pt", padding=True)
    outputs = model(**inputs)
    probs = outputs.logits_per_image.softmax(dim=1).detach().numpy()[0]
    return themes[probs.argmax()]

def extract_dominant_colors(image_path, k=3):
    image = Image.open(image_path).convert("RGB")
    image = image.resize((150, 150))
    pixels = np.array(image).reshape(-1, 3)
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    kmeans.fit(pixels)
    colors = kmeans.cluster_centers_.astype(int)
    return [tuple(color) for color in colors]

def analyze_sentiment(caption):
    if not isinstance(caption, str) or caption.strip() == "":
        return 'neutral'
    blob = TextBlob(caption)
    polarity = blob.sentiment.polarity
    if polarity > 0.2:
        return 'positive'
    elif polarity < -0.2:
        return 'negative'
    else:
        return 'neutral'

df = pd.read_csv('../frontend/static/posts.csv')
df['Shortcode'] = df['Shortcode'].astype(str).str.strip().str.lower()
df['City'] = df['City'].astype(str).str.strip().str.lower()
df['Sentiment'] = df['Caption'].apply(analyze_sentiment)

base_dir = '../frontend/static/downloads'
results = []

for city_folder in os.listdir(base_dir):
    city_path = os.path.join(base_dir, city_folder)
    if os.path.isdir(city_path):
        for img_file in os.listdir(city_path):
            if img_file.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
                img_path = os.path.join(city_path, img_file)
                shortcode = os.path.splitext(img_file)[0].strip().lower().split('_')[0]
                city = city_folder.strip().lower()

                match = df[(df['Shortcode'] == shortcode) & (df['City'] == city)]
                if not match.empty:
                    row = match.iloc[0]
                    caption = row['Caption']
                    try:
                        theme = classify_theme(img_path)
                        sentiment = analyze_sentiment(caption)
                        colors = extract_dominant_colors(img_path)

                        results.append({
                            'Shortcode': shortcode,
                            'City': city,
                            'Caption': caption,
                            'Location': row['Location'],
                            'Posted Date': row['Posted Date'],
                            'Hashtags': row['Hashtags'],
                            'Theme': theme,
                            'Sentiment': sentiment,
                            'Color_1': str(colors[0]),
                            'Color_2': str(colors[1]),
                            'Color_3': str(colors[2])
                        })
                        print(f"{shortcode} in {city} → {theme}, {sentiment}, colors: {colors}")
                    except Exception as e:
                        print(f"Error processing {img_file}: {e}")
                else:
                    print(f"Image not matched in CSV: {shortcode} in {city}")

output_path = 'final_output.csv'
with open(output_path, 'w', newline='', encoding='utf-8') as f:
    fieldnames = ['Shortcode', 'City', 'Caption', 'Location', 'Posted Date', 'Hashtags', 'Theme', 'Sentiment', 'Color_1', 'Color_2', 'Color_3']
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

print(f"✅ Done. {len(results)} matched images processed and saved to {output_path}.") 