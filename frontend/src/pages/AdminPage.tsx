import { ShieldCheck } from 'lucide-react';

import { EmptyState } from '../components/EmptyState';
import { Navbar } from '../components/Navbar';

export function AdminPage() {
  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar />
      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <h1 className="mb-6 text-2xl font-bold text-slate-900">Admin Console</h1>
        <EmptyState
          icon={<ShieldCheck className="h-6 w-6" />}
          title="Admin Event Management coming in Part 2"
          description="Create, edit, delete events, and add seats from this console in the next step."
        />
      </main>
    </div>
  );
}
