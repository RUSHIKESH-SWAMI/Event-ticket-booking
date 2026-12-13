import { screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { describe, expect, it } from 'vitest';

import { mockAdmin, mockEvents } from '../../test/handlers';
import { renderWithProviders } from '../../test/renderWithProviders';
import { server } from '../../test/setup';
import { AdminPage } from '../AdminPage';

const API_URL = 'http://localhost:8000/api';

describe('AdminPage', () => {
  it('validates create event form and displays duplicate event_code error under field', async () => {
    const user = userEvent.setup();
    server.use(
      http.post(`${API_URL}/events`, () =>
        HttpResponse.json(
          {
            error: {
              code: 'duplicate_event_code',
              message: "An event with code 'ROCK-01' already exists.",
              details: {
                event_code: ["An event with code 'ROCK-01' already exists."],
              },
            },
          },
          { status: 409 },
        ),
      ),
    );

    renderWithProviders(<AdminPage />, { user: mockAdmin });

    await screen.findAllByText('Indie Rock Night');
    await user.click(screen.getByRole('button', { name: /add event/i }));

    // Submit empty -> client-side validation
    await user.click(screen.getByRole('button', { name: /create event/i }));
    expect(screen.getByText('Event code is required.')).toBeInTheDocument();
    expect(screen.getByText('Event name is required.')).toBeInTheDocument();

    await user.type(screen.getByLabelText(/event code/i), 'ROCK-01');
    await user.type(screen.getByLabelText(/event name/i), 'Duplicate Rock');
    await user.type(screen.getByLabelText(/venue/i), 'Arena');
    await user.type(screen.getByLabelText(/date & time/i), '2027-08-15T19:00');
    await user.click(screen.getByRole('button', { name: /create event/i }));

    expect(
      await screen.findByText("An event with code 'ROCK-01' already exists."),
    ).toBeInTheDocument();
  });

  it('shows 409 active bookings error toast when deleting protected event', async () => {
    const user = userEvent.setup();
    server.use(
      http.delete(`${API_URL}/events/${mockEvents[0].id}`, () =>
        HttpResponse.json(
          {
            error: {
              code: 'event_has_active_bookings',
              message: 'Event has active bookings.',
              details: {},
            },
          },
          { status: 409 },
        ),
      ),
    );

    renderWithProviders(<AdminPage />, { user: mockAdmin });

    const deleteBtns = await screen.findAllByRole('button', { name: /delete indie rock night/i });
    await user.click(deleteBtns[0]);

    await user.click(screen.getByRole('button', { name: /^delete event$/i }));

    await waitFor(() => {
      expect(screen.getByText('Event has active bookings.')).toBeInTheDocument();
    });
  });

  it('supports adding seats to an event', async () => {
    const user = userEvent.setup();
    let addedSeats = 0;

    server.use(
      http.post(`${API_URL}/events/${mockEvents[0].id}/add-seats`, async ({ request }) => {
        const body = (await request.json()) as { seats: number };
        addedSeats = body.seats;
        return HttpResponse.json({
          ...mockEvents[0],
          seats_available: mockEvents[0].seats_available + body.seats,
        });
      }),
    );

    renderWithProviders(<AdminPage />, { user: mockAdmin });

    const addSeatsBtns = await screen.findAllByRole('button', {
      name: /add seats to indie rock night/i,
    });
    await user.click(addSeatsBtns[0]);

    const dialog = screen.getByRole('dialog');
    const input = within(dialog).getByLabelText(/seats to add/i);
    await user.clear(input);
    await user.type(input, '25');
    await user.click(within(dialog).getByRole('button', { name: /^add seats$/i }));

    await waitFor(() => {
      expect(addedSeats).toBe(25);
      expect(screen.getByText(/added 25 seats/i)).toBeInTheDocument();
    });
  });
});
