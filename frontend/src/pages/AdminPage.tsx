import { AlertCircle, Pencil, Plus, PlusCircle, ShieldCheck, Trash2 } from 'lucide-react';
import { useMemo, useState } from 'react';
import toast from 'react-hot-toast';

import { deleteEventApi } from '../api/events';
import { AddSeatsModal } from '../components/AddSeatsModal';
import { Button } from '../components/Button';
import { ConfirmDialog } from '../components/ConfirmDialog';
import { EmptyState } from '../components/EmptyState';
import { EventFormModal } from '../components/EventFormModal';
import { Navbar } from '../components/Navbar';
import { EventCardSkeleton } from '../components/Spinner';
import { useEvents } from '../hooks/useEvents';
import type { EventItem, EventSearchParams } from '../types';
import { formatCurrency } from '../utils/formatCurrency';
import { formatDateTime } from '../utils/formatDateTime';
import { getErrorMessage } from '../utils/getErrorMessage';

const EMPTY_FILTERS: EventSearchParams = {};

export function AdminPage() {
  const filters = useMemo(() => EMPTY_FILTERS, []);
  const { events, isLoading, error, refetch } = useEvents(filters);

  const [isFormOpen, setIsFormOpen] = useState(false);
  const [editingEvent, setEditingEvent] = useState<EventItem | null>(null);
  const [seatsEvent, setSeatsEvent] = useState<EventItem | null>(null);
  const [deletingEvent, setDeletingEvent] = useState<EventItem | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const openCreate = () => {
    setEditingEvent(null);
    setIsFormOpen(true);
  };

  const openEdit = (event: EventItem) => {
    setEditingEvent(event);
    setIsFormOpen(true);
  };

  const handleConfirmDelete = async () => {
    if (!deletingEvent) return;
    setIsDeleting(true);
    try {
      await deleteEventApi(deletingEvent.id);
      toast.success(`Deleted ${deletingEvent.name}.`);
      setDeletingEvent(null);
      refetch();
    } catch (err) {
      toast.error(getErrorMessage(err, 'Could not delete event.'));
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />

      <main className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
              Admin Console
            </h1>
            <p className="mt-1 text-sm text-slate-500">
              Create, update, delete upcoming events, and add seat inventory.
            </p>
          </div>
          <Button onClick={openCreate}>
            <Plus className="h-4 w-4" />
            Add event
          </Button>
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
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {Array.from({ length: 4 }).map((_, idx) => (
              <EventCardSkeleton key={idx} />
            ))}
          </div>
        ) : !error && events.length === 0 ? (
          <EmptyState
            icon={<ShieldCheck className="h-6 w-6" />}
            title="No upcoming events"
            description="Create your first event to start selling tickets."
            action={<Button onClick={openCreate}>Add event</Button>}
          />
        ) : (
          <>
            {/* Desktop table */}
            <div className="hidden overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm md:block">
              <div className="overflow-x-auto">
                <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
                  <thead className="bg-slate-50 text-xs font-semibold uppercase tracking-wider text-slate-500">
                    <tr>
                      <th className="px-4 py-3.5">Code</th>
                      <th className="px-4 py-3.5">Event</th>
                      <th className="px-4 py-3.5">Category</th>
                      <th className="px-4 py-3.5">Venue</th>
                      <th className="px-4 py-3.5">Date &amp; Time</th>
                      <th className="px-4 py-3.5">Price</th>
                      <th className="px-4 py-3.5">Seats</th>
                      <th className="px-4 py-3.5 text-right">Actions</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {events.map((event) => (
                      <tr key={event.id} className="hover:bg-slate-50/70">
                        <td className="whitespace-nowrap px-4 py-3.5 font-mono text-xs font-semibold text-slate-600">
                          {event.event_code}
                        </td>
                        <td className="px-4 py-3.5 font-semibold text-slate-900">{event.name}</td>
                        <td className="whitespace-nowrap px-4 py-3.5 capitalize text-slate-600">
                          {event.category}
                        </td>
                        <td className="px-4 py-3.5 text-slate-600">{event.venue}</td>
                        <td className="whitespace-nowrap px-4 py-3.5 text-slate-600">
                          {formatDateTime(event.date_time)}
                        </td>
                        <td className="whitespace-nowrap px-4 py-3.5 font-semibold text-slate-900">
                          {formatCurrency(event.ticket_price)}
                        </td>
                        <td className="whitespace-nowrap px-4 py-3.5 font-medium text-slate-700">
                          {event.seats_available}
                        </td>
                        <td className="whitespace-nowrap px-4 py-3.5 text-right">
                          <div className="inline-flex items-center gap-1.5">
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => openEdit(event)}
                              aria-label={`Edit ${event.name}`}
                            >
                              <Pencil className="h-3.5 w-3.5" />
                              Edit
                            </Button>
                            <Button
                              size="sm"
                              variant="outline"
                              onClick={() => setSeatsEvent(event)}
                              aria-label={`Add seats to ${event.name}`}
                            >
                              <PlusCircle className="h-3.5 w-3.5" />
                              Add seats
                            </Button>
                            <Button
                              size="sm"
                              variant="danger"
                              onClick={() => setDeletingEvent(event)}
                              aria-label={`Delete ${event.name}`}
                            >
                              <Trash2 className="h-3.5 w-3.5" />
                              Delete
                            </Button>
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {/* Mobile cards */}
            <div className="space-y-4 md:hidden">
              {events.map((event) => (
                <article
                  key={event.id}
                  className="space-y-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm"
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-xs font-semibold text-slate-500">
                      {event.event_code}
                    </span>
                    <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium capitalize text-slate-700">
                      {event.category}
                    </span>
                  </div>
                  <div>
                    <h2 className="text-base font-bold text-slate-900">{event.name}</h2>
                    <p className="text-sm text-slate-600">{event.venue}</p>
                    <p className="text-xs text-slate-500">{formatDateTime(event.date_time)}</p>
                  </div>
                  <div className="flex items-center justify-between text-sm">
                    <span className="font-bold text-slate-900">
                      {formatCurrency(event.ticket_price)}
                    </span>
                    <span className="text-slate-600">{event.seats_available} seats left</span>
                  </div>
                  <div className="flex flex-wrap gap-2 border-t border-slate-100 pt-3">
                    <Button size="sm" variant="outline" onClick={() => openEdit(event)}>
                      Edit
                    </Button>
                    <Button size="sm" variant="outline" onClick={() => setSeatsEvent(event)}>
                      Add seats
                    </Button>
                    <Button size="sm" variant="danger" onClick={() => setDeletingEvent(event)}>
                      Delete
                    </Button>
                  </div>
                </article>
              ))}
            </div>
          </>
        )}
      </main>

      <EventFormModal
        isOpen={isFormOpen}
        editingEvent={editingEvent}
        onClose={() => setIsFormOpen(false)}
        onSuccess={refetch}
      />

      <AddSeatsModal event={seatsEvent} onClose={() => setSeatsEvent(null)} onSuccess={refetch} />

      <ConfirmDialog
        isOpen={Boolean(deletingEvent)}
        onClose={() => setDeletingEvent(null)}
        onConfirm={handleConfirmDelete}
        title="Delete event"
        message={
          deletingEvent
            ? `Delete "${deletingEvent.name}" (${deletingEvent.event_code})? This cannot be undone.`
            : ''
        }
        confirmLabel="Delete event"
        isLoading={isDeleting}
      />
    </div>
  );
}
