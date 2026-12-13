import axios from 'axios';
import { useEffect, useState, type FormEvent } from 'react';
import toast from 'react-hot-toast';

import { createEventApi, updateEventApi } from '../api/events';
import type { ApiErrorResponse, EventCategory, EventItem, EventPayload } from '../types';
import { getErrorMessage } from '../utils/getErrorMessage';

export interface EventFormValues {
  event_code: string;
  name: string;
  venue: string;
  category: EventCategory;
  date_time: string;
  ticket_price: string;
  seats_available: string;
}

export type EventFormErrors = Partial<Record<keyof EventFormValues, string>>;

function toLocalDateTimeInput(isoString: string): string {
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return '';
  const pad = (n: number) => String(n).padStart(2, '0');
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}T${pad(
    date.getHours(),
  )}:${pad(date.getMinutes())}`;
}

function initialValuesFor(event: EventItem | null): EventFormValues {
  if (!event) {
    return {
      event_code: '',
      name: '',
      venue: '',
      category: 'concert',
      date_time: '',
      ticket_price: '0',
      seats_available: '100',
    };
  }
  return {
    event_code: event.event_code,
    name: event.name,
    venue: event.venue,
    category: event.category,
    date_time: toLocalDateTimeInput(event.date_time),
    ticket_price: event.ticket_price,
    seats_available: String(event.seats_available),
  };
}

export function useEventForm(
  editingEvent: EventItem | null,
  onSuccess: () => void,
  onClose: () => void,
) {
  const [values, setValues] = useState<EventFormValues>(() => initialValuesFor(editingEvent));
  const [fieldErrors, setFieldErrors] = useState<EventFormErrors>({});
  const [serverError, setServerError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    setValues(initialValuesFor(editingEvent));
    setFieldErrors({});
    setServerError(null);
  }, [editingEvent]);

  const setField = <K extends keyof EventFormValues>(key: K, value: EventFormValues[K]) => {
    setValues((prev) => ({ ...prev, [key]: value }));
    setFieldErrors((prev) => ({ ...prev, [key]: undefined }));
  };

  const validate = (): boolean => {
    const errors: EventFormErrors = {};
    if (!values.event_code.trim()) errors.event_code = 'Event code is required.';
    if (!values.name.trim()) errors.name = 'Event name is required.';
    if (!values.venue.trim()) errors.venue = 'Venue is required.';

    if (!values.date_time) {
      errors.date_time = 'Date and time is required.';
    } else {
      const parsedDate = new Date(values.date_time);
      if (Number.isNaN(parsedDate.getTime())) {
        errors.date_time = 'Enter a valid date and time.';
      } else if (parsedDate.getTime() <= Date.now()) {
        errors.date_time = 'Event date must be in the future.';
      }
    }

    const priceNum = Number(values.ticket_price);
    if (values.ticket_price.trim() === '' || Number.isNaN(priceNum) || priceNum < 0) {
      errors.ticket_price = 'Ticket price must be 0 or greater.';
    }

    const seatsTrimmed = values.seats_available.trim();
    if (!/^\d+$/.test(seatsTrimmed)) {
      errors.seats_available = 'Seats available must be a whole number >= 0.';
    }

    setFieldErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setServerError(null);
    if (!validate()) return;

    const payload: EventPayload = {
      event_code: values.event_code.trim(),
      name: values.name.trim(),
      venue: values.venue.trim(),
      category: values.category,
      date_time: new Date(values.date_time).toISOString(),
      ticket_price: Number(values.ticket_price).toFixed(2),
      seats_available: Number.parseInt(values.seats_available.trim(), 10),
    };

    setIsSubmitting(true);
    try {
      if (editingEvent) {
        await updateEventApi(editingEvent.id, payload);
        toast.success('Event updated!');
      } else {
        await createEventApi(payload);
        toast.success('Event created!');
      }
      onSuccess();
      onClose();
    } catch (err) {
      if (axios.isAxiosError<ApiErrorResponse>(err) && err.response?.data?.error?.details) {
        const details = err.response.data.error.details;
        const mapped: EventFormErrors = {};
        for (const [field, messages] of Object.entries(details)) {
          if (messages.length > 0 && field in values) {
            mapped[field as keyof EventFormValues] = messages[0];
          }
        }
        if (Object.keys(mapped).length > 0) {
          setFieldErrors(mapped);
          return;
        }
      }
      setServerError(getErrorMessage(err, 'Failed to save event.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  return {
    values,
    fieldErrors,
    serverError,
    isSubmitting,
    setField,
    handleSubmit,
  };
}
