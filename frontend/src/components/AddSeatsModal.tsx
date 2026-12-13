import { useEffect, useState, type FormEvent } from 'react';
import toast from 'react-hot-toast';

import { addSeatsApi } from '../api/events';
import type { EventItem } from '../types';
import { getErrorMessage } from '../utils/getErrorMessage';
import { Button } from './Button';
import { Input } from './Input';
import { Modal } from './Modal';

interface AddSeatsModalProps {
  event: EventItem | null;
  onClose: () => void;
  onSuccess: () => void;
}

export function AddSeatsModal({ event, onClose, onSuccess }: AddSeatsModalProps) {
  const [seatsInput, setSeatsInput] = useState('50');
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    setSeatsInput('50');
    setError(null);
  }, [event]);

  if (!event) return null;

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);

    const trimmed = seatsInput.trim();
    if (!/^\d+$/.test(trimmed) || Number.parseInt(trimmed, 10) < 1) {
      setError('Enter a whole number of at least 1 seat.');
      return;
    }

    const seatsToAdd = Number.parseInt(trimmed, 10);
    setIsSubmitting(true);
    try {
      const updated = await addSeatsApi(event.id, seatsToAdd);
      toast.success(`Added ${seatsToAdd} seats! New total: ${updated.seats_available}.`);
      onSuccess();
      onClose();
    } catch (err) {
      setError(getErrorMessage(err, 'Failed to add seats.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <Modal isOpen={Boolean(event)} onClose={onClose} title={`Add seats — ${event.event_code}`}>
      <form onSubmit={handleSubmit} noValidate className="space-y-4">
        <p className="text-sm text-slate-600">
          Current availability for <span className="font-semibold">{event.name}</span>:{' '}
          <span className="font-bold text-slate-900">{event.seats_available}</span> seats.
        </p>

        <Input
          label="Seats to add"
          type="number"
          min="1"
          step="1"
          value={seatsInput}
          onChange={(e) => setSeatsInput(e.target.value)}
          error={error ?? undefined}
          required
        />

        <div className="flex items-center justify-end gap-3 pt-1">
          <Button variant="outline" onClick={onClose} disabled={isSubmitting}>
            Cancel
          </Button>
          <Button type="submit" isLoading={isSubmitting}>
            Add seats
          </Button>
        </div>
      </form>
    </Modal>
  );
}
