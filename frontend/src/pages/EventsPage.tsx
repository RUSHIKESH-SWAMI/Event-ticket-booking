import { AlertCircle, Ticket } from 'lucide-react';
import { useMemo, useState } from 'react';

import { BookingModal } from '../components/BookingModal';
import { Button } from '../components/Button';
import { EmptyState } from '../components/EmptyState';
import { EventCard } from '../components/EventCard';
import { Navbar } from '../components/Navbar';
import { SearchFilters } from '../components/SearchFilters';
import { EventCardSkeleton } from '../components/Spinner';
import { useDebounce } from '../hooks/useDebounce';
import { useEvents } from '../hooks/useEvents';
import type { EventItem, EventSearchParams } from '../types';

const INITIAL_FILTERS: EventSearchParams = {
  name: '',
  venue: '',
  category: '',
  date_from: '',
  date_to: '',
  min_price: '',
  max_price: '',
};

export function EventsPage() {
  const [filters, setFilters] = useState<EventSearchParams>(INITIAL_FILTERS);
  const [selectedEvent, setSelectedEvent] = useState<EventItem | null>(null);

  const debouncedName = useDebounce(filters.name, 300);
  const debouncedVenue = useDebounce(filters.venue, 300);

  const effectiveFilters = useMemo<EventSearchParams>(
    () => ({
      ...filters,
      name: debouncedName,
      venue: debouncedVenue,
    }),
    [filters, debouncedName, debouncedVenue],
  );

  const { events, isLoading, error, refetch } = useEvents(effectiveFilters);

  const hasFilters = Object.values(filters).some((val) => val !== undefined && val !== '');

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />

      <main className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-1">
          <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Upcoming Events
          </h1>
          <p className="text-sm text-slate-500">
            Browse concerts, conferences, sports, and theatre shows near you.
          </p>
        </div>

        <SearchFilters
          filters={filters}
          onChange={setFilters}
          onClear={() => setFilters(INITIAL_FILTERS)}
        />

        {error && !isLoading && (
          <div
            role="alert"
            className="flex flex-col items-start justify-between gap-3 rounded-xl border border-rose-200 bg-rose-50 p-4 sm:flex-row sm:items-center"
          >
            <div className="flex items-center gap-2.5 text-sm font-medium text-rose-700">
              <AlertCircle className="h-5 w-5 shrink-0" />
              <span>{error}</span>
            </div>
            <Button size="sm" variant="outline" onClick={refetch}>
              Retry
            </Button>
          </div>
        )}

        {isLoading ? (
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {Array.from({ length: 8 }).map((_, idx) => (
              <EventCardSkeleton key={idx} />
            ))}
          </div>
        ) : !error && events.length === 0 ? (
          <EmptyState
            icon={<Ticket className="h-6 w-6" />}
            title="No upcoming events found"
            description={
              hasFilters
                ? 'Try adjusting or clearing your search filters to see more events.'
                : 'Check back soon for newly announced events.'
            }
            action={
              hasFilters ? (
                <Button variant="outline" onClick={() => setFilters(INITIAL_FILTERS)}>
                  Clear filters
                </Button>
              ) : undefined
            }
          />
        ) : (
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
            {events.map((event) => (
              <EventCard key={event.id} event={event} onBook={setSelectedEvent} />
            ))}
          </div>
        )}
      </main>

      <BookingModal
        event={selectedEvent}
        onClose={() => setSelectedEvent(null)}
        onSuccess={refetch}
      />
    </div>
  );
}
