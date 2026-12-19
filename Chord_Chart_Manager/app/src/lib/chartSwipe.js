// Desktop browsers have no swipe: the arrow keys move between songs the same way.
export function chartArrowDirection(event) {
  if (event.defaultPrevented || event.repeat || event.altKey || event.ctrlKey
    || event.metaKey || event.shiftKey) return null;
  const direction = { ArrowRight: 'next', ArrowLeft: 'previous' }[event.key];
  if (!direction) return null;
  // Text fields and rows that scroll sideways keep the arrows for themselves.
  if (event.target?.closest?.('input, textarea, select, [contenteditable="true"]')) return null;
  return shouldIgnoreChartRowSwipe(event.target) ? null : direction;
}

export function shouldIgnoreChartRowSwipe(target) {
  const row = target?.closest?.('.chart-line, .paired-literal-scroll');
  return Boolean(row && row.scrollWidth > row.clientWidth + 1);
}
