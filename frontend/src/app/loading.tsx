export default function Loading() {
  return (
    <div className="min-h-screen max-w-7xl mx-auto px-6 pt-12 pb-20">
      {/* Hero skeleton */}
      <div className="mb-8">
        <div className="skeleton h-4 w-24 mb-3 rounded-full" />
        <div className="skeleton h-10 w-80 mb-3 rounded-full" />
        <div className="skeleton h-5 w-96 rounded-full" />
      </div>

      {/* KPI Cards skeleton */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-12">
        {Array.from({ length: 3 }).map((_, i) => (
          <div key={i} className="skeleton h-32 rounded-apple" />
        ))}
      </div>

      {/* Content skeleton */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-8">
        <div className="lg:col-span-3 space-y-4">
          {Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="skeleton h-40 rounded-apple" />
          ))}
        </div>
        <div className="lg:col-span-2">
          <div className="skeleton h-96 rounded-apple" />
        </div>
      </div>
    </div>
  );
}
