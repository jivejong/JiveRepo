import { images, regions } from '../regions.js';
import { place } from '../stage.js';
import { suspects, verdict } from '../content.js';

export function enter(stageEl) {
  const img = document.createElement('img');
  img.className = 'stage-bg';
  img.src = images.verdict;
  img.alt = 'Final Verdict';
  stageEl.appendChild(img);

  const paperRegion = regions.verdict.find((r) => r.id === 'widget.paper');
  const paper = document.createElement('article');
  paper.className = 'verdict-paper';
  paper.dataset.region = 'widget.paper';
  if (paperRegion) place(paper, paperRegion);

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
