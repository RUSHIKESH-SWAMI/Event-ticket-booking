import { Calendar, Clock, MapPin, Ticket } from 'lucide-react';

import type { Booking } from '../types';
import { formatCurrency } from '../utils/formatCurrency';
import { formatDateTime } from '../utils/formatDateTime';
import { Button } from './Button';

interface BookingCardProps {
  booking: Booking;
  onRequestCancel: (booking: Booking) => void;
}

export function BookingCard({ booking, onRequestCancel }: BookingCardProps) {
  const isConfirmed = booking.status === 'confirmed';

  return (
    <article className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
      <div className="flex flex-col justify-between gap-4 p-5 sm:flex-row sm:items-center">
        <div className="space-y-2">
          <div className="flex flex-wrap items-center gap-2.5">
            <span
              className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${
                isConfirmed ? 'bg-emerald-100 text-emerald-700' : 'bg-slate-200 text-slate-700'
              }`}
            >
              {booking.status}
            </span>
            <span className="font-mono text-xs text-slate-400">{booking.event.event_code}</span>
          </div>

          <h2 className="text-lg font-bold text-slate-900">{booking.event.name}</h2>

          <div className="flex flex-wrap gap-x-5 gap-y-1.5 text-sm text-slate-600">
            <span className="flex items-center gap-1.5">
              <MapPin className="h-4 w-4 text-slate-400" />
              {booking.event.venue}
            </span>
            <span className="flex items-center gap-1.5">
              <Calendar className="h-4 w-4 text-slate-400" />
              {formatDateTime(booking.event.date_time)}
            </span>
            <span className="flex items-center gap-1.5">
              <Ticket className="h-4 w-4 text-slate-400" />
              {booking.tickets} {booking.tickets === 1 ? 'ticket' : 'tickets'}
            </span>
          </div>
        </div>

        <div className="flex items-center justify-between gap-4 border-t border-dashed border-slate-200 pt-4 sm:flex-col sm:items-end sm:border-l sm:border-t-0 sm:pl-6 sm:pt-0">
          <div className="sm:text-right">
            <p className="text-xs font-medium uppercase tracking-wider text-slate-400">
              Total paid
            </p>
            <p className="text-xl font-extrabold text-slate-900">
              {formatCurrency(booking.total_price)}
            </p>
            <p className="mt-0.5 flex items-center gap-1 text-xs text-slate-400 sm:justify-end">
              <Clock className="h-3 w-3" />
              Booked {formatDateTime(booking.booked_at)}
            </p>
          </div>

          {booking.can_cancel && (
            <Button variant="outline" size="sm" onClick={() => onRequestCancel(booking)}>
              Cancel
            </Button>
          )}
        </div>
      </div>
    </article>
  );
}
