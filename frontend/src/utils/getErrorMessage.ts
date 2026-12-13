import axios from 'axios';

import type { ApiErrorResponse } from '../types';

export function getErrorMessage(
  error: unknown,
  fallback = 'Something went wrong. Please try again.',
): string {
  if (!axios.isAxiosError<ApiErrorResponse>(error)) {
    if (error instanceof Error && error.message) {
      return error.message;
    }
    return fallback;
  }

  const apiError = error.response?.data?.error;
  if (!apiError) {
    return error.message || fallback;
  }

  if (apiError.details && Object.keys(apiError.details).length > 0) {
    const detailMessages = Object.entries(apiError.details)
      .flatMap(([field, messages]) =>
        messages.map((msg) => (field === 'non_field_errors' ? msg : `${field}: ${msg}`)),
      )
      .filter(Boolean);

    if (detailMessages.length > 0) {
      return detailMessages.join(' ');
    }
  }

  return apiError.message || fallback;
}
