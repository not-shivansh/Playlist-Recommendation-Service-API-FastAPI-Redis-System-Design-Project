/**
 * 🎵 Playlist & Recommendation Service — Frontend Application
 *
 * Pure vanilla JavaScript, no frameworks.
 * Connects to the FastAPI backend at the same origin.
 */

// ---------------------------------------------------------------------------
// Configuration
// ---------------------------------------------------------------------------

const API_BASE = '';  // Same origin
let currentUserId = 'user-1';
let currentStrategy = 'popularity';
let allSongs = [];
let currentGenreFilter = 'All';

// ---------------------------------------------------------------------------
// Utility: API request wrapper
// ---------------------------------------------------------------------------

async function api(method, path, body = null) {
  const opts = {
    method,
    headers: {
      'Content-Type': 'application/json',
      'X-User-Id': currentUserId,
    },
  };
  if (body) opts.body = JSON.stringify(body);

  const res = await fetch(`${API_BASE}${path}`, opts);

  // Update rate-limit badge from headers
  const limit = res.headers.get('X-RateLimit-Limit');
  const remaining = res.headers.get('X-RateLimit-Remaining');
  if (limit && remaining) {
    updateRateLimitBadge(remaining, limit);
  }

  if (res.status === 429) {
    showToast('Rate limit exceeded — slow down!', 'error');
    throw new Error('Rate limited');
  }

  const data = await res.json();

  if (!res.ok) {
    showToast(data.detail || data.message || 'Request failed', 'error');
    throw new Error(data.detail || 'Request failed');
  }

  return data;
}

// ---------------------------------------------------------------------------
// Rate Limit Badge
// ---------------------------------------------------------------------------

function updateRateLimitBadge(remaining, limit) {
  const el = document.getElementById('rateLimitText');
  el.textContent = `${remaining} / ${limit} requests`;

  const dot = document.querySelector('.rate-limit-badge .dot');
  const pct = parseInt(remaining) / parseInt(limit);
  if (pct < 0.2) {
    dot.style.background = '#e74c3c';
  } else if (pct < 0.5) {
    dot.style.background = '#f39c12';
  } else {
    dot.style.background = '#1db954';
  }
}

// ---------------------------------------------------------------------------
// Toast Notifications
// ---------------------------------------------------------------------------

function showToast(message, type = 'success') {
  const container = document.getElementById('toastContainer');
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;

  const icons = { success: '✅', error: '❌', info: 'ℹ️' };
  toast.innerHTML = `<span>${icons[type] || '📢'}</span> <span>${message}</span>`;

  container.appendChild(toast);
  setTimeout(() => toast.remove(), 3000);
}

// ---------------------------------------------------------------------------
// Tab Navigation
// ---------------------------------------------------------------------------

document.querySelectorAll('.nav-tab').forEach(tab => {
  tab.addEventListener('click', () => {
    // Deactivate all
    document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));

    // Activate selected
    tab.classList.add('active');
    document.getElementById(`panel-${tab.dataset.tab}`).classList.add('active');
  });
});

// User selector
document.getElementById('userId').addEventListener('change', (e) => {
  currentUserId = e.target.value;
  loadPlaylists();
  showToast(`Switched to ${currentUserId}`, 'info');
});

// ---------------------------------------------------------------------------
// PLAYLISTS
// ---------------------------------------------------------------------------

async function loadPlaylists() {
  const grid = document.getElementById('playlistGrid');
  grid.innerHTML = '<div class="loading-state"><div class="spinner"></div><p>Loading playlists...</p></div>';

  try {
    const res = await api('GET', `/playlists?user_id=${currentUserId}`);
    const playlists = res.data || [];

    if (playlists.length === 0) {
      grid.innerHTML = `
        <div class="empty-state" style="grid-column: 1 / -1;">
          <div class="empty-icon">📋</div>
          <p>No playlists yet. Create your first one above!</p>
        </div>
      `;
      return;
    }

    grid.innerHTML = playlists.map(pl => renderPlaylistCard(pl)).join('');
  } catch (e) {
    grid.innerHTML = '<div class="empty-state"><p>Failed to load playlists.</p></div>';
  }
}

function renderPlaylistCard(pl) {
  const songCount = (pl.song_ids || []).length;
  const songChips = (pl.song_ids || []).map(sid => {
    const song = allSongs.find(s => s.id === sid);
    const title = song ? song.title : sid;
    return `<span class="song-chip">
      ${title}
      <button class="remove-btn" onclick="event.stopPropagation(); removeSong('${pl.id}', '${sid}')" title="Remove">✕</button>
    </span>`;
  }).join('');

  return `
    <div class="playlist-card" id="playlist-${pl.id}">
      <div class="playlist-card-header">
        <div class="playlist-icon">🎧</div>
        <div class="playlist-actions">
          <button class="btn btn-sm btn-secondary" onclick="event.stopPropagation(); openAddSongModal('${pl.id}', '${pl.name}')" title="Add songs">➕</button>
          <button class="btn btn-sm btn-secondary" onclick="event.stopPropagation(); renamePlaylist('${pl.id}', '${pl.name}')" title="Rename">✏️</button>
          <button class="btn btn-sm btn-danger" onclick="event.stopPropagation(); deletePlaylist('${pl.id}')" title="Delete">🗑️</button>
        </div>
      </div>
      <div class="playlist-name">${escapeHtml(pl.name)}</div>
      <div class="playlist-meta">
        <span class="playlist-songs-count">🎵 ${songCount} song${songCount !== 1 ? 's' : ''}</span>
        <span>👤 ${pl.user_id}</span>
      </div>
      ${songCount > 0 ? `<div class="playlist-songs-list">${songChips}</div>` : ''}
    </div>
  `;
}

async function createPlaylist() {
  const nameInput = document.getElementById('playlistName');
  const name = nameInput.value.trim();
  if (!name) {
    showToast('Please enter a playlist name', 'error');
    return;
  }

  try {
    await api('POST', '/playlists', { name, user_id: currentUserId });
    nameInput.value = '';
    showToast(`Playlist "${name}" created!`, 'success');
    loadPlaylists();
  } catch (e) { /* handled by api() */ }
}

// Enter key to create
document.getElementById('playlistName').addEventListener('keydown', (e) => {
  if (e.key === 'Enter') createPlaylist();
});

async function deletePlaylist(id) {
  if (!confirm('Delete this playlist?')) return;
  try {
    await api('DELETE', `/playlists/${id}`);
    showToast('Playlist deleted', 'success');
    loadPlaylists();
  } catch (e) { /* handled */ }
}

async function renamePlaylist(id, currentName) {
  const newName = prompt('New playlist name:', currentName);
  if (!newName || newName === currentName) return;
  try {
    await api('PUT', `/playlists/${id}`, { name: newName });
    showToast('Playlist renamed!', 'success');
    loadPlaylists();
  } catch (e) { /* handled */ }
}

async function removeSong(playlistId, songId) {
  try {
    await api('DELETE', `/playlists/${playlistId}/songs/${songId}`);
    showToast('Song removed', 'success');
    loadPlaylists();
  } catch (e) { /* handled */ }
}

// ---------------------------------------------------------------------------
// ADD SONG MODAL
// ---------------------------------------------------------------------------

let modalPlaylistId = null;

function openAddSongModal(playlistId, playlistName) {
  modalPlaylistId = playlistId;
  document.getElementById('modalPlaylistName').textContent = playlistName;
  document.getElementById('modalSongSearch').value = '';
  renderModalSongList(allSongs);
  document.getElementById('addSongModal').classList.add('active');
}

function closeModal() {
  document.getElementById('addSongModal').classList.remove('active');
  modalPlaylistId = null;
}

// Close on overlay click
document.getElementById('addSongModal').addEventListener('click', (e) => {
  if (e.target.classList.contains('modal-overlay')) closeModal();
});

// Close on Escape
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') closeModal();
});

function renderModalSongList(songs) {
  const list = document.getElementById('modalSongList');
  list.innerHTML = songs.map(s => `
    <div class="modal-song-item">
      <div class="modal-song-info">
        <span class="title">${escapeHtml(s.title)}</span>
        <span class="artist">${escapeHtml(s.artist)} · <span class="genre-badge ${s.genre.replace(/[&\/]/g, '')}">${s.genre}</span></span>
      </div>
      <button class="btn btn-sm btn-primary" onclick="addSongToPlaylist('${s.id}')">➕ Add</button>
    </div>
  `).join('');
}

function filterModalSongs() {
  const q = document.getElementById('modalSongSearch').value.toLowerCase();
  const filtered = allSongs.filter(s =>
    s.title.toLowerCase().includes(q) ||
    s.artist.toLowerCase().includes(q) ||
    s.genre.toLowerCase().includes(q)
  );
  renderModalSongList(filtered);
}

async function addSongToPlaylist(songId) {
  if (!modalPlaylistId) return;
  try {
    await api('POST', `/playlists/${modalPlaylistId}/songs/${songId}`);
    const song = allSongs.find(s => s.id === songId);
    showToast(`Added "${song?.title || songId}"`, 'success');
    loadPlaylists();
  } catch (e) { /* handled */ }
}

// ---------------------------------------------------------------------------
// SONGS CATALOG
// ---------------------------------------------------------------------------

async function loadSongs() {
  try {
    const res = await api('GET', '/songs');
    allSongs = res.data || [];
    renderSongsTable(allSongs);
  } catch (e) {
    document.getElementById('songsTableBody').innerHTML =
      '<tr><td colspan="5"><div class="empty-state"><p>Failed to load songs.</p></div></td></tr>';
  }
}

function renderSongsTable(songs) {
  const tbody = document.getElementById('songsTableBody');
  if (songs.length === 0) {
    tbody.innerHTML = '<tr><td colspan="5"><div class="empty-state"><p>No songs match your search.</p></div></td></tr>';
    return;
  }

  tbody.innerHTML = songs.map((s, i) => `
    <tr>
      <td><span class="song-number">${i + 1}</span></td>
      <td>
        <div class="song-title-cell">
          <span class="song-title">${escapeHtml(s.title)}</span>
        </div>
      </td>
      <td><span class="song-artist">${escapeHtml(s.artist)}</span></td>
      <td><span class="genre-badge ${s.genre.replace(/[&\/]/g, '')}">${s.genre}</span></td>
      <td>
        <div class="popularity-bar">
          <div class="popularity-track">
            <div class="popularity-fill" style="width: ${(s.popularity * 100).toFixed(0)}%"></div>
          </div>
          <span class="popularity-value">${(s.popularity * 100).toFixed(0)}%</span>
        </div>
      </td>
    </tr>
  `).join('');
}

function filterSongs() {
  const q = document.getElementById('songSearch').value.toLowerCase();
  let filtered = allSongs;

  if (currentGenreFilter !== 'All') {
    filtered = filtered.filter(s => s.genre === currentGenreFilter);
  }

  if (q) {
    filtered = filtered.filter(s =>
      s.title.toLowerCase().includes(q) ||
      s.artist.toLowerCase().includes(q)
    );
  }

  renderSongsTable(filtered);
}

function filterByGenre(genre, el) {
  currentGenreFilter = genre;
  document.querySelectorAll('.genre-pill').forEach(p => p.classList.remove('active'));
  el.classList.add('active');
  filterSongs();
}

// ---------------------------------------------------------------------------
// RECOMMENDATIONS
// ---------------------------------------------------------------------------

function selectStrategy(name, el) {
  currentStrategy = name;
  document.querySelectorAll('.strategy-card').forEach(c => c.classList.remove('active'));
  el.classList.add('active');
}

async function getRecommendations() {
  const n = document.getElementById('recCount').value;
  const results = document.getElementById('recResults');

  results.innerHTML = '<div class="loading-state"><div class="spinner"></div><p>Finding songs for you...</p></div>';

  try {
    const res = await api('GET', `/recommendations?user_id=${currentUserId}&strategy=${currentStrategy}&n=${n}`);
    const songs = res.data || [];

    if (songs.length === 0) {
      results.innerHTML = `
        <div class="empty-state" style="grid-column: 1 / -1;">
          <div class="empty-icon">🎵</div>
          <p>No recommendations found. Try creating some playlists first!</p>
        </div>
      `;
      return;
    }

    const cached = res.message?.toLowerCase().includes('cache') ? ' (from cache ⚡)' : '';
    if (cached) showToast('Served from cache — lightning fast!', 'info');

    results.innerHTML = songs.map(s => `
      <div class="rec-song-card">
        <div class="rec-song-cover">🎵</div>
        <div class="rec-song-title" title="${escapeHtml(s.title)}">${escapeHtml(s.title)}</div>
        <div class="rec-song-artist">${escapeHtml(s.artist)}</div>
        <div class="rec-song-genre">
          <span class="genre-badge ${s.genre.replace(/[&\/]/g, '')}">${s.genre}</span>
        </div>
        <div class="popularity-bar" style="justify-content: center; margin-top: 10px;">
          <div class="popularity-track">
            <div class="popularity-fill" style="width: ${(s.popularity * 100).toFixed(0)}%"></div>
          </div>
          <span class="popularity-value">${(s.popularity * 100).toFixed(0)}%</span>
        </div>
      </div>
    `).join('');
  } catch (e) {
    results.innerHTML = '<div class="empty-state"><p>Failed to get recommendations.</p></div>';
  }
}

// ---------------------------------------------------------------------------
// Utilities
// ---------------------------------------------------------------------------

function escapeHtml(str) {
  const div = document.createElement('div');
  div.textContent = str;
  return div.innerHTML;
}

// ---------------------------------------------------------------------------
// Init
// ---------------------------------------------------------------------------

async function init() {
  await loadSongs();
  await loadPlaylists();
}

init();
