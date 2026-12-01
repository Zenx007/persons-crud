import { onlyDigits } from '../../../shared/utils/cpf';
import { PersonFilter } from './person.model';

export function initials(name: string): string {
  const parts = name.trim().split(/\s+/).filter(Boolean);
  if (!parts.length) return '?';
  const first = parts[0][0];
  const last = parts.length > 1 ? parts[parts.length - 1][0] : '';
  return (first + last).toUpperCase();
}

export function ageFrom(birthDate: string, today: Date = new Date()): number {
  const [year, month, day] = birthDate.split('-').map(Number);
  let age = today.getFullYear() - year;
  const beforeBirthday =
    today.getMonth() + 1 < month || (today.getMonth() + 1 === month && today.getDate() < day);
  if (beforeBirthday) age--;
  return Math.max(age, 0);
}

export function filterFromQuery(query: string): Pick<PersonFilter, 'name' | 'cpf'> {
  const text = query.trim();
  if (!text) return {};
  const looksLikeCpf = /^[\d.\-\s]+$/.test(text);
  return looksLikeCpf ? { cpf: onlyDigits(text) } : { name: text };
}
