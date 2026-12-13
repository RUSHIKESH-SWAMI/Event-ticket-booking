import { http, HttpResponse } from 'msw';

import type { Booking, EventItem, User } from '../types';

const API_URL = 'http://localhost:8000/api';

export const mockUser: User = {
  id: 1,
  email: 'user@demo.com',
  first_name: 'Demo',
  last_name: 'User',
  role: 'user',
};

export const mockAdmin: User = {
  id: 2,
  email: 'admin@demo.com',
  first_name: 'Demo',
  last_name: 'Admin',
  role: 'admin',
};

export const mockEvents: EventItem[] = [
  {
    id: 1,
    event_code: 'ROCK-01',
    name: 'Indie Rock Night',
    venue: 'DY Patil Stadium, Mumbai',
    category: 'concert',
    date_time: '2027-06-15T18:00:00Z',
    ticket_price: '1500.00',
    seats_available: 50,
    has_started: false,
    is_sold_out: false,
    created_at: '2026-12-01T10:00:00Z',
    updated_at: '2026-12-01T10:00:00Z',
  },
  {
    id: 2,
    event_code: 'CONF-01',
    name: 'PyCon India Summit',
    venue: 'HICC, Hyderabad',
    category: 'conference',
    date_time: '2027-07-20T09:00:00Z',
    ticket_price: '2500.00',
    seats_available: 0,
    has_started: false,
    is_sold_out: true,
    created_at: '2026-12-01T10:00:00Z',
    updated_at: '2026-12-01T10:00:00Z',
  },
  {
    id: 3,
    event_code: 'SPRT-01',
    name: 'T20 Final Match',
    venue: 'Wankhede Stadium, Mumbai',
    category: 'sports',
    date_time: '2026-01-01T18:00:00Z',
    ticket_price: '1000.00',
    seats_available: 15,
    has_started: true,
    is_sold_out: false,
    created_at: '2025-12-01T10:00:00Z',
    updated_at: '2025-12-01T10:00:00Z',
  },
];

export const mockBookings: Booking[] = [
  {
    id: 10,
    event: {
      id: 1,
      event_code: 'ROCK-01',
      name: 'Indie Rock Night',
      venue: 'DY Patil Stadium, Mumbai',
      category: 'concert',
      date_time: '2027-06-15T18:00:00Z',
      ticket_price: '1500.00',
    },
    tickets: 2,
    total_price: '3000.00',
    status: 'confirmed',
    booked_at: '2026-12-12T10:00:00Z',
    cancelled_at: null,
    can_cancel: true,
  },
  {
    id: 11,
    event: {
      id: 3,
      event_code: 'SPRT-01',
      name: 'T20 Final Match',
      venue: 'Wankhede Stadium, Mumbai',
      category: 'sports',
      date_time: '2026-01-01T18:00:00Z',
      ticket_price: '1000.00',
    },
    tickets: 1,
    total_price: '1000.00',
    status: 'cancelled',
    booked_at: '2026-12-10T10:00:00Z',
    cancelled_at: '2026-12-11T10:00:00Z',
    can_cancel: false,
  },
];

export const handlers = [
  http.post(`${API_URL}/auth/login`, () =>
    HttpResponse.json({
      access: 'mock-access-token',
      refresh: 'mock-refresh-token',
      user: mockUser,
    }),
  ),

  http.post(`${API_URL}/auth/register`, () => HttpResponse.json(mockUser, { status: 201 })),

  http.post(`${API_URL}/auth/refresh`, () =>
    HttpResponse.json({ access: 'refreshed-access-token' }),
  ),

  http.get(`${API_URL}/events`, () => HttpResponse.json(mockEvents)),

  http.get(`${API_URL}/events/search`, () => HttpResponse.json([mockEvents[0]])),

  http.post(`${API_URL}/events`, async ({ request }) => {
    const body = (await request.json()) as Partial<EventItem>;
    return HttpResponse.json(
      {
        ...mockEvents[0],
        ...body,
        id: 99,
        has_started: false,
        is_sold_out: body.seats_available === 0,
      },
      { status: 201 },
    );
  }),

  http.put(`${API_URL}/events/:id`, async ({ params, request }) => {
    const body = (await request.json()) as Partial<EventItem>;
    return HttpResponse.json({
      ...mockEvents[0],
      ...body,
      id: Number(params.id),
    });
  }),

  http.delete(`${API_URL}/events/:id`, () => new HttpResponse(null, { status: 204 })),

  http.post(`${API_URL}/events/:id/add-seats`, async ({ params, request }) => {
    const body = (await request.json()) as { seats: number };
    return HttpResponse.json({
      ...mockEvents[0],
      id: Number(params.id),
      seats_available: mockEvents[0].seats_available + body.seats,
    });
  }),

  http.post(`${API_URL}/events/:id/book`, async ({ request }) => {
    const body = (await request.json()) as { tickets: number };
    return HttpResponse.json(
      {
        ...mockBookings[0],
        tickets: body.tickets,
        total_price: String(body.tickets * 1500),
      },
      { status: 201 },
    );
  }),

  http.get(`${API_URL}/bookings/me`, () => HttpResponse.json(mockBookings)),

  http.post(`${API_URL}/bookings/:id/cancel`, ({ params }) =>
    HttpResponse.json({
      ...mockBookings[0],
      id: Number(params.id),
      status: 'cancelled',
      cancelled_at: '2026-12-13T12:00:00Z',
      can_cancel: false,
    }),
  ),
];
