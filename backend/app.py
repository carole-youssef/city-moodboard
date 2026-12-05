import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
import pandas as pd
import glob
import random
from collections import Counter
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import secrets
from functools import wraps

app = Flask(
    __name__,
    template_folder=os.path.abspath('../frontend/templates'),
    static_folder=os.path.abspath('../frontend/static')
)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = secrets.token_hex(32)
db = SQLAlchemy(app)

CSV_PATH = os.path.join(app.static_folder, 'final_output.csv')
df = pd.read_csv(CSV_PATH)
df['City'] = df['City'].str.strip().str.lower()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

class SavedMoodboard(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    city = db.Column(db.String(80), nullable=False)
    filters = db.Column(db.String(256))  # JSON string of filters (sentiment, theme, etc.)
    shortcodes = db.Column(db.String(512))  # Comma-separated list of image shortcodes
    user = db.relationship('User', backref=db.backref('moodboards', lazy=True))

def get_user(username):
    return User.query.filter_by(username=username).first()

def add_user(username, email, password):
    if User.query.filter((User.username == username) | (User.email == email)).first():
        return False
    user = User(username=username, email=email, password_hash=generate_password_hash(password))
    db.session.add(user)
    db.session.commit()
    return True

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('signup'))
        return f(*args, **kwargs)
    return decorated_function

with app.app_context():
    db.create_all()

@app.route('/')
@login_required
def index():
    user = get_user(session['user'])
    saved_moodboards = SavedMoodboard.query.filter_by(user_id=user.id).all() if user else []
    city_data = []
    original_df = pd.read_csv(CSV_PATH)
    original_df['City'] = original_df['City'].str.strip()
    for city in df['City'].unique():
        city_posts = df[df['City'] == city]
        if not city_posts.empty:
            shortcode = city_posts.iloc[0]['Shortcode']
            # Find the correct folder capitalization for the city
            matching_cities = original_df[original_df['City'].str.lower() == city]['City'].unique()
            if len(matching_cities) > 0:
                city_folder = matching_cities[0]
                display_name = city_folder
            else:
                city_folder = city.capitalize()
                display_name = city.capitalize()
            # Special case for New York
            if display_name.lower().replace(' ', '') == 'newyork':
                display_name = 'New York'
            # Find all images for the first post's shortcode
            pattern = os.path.join(app.static_folder, 'downloads', city_folder, f'{shortcode}*.jpg')
            image_files = glob.glob(pattern)
            if image_files:
                image_url = f"/static/downloads/{city_folder}/" + os.path.basename(image_files[0])
            else:
                image_url = None
            city_data.append({
                "name": city,
                "image_url": image_url,
                "display_name": display_name
            })

    return render_template('index.html', cities=sorted(city_data, key=lambda x: x["display_name"]), saved_moodboards=saved_moodboards)

@app.route('/city/<city_name>', methods=['GET', 'POST'])
@login_required
def city_view(city_name):
    # Find posts for the city (case-insensitive)
    city_posts = df[df['City'] == city_name.lower()].to_dict(orient='records')
    if not city_posts:
        return f"❌ No posts found for city: {city_name}", 404
    # Find the correct capitalization for the city folder
    original_df = pd.read_csv(CSV_PATH)
    original_df['City'] = original_df['City'].str.strip()
    matching_cities = original_df[original_df['City'].str.lower() == city_name.lower()]['City'].unique()
    if len(matching_cities) > 0:
        city_folder = matching_cities[0]
    else:
        city_folder = city_name.capitalize()

    # Sentiment selection only (theme filter removed)
    sentiments = sorted(list(set([p['Sentiment'] for p in city_posts if p['Sentiment']])))
    # Select 5 random themes for floating background visuals
    all_themes = list(set([p['Theme'] for p in city_posts if p.get('Theme')]))
    random_themes = random.sample(all_themes, min(5, len(all_themes))) if all_themes else []
    selected_sentiment = request.form.get('sentiment') if request.method == 'POST' else None
    filtered_posts = [p for p in city_posts if (not selected_sentiment or p['Sentiment'] == selected_sentiment)]
    # Remove duplicate shortcodes
    seen_shortcodes = set()
    unique_posts = []
    for p in filtered_posts:
        if p['Shortcode'] not in seen_shortcodes:
            unique_posts.append(p)
            seen_shortcodes.add(p['Shortcode'])
    random.shuffle(unique_posts)
    
    # Get count from GET params, default 20
    count = 20
    if request.method == 'GET':
        try:
            count = int(request.args.get('count', 20))
        except Exception:
            count = 20
    elif request.method == 'POST':
        try:
            count = int(request.form.get('count', 20))
        except Exception:
            count = 20
    unique_posts = unique_posts[:count]
    # For each post, find all images that start with the shortcode
    static_folder = app.static_folder
    for post in unique_posts:
        shortcode = post['Shortcode']
        pattern = os.path.join(static_folder, 'downloads', city_folder, f'{shortcode}*.jpg')
        image_files = glob.glob(pattern)
        post['images'] = [f"/static/downloads/{city_folder}/" + os.path.basename(img) for img in image_files]
        post['caption'] = post.get('Caption', '')
        post['sentiment'] = post.get('Sentiment', '')
        post['color_1'] = post.get('Color_1', '')
        post['color_2'] = post.get('Color_2', '')
        post['color_3'] = post.get('Color_3', '')
        post['theme'] = post.get('Theme', '')
    # Set a color based on sentiment
    color = '#e3f0ff'
    if selected_sentiment == 'positive':
        color = '#d0f5e8'
    elif selected_sentiment == 'neutral':
        color = '#e3e6f0'
    elif selected_sentiment == 'negative':
        color = '#f5d0d0'
    # Calculate top 3 most frequent colors from color_1/2/3 in filtered posts
    color_counter = Counter()
    for p in filtered_posts:
        for c in [p.get('color_1'), p.get('color_2'), p.get('color_3')]:
            if c and c != '':
                color_counter[c] += 1
    floating_colors = [c for c, _ in color_counter.most_common(3)]
    return render_template('city_moodboard.html', city=city_folder, sentiments=sentiments, selected_sentiment=selected_sentiment, posts=unique_posts, color=color, floating_themes=random_themes, floating_colors=floating_colors)

@app.route('/save_moodboard', methods=['POST'])
@login_required
def save_moodboard():
    user = get_user(session['user'])
    name = request.form.get('name', 'Untitled Moodboard')
    city = request.form.get('city')
    filters = request.form.get('filters', '{}')
    shortcodes = request.form.get('shortcodes', '')
    if user and city and shortcodes:
        mb = SavedMoodboard(user_id=user.id, name=name, city=city, filters=filters, shortcodes=shortcodes)
        db.session.add(mb)
        db.session.commit()
        flash('Moodboard saved!', 'success')
    else:
        flash('Failed to save moodboard.', 'danger')
    return redirect(url_for('index'))

@app.route('/moodboard', methods=['GET', 'POST'])
def moodboard():
    sentiments = sorted(df['Sentiment'].dropna().unique())
    selected_sentiment = request.form.get('sentiment') if request.method == 'POST' else None
    posts = []
    color = '#e3f0ff'  # default color
    if selected_sentiment:
        filtered = df[df['Sentiment'] == selected_sentiment]
        sample = filtered.sample(n=min(20, len(filtered)), random_state=None) if not filtered.empty else pd.DataFrame()
        original_df = pd.read_csv(CSV_PATH)
        original_df['City'] = original_df['City'].str.strip()
        for _, row in sample.iterrows():
            city = row['City'].strip().lower()
            shortcode = row['Shortcode']
            matching_cities = original_df[original_df['City'].str.lower() == city]['City'].unique()
            if len(matching_cities) > 0:
                city_folder = matching_cities[0]
            else:
                city_folder = city.capitalize()
            pattern = os.path.join(app.static_folder, 'downloads', city_folder, f'{shortcode}*.jpg')
            image_files = glob.glob(pattern)
            images = [f"/static/downloads/{city_folder}/" + os.path.basename(img) for img in image_files]
            posts.append({
                'caption': row['Caption'],
                'images': images,
                'city': city_folder,
                'shortcode': shortcode
            })
        # Set a color based on sentiment
        if selected_sentiment == 'positive':
            color = '#d0f5e8'
        elif selected_sentiment == 'neutral':
            color = '#e3e6f0'
        elif selected_sentiment == 'negative':
            color = '#f5d0d0'
    return render_template('moodboard.html', sentiments=sentiments, selected_sentiment=selected_sentiment, posts=posts, color=color)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm = request.form['confirm']
        if not username or not email or not password or not confirm:
            flash('All fields are required.', 'danger')
        elif password != confirm:
            flash('Passwords do not match.', 'danger')
        elif get_user(username):
            flash('Username already exists.', 'danger')
        else:
            add_user(username, email, password)
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = get_user(username)
        if not user or not check_password_hash(user.password_hash, password):
            flash('Invalid username or password.', 'danger')
        else:
            session['user'] = username
            flash('Logged in successfully!', 'success')
            return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('Logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/view_moodboard/<int:moodboard_id>')
@login_required
def view_moodboard(moodboard_id):
    mb = SavedMoodboard.query.get(moodboard_id)
    user = get_user(session['user'])
    if not mb or mb.user_id != user.id:
        flash('Moodboard not found or not yours.', 'danger')
        return redirect(url_for('index'))
    import json
    try:
        filters = json.loads(mb.filters) if mb.filters else {}
    except Exception:
        filters = {}
    shortcodes = mb.shortcodes.split(',') if mb.shortcodes else []
    return render_template('view_moodboard.html', moodboard=mb, filters=filters, shortcodes=shortcodes)

if __name__ == '__main__':
    print("✅ Flask app is starting...")
    app.run(debug=True)


