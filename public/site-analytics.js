/* First-party Umami events. No search text, financial inputs or visitor IDs. */
(() => {
  'use strict';
  const allowedHost = /^(www\.)?relayhall\.com$/.test(location.hostname);
  const disabled = () => {
    if (!allowedHost || ['1', 'yes'].includes(String(navigator.doNotTrack || window.doNotTrack))) return true;
    try { return !!localStorage.getItem('umami.disabled'); } catch { return false; }
  };
  const utmKeys = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'];
  const campaign = {};
  const params = new URLSearchParams(location.search);
  for (const key of utmKeys) if (params.has(key)) campaign[key] = params.get(key).slice(0, 100);
  const cleanURL = (value, keepCampaign = false) => {
    try {
      const url = new URL(value, location.origin);
      const query = new URLSearchParams();
      if (keepCampaign) for (const key of utmKeys) if (url.searchParams.has(key)) query.set(key, url.searchParams.get(key).slice(0, 100));
      url.search = query.toString(); url.hash = '';
      return value.startsWith('/') ? url.pathname + url.search : url.href;
    } catch { return ''; }
  };
  window.relayUmamiBeforeSend = (_type, payload) => ({...payload,
    url: cleanURL(payload.url || location.href, true),
    referrer: payload.referrer ? cleanURL(payload.referrer) : payload.referrer,
  });
  const queue = window.relayAnalyticsQueue || [];
  window.relayAnalyticsQueue = queue;
  const section = () => document.querySelector('.atlas-report .tab.active')?.id || 'page';
  const flush = () => {
    if (disabled()) { queue.length = 0; return; }
    if (!window.umami?.track) return;
    while (queue.length) {
      const item = queue.shift();
      try { Promise.resolve(window.umami.track(item.name, item.data)).catch(() => {}); } catch { /* Analytics must never interrupt a task. */ }
    }
  };
  window.relayTrack = (name, data = {}) => {
    if (disabled()) return;
    if (queue.length < 60) queue.push({name, data: {page: location.pathname, ...campaign, ...data}});
    flush();
  };
  // Early Atlas events are emitted before deferred scripts execute.
  for (const item of queue) item.data = {page: location.pathname, ...campaign, ...item.data};
  flush();
  let retries = 0;
  const ready = setInterval(() => { flush(); if (window.umami?.track || ++retries >= 40) clearInterval(ready); }, 250);
  const atlas = document.querySelector('.atlas-report');
  if (atlas) window.relayTrack('atlas_open', {section: section(), entry: location.hash.slice(1).split('/')[0] || 'overview'});
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href]');
    if (!link || link.hasAttribute('data-umami-event')) return;
    let url; try { url = new URL(link.href); } catch { return; }
    if (!['http:', 'https:'].includes(url.protocol)) return;
    const place = link.closest('header.site-header') ? 'header' : link.closest('footer') ? 'footer' : link.closest('.atlas-feature') ? 'atlas_feature' : link.closest('.atlas-report') ? 'atlas' : 'content';
    if (atlas && place === 'atlas') {
      const route = url.hash.slice(1);
      if (url.origin === location.origin && /^(models|profile)\//.test(route)) {
        window.relayTrack('atlas_cross_link', {section: section(), target: route.split('/')[0], id: route.split('/')[1]});
      } else if (url.origin !== location.origin) {
        const source = link.closest('.refs, .source, .printrefs');
        window.relayTrack(source ? 'atlas_source_click' : 'atlas_outbound_click', {section: section(), host: url.hostname, path: url.pathname});
      } else if (url.pathname !== location.pathname) {
        window.relayTrack('atlas_site_click', {section: section(), destination: url.pathname, anchor: route});
      }
    } else if (url.pathname.startsWith('/reports/harness-atlas')) {
      window.relayTrack('atlas_entry_click', {place, target: url.hash.slice(1) || 'overview'});
    } else if (place === 'header' || place === 'footer') {
      window.relayTrack('site_navigation', {place, destination: url.hostname === location.hostname ? url.pathname : url.hostname});
    }
  }, true);
  const timers = new Map();
  const controls = new Set(['search', 'region', 'category', 'platform', 'licenseFilter', 'profileSearch', 'compareScope', 'compareGroup', 'compareSearch', 'benchmark', 'modelProvider', 'modelFocus', 'sourceSearch']);
  const filterEvent = target => {
    if (!controls.has(target.id)) return;
    const query = target.tagName === 'INPUT';
    const data = {section: section(), control: target.id};
    if (query) {
      data.has_query = !!target.value.trim();
      data.query_length = target.value.length;
      data.results = target.id === 'search' ? document.querySelectorAll('#catalogue article').length : target.id === 'profileSearch' ? document.querySelectorAll('#profileList button').length : target.id === 'sourceSearch' ? document.querySelectorAll('#sources .source').length : document.querySelectorAll('#matrix tbody tr:not(.matrix-group)').length;
    } else data.value = target.value || 'all';
    window.relayTrack(query ? 'atlas_search' : 'atlas_filter', data);
  };
  document.addEventListener('change', event => { if (event.target.tagName === 'SELECT') filterEvent(event.target); });
  document.addEventListener('input', event => {
    if (event.target.tagName !== 'INPUT' || !controls.has(event.target.id)) return;
    clearTimeout(timers.get(event.target.id));
    timers.set(event.target.id, setTimeout(() => filterEvent(event.target), 800));
  });
  const reached = new Set();
  let scrollTimer;
  const depth = () => {
    if (document.visibilityState !== 'visible') return;
    const active = atlas ? document.querySelector('.atlas-report .tab.active') : document.querySelector('main');
    if (!active) return;
    const rect = active.getBoundingClientRect();
    if (rect.top >= innerHeight || rect.bottom <= 0) return;
    const percent = Math.min(100, Math.max(0, (innerHeight - rect.top) / Math.max(rect.height, 1) * 100));
    for (const threshold of [25, 50, 75, 100]) {
      const key = section() + ':' + threshold;
      if (percent >= threshold && !reached.has(key)) {
        reached.add(key); window.relayTrack(atlas ? 'atlas_scroll_depth' : 'site_scroll_depth', {section: section(), percent: threshold});
      }
    }
  };
  window.addEventListener('scroll', () => { clearTimeout(scrollTimer); scrollTimer = setTimeout(depth, 300); }, {passive: true});
  const feature = document.querySelector('.atlas-feature');
  if (feature && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.isIntersecting)) { window.relayTrack('atlas_promotion_view', {place: feature.dataset.context}); observer.disconnect(); }
    }, {threshold: 0.25}); observer.observe(feature);
  }

  // Films (FilmPlayer.astro): what was watched, how far, which chapters, and how long. Positions are whole seconds.
  for (const video of document.querySelectorAll('video[data-track-video]')) {
    const name = video.dataset.trackVideo;
    const fig = video.closest('figure.film');
    const marks = fig ? [...fig.querySelectorAll('[data-seek]')].map(b => ({at: Number(b.dataset.seek), n: Number(b.dataset.chapter), title: b.dataset.chapterTitle})) : [];
    const watched = new Set(); const percents = new Set(); const chapters = new Set();
    let started = false, last = 0, reported = 0, seekFrom = null;
    const at = () => Math.round(video.currentTime || 0);
    const lang = () => video.dataset.narration || 'en';   // narration language (FilmPlayer switches it)
    const pct = () => video.duration ? Math.round(watched.size / video.duration * 100) : 0;
    if ('IntersectionObserver' in window) {
      const seen = new IntersectionObserver(entries => { if (entries.some(e => e.isIntersecting)) { window.relayTrack('video_view', {video: name}); seen.disconnect(); } }, {threshold: 0.5});
      seen.observe(video);
    }
    video.addEventListener('play', () => {
      window.relayTrack(started ? 'video_resume' : 'video_start', {video: name, at: at(), narration: lang()});
      started = true;
    });
    video.addEventListener('pause', () => { if (!video.ended) window.relayTrack('video_pause', {video: name, at: at(), watched_seconds: watched.size}); });
    video.addEventListener('ended', () => window.relayTrack('video_complete', {video: name, watched_seconds: watched.size, percent_watched: pct(), narration: lang()}));
    // The browser fires timeupdate at the new position before 'seeked', so the start point is taken on 'seeking'.
    video.addEventListener('seeking', () => { if (seekFrom === null) seekFrom = last; });
    video.addEventListener('seeked', () => {
      if (seekFrom !== null && Math.abs(video.currentTime - seekFrom) > 3) window.relayTrack('video_seek', {video: name, from: Math.round(seekFrom), to: at()});
      seekFrom = null; last = video.currentTime;
    });
    video.addEventListener('timeupdate', () => {
      if (video.paused || video.seeking) return;
      const prev = last, now = video.currentTime; last = now;
      watched.add(Math.floor(now));
      // Milestones count only when playback crosses them, not when a seek jumps over them.
      if (video.duration && now - prev >= 0 && now - prev < 3) for (const p of [10, 25, 50, 75, 90]) {
        const mark = video.duration * p / 100;
        if (prev < mark && now >= mark && !percents.has(p)) { percents.add(p); window.relayTrack('video_progress', {video: name, percent: p, narration: lang()}); }
      }
      let cur = null; for (const m of marks) if (video.currentTime + 0.1 >= m.at) cur = m;
      if (cur && !chapters.has(cur.n)) { chapters.add(cur.n); window.relayTrack('video_chapter_reached', {video: name, chapter: cur.n, title: cur.title}); }
    });
    video.addEventListener('fullscreenchange', () => window.relayTrack('video_fullscreen', {video: name, on: document.fullscreenElement === video}));
    if (video.textTracks) video.textTracks.addEventListener('change', () => {
      const on = [...video.textTracks].some(t => t.kind === 'captions' && t.mode === 'showing');
      window.relayTrack('video_captions', {video: name, on});
    });
    // Total watch time, sent when the page is hidden or left (only when it grew since the last report).
    const flushWatch = () => {
      if (!started || watched.size <= reported) return;
      reported = watched.size;
      window.relayTrack('video_watch_time', {video: name, watched_seconds: watched.size, percent_watched: pct(), furthest: Math.max(...watched), chapters_reached: chapters.size, narration: lang()});
    };
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') flushWatch(); });
    window.addEventListener('pagehide', flushWatch);
  }
  let visibleSeconds = 0;
  const engaged = setInterval(() => {
    if (document.visibilityState !== 'visible') return;
    visibleSeconds += 5;
    if ([30, 90].includes(visibleSeconds)) window.relayTrack(atlas ? 'atlas_engaged' : 'site_engaged', {section: section(), seconds: visibleSeconds});
    if (visibleSeconds >= 90) clearInterval(engaged);
  }, 5000);
})();
