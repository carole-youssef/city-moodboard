# City moodboards

**What does a city look like online?** A personal project that turns Instagram posts about five cities (Tokyo, New York, London, Barcelona and Bangkok) into interactive moodboards.

123 posts and 733 images were analysed three ways:

- **Scene:** OpenAI's CLIP model (via Hugging Face) matches each image against 30 labels, such as skyline, market scenes, neon lights or cafés.
- **Colour:** k-means clustering on each image's pixels finds its three dominant colours.
- **Mood:** TextBlob scores each caption as positive, neutral or negative.

The results feed a Flask web app where users sign up, browse a city, filter posts by sentiment, favourite and shuffle posts, and save their own moodboards.

See it explained on [caroleyoussef.com](https://caroleyoussef.com/#ai-data).

## How it fits together

| File | What it does |
| --- | --- |
| `backend/download_images.py` | Downloads the images for each post in `posts.csv` with Instaloader |
| `backend/image_metadata.py` | Runs CLIP, k-means and TextBlob and writes `final_output.csv` |
| `backend/generate_city_json.py` | Builds a JSON file per city from the results |
| `backend/app.py` | The Flask app: accounts, city boards, sentiment filter, saved moodboards |
| `frontend/templates/` | Page templates |
| `frontend/static/` | Styles, scripts, the analysed data and per-city JSON |

## Run it

```bash
pip install -r requirements.txt
cd backend
python download_images.py   # needs your own Instagram login
python image_metadata.py
python app.py
```

Images, login sessions and the user database are not included in this repo.
