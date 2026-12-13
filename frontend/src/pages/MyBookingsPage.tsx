import { AlertCircle, CalendarCheck } from 'lucide-react';
import { useMemo, useState } from 'react';
import toast from 'react-hot-toast';
import { Link } from 'react-router-dom';

import { cancelBookingApi } from '../api/bookings';
import { BookingCard } from '../components/BookingCard';
import { Button } from '../components/Button';
import { ConfirmDialog } from '../components/ConfirmDialog';
import { EmptyState } from '../components/EmptyState';
import { Navbar } from '../components/Navbar';
import { EventCardSkeleton } from '../components/Spinner';
import { useBookings } from '../hooks/useBookings';
import type { Booking, BookingStatus } from '../types';
import { getErrorMessage } from '../utils/getErrorMessage';

type FilterTab = 'all' | BookingStatus;

const TABS: { key: FilterTab; label: string }[] = [
  { key: 'all', label: 'All' },
  { key: 'confirmed', label: 'Confirmed' },
  { key: 'cancelled', label: 'Cancelled' },
];

export function MyBookingsPage() {
  const { bookings, isLoading, error, refetch } = useBookings();
  const [activeTab, setActiveTab] = useState<FilterTab>('all');
  const [bookingToCancel, setBookingToCancel] = useState<Booking | null>(null);
  const [isCancelling, setIsCancelling] = useState(false);

  const filteredBookings = useMemo(() => {
    if (activeTab === 'all') return bookings;
    return bookings.filter((b) => b.status === activeTab);
  }, [bookings, activeTab]);

  const counts = useMemo(
    () => ({
      all: bookings.length,
      confirmed: bookings.filter((b) => b.status === 'confirmed').length,
      cancelled: bookings.filter((b) => b.status === 'cancelled').length,
    }),
    [bookings],
  );

  const handleConfirmCancel = async () => {
    if (!bookingToCancel) return;
    setIsCancelling(true);
    try {
      await cancelBookingApi(bookingToCancel.id);
      toast.success('Booking cancelled and seats restored.');
      setBookingToCancel(null);
      refetch();
    } catch (err) {
      toast.error(getErrorMessage(err, 'Could not cancel booking.'));
    } finally {
      setIsCancelling(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />

      <main className="mx-auto max-w-5xl space-y-6 px-4 py-8 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
              My Bookings
            </h1>
            <p className="mt-1 text-sm text-slate-500">
              View your tickets and cancel upcoming reservations if plans change.
            </p>
          </div>

          <div
            role="tablist"
            aria-label="Filter bookings by status"
            className="inline-flex rounded-xl border border-slate-200 bg-white p-1 shadow-xs"
          >
            {TABS.map((tab) => {
              const isActive = activeTab === tab.key;
              return (
                <button
                  key={tab.key}
                  type="button"
                  role="tab"
                  aria-selected={isActive}
                  onClick={() => setActiveTab(tab.key)}
                  className={`rounded-lg px-3 py-1.5 text-sm font-medium transition-colors ${
                    isActive ? 'bg-brand-600 text-white' : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  {tab.label} ({counts[tab.key]})
                </button>
              );
            })}
          </div>
        </div>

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
          <div className="space-y-4">
            {Array.from({ length: 3 }).map((_, idx) => (
              <EventCardSkeleton key={idx} />
            ))}
          </div>
        ) : !error && filteredBookings.length === 0 ? (
          <EmptyState
            icon={<CalendarCheck className="h-6 w-6" />}
            title={activeTab === 'all' ? 'No bookings yet' : `No ${activeTab} bookings`}
            description="Explore upcoming events and grab your tickets in seconds."
            action={
              <Link to="/">
                <Button>Browse events</Button>
              </Link>
            }
          />
        ) : (
          <div className="space-y-4">
            {filteredBookings.map((booking) => (
              <BookingCard
                key={booking.id}
                booking={booking}
                onRequestCancel={setBookingToCancel}
              />
            ))}
          </div>
        )}
      </main>

      <ConfirmDialog
        isOpen={Boolean(bookingToCancel)}
        onClose={() => setBookingToCancel(null)}
        onConfirm={handleConfirmCancel}
        title="Cancel booking"
        message={
          bookingToCancel
            ? `Cancel ${bookingToCancel.tickets} ${
                bookingToCancel.tickets === 1 ? 'ticket' : 'tickets'
              } for ${bookingToCancel.event.name}? This can't be undone.`
            : ''
        }
        confirmLabel="Yes, cancel booking"
        isLoading={isCancelling}
      />
    </div>
  );
}
