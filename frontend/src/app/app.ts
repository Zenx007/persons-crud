import { ChangeDetectionStrategy, Component } from '@angular/core';
import { RouterOutlet } from '@angular/router';

import { ToastContainer } from './core/notifications/toast-container';

@Component({
  selector: 'app-root',
  imports: [RouterOutlet, ToastContainer],
  changeDetection: ChangeDetectionStrategy.OnPush,
  template: `
    <main class="main">
      <router-outlet />
    </main>
    <app-toast-container />
  `,
  styles: `
    .main {
      width: 100%;
      max-width: 1040px;
      margin: 0 auto;
      padding: 1.75rem 1rem 3rem;
    }
  `,
})
export class App {}
