import { findRegion } from '../regions.js';
import { createBackground, place } from '../stage.js';
import { suspects, verdict } from '../content.js';

export function enter(stageEl) {
  stageEl.appendChild(createBackground('verdict', 'Final Verdict'));

  const paper = document.createElement('article');
  paper.className = 'verdict-paper';
  place(paper, findRegion('verdict', 'widget.paper'));

  const heading = document.createElement('h1');
  heading.className = 'verdict-heading';
  heading.textContent = verdict.heading;

  const list = document.createElement('ol');
  list.className = 'verdict-list';
  for (const suspect of suspects) {
    const li = document.createElement('li');
    li.textContent = `Suspect 0${suspect.n} · ${suspect.alias}: ${suspect.identity}`;
    list.appendChild(li);
  }

  const victim = document.createElement('p');
  victim.className = 'verdict-victim';
  victim.textContent = verdict.victimLine;

  paper.append(heading, list, victim);
  stageEl.appendChild(paper);
}

export function leave() {}
