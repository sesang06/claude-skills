import Reveal from 'reveal.js';
import Markdown from 'reveal.js/plugin/markdown';
import Highlight from 'reveal.js/plugin/highlight';
import Notes from 'reveal.js/plugin/notes';
import Zoom from 'reveal.js/plugin/zoom';
import Search from 'reveal.js/plugin/search';

import 'reveal.js/reset.css';
import 'reveal.js/reveal.css';
import 'reveal.js/theme/white.css';
import 'reveal.js/plugin/highlight/monokai.css';
import './fonts.css';
import './style.css';

const deck = new Reveal({
  hash: true,
  width: 1920,
  height: 1080,
  margin: 0.04,
  center: false,
  transition: 'slide',
  slideNumber: 'c/t',
  plugins: [Markdown, Highlight, Notes, Zoom, Search],
});

deck.initialize();
