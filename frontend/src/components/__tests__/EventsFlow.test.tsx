import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { describe, expect, it, vi } from 'vitest';

import { mockEvents, mockUser } from '../../test/handlers';
import { renderWithProviders } from '../../test/renderWithProviders';
import { server } from '../../test/setup';
import { BookingModal } from '../BookingModal';
import { EventCard } from '../EventCard';

const API_URL = 'http://localhost:8000/api';

describe('EventCard', () => {
  it('enables Book button for active event with seats', async () => {
    const user = userEvent.setup();
    const onBook = vi.fn();

    renderWithProviders(<EventCard event={mockEvents[0]} onBook={onBook} />, { user: mockUser });

    const bookBtn = screen.getByRole('button', { name: /book/i });
    expect(bookBtn).toBeEnabled();
    await user.click(bookBtn);
    expect(onBook).toHaveBeenCalledWith(mockEvents[0]);
  });

  it('disables Book button with "Sold out" when seats_available is 0', () => {
    renderWithProviders(<EventCard event={mockEvents[1]} onBook={vi.fn()} />, { user: mockUser });

    const btn = screen.getByRole('button', { name: /sold out/i });
    expect(btn).toBeDisabled();
  });

  it('disables Book button with "Event started" when has_started is true', () => {
    renderWithProviders(<EventCard event={mockEvents[2]} onBook={vi.fn()} />, { user: mockUser });

    const btn = screen.getByRole('button', { name: /event started/i });
    expect(btn).toBeDisabled();
  });
});

describe('BookingModal', () => {
  it('enforces quantity bounds, updates live total, and submits booking', async () => {
    const user = userEvent.setup();
    const onClose = vi.fn();
    const onSuccess = vi.fn();
    const smallEvent = { ...mockEvents[0], seats_available: 2, ticket_price: '1500.00' };

    let bookedTickets = 0;
    server.use(
      http.post(`${API_URL}/events/${smallEvent.id}/book`, async ({ request }) => {
        const body = (await request.json()) as { tickets: number };
        bookedTickets = body.tickets;
        return HttpResponse.json({ id: 1, tickets: body.tickets }, { status: 201 });
      }),
    );

    renderWithProviders(
      <BookingModal event={smallEvent} onClose={onClose} onSuccess={onSuccess} />,
      { user: mockUser },
    );

    const decreaseBtn = screen.getByRole('button', { name: /decrease tickets/i });
    const increaseBtn = screen.getByRole('button', { name: /increase tickets/i });

    expect(decreaseBtn).toBeDisabled();
    expect(screen.getByText('₹1,500')).toBeInTheDocument();

    await user.click(increaseBtn);
    expect(screen.getByLabelText(/number of tickets/i)).toHaveValue(2);
    expect(screen.getByText('₹3,000')).toBeInTheDocument();
    expect(increaseBtn).toBeDisabled();

    await user.click(screen.getByRole('button', { name: /confirm booking/i }));

    await waitFor(() => {
      expect(bookedTickets).toBe(2);
      expect(onSuccess).toHaveBeenCalledTimes(1);
      expect(onClose).toHaveBeenCalledTimes(1);
    });
  });

  it('displays backend error inside modal when booking fails', async () => {
    const user = userEvent.setup();
    server.use(
      http.post(`${API_URL}/events/${mockEvents[0].id}/book`, () =>
        HttpResponse.json(
          {
            error: {
              code: 'insufficient_seats',
              message: 'Only 0 seat(s) available.',
              details: {},
            },
          },
          { status: 400 },
        ),
      ),
    );

    renderWithProviders(
      <BookingModal event={mockEvents[0]} onClose={vi.fn()} onSuccess={vi.fn()} />,
      { user: mockUser },
    );

    await user.click(screen.getByRole('button', { name: /confirm booking/i }));

    expect(await screen.findByRole('alert')).toHaveTextContent('Only 0 seat(s) available.');
  });
});
