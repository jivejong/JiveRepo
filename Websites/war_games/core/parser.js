const ARTICLES = ['THE', 'A', 'AN'];

export function parse(text, lexicon) {
  const tokens = text.toUpperCase().split(/\s+/).filter((word) => word && !ARTICLES.includes(word));
  const [verb, objectWords] = matchVerb(tokens, lexicon);
  const split = objectWords.findIndex((word) => lexicon.prepositions.includes(word));
  const directWords = split < 0 ? objectWords : objectWords.slice(0, split);
  const direct = resolveNoun(directWords, lexicon);
  const indirect = split < 0 ? null : resolveNoun(objectWords.slice(split + 1), lexicon);
  const unknownNoun = (directWords.length > 0 && !direct) || (split >= 0 && !indirect);

  let status = 'VALID';
  if (unknownNoun) status = 'UNKNOWN_NOUN';
  if (!verb) status = 'UNKNOWN_VERB';

  return {
    raw_input: text,
    normalized_tokens: tokens,
    verb_id: verb,
    direct_object_id: direct,
    preposition_id: split < 0 ? null : objectWords[split],
    indirect_object_id: indirect,
    resolution_status: status,
  };
}

function matchVerb(tokens, { verbs, directions }) {
  // A bare direction ("N") is GO with that direction as its object.
  if (directions[tokens[0]]) return ['GO', tokens];
  const pair = tokens.slice(0, 2).join(' ');
  if (verbs[pair]) return [verbs[pair], tokens.slice(2)];
  return [verbs[tokens[0]] ?? null, tokens.slice(1)];
}

function resolveNoun(words, { nouns, directions }) {
  const phrase = words.join(' ');
  if (/^\d+$/.test(phrase)) return phrase;
  return nouns[phrase] ?? directions[phrase] ?? null;
}
