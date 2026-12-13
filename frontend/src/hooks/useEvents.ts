import { useCallback, useEffect, useMemo, useState } from 'react';

import { listUpcomingEventsApi, searchEventsApi } from '../api/events';
import type { EventItem, EventSearchParams } from '../types';
import { getErrorMessage } from '../utils/getErrorMessage';

interface UseEventsResult {
  events: EventItem[];
  isLoading: boolean;
  error: string | null;
  refetch: () => void;
}

export function useEvents(filters: EventSearchParams): UseEventsResult {
  const [events, setEvents] = useState<EventItem[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [refreshTick, setRefreshTick] = useState(0);

  const hasActiveFilters = useMemo(
    () =>
      Boolean(
        filters.name?.trim() ||
        filters.venue?.trim() ||
        filters.category ||
        filters.date_from ||
        filters.date_to ||
        filters.min_price ||
        filters.max_price,
      ),
    [filters],
  );

  const refetch = useCallback(() => {
    setRefreshTick((prev) => prev + 1);
  }, []);

  useEffect(() => {
    let cancelled = false;
    setIsLoading(true);
    setError(null);

    const request = hasActiveFilters ? searchEventsApi(filters) : listUpcomingEventsApi();

    request
      .then((data) => {
        if (!cancelled) {
          setEvents(data);
        }
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(getErrorMessage(err, 'Failed to load events.'));
        }
      })
      .finally(() => {
        if (!cancelled) {
          setIsLoading(false);
        }
      });

    return () => {
      cancelled = true;
    };
  }, [filters, hasActiveFilters, refreshTick]);

  return { events, isLoading, error, refetch };
}
