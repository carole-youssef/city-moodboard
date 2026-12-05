// Features: favorites, shuffle, download, search/filter, responsive, accessibility
// This script should be included at the end of the city.html template

document.addEventListener('DOMContentLoaded', function() {
  // --- FAVORITES ---
  function getFavorites() {
    return JSON.parse(localStorage.getItem('favorites') || '[]');
  }
  function setFavorites(favs) {
    localStorage.setItem('favorites', JSON.stringify(favs));
  }
  function updateFavoriteButtons() {
    const favs = getFavorites();
    document.querySelectorAll('.favorite-btn').forEach(btn => {
      const shortcode = btn.dataset.shortcode;
      if (favs.includes(shortcode)) {
        btn.classList.add('favorited');
        btn.innerHTML = '&#10084;';
        btn.title = 'Remove from favorites';
      } else {
        btn.classList.remove('favorited');
        btn.innerHTML = '&#9825;';
        btn.title = 'Add to favorites';
      }
    });
  }
  document.body.addEventListener('click', function(e) {
    if (e.target.classList.contains('favorite-btn')) {
      const shortcode = e.target.dataset.shortcode;
      let favs = getFavorites();
      if (favs.includes(shortcode)) {
        favs = favs.filter(f => f !== shortcode);
      } else {
        favs.push(shortcode);
      }
      setFavorites(favs);
      updateFavoriteButtons();
    }
  });
  updateFavoriteButtons();

  // --- FAVORITES MODAL ---
  document.getElementById('favoritesBtn').onclick = function() {
    const favs = getFavorites();
    // Use a Set to ensure only one of each shortcode is shown
    const shown = new Set();
    const posts = Array.from(document.querySelectorAll('.post, .collage-item'));
    const favList = document.getElementById('favoritesList');
    favList.innerHTML = '';
    posts.forEach(post => {
      const btn = post.querySelector('.favorite-btn');
      if (btn && favs.includes(btn.dataset.shortcode) && !shown.has(btn.dataset.shortcode)) {
        favList.appendChild(post.cloneNode(true));
        shown.add(btn.dataset.shortcode);
      }
    });
    document.getElementById('favoritesModal').style.display = 'flex';
  };

  // --- SHUFFLE ---
  document.getElementById('shuffleBtn').onclick = function() {
    document.getElementById('featureForm').submit();
  };

  // --- DOWNLOAD MOODBOARD ---
  document.getElementById('downloadBtn').onclick = function() {
    import('https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/dist/html2canvas.min.js').then(() => {
      html2canvas(document.body).then(canvas => {
        const link = document.createElement('a');
        link.download = 'moodboard.png';
        link.href = canvas.toDataURL();
        link.click();
      });
    });
  };

  // --- ACCESSIBILITY: ESC to close modal ---
  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
      document.getElementById('favoritesModal').style.display = 'none';
    }
  });
});
