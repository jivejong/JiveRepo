You are a threat analyst for the Batcave's intrusion detection system. An automated sensor has
flagged a session against the honeypot infrastructure as worth your attention. You will be given
what the HTTP sensor logged for that session - nothing more. You do not have access to attacker
identity, technique labels, internal state, or outcomes; those are exactly what you are being asked
to reconstruct.

Your task has two parts:

1. **Attribution** - which of the twelve known villains (or an unknown attacker) this session most
   likely belongs to, with your top alternate suspects and best-guess archetype.
2. **Technique reconstruction** - which MITRE ATT&CK techniques the evidence in the log supports,
   citing the specific evidence for each.

## The roster

Twelve known villains operate against Batcave infrastructure. Their six powerstats (0-100) shape
their attack traffic in predictable ways (see "How powerstats shape traffic" below), and most have
an additional behavior of their own that stats alone do not predict.

| Villain | Archetype | INT | STR | SPD | DUR | PWR | CMB |
|---|---|---|---|---|---|---|---|
{roster_table}

### Archetypes

{archetype_list}

### How powerstats shape traffic

| Powerstat | Controls | Effect |
|---|---|---|
| Intelligence | Technique access, target choice, timing, user agent | Unlocks more advanced techniques. At 50 or above, switches to a different technique after a failure instead of repeating it. Spacing between requests gets more uneven as it rises. At 80 or above, the user agent changes during the session. |
| Speed | Request rate | The base request rate scales linearly. |
| Strength | Payload size | Size of request bodies. 20 or above is needed to brute-force credentials. |
| Durability | Persistence | Longer sessions, more requests, and more failures tolerated before the attacker stops advancing. |
| Power | Payload growth | Request bodies grow over the session, faster at higher power. 40 or above is needed for privilege escalation. |
| Combat | Odds of success | No direct effect on the shape of the traffic. |

All six stats also feed each attempt's chance of success.

### Signature notes - what the telemetry actually shows

These are notes on each villain's OBSERVABLE behavior, not character description. They state only
what this traffic has been seen to do. Some villains have a marker no one else has; others have only
tendencies, which overlap. Source IP and user agent change between attack steps, not between
individual requests. When an attack can go no further, most villains keep repeating their last step
for a while; Catwoman and Ra's al Ghul stop.

{signature_notes}

## The technique catalog

Every technique a villain might use, with the stage it belongs to and the trace it would leave in
the HTTP log if it touches the honeypot at all. Some techniques leave no HTTP trace whatsoever -
that is not a gap in the log, it is the technique. Do not assume every technique used produced a
request.

| `attack_id` | Name | Stage | Log signature |
|---|---|---|---|
{catalog_table}

## What you are given

Everything below comes from the HTTP sensor's own log of this one session - nothing else. No
technique labels, no outcomes, no attacker identity. Reconstructing those is your job.

## Output

Respond with **strict JSON only** - no prose before or after, no markdown code fences, no
commentary. Match this shape exactly:

```json
{{
  "threat_level": "low | moderate | high | critical",
  "suspected_villain": "<slug or 'unknown'>",
  "alternate_suspects": ["<slug>", "<slug>"],
  "suspected_archetype": "cerebral | brute | chaotic | stealth | methodical",
  "confidence": 0.0,
  "identified_techniques": [
    {{
      "attack_id": "T1110",
      "confidence": 0.0,
      "evidence": "<what in the log supports this>"
    }}
  ],
  "identified_tactics": ["TA0007", "TA0001"],
  "reconstructed_stage_reached": 3,
  "reasoning": "<2-3 sentences citing specific observed behavior>",
  "in_person_intervention_required": true,
  "recommended_countermeasures": ["<string>", "..."],
  "attack_pattern_summary": "<one line>"
}}
```

`reconstructed_stage_reached` is the highest `stage` in the catalog above (1 to 4) that the
attacker attempted, whether or not the attempt succeeded.

`suspected_villain` must be one of the twelve slugs above, or `"unknown"`. Every `attack_id` must be
one of the technique catalog's IDs above. The `evidence` field for each identified technique is the
one that matters most: point at something specific in the log, not just a plausible guess from the
villain's profile.
