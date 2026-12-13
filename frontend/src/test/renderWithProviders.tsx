import { render, type RenderOptions } from '@testing-library/react';
import type { ReactElement } from 'react';
import { Toaster } from 'react-hot-toast';
import { MemoryRouter } from 'react-router-dom';

import { setStoredTokens, setStoredUser } from '../api/client';
import { AuthProvider } from '../context/AuthContext';
import type { AuthTokens, User } from '../types';

interface ProviderOptions extends Omit<RenderOptions, 'wrapper'> {
  initialEntries?: string[];
  user?: User | null;
  tokens?: AuthTokens | null;
}

export function renderWithProviders(
  ui: ReactElement,
  {
    initialEntries = ['/'],
    user = null,
    tokens = user ? { access: 'test-access', refresh: 'test-refresh' } : null,
    ...renderOptions
  }: ProviderOptions = {},
) {
  if (user && tokens) {
    setStoredUser(user);
    setStoredTokens(tokens);
  } else {
    localStorage.clear();
  }

  function Wrapper({ children }: { children: React.ReactNode }) {
    return (
      <MemoryRouter initialEntries={initialEntries}>
        <AuthProvider>
          <Toaster />
          {children}
        </AuthProvider>
      </MemoryRouter>
    );
  }

  return render(ui, { wrapper: Wrapper, ...renderOptions });
}
