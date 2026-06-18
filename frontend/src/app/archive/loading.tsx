export default function ArchiveLoading() {
  return (
    <div className="min-h-screen max-w-7xl mx-auto px-6 pt-12 pb-20">
      <div className="mb-10">
        <div className="skeleton h-8 w-32 mb-3 rounded-full" />
        <div className="skeleton h-4 w-56 rounded-full" />
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
        {Array.from({ length: 9 }).map((_, i) => (
          <div key={i} className="skeleton h-48 rounded-apple-lg" />
        ))}
      </div>
    </div>
  );
}
