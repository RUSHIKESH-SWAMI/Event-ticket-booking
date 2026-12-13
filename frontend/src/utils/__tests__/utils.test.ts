import { AxiosError, AxiosHeaders } from 'axios';
import { describe, expect, it } from 'vitest';

import { formatCurrency } from '../formatCurrency';
import { formatDateTime } from '../formatDateTime';
import { getErrorMessage } from '../getErrorMessage';

describe('formatCurrency', () => {
  it('formats numeric and string amounts in INR', () => {
    expect(formatCurrency(1500)).toContain('1,500');
    expect(formatCurrency('75.50')).toContain('75.5');
    expect(formatCurrency(0)).toContain('0');
  });

  it('returns ₹0 for NaN input', () => {
    expect(formatCurrency('not-a-number')).toBe('₹0');
  });
});

describe('formatDateTime', () => {
  it('formats valid ISO date strings and returns invalid strings as-is', () => {
    const formatted = formatDateTime('2027-06-15T18:00:00Z');
    expect(formatted).toContain('2027');
    expect(formatDateTime('invalid-date')).toBe('invalid-date');
  });
});

describe('getErrorMessage', () => {
  it('formats field details from backend error envelope', () => {
    const err = new AxiosError('Bad Request', '400', undefined, undefined, {
      status: 400,
      statusText: 'Bad Request',
      headers: {},
      config: { headers: new AxiosHeaders() },
      data: {
        error: {
          code: 'validation_error',
          message: 'Validation failed.',
          details: {
            email: ['A user with this email already exists.'],
          },
        },
      },
    });

    expect(getErrorMessage(err)).toBe('email: A user with this email already exists.');
  });

  it('returns non_field_errors without field prefix and falls back to message', () => {
    const nonFieldErr = new AxiosError('Bad Request', '400', undefined, undefined, {
      status: 400,
      statusText: 'Bad Request',
      headers: {},
      config: { headers: new AxiosHeaders() },
      data: {
        error: {
          code: 'validation_error',
          message: 'Validation failed.',
          details: { non_field_errors: ['Invalid range.'] },
        },
      },
    });
    expect(getErrorMessage(nonFieldErr)).toBe('Invalid range.');

    const genericApiErr = new AxiosError('Unauthorized', '401', undefined, undefined, {
      status: 401,
      statusText: 'Unauthorized',
      headers: {},
      config: { headers: new AxiosHeaders() },
      data: {
        error: {
          code: 'invalid_credentials',
          message: 'Invalid email or password.',
          details: {},
        },
      },
    });
    expect(getErrorMessage(genericApiErr)).toBe('Invalid email or password.');
  });

  it('handles standard Error and unknown values', () => {
    expect(getErrorMessage(new Error('Network down'))).toBe('Network down');
    expect(getErrorMessage('unexpected', 'Fallback msg')).toBe('Fallback msg');
  });
});
