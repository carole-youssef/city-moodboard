import instaloader
import pandas as pd
import os
import time
from getpass import getpass


csv_path = "static/posts.csv"  
df = pd.read_csv(csv_path)
df.columns = df.columns.str.strip() 

L = instaloader.Instaloader(
    dirname_pattern="downloads/{target}",
    filename_pattern="{shortcode}"
)

L.download_video_thumbnails = False
L.save_metadata = False
L.download_geotags = False
L.download_comments = False
L.post_metadata_txt_pattern = ""

username = input("Enter your Instagram username: ")
session_file = f"session-{username}"

try:
    L.load_session_from_file(username, session_file)
    print("✅ Session loaded.")
except FileNotFoundError:
    print("🔐 No saved session found. Logging in...")
    password = getpass("Enter your Instagram password (input hidden): ")
    try:
        L.login(username, password)
    except instaloader.exceptions.TwoFactorAuthRequiredException:
        code = input("Enter 2FA code: ")
        L.two_factor_login(code)
    L.save_session_to_file(session_file)
    print("✅ Logged in and session saved.")


metadata = []

for index, row in df.iterrows():
    try:
        url = row["Image URL"].strip()
        shortcode = url.rstrip('/').split("/")[-1]
        city = row["City"].strip()

        print(f"\n⏳ Downloading post: {shortcode} (City: {city})")

        post = instaloader.Post.from_shortcode(L.context, shortcode)
        L.download_post(post, target=city)

        metadata.append({
            "Shortcode": shortcode,
            "City": city,
            "Caption": row.get("Caption", ""),
            "Location": row.get("Location", ""),
            "Posted Date": row.get("Posted Date", ""),
            "Hashtags": row.get("Hashtags in Caption", ""),
            "Sentiment": row.get("Sentiment", ""),
            "Mood Keywords": row.get("Mood Keywords", "")
        })

        time.sleep(2) 

    except Exception as e:
        print(f"❌ Failed to download {row.get('Image URL', 'unknown URL')}: {e}")
        continue

os.makedirs("downloads", exist_ok=True)
metadata_df = pd.DataFrame(metadata)
metadata_df.to_csv("downloads/metadata.csv", index=False)
print("\n✅ All done. Images and metadata saved in the 'downloads/' folder.")

