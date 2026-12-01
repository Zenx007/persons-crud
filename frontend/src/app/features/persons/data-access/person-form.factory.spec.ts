import { TestBed } from '@angular/core/testing';

import { createPersonForm } from './person-form.factory';

describe('createPersonForm limits', () => {
  const build = () => TestBed.runInInjectionContext(() => createPersonForm());

  it('rejects birth dates before 1900 and accepts 01/01/1900', () => {
    const form = build();
    form.controls.birthDate.setValue('1899-12-31');
    expect(form.controls.birthDate.hasError('birthDateMin')).toBeTrue();

    form.controls.birthDate.setValue('1900-01-01');
    expect(form.controls.birthDate.valid).toBeTrue();
  });

  it('accepts heights from 0,50 m to 2,20 m only', () => {
    const form = build();
    for (const [value, valid] of [[0.49, false], [0.5, true], [2.2, true], [2.21, false]] as const) {
      form.controls.height.setValue(value);
      expect(form.controls.height.valid).withContext(String(value)).toBe(valid);
    }
  });

  it('accepts weights from 2,5 kg to 300 kg only', () => {
    const form = build();
    for (const [value, valid] of [[2.4, false], [2.5, true], [300, true], [300.1, false]] as const) {
      form.controls.weight.setValue(value);
      expect(form.controls.weight.valid).withContext(String(value)).toBe(valid);
    }
  });

  it('requires at least 3 letters in the name', () => {
    const form = build();
    for (const [value, valid] of [['Jo', false], ['A B', false], ['J. 12', false], ['Ana', true], ['João', true]] as const) {
      form.controls.name.setValue(value);
      expect(form.controls.name.hasError('nameLetters')).withContext(value).toBe(!valid);
    }
  });
});
