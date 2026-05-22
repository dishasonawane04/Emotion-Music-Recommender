// static/js/detect.js

// --- Utility: read csrftoken from cookie (Django standard) ---
function getCookie(name) {
  const cookies = document.cookie ? document.cookie.split(';') : [];
  for (let i = 0; i < cookies.length; i++) {
    const cookie = cookies[i].trim();
    if (cookie.startsWith(name + '=')) {
      return decodeURIComponent(cookie.substring(name.length + 1));
    }
  }
  return null;
}
const csrftoken = getCookie('csrftoken');

// --- DOM elements ---
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const startBtn = document.getElementById('startBtn');
const captureBtn = document.getElementById('captureBtn');
const stopBtn = document.getElementById('stopBtn');
const statusEl = document.getElementById('status');
const emotionResult = document.getElementById('emotionResult');
const tracksList = document.getElementById('tracksList');

let stream = null;

// Start webcam
startBtn.addEventListener('click', async () => {
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
    video.srcObject = stream;
    video.play();
    captureBtn.disabled = false;
    stopBtn.disabled = false;
    startBtn.disabled = true;
    statusEl.textContent = 'Webcam running. Click "Detect Emotion" to capture a frame.';
  } catch (err) {
    console.error('getUserMedia error:', err);
    statusEl.textContent = 'Could not access webcam: ' + err.message;
  }
});

// Stop webcam
stopBtn.addEventListener('click', () => {
  if (stream) {
    const tracks = stream.getTracks();
    tracks.forEach(t => t.stop());
    stream = null;
    video.srcObject = null;
    captureBtn.disabled = true;
    stopBtn.disabled = true;
    startBtn.disabled = false;
    statusEl.textContent = 'Webcam stopped.';
  }
});

// Capture frame and send to backend
captureBtn.addEventListener('click', async () => {
  try {
    if (!stream) {
      statusEl.textContent = 'Webcam not started.';
      return;
    }

    // draw current video frame onto canvas
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    // get base64
    const dataUrl = canvas.toDataURL('image/png');

    // UI feedback
    statusEl.textContent = 'Analyzing...';
    emotionResult.textContent = 'Detecting...';
    tracksList.innerHTML = '';

    // POST to your Django endpoint (must match urls.py)
    const res = await fetch('/api/analyze_emotion/', {

      method: 'POST',
      headers: {
        'X-CSRFToken': csrftoken,
        'Accept': 'application/json',
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
      },
      body: new URLSearchParams({ image: dataUrl })
    });

    if (!res.ok) {
      const txt = await res.text();
      statusEl.textContent = 'Server error: ' + res.status;
      console.error('Server response', res.status, txt);
      emotionResult.textContent = 'Error';
      return;
    }

    const data = await res.json();

    if (data.error) {
      statusEl.textContent = 'Error: ' + (data.details || data.error);
      emotionResult.textContent = '—';
      tracksList.innerHTML = `<div class="text-danger">${data.error}</div>`;
      return;
    }

    // expected response: { emotion: 'happy', songs: [ {name, artist, url, image, preview} ] }
    const emotion = data.emotion || 'neutral';
    const songs = data.songs || [];

    emotionResult.innerHTML = `<strong>${emotion}</strong>`;
    statusEl.textContent = 'Done. Showing recommendations.';

    if (!songs.length) {
      tracksList.innerHTML = '<p class="text-muted">No songs found for this emotion.</p>';
    } else {
      // build track cards
      const frag = document.createDocumentFragment();
      songs.forEach((t) => {
        const div = document.createElement('div');
        div.className = 'mb-2';
        const imgHtml = t.image ? `<img src="${t.image}" style="width:64px;height:64px;object-fit:cover;margin-right:8px;" />` : '';
        const previewBtn = t.preview ? `<button class="btn btn-sm btn-outline-secondary preview-btn" data-preview="${t.preview}">Preview</button>` : '';
        div.innerHTML = `
          <div class="d-flex align-items-center">
            ${imgHtml}
            <div>
              <div><strong>${t.name}</strong></div>
              <div><strong>${t.artists || t.artist || ''}</strong></div>
              <div class="mt-1">
                <a href="${t.url}" target="_blank" class="btn btn-sm btn-primary">Open in Spotify</a>
                ${previewBtn}
              </div>
            </div>
          </div>
        `;
        frag.appendChild(div);
      });
      tracksList.innerHTML = '';
      tracksList.appendChild(frag);

      // attach preview handlers
      document.querySelectorAll('.preview-btn').forEach(btn => {
        btn.addEventListener('click', (ev) => {
          const previewSrc = ev.currentTarget.dataset.preview;
          if (!previewSrc) return;
          // stop previous audio
          if (window.__previewAudio) {
            window.__previewAudio.pause();
          }
          window.__previewAudio = new Audio(previewSrc);
          window.__previewAudio.play();
        });
      });
    }

  } catch (err) {
    console.error('Error during detection', err);
    statusEl.textContent = 'Client error: ' + err.message;
    emotionResult.textContent = 'Error';
  }
});
