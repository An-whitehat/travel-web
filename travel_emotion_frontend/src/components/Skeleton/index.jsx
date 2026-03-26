/**
 * src/components/Skeleton/index.jsx
 */

export function PlaceCardSkeleton() {
  return (
    <div className="glass rounded-2xl overflow-hidden">
      <div className="skeleton h-52 w-full" />
      <div className="p-5 space-y-3">
        <div className="skeleton h-5 w-3/4 rounded-lg" />
        <div className="skeleton h-3 w-1/3 rounded-lg" />
        <div className="skeleton h-3 w-full rounded-lg" />
        <div className="skeleton h-3 w-5/6 rounded-lg" />
        <div className="flex justify-between mt-4">
          <div className="skeleton h-6 w-20 rounded-full" />
          <div className="skeleton h-6 w-16 rounded-full" />
        </div>
      </div>
    </div>
  );
}

export function EmotionCardSkeleton() {
  return (
    <div className="glass rounded-2xl p-6">
      <div className="flex flex-col items-center gap-3">
        <div className="skeleton w-12 h-12 rounded-full" />
        <div className="skeleton h-4 w-16 rounded-lg" />
        <div className="skeleton h-3 w-12 rounded-lg" />
      </div>
    </div>
  );
}

export function ImageSkeleton({ className = "h-80" }) {
  return (
    <div className={`skeleton rounded-2xl ${className}`} />
  );
}
