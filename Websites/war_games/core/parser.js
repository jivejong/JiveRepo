import { lexicon } from './world.js';

const ARTICLES = ['THE', 'A', 'AN'];

export function parse(text) {
  const tokens = text.toUpperCase().split(/\s+/).filter((word) => word && !ARTICLES.includes(word));
  const [verb, objectWords] = matchVerb(tokens);
  const split = objectWords.findIndex((word) => lexicon.prepositions.includes(word));
  const directWords = split < 0 ? objectWords : objectWords.slice(0, split);
  const direct = resolveNoun(directWords);
  const indirect = split < 0 ? null : resolveNoun(objectWords.slice(split + 1));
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

function matchVerb(tokens) {
  // A bare direction ("N") is GO with that direction as its object.
  if (lexicon.directions[tokens[0]]) return ['GO', tokens];
  const pair = tokens.slice(0, 2).join(' ');
  if (lexicon.verbs[pair]) return [lexicon.verbs[pair], tokens.slice(2)];
  return [lexicon.verbs[tokens[0]] ?? null, tokens.slice(1)];
}

function resolveNoun(words) {
  const phrase = words.join(' ');
  if (/^\d+$/.test(phrase)) return phrase;
  return lexicon.nouns[phrase] ?? lexicon.directions[phrase] ?? null;
}
