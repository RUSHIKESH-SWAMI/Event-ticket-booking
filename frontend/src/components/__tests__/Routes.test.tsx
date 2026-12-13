import { screen } from '@testing-library/react';
import { Route, Routes } from 'react-router-dom';
import { describe, expect, it } from 'vitest';

import { mockAdmin, mockUser } from '../../test/handlers';
import { renderWithProviders } from '../../test/renderWithProviders';
import { AdminRoute } from '../AdminRoute';
import { ProtectedRoute } from '../ProtectedRoute';

describe('Route Guards', () => {
  it('redirects unauthenticated users from protected routes to /login', () => {
    renderWithProviders(
      <Routes>
        <Route path="/login" element={<div>Login Screen</div>} />
        <Route element={<ProtectedRoute />}>
          <Route path="/" element={<div>Protected Home</div>} />
        </Route>
      </Routes>,
      { initialEntries: ['/'], user: null },
    );

    expect(screen.getByText('Login Screen')).toBeInTheDocument();
  });

  it('redirects normal users from /admin to /', () => {
    renderWithProviders(
      <Routes>
        <Route path="/" element={<div>Events Home</div>} />
        <Route element={<AdminRoute />}>
          <Route path="/admin" element={<div>Admin Panel</div>} />
        </Route>
      </Routes>,
      { initialEntries: ['/admin'], user: mockUser },
    );

    expect(screen.getByText('Events Home')).toBeInTheDocument();
    expect(screen.queryByText('Admin Panel')).not.toBeInTheDocument();
  });

  it('allows admin users to access /admin', () => {
    renderWithProviders(
      <Routes>
        <Route path="/" element={<div>Events Home</div>} />
        <Route element={<AdminRoute />}>
          <Route path="/admin" element={<div>Admin Panel</div>} />
        </Route>
      </Routes>,
      { initialEntries: ['/admin'], user: mockAdmin },
    );

    expect(screen.getByText('Admin Panel')).toBeInTheDocument();
  });
});
