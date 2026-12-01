import { ageFrom, filterFromQuery, initials } from './person-display';

describe('person display helpers', () => {
  it('builds initials from the first and last names', () => {
    expect(initials('Ana Maria Souza')).toBe('AS');
    expect(initials('joão')).toBe('J');
  });

  it('computes the age considering whether the birthday already happened', () => {
    const today = new Date(2026, 10, 30);
    expect(ageFrom('2004-07-06', today)).toBe(22);
    expect(ageFrom('2000-12-01', today)).toBe(25);
  });

  it('treats numeric queries as CPF and the rest as name', () => {
    expect(filterFromQuery(' 529.982-2 ')).toEqual({ cpf: '5299822' });
    expect(filterFromQuery('Maria')).toEqual({ name: 'Maria' });
    expect(filterFromQuery('  ')).toEqual({});
  });
});
