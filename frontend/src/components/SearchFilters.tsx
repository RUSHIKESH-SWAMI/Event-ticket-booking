import { RotateCcw, Search, SlidersHorizontal } from 'lucide-react';
import { useState } from 'react';

import type { EventCategory, EventSearchParams } from '../types';
import { Button } from './Button';
import { Input } from './Input';
import { Select } from './Select';

interface SearchFiltersProps {
  filters: EventSearchParams;
  onChange: (next: EventSearchParams) => void;
  onClear: () => void;
}

const categoryOptions = [
  { value: '', label: 'All categories' },
  { value: 'concert', label: 'Concert' },
  { value: 'conference', label: 'Conference' },
  { value: 'sports', label: 'Sports' },
  { value: 'theatre', label: 'Theatre' },
];

export function SearchFilters({ filters, onChange, onClear }: SearchFiltersProps) {
  const [mobileExpanded, setMobileExpanded] = useState(false);

  const activeCount = Object.values(filters).filter((v) => v !== undefined && v !== '').length;

  const updateField = <K extends keyof EventSearchParams>(key: K, value: EventSearchParams[K]) => {
    onChange({ ...filters, [key]: value });
  };

  return (
    <section
      aria-label="Search and filter events"
      className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5"
    >
      <div className="flex items-center justify-between gap-3">
        <div className="relative flex-1">
          <Search className="pointer-events-none absolute left-3.5 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="search"
            aria-label="Search events by name"
            placeholder="Search events by name..."
            value={filters.name ?? ''}
            onChange={(e) => updateField('name', e.target.value)}
            className="block w-full rounded-lg border border-slate-300 bg-white py-2.5 pl-10 pr-3.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-brand-600 focus:outline-none focus:ring-2 focus:ring-brand-500/20"
          />
        </div>

        <Button
          variant="outline"
          size="md"
          onClick={() => setMobileExpanded((prev) => !prev)}
          aria-expanded={mobileExpanded}
          className="md:hidden"
        >
          <SlidersHorizontal className="h-4 w-4" />
          Filters
          {activeCount > 0 && (
            <span className="rounded-full bg-brand-100 px-1.5 py-0.5 text-xs font-bold text-brand-700">
              {activeCount}
            </span>
          )}
        </Button>

        {activeCount > 0 && (
          <Button variant="ghost" size="sm" onClick={onClear} className="hidden md:inline-flex">
            <RotateCcw className="h-4 w-4" />
            Clear filters
          </Button>
        )}
      </div>

      <div
        className={`mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-6 ${
          mobileExpanded ? 'grid' : 'hidden md:grid'
        }`}
      >
        <Input
          label="Venue"
          type="text"
          placeholder="e.g. Mumbai"
          value={filters.venue ?? ''}
          onChange={(e) => updateField('venue', e.target.value)}
        />

        <Select
          label="Category"
          options={categoryOptions}
          value={filters.category ?? ''}
          onChange={(e) => updateField('category', e.target.value as EventCategory | '')}
        />

        <Input
          label="Date from"
          type="date"
          value={filters.date_from ?? ''}
          onChange={(e) => updateField('date_from', e.target.value)}
        />

        <Input
          label="Date to"
          type="date"
          value={filters.date_to ?? ''}
          onChange={(e) => updateField('date_to', e.target.value)}
        />

        <Input
          label="Min price (₹)"
          type="number"
          min="0"
          step="1"
          placeholder="0"
          value={filters.min_price ?? ''}
          onChange={(e) => updateField('min_price', e.target.value)}
        />

        <Input
          label="Max price (₹)"
          type="number"
          min="0"
          step="1"
          placeholder="5000"
          value={filters.max_price ?? ''}
          onChange={(e) => updateField('max_price', e.target.value)}
        />

        {activeCount > 0 && (
          <div className="sm:col-span-2 md:hidden">
            <Button variant="outline" size="sm" onClick={onClear} className="w-full">
              <RotateCcw className="h-4 w-4" />
              Clear all filters
            </Button>
          </div>
        )}
      </div>
    </section>
  );
}
