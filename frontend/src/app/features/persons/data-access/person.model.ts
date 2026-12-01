export type Sex = 'M' | 'F';

export interface Person {
  id: number;
  name: string;
  birth_date: string;
  cpf: string;
  sex: Sex;
  height: number;
  weight: number;
}

export type PersonPayload = Omit<Person, 'id'>;

export interface PersonFilter {
  name?: string;
  cpf?: string;
  sex?: Sex | '';
}

export interface PersonSummary {
  total: number;
  male: number;
  female: number;
}

export interface IdealWeight {
  person_id: number;
  name: string;
  sex: Sex;
  height: number;
  weight: number;
  ideal_weight: number;
  difference: number;
}
