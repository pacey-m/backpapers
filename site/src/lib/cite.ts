/**
 * Citation helpers for the "Cite" section of a strategy page.
 * Input is meta.paper (see schemas/meta.schema.json). Output is plain text.
 */
import type { Meta } from './data';

type Paper = NonNullable<Meta['paper']>;

/** "Tobias J. Moskowitz" -> { last: "Moskowitz", initials: "T. J." } */
function splitName(full: string): { last: string; initials: string } {
  const parts = full.trim().split(/\s+/);
  const last = parts.pop() ?? full;
  const initials = parts.map((p) => p.replace(/\.$/, '').charAt(0).toUpperCase() + '.').join(' ');
  return { last, initials };
}

function paperLink(p: Paper): string {
  return p.doi ? `https://doi.org/${p.doi}` : p.url;
}

/** APA-like reference: Last, F., & Last, F. (Year). Title. Journal, Vol, pages. link */
export function plainCitation(p: Paper): string {
  const names = p.authors.map((a) => {
    const { last, initials } = splitName(a);
    return initials ? `${last}, ${initials}` : last;
  });
  const authors =
    names.length === 1 ? names[0]
      : names.length === 2 ? `${names[0]}, & ${names[1]}`
        : `${names.slice(0, -1).join(', ')}, & ${names[names.length - 1]}`;
  let source = '';
  if (p.journal) {
    source = ` ${p.journal}`;
    if (p.volume) source += `, ${p.volume}`;
    if (p.pages) source += `, ${p.pages}`;
    source += '.';
  } else {
    source = ' Working paper.';
  }
  return `${authors} (${p.year}). ${p.title}.${source} ${paperLink(p)}`;
}

/** BibTeX entry: @article when a journal is known, else @misc with the URL. */
export function bibtex(p: Paper): string {
  const first = splitName(p.authors[0] ?? 'anon').last.toLowerCase().replace(/[^a-z]/g, '');
  const word = (p.title.split(/\s+/).find((w) => w.length > 3) ?? 'paper').toLowerCase().replace(/[^a-z]/g, '');
  const key = `${first}${p.year}${word}`;
  const fields: [string, string | null | undefined][] = [
    ['author', p.authors.join(' and ')],
    ['title', `{${p.title}}`],
  ];
  if (p.journal) {
    const m = /^(\w+)\((\w+)\)$/.exec(p.volume ?? '');
    fields.push(['journal', p.journal]);
    fields.push(['year', String(p.year)]);
    fields.push(['volume', m ? m[1] : p.volume]);
    if (m) fields.push(['number', m[2]]);
    fields.push(['pages', p.pages?.replace(/-/g, '--')]);
    fields.push(['doi', p.doi]);
  } else {
    fields.push(['year', String(p.year)]);
    fields.push(['howpublished', `\\url{${p.url}}`]);
    if (p.ssrn_id) fields.push(['note', `SSRN working paper ${p.ssrn_id}`]);
  }
  const body = fields
    .filter(([, v]) => v)
    .map(([k, v]) => `  ${k.padEnd(12)} = {${v}}`)
    .join(',\n');
  return `@${p.journal ? 'article' : 'misc'}{${key},\n${body}\n}`;
}
