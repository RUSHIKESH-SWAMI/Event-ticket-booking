import { Calendar, MapPin, Ticket, Users } from 'lucide-react';

import type { EventCategory, EventItem } from '../types';
import { formatCurrency } from '../utils/formatCurrency';
import { formatDateTime } from '../utils/formatDateTime';
import { Button } from './Button';

interface EventCardProps {
  event: EventItem;
  onBook: (event: EventItem) => void;
}

const categoryStyles: Record<EventCategory, { label: string; className: string }> = {
  concert: { label: 'Concert', className: 'bg-purple-100 text-purple-700 ring-purple-200' },
  conference: { label: 'Conference', className: 'bg-sky-100 text-sky-700 ring-sky-200' },
  sports: { label: 'Sports', className: 'bg-emerald-100 text-emerald-700 ring-emerald-200' },
  theatre: { label: 'Theatre', className: 'bg-amber-100 text-amber-700 ring-amber-200' },
};

export function EventCard({ event, onBook }: EventCardProps) {
  const categoryMeta = categoryStyles[event.category];
  const isLowSeats = !event.is_sold_out && event.seats_available < 10;
  const isDisabled = event.is_sold_out || event.has_started;

  let buttonLabel = 'Book';
  if (event.has_started) {
    buttonLabel = 'Event started';
  } else if (event.is_sold_out) {
    buttonLabel = 'Sold out';
  }

  return (
    <article className="group flex flex-col justify-between overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:shadow-md">
      <div className="space-y-3.5 p-5">
        <div className="flex items-center justify-between gap-2">
          <span
            className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold ring-1 ring-inset ${categoryMeta.className}`}
          >
            {categoryMeta.label}
          </span>
          <span className="font-mono text-xs font-medium text-slate-400">{event.event_code}</span>
        </div>

        <h2 className="line-clamp-2 text-lg font-bold leading-snug text-slate-900">{event.name}</h2>

        <div className="space-y-2 text-sm text-slate-600">
          <p className="flex items-start gap-2">
            <MapPin className="mt-0.5 h-4 w-4 shrink-0 text-slate-400" />
            <span className="line-clamp-1">{event.venue}</span>
          </p>
          <p className="flex items-center gap-2">
            <Calendar className="h-4 w-4 shrink-0 text-slate-400" />
            <span>{formatDateTime(event.date_time)}</span>
          </p>
          <p className="flex items-center gap-2">
            <Users className="h-4 w-4 shrink-0 text-slate-400" />
            {event.is_sold_out ? (
              <span className="inline-flex items-center rounded-full bg-rose-100 px-2 py-0.5 text-xs font-semibold text-rose-700">
                Sold out
              </span>
            ) : (
              <span
                className={
                  isLowSeats ? 'font-semibold text-amber-700' : 'font-medium text-slate-600'
                }
              >
                {isLowSeats
                  ? `Only ${event.seats_available} seats left!`
                  : `${event.seats_available} seats left`}
              </span>
            )}
          </p>
        </div>
      </div>

      {/* Perforated ticket stub divider */}
      <div className="relative border-t-2 border-dashed border-slate-200 bg-slate-50/80 px-5 py-4">
        <span
          aria-hidden="true"
          className="absolute -left-2.5 -top-2.5 h-5 w-5 rounded-full border border-slate-200 bg-slate-50"
        />
        <span
          aria-hidden="true"
          className="absolute -right-2.5 -top-2.5 h-5 w-5 rounded-full border border-slate-200 bg-slate-50"
        />
        <div className="flex items-center justify-between gap-3">
          <div>
            <p className="text-[11px] font-medium uppercase tracking-wider text-slate-400">
              Ticket price
            </p>
            <p className="text-lg font-extrabold text-slate-900">
              {formatCurrency(event.ticket_price)}
            </p>
          </div>

          <Button
            size="sm"
            variant={isDisabled ? 'outline' : 'primary'}
            disabled={isDisabled}
            onClick={() => onBook(event)}
          >
            {!isDisabled && <Ticket className="h-4 w-4" />}
            {buttonLabel}
          </Button>
        </div>
      </div>
    </article>
  );
}
