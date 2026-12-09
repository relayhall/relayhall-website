// A lens is one door into the same hall: the product, its nouns and its honesty lines never change;
// the trade practised inside, the vantage point and the reader's own vocabulary do.
// Every analogy word on a lens page must map to a product noun in the lexicon — if it does not, it is decoration.
export type BeatKind = 'hall' | 'yours' | 'person';

export interface Beat {
  who: string;        // who acts at this beat, in the reader's words
  kind: BeatKind;     // hall = the product, yours = customer machinery, person = a human
  station: string;    // the station or plane involved (analogy · noun)
  text: string;
  state: string;      // the followed item's state after this beat
  chips?: string[];
}

export interface Lens {
  slug: string;
  door: string;           // the door label on the landing page
  doorSub: string;        // one line under the door label
  vantage: string;        // where this reader stands in the hall
  title: string;          // <title>
  description: string;    // meta description — status-qualified, never claims a designed feature as shipped
  eyebrow: string;
  titleHtml: string;      // display heading with one <span class="accent"> — set:html
  lead: string;
  status: string;         // the honesty line under the lead
  image: { src: string; alt: string };
  question: string;       // the opening question this reader actually gets asked
  answer: string;
  problems: { name: string; text: string }[];
  lexicon: { theirs: string; hall: string; noun: string }[];
  stations: { name: string; noun: string; text: string; href: string }[];
  item: { name: string; what: string };
  beats: Beat[];
  seam: { hall: string[]; yours: string[] };
  scale: { shed: string; workshop: string; hall: string };
  honesty: string;
  cta: { title: string; text: string; href: string; label: string };
  related: { href: string; label: string; text: string }[];
}
