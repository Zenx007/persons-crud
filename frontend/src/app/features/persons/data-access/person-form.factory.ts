import { inject } from '@angular/core';
import {
  AbstractControl,
  FormControl,
  FormGroup,
  NonNullableFormBuilder,
  ValidationErrors,
  Validators,
} from '@angular/forms';

import { cpfValidator } from '../../../shared/validators/cpf.validator';
import { formatCpf, onlyDigits } from '../../../shared/utils/cpf';
import { Person, PersonPayload, Sex } from './person.model';

export type PersonFormGroup = FormGroup<{
  name: FormControl<string>;
  birthDate: FormControl<string>;
  cpf: FormControl<string>;
  sex: FormControl<Sex | ''>;
  height: FormControl<number | null>;
  weight: FormControl<number | null>;
}>;

export const PERSON_LIMITS = {
  minNameLetters: 3,
  minBirthDate: '1900-01-01',
  minHeight: 0.5,
  maxHeight: 2.2,
  minWeight: 2.5,
  maxWeight: 300,
} as const;

export function countLetters(text: string | null | undefined): number {
  return (text ?? '').match(/\p{L}/gu)?.length ?? 0;
}

function nameLetters(control: AbstractControl<string>): ValidationErrors | null {
  const value = control.value;
  if (!value?.trim()) return null;
  return countLetters(value) < PERSON_LIMITS.minNameLetters ? { nameLetters: true } : null;
}

function birthDateRange(control: AbstractControl<string>): ValidationErrors | null {
  const value = control.value;
  if (!value) return null;
  if (value < PERSON_LIMITS.minBirthDate) return { birthDateMin: true };
  if (value > new Date().toISOString().slice(0, 10)) return { birthDateFuture: true };
  return null;
}

export const API_FIELD_TO_CONTROL: Record<string, keyof PersonFormGroup['controls']> = {
  name: 'name',
  birth_date: 'birthDate',
  cpf: 'cpf',
  sex: 'sex',
  height: 'height',
  weight: 'weight',
};

export function createPersonForm(): PersonFormGroup {
  const fb = inject(NonNullableFormBuilder);
  return fb.group({
    name: fb.control('', [Validators.required, Validators.maxLength(150), nameLetters]),
    birthDate: fb.control('', [Validators.required, birthDateRange]),
    cpf: fb.control('', [Validators.required, cpfValidator()]),
    sex: fb.control<Sex | ''>('', Validators.required),
    height: new FormControl<number | null>(null, [
      Validators.required,
      Validators.min(PERSON_LIMITS.minHeight),
      Validators.max(PERSON_LIMITS.maxHeight),
    ]),
    weight: new FormControl<number | null>(null, [
      Validators.required,
      Validators.min(PERSON_LIMITS.minWeight),
      Validators.max(PERSON_LIMITS.maxWeight),
    ]),
  });
}

export function toPayload(form: PersonFormGroup): PersonPayload {
  const v = form.getRawValue();
  return {
    name: v.name.trim(),
    birth_date: v.birthDate,
    cpf: onlyDigits(v.cpf),
    sex: v.sex as Sex,
    height: Number(v.height),
    weight: Number(v.weight),
  };
}

export function toFormValue(person: Person): PersonFormGroup['value'] {
  return {
    name: person.name,
    birthDate: person.birth_date,
    cpf: formatCpf(person.cpf),
    sex: person.sex,
    height: person.height,
    weight: person.weight,
  };
}
