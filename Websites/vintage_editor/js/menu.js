const MENU_ORDER = ['File', 'Edit', 'Search', 'View'];

export function createMenubar(container, commands) {
  const groups = new Map();
  let openMenu = null;

  for (const name of MENU_ORDER) {
    const group = document.createElement('div');
    group.className = 'menu-group';

    const trigger = document.createElement('button');
    trigger.type = 'button';
    trigger.className = 'menu-trigger';
    trigger.textContent = name;
    trigger.setAttribute('aria-expanded', 'false');

    const list = document.createElement('div');
    list.className = 'menu-list';
    list.setAttribute('role', 'menu');

    trigger.addEventListener('pointerdown', (e) => e.preventDefault());
    trigger.addEventListener('click', () => {
      const opening = openMenu !== name;
      closeAll();
      if (opening) {
        refreshChecks(list);
        list.classList.add('open');
        trigger.setAttribute('aria-expanded', 'true');
        openMenu = name;
      }
    });

    group.append(trigger, list);
    container.appendChild(group);
    groups.set(name, { trigger, list, items: [] });
  }

  for (const cmd of commands) {
    const group = groups.get(cmd.menu);
    if (!group) {
      continue;
    }
    const item = document.createElement('button');
    item.type = 'button';
    item.className = 'menu-item';
    item.setAttribute('role', 'menuitem');

    const left = document.createElement('span');
    const check = document.createElement('span');
    check.className = 'menu-check';
    const label = document.createElement('span');
    label.textContent = cmd.label;
    left.append(check, label);

    const shortcut = document.createElement('span');
    shortcut.className = 'menu-shortcut';
    shortcut.textContent = cmd.shortcut ?? '';

    item.append(left, shortcut);
    item.addEventListener('pointerdown', (e) => e.preventDefault());
    item.addEventListener('click', () => {
      closeAll();
      cmd.run();
    });

    group.list.appendChild(item);
    group.items.push({ cmd, check });
  }

  function refreshChecks(targetList) {
    for (const { list, items } of groups.values()) {
      if (list !== targetList) {
        continue;
      }
      for (const { cmd, check } of items) {
        check.textContent = cmd.checked ? (cmd.checked() ? '✓' : '') : '';
      }
    }
  }

  function closeAll() {
    openMenu = null;
    for (const { trigger, list } of groups.values()) {
      list.classList.remove('open');
      trigger.setAttribute('aria-expanded', 'false');
    }
  }

  document.addEventListener('pointerdown', (e) => {
    if (openMenu && !container.contains(e.target)) {
      closeAll();
    }
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && openMenu) {
      closeAll();
    }
  });
}
