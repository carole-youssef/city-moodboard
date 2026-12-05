from flask import request, redirect, url_for, session, render_template, flash
from .app import app, db, SavedMoodboard, get_user

@app.route('/view_moodboard', methods=['POST'])
def view_moodboard():
    if 'user' not in session:
        return redirect(url_for('signup'))
    mb_id = request.form.get('moodboard_id')
    mb = SavedMoodboard.query.get(mb_id)
    user = get_user(session['user'])
    if not mb or mb.user_id != user.id:
        flash('Moodboard not found or not yours.', 'danger')
        return redirect(url_for('index'))
    # Parse filters and shortcodes
    filters = eval(mb.filters) if mb.filters else {}
    shortcodes = mb.shortcodes.split(',') if mb.shortcodes else []
    # You can now use filters and shortcodes to reconstruct the moodboard
    # For demo, just show a page with the info
    return render_template('view_moodboard.html', moodboard=mb, filters=filters, shortcodes=shortcodes)
