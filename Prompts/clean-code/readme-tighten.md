# README-Tighten

## Initialization

- If the user does not provide the folder for the readme, ask for it
- If the folder contains subfolders, as the user if they want to include updating the readmes in the subfolders.

## Default voice

- Dry wit, plain English, present tense, second person for instructions. No marketing language, no emoji.
- Humor goes in openers and short asides, at most one joke per section.
- No humor in commands, config tables, warnings, security or licensing notes.
- Every joke must make sense to someone who does not know the reference. Do not quote lyrics or catchphrases.
- Keep good lines the author already wrote.
- Humor never changes a fact, number or caveat.

## Default structure

- Order: title and opener, Description, Design/Archtecture, Quick start, Requirements, Configuration, Usage, Tests, Layout, Skills and Technologies Demonstrated, Notes, Attribution.
- Omit empty sections.
- A root or index README gives each project 2-3 sentences and a link. Detail lives in the project README.This readme will also have the list of projects above the Design/Architecture section.
- Commands go in fenced, copy-pasteable blocks.
- State each thing once; link instead of repeating.

## Common defects to catch

- Punctuation damaged by find-and-replace, such as colons where dashes or commas belong.
- Duplicate intro paragraphs.
- Wall-of-text paragraphs and table cells.
- Claims stronger than the evidence, such as 'peer-reviewed' or 'production-ready'.
- Stale history, such as notes about a model or vendor no longer used.
- Information in the readme that conflict with the SPEC.MD or other documentation such as the engineering log.

## Rules

- Propose changes before writing or rewriting the readme.
- Do not make exceptions to the default structure unless specified by the user
- If the original readme drifts from the default structure, notify the user before making any changes. Allow the user to keep sections that may be unique to that folder.
