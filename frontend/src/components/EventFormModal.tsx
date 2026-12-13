import { useEventForm } from '../hooks/useEventForm';
import type { EventCategory, EventItem } from '../types';
import { Button } from './Button';
import { Input } from './Input';
import { Modal } from './Modal';
import { Select } from './Select';

interface EventFormModalProps {
  isOpen: boolean;
  editingEvent: EventItem | null;
  onClose: () => void;
  onSuccess: () => void;
}

const categoryOptions = [
  { value: 'concert', label: 'Concert' },
  { value: 'conference', label: 'Conference' },
  { value: 'sports', label: 'Sports' },
  { value: 'theatre', label: 'Theatre' },
];

export function EventFormModal({ isOpen, editingEvent, onClose, onSuccess }: EventFormModalProps) {
  const { values, fieldErrors, serverError, isSubmitting, setField, handleSubmit } = useEventForm(
    editingEvent,
    onSuccess,
    onClose,
  );

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={editingEvent ? `Edit ${editingEvent.event_code}` : 'Add new event'}
    >
      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        {serverError && (
          <div
            role="alert"
            className="rounded-lg border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm font-medium text-rose-700"
          >
            {serverError}
          </div>
        )}

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <Input
            label="Event code"
            type="text"
            placeholder="ROCK-2027"
            value={values.event_code}
            onChange={(e) => setField('event_code', e.target.value)}
            error={fieldErrors.event_code}
            required
          />
          <Select
            label="Category"
            options={categoryOptions}
            value={values.category}
            onChange={(e) => setField('category', e.target.value as EventCategory)}
            error={fieldErrors.category}
          />
        </div>

        <Input
          label="Event name"
          type="text"
          placeholder="Summer Rock Festival"
          value={values.name}
          onChange={(e) => setField('name', e.target.value)}
          error={fieldErrors.name}
          required
        />

        <Input
          label="Venue"
          type="text"
          placeholder="DY Patil Stadium, Mumbai"
          value={values.venue}
          onChange={(e) => setField('venue', e.target.value)}
          error={fieldErrors.venue}
          required
        />

        <Input
          label="Date & time"
          type="datetime-local"
          value={values.date_time}
          onChange={(e) => setField('date_time', e.target.value)}
          error={fieldErrors.date_time}
          required
        />

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <Input
            label="Ticket price (₹)"
            type="number"
            min="0"
            step="0.01"
            value={values.ticket_price}
            onChange={(e) => setField('ticket_price', e.target.value)}
            error={fieldErrors.ticket_price}
            required
          />
          <Input
            label="Seats available"
            type="number"
            min="0"
            step="1"
            value={values.seats_available}
            onChange={(e) => setField('seats_available', e.target.value)}
            error={fieldErrors.seats_available}
            required
          />
        </div>

        <div className="flex items-center justify-end gap-3 pt-2">
          <Button variant="outline" onClick={onClose} disabled={isSubmitting}>
            Cancel
          </Button>
          <Button type="submit" isLoading={isSubmitting}>
            {editingEvent ? 'Save changes' : 'Create event'}
          </Button>
        </div>
      </form>
    </Modal>
  );
}
