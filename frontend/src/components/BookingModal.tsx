import { Minus, Plus } from 'lucide-react';
import { useEffect, useState, type FormEvent } from 'react';
import toast from 'react-hot-toast';

import { bookTicketsApi } from '../api/bookings';
import type { EventItem } from '../types';
import { formatCurrency } from '../utils/formatCurrency';
import { formatDateTime } from '../utils/formatDateTime';
import { getErrorMessage } from '../utils/getErrorMessage';
import { Button } from './Button';
import { Modal } from './Modal';

interface BookingModalProps {
  event: EventItem | null;
  onClose: () => void;
  onSuccess: () => void;
}

export function BookingModal({ event, onClose, onSuccess }: BookingModalProps) {
  const [tickets, setTickets] = useState(1);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setTickets(1);
    setError(null);
  }, [event]);

  if (!event) return null;

  const maxTickets = Math.max(1, event.seats_available);
  const totalAmount = Number.parseFloat(event.ticket_price) * tickets;

  const decrement = () => setTickets((prev) => Math.max(1, prev - 1));
  const increment = () => setTickets((prev) => Math.min(maxTickets, prev + 1));

  const handleConfirm = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      await bookTicketsApi(event.id, { tickets });
      toast.success(`Booked ${tickets} ticket${tickets > 1 ? 's' : ''} for ${event.name}!`);
      onSuccess();
      onClose();
    } catch (err) {
      setError(getErrorMessage(err, 'Could not complete booking.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <Modal isOpen={Boolean(event)} onClose={onClose} title="Confirm your booking">
      <form onSubmit={handleConfirm} className="space-y-5">
        <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
          <p className="text-base font-bold text-slate-900">{event.name}</p>
          <p className="mt-1 text-xs text-slate-600">
            {event.venue} • {formatDateTime(event.date_time)}
          </p>
          <p className="mt-2 text-xs font-medium text-slate-500">
            {event.seats_available} seats available at {formatCurrency(event.ticket_price)} each
          </p>
        </div>

        {error && (
          <div
            role="alert"
            className="rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm font-medium text-rose-700"
          >
            {error}
          </div>
        )}

        <div className="flex items-center justify-between">
          <label htmlFor="ticket-quantity" className="text-sm font-medium text-slate-700">
            Number of tickets
          </label>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={decrement}
              disabled={tickets <= 1 || isSubmitting}
              aria-label="Decrease tickets"
              className="flex h-9 w-9 items-center justify-center rounded-lg border border-slate-300 bg-white text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
            >
              <Minus className="h-4 w-4" />
            </button>
            <input
              id="ticket-quantity"
              type="number"
              min={1}
              max={maxTickets}
              value={tickets}
              onChange={(e) => {
                const parsed = Number.parseInt(e.target.value, 10);
                if (!Number.isNaN(parsed)) {
                  setTickets(Math.min(maxTickets, Math.max(1, parsed)));
                }
              }}
              className="h-9 w-16 rounded-lg border border-slate-300 text-center text-sm font-bold text-slate-900 focus:border-brand-600 focus:outline-none"
            />
            <button
              type="button"
              onClick={increment}
              disabled={tickets >= maxTickets || isSubmitting}
              aria-label="Increase tickets"
              className="flex h-9 w-9 items-center justify-center rounded-lg border border-slate-300 bg-white text-slate-700 hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-40"
            >
              <Plus className="h-4 w-4" />
            </button>
          </div>
        </div>

        <div className="flex items-center justify-between border-t border-slate-200 pt-4">
          <span className="text-sm font-medium text-slate-600">Total amount</span>
          <span className="text-xl font-extrabold text-slate-900">
            {formatCurrency(totalAmount)}
          </span>
        </div>

        <div className="flex items-center justify-end gap-3 pt-1">
          <Button variant="outline" onClick={onClose} disabled={isSubmitting}>
            Cancel
          </Button>
          <Button type="submit" isLoading={isSubmitting}>
            Confirm booking
          </Button>
        </div>
      </form>
    </Modal>
  );
}
