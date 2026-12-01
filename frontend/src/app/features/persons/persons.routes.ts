import { Routes } from '@angular/router';

export const PERSONS_ROUTES: Routes = [
  {
    path: '',
    title: 'Cadastro de Pessoas',
    loadComponent: () => import('./pages/person-page/person-page').then((m) => m.PersonPage),
  },
];
