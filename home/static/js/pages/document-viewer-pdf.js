(function () {
  const status = document.getElementById('pdfStatus');
  const viewer = document.getElementById('viewer');
  if (!window.pdfjsLib) { status.textContent = 'The viewer could not load. Check your internet connection and refresh.'; return; }
  pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
  const raw = atob(document.getElementById('pdfData').textContent.trim());
  const bytes = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
  let pdf, zoom = 1, rendering = false;
  const label = document.getElementById('zoomLabel');

  async function draw() {
    if (rendering) return;
    rendering = true;
    viewer.querySelectorAll('canvas').forEach(c => c.remove());
    const width = Math.min(viewer.clientWidth - 16, 900);
    const ratio = window.devicePixelRatio || 1;
    for (let n = 1; n <= pdf.numPages; n++) {
      const page = await pdf.getPage(n);
      const base = page.getViewport({ scale: 1 });
      const scale = (width / base.width) * zoom;
      const vp = page.getViewport({ scale: scale * ratio });
      const canvas = document.createElement('canvas');
      canvas.className = 'dv-page';
      canvas.width = vp.width; canvas.height = vp.height;
      canvas.style.width = (vp.width / ratio) + 'px';
      canvas.style.height = (vp.height / ratio) + 'px';
      canvas.setAttribute('aria-label', 'Page ' + n + ' of ' + pdf.numPages);
      viewer.appendChild(canvas);
      await page.render({ canvasContext: canvas.getContext('2d'), viewport: vp }).promise;
    }
    label.textContent = Math.round(zoom * 100) + '%';
    rendering = false;
  }
  pdfjsLib.getDocument({ data: bytes }).promise.then(function (doc) {
    pdf = doc;
    status.remove();
    return draw();
  }).catch(function () { status.textContent = 'This PDF could not be opened.'; });
  document.getElementById('zoomIn').addEventListener('click', () => { zoom = Math.min(zoom + 0.25, 3); draw(); });
  document.getElementById('zoomOut').addEventListener('click', () => { zoom = Math.max(zoom - 0.25, 0.5); draw(); });
  let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => pdf && draw(), 250); });
})();
