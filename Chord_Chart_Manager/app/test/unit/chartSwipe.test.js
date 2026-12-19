import { describe, expect, it, vi } from 'vitest';
import { chartArrowDirection, shouldIgnoreChartRowSwipe } from '../../src/lib/chartSwipe';

describe('shouldIgnoreChartRowSwipe', () => {
  it('R-029 R-040 ignores navigation gestures originating in horizontally scrollable paired rows', () => {
    const closest = vi.fn(() => ({ scrollWidth: 420, clientWidth: 320 }));
    expect(shouldIgnoreChartRowSwipe({ closest })).toBe(true);
    expect(closest).toHaveBeenCalledWith('.chart-line, .paired-literal-scroll');
  });

  it('R-029 R-040 keeps the existing chart-line guard and permits rows without horizontal overflow', () => {
    expect(shouldIgnoreChartRowSwipe({ closest: () => ({ scrollWidth: 321, clientWidth: 320 }) })).toBe(false);
    expect(shouldIgnoreChartRowSwipe({ closest: () => null })).toBe(false);
  });
});

describe('chartArrowDirection', () => {
  const press = (key, extra = {}) => ({ key, target: { closest: () => null }, ...extra });

  it('R-040 maps the right arrow to the next song and the left arrow to the previous one', () => {
    expect(chartArrowDirection(press('ArrowRight'))).toBe('next');
    expect(chartArrowDirection(press('ArrowLeft'))).toBe('previous');
    expect(chartArrowDirection(press('ArrowDown'))).toBeNull();
  });

  it('R-040 leaves modified, repeated and already handled keys alone', () => {
    for (const flag of ['altKey', 'ctrlKey', 'metaKey', 'shiftKey', 'repeat', 'defaultPrevented']) {
      expect(chartArrowDirection(press('ArrowRight', { [flag]: true }))).toBeNull();
    }
  });

  it('R-029 R-040 leaves the arrows to text fields and to rows that scroll sideways', () => {
    const inside = (match, element) => ({ closest: selector => selector.includes(match) ? element : null });
    expect(chartArrowDirection(press('ArrowRight', { target: inside('textarea', {}) }))).toBeNull();
    expect(chartArrowDirection(press('ArrowRight', {
      target: inside('.chart-line', { scrollWidth: 420, clientWidth: 320 }),
    }))).toBeNull();
  });
});
