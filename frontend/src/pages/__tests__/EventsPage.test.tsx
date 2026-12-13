import { screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { http, HttpResponse } from 'msw';
import { describe, expect, it } from 'vitest';

import { mockEvents, mockUser } from '../../test/handlers';
import { renderWithProviders } from '../../test/renderWithProviders';
import { server } from '../../test/setup';
import { EventsPage } from '../EventsPage';

const API_URL = 'http://localhost:8000/api';

describe('EventsPage & SearchFilters', () => {
  it('loads events, calls /events/search on filter changes, and resets on clear', async () => {
    const user = userEvent.setup();
    const searchUrls: string[] = [];

    server.use(
      http.get(`${API_URL}/events/search`, ({ request }) => {
        searchUrls.push(request.url);
        return HttpResponse.json([mockEvents[0]]);
      }),
    );

    renderWithProviders(<EventsPage />, { user: mockUser });

    expect(await screen.findByText('Indie Rock Night')).toBeInTheDocument();
    expect(screen.getByText('PyCon India Summit')).toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText(/category/i), 'concert');

    await waitFor(() => {
      expect(searchUrls.some((url) => url.includes('category=concert'))).toBe(true);
    });

    await user.type(screen.getByLabelText(/search events by name/i), 'Rock');

    await waitFor(() => {
      expect(searchUrls.some((url) => url.includes('name=Rock'))).toBe(true);
    });

    await user.click(screen.getByRole('button', { name: /clear filters/i }));

    await waitFor(() => {
      expect(screen.getByText('PyCon India Summit')).toBeInTheDocument();
    });
  });
});
