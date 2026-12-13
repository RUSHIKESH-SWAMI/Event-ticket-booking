import { http, HttpResponse } from 'msw';
import { describe, expect, it, vi } from 'vitest';

import { server } from '../../test/setup';
import {
  apiClient,
  getStoredTokens,
  registerAuthFailureHandler,
  setStoredTokens,
} from '../client';

const API_URL = 'http://localhost:8000/api';

describe('apiClient', () => {
  it('attaches Bearer token from localStorage to outgoing requests', async () => {
    let seenAuthHeader: string | null = null;
    server.use(
      http.get(`${API_URL}/protected-check`, ({ request }) => {
        seenAuthHeader = request.headers.get('Authorization');
        return HttpResponse.json({ ok: true });
      }),
    );

    setStoredTokens({ access: 'my-access-token', refresh: 'my-refresh-token' });
    const response = await apiClient.get('/protected-check');

    expect(response.data).toEqual({ ok: true });
    expect(seenAuthHeader).toBe('Bearer my-access-token');
  });

  it('refreshes access token once on 401 and retries original request', async () => {
    let attempts = 0;
    let refreshCalls = 0;

    server.use(
      http.get(`${API_URL}/retry-me`, ({ request }) => {
        attempts += 1;
        if (request.headers.get('Authorization') === 'Bearer expired-token') {
          return HttpResponse.json(
            { error: { code: 'token_not_valid', message: 'Expired' } },
            { status: 401 },
          );
        }
        return HttpResponse.json({ data: 'success' });
      }),
      http.post(`${API_URL}/auth/refresh`, () => {
        refreshCalls += 1;
        return HttpResponse.json({ access: 'fresh-access-token' });
      }),
    );

    setStoredTokens({ access: 'expired-token', refresh: 'valid-refresh' });
    const response = await apiClient.get('/retry-me');

    expect(response.data).toEqual({ data: 'success' });
    expect(attempts).toBe(2);
    expect(refreshCalls).toBe(1);
    expect(getStoredTokens()?.access).toBe('fresh-access-token');
  });

  it('clears auth and calls failure handler when refresh fails', async () => {
    const onFailure = vi.fn();
    registerAuthFailureHandler(onFailure);

    server.use(
      http.get(`${API_URL}/retry-fail`, () =>
        HttpResponse.json(
          { error: { code: 'token_not_valid', message: 'Expired' } },
          { status: 401 },
        ),
      ),
      http.post(`${API_URL}/auth/refresh`, () =>
        HttpResponse.json(
          { error: { code: 'token_not_valid', message: 'Refresh expired' } },
          { status: 401 },
        ),
      ),
    );

    setStoredTokens({ access: 'expired-token', refresh: 'bad-refresh' });

    await expect(apiClient.get('/retry-fail')).rejects.toBeDefined();
    expect(getStoredTokens()).toBeNull();
    expect(onFailure).toHaveBeenCalledTimes(1);
  });
});
