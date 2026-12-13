import { CalendarCheck } from 'lucide-react';

import { EmptyState } from '../components/EmptyState';
import { Navbar } from '../components/Navbar';

export function MyBookingsPage() {
  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <h1 className="mb-6 text-2xl font-bold text-slate-900">My Bookings</h1>
        <EmptyState
          icon={<CalendarCheck className="h-6 w-6" />}
          title="My Bookings coming in Part 2"
          description="Your confirmed and cancelled ticket bookings will appear here soon."
        />
      </main>
    </div>
  );
}
