import pandas as pd
import os
import json

df = pd.read_csv('final_output.csv')
df['City'] = df['City'].str.strip().str.lower()

output_dir = '../frontend/static/city_data'
os.makedirs(output_dir, exist_ok=True)

for city in df['City'].unique():
    city_df = df[df['City'] == city]
    city_json = []

    for _, row in city_df.iterrows():
        city_json.append({
            'shortcode': row['Shortcode'],
            'caption': row['Caption'],
            'location': row['Location'],
            'posted_date': row['Posted Date'],
            'hashtags': row['Hashtags'],
            'theme': row['Theme'],
            'sentiment': row['Sentiment'],
            'colors': [row['Color_1'], row['Color_2'], row['Color_3']],
            'file': f"{row['Shortcode']}_*.*"  
        })

    file_path = os.path.join(output_dir, f"{city}.json")
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(city_json, f, indent=2)

print(f"✅ City JSON files created in: {output_dir}")
