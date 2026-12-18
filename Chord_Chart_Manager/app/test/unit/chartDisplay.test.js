import { describe, expect, it } from 'vitest';
import {
  CHART_SIZES, CHART_SIZE_STORAGE_KEY, chartScale, chartSizeLabel, readChartSize,
  stepChartSize, writeChartSize,
} from '../../src/lib/chartDisplay.js';

function memoryStorage(initial = {}) {
  const data = { ...initial };
  return {
    getItem: key => (key in data ? data[key] : null),
    setItem: (key, value) => { data[key] = String(value); },
    data,
  };
}

describe('chart text size', () => {
  it('R-045 offers five sizes from 0.85x to 1.15x in 7.5% steps', () => {
    expect(CHART_SIZES.map(item => item.scale)).toEqual([0.85, 0.925, 1, 1.075, 1.15]);
    expect(chartScale('0')).toBe(1);
    expect(chartScale('not a size')).toBe(1);
  });

  it('R-045 steps one size smaller or larger and stops at the ends', () => {
    expect(stepChartSize('0', -1)).toBe('-1');
    expect(stepChartSize('0', 1)).toBe('1');
    expect(stepChartSize('-1', -1)).toBe('-2');
    expect(stepChartSize('-2', -1)).toBe('-2');
    expect(stepChartSize('1', 1)).toBe('2');
    expect(stepChartSize('2', 1)).toBe('2');
  });

  it('R-045 steps from the default when the stored value is not a size', () => {
    expect(stepChartSize('banana', -1)).toBe('-1');
    expect(stepChartSize(undefined, 1)).toBe('1');
    expect(chartSizeLabel('banana')).toBe('Default');
    expect(chartSizeLabel('-2')).toBe('-2 Smallest');
  });

  it('R-045 persists the chosen size per device and ignores an unknown value', () => {
    const storage = memoryStorage();
    expect(readChartSize(storage)).toBe('0');
    expect(writeChartSize('-1', storage)).toBe(true);
    expect(storage.data[CHART_SIZE_STORAGE_KEY]).toBe('-1');
    expect(readChartSize(storage)).toBe('-1');
    expect(writeChartSize('9', storage)).toBe(false);
    expect(readChartSize(storage)).toBe('-1');
  });

  it('R-045 falls back to the default when storage is unavailable', () => {
    expect(readChartSize(null)).toBe('0');
    expect(writeChartSize('1', null)).toBe(false);
  });
});
