import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { describe, expect, it } from 'vitest';

import { mockBookings, mockUser } from '../../test/handlers';
import { renderWithProviders } from '../../test/renderWithProviders';
import { server } from '../../test/setup';
import { MyBookingsPage } from '../MyBookingsPage';

const API_URL = 'http://localhost:8000/api';

describe('MyBookingsPage', () => {
  it('shows Cancel button only on cancellable bookings and filters by status tabs', async () => {
    const user = userEvent.setup();
    renderWithProviders(<MyBookingsPage />, { user: mockUser });

    expect(await screen.findByText('Indie Rock Night')).toBeInTheDocument();
    expect(screen.getByText('T20 Final Match')).toBeInTheDocument();

    // Only 1 booking has can_cancel=true
    expect(screen.getAllByRole('button', { name: /^cancel$/i })).toHaveLength(1);

    await user.click(screen.getByRole('tab', { name: /cancelled/i }));
    expect(screen.queryByText('Indie Rock Night')).not.toBeInTheDocument();
    expect(screen.getByText('T20 Final Match')).toBeInTheDocument();

    await user.click(screen.getByRole('tab', { name: /confirmed/i }));
    expect(screen.getByText('Indie Rock Night')).toBeInTheDocument();
    expect(screen.queryByText('T20 Final Match')).not.toBeInTheDocument();
  });

  it('cancels booking after confirmation and refreshes list', async () => {
    const user = userEvent.setup();
    let bookingsState = [...mockBookings];

    server.use(
      http.get(`${API_URL}/bookings/me`, () => HttpResponse.json(bookingsState)),
      http.post(`${API_URL}/bookings/10/cancel`, () => {
        const updated = {
          ...mockBookings[0],
          status: 'cancelled' as const,
          cancelled_at: '2026-12-13T12:00:00Z',
          can_cancel: false,
        };
        bookingsState = [updated, mockBookings[1]];
        return HttpResponse.json(updated);
      }),
    );

    renderWithProviders(<MyBookingsPage />, { user: mockUser });

    const cancelBtn = await screen.findByRole('button', { name: /^cancel$/i });
    await user.click(cancelBtn);

    expect(
      screen.getByText(/Cancel 2 tickets for Indie Rock Night\? This can't be undone\./i),
    ).toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: /yes, cancel booking/i }));

    await waitFor(() => {
      expect(screen.queryByRole('button', { name: /^cancel$/i })).not.toBeInTheDocument();
    });
  });
});
