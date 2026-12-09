// The films on /product/ and the home page (media in /public/video; MP4s deployed by deploy/deploy-media.sh).
// Chapters are generated with the film (VideoStudio tools/pub/webkit.py): keep them in step with the MP4 version.
export const walkthrough = {
  src: '/video/relayhall-walkthrough-v1.mp4', poster: '/video/relayhall-walkthrough-v1.webp',
  captions: '/video/relayhall-walkthrough-v1-captions.vtt', chapterTrack: '/video/relayhall-walkthrough-v1-chapters.vtt',
  duration: 982.7,
  // Narration languages: the same picture with another voice-over (VideoStudio lang-track.py + mux-tracks.py
  // --singles). English is the original and the default; the others are machine-translated and synthesised.
  narrations: [
    { code: 'en', label: 'English', src: '/video/relayhall-walkthrough-v1.mp4' },
    { code: 'de', label: 'Deutsch', src: '/video/relayhall-walkthrough-v1-de.mp4' },
    { code: 'es', label: 'Español', src: '/video/relayhall-walkthrough-v1-es.mp4' },
    { code: 'it', label: 'Italiano', src: '/video/relayhall-walkthrough-v1-it.mp4' },
    { code: 'pl', label: 'Polski', src: '/video/relayhall-walkthrough-v1-pl-r2.mp4' },
  ],
  chapters: [
    { title: "Why RelayHall", start: 0.0 },
    { title: "The map: every part, and how it connects", start: 45.2 },
    { title: "1 · Up and running", start: 200.93 },
    { title: "2 · Who you are: identity, groups and grants", start: 316.73 },
    { title: "3 · Use case A: failed autopatching", start: 401.53 },
    { title: "4 · Use case B: a vulnerability question", start: 549.43 },
    { title: "5 · Use case C: a correlated change", start: 608.4 },
    { title: "6 · The fix, from code to a verified change", start: 704.57 },
    { title: "7 · On the record, and a safe way to start", start: 804.47 },
    { title: "8 · Built to grow", start: 880.43 },
  ],
};
export const mapFilm = {
  src: '/video/relayhall-map-v1.mp4', poster: '/video/relayhall-map-v1.webp', captions: '/video/relayhall-map-v1-captions.vtt',
};
// The v1.0.0-beta.102 overview on its news post (E519). English captions are burned into the picture, so it has no
// caption track. Chapters from the film's chapter list (VideoStudio release-102, v3).
export const beta102Overview = {
  src: '/video/relayhall-beta102-overview-v3.mp4', poster: '/video/relayhall-beta102-overview-v3.webp',
  duration: 284.5,
  chapters: [
    { title: 'A first install that works end to end', start: 0 },
    { title: 'Groups: ownership and lenses', start: 51 },
    { title: 'Change requests', start: 85 },
    { title: 'One-line harness connections', start: 132 },
    { title: 'The Action Center', start: 168 },
    { title: 'Knowledge search', start: 193 },
    { title: 'The plugin host', start: 216 },
    { title: 'MCP and the CLI', start: 241 },
  ],
};
