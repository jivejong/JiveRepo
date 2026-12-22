// Reads the parts and paragraphs of a .docx, for the export tests.
const { inflateRawSync } = require('node:zlib');

// A .docx is a zip file. Walk its central directory to read one part.
function part(docx, name) {
  let at = docx.readUInt32LE(docx.lastIndexOf(Buffer.from('PK\x05\x06')) + 16);
  while (docx.readUInt32LE(at) === 0x02014b50) {
    const [method, packed] = [docx.readUInt16LE(at + 10), docx.readUInt32LE(at + 20)];
    const [nameLength, extraLength, commentLength] = [28, 30, 32].map(o => docx.readUInt16LE(at + o));
    const local = docx.readUInt32LE(at + 42);
    if (docx.toString('utf8', at + 46, at + 46 + nameLength) === name) {
      const start = local + 30 + docx.readUInt16LE(local + 26) + docx.readUInt16LE(local + 28);
      const bytes = docx.subarray(start, start + packed);
      return (method === 8 ? inflateRawSync(bytes) : bytes).toString('utf8');
    }
    at += 46 + nameLength + extraLength + commentLength;
  }
  throw new Error(`no part ${name}`);
}

const unescape = text => text.replace(/&(lt|gt|quot|apos|amp);/g,
  (_, entity) => ({ lt: '<', gt: '>', quot: '"', apos: "'", amp: '&' })[entity]);

// [{ style, text, sizes, markSize, newPage, bold }] for every paragraph; sizes are
// the distinct explicit sizes of its runs and mark, markSize the size of the
// paragraph mark (what an empty line is as tall as), newPage is true when the
// paragraph starts a page, bold lists the text of the bold runs.
function read(docx) {
  const xml = part(docx, 'word/document.xml');
  return [...xml.matchAll(/<w:p(?: [^>]*)?(?:\/>|>(.*?)<\/w:p>)/gs)].map(([, body = '']) => ({
    style: body.match(/<w:pStyle w:val="([^"]+)"/)?.[1],
    text: unescape([...body.matchAll(/<w:t(?: [^>]*)?>([^<]*)<\/w:t>|<w:tab\/>/g)]
      .map(match => match[1] ?? '\t').join('')),
    sizes: [...new Set([...body.matchAll(/<w:sz w:val="(\d+)"/g)].map(match => Number(match[1])))],
    markSize: Number(body.match(/<w:pPr>(?:(?!<\/w:pPr>).)*?<w:rPr>(?:(?!<\/w:rPr>).)*?<w:sz w:val="(\d+)"/s)?.[1]) || undefined,
    newPage: /<w:pageBreakBefore\/>/.test(body),
    bold: [...body.matchAll(/<w:r>(?:(?!<\/w:r>).)*?<w:b\/>(?:(?!<\/w:r>).)*?<w:t(?: [^>]*)?>([^<]*)<\/w:t>/gs)]
      .map(match => unescape(match[1])),
  }));
}

module.exports = { part, read };
