"use client";

import { cn } from "@/lib/utils";

function SkeletonItem() {
  return (
    <article
      className="rounded-xl border border-gray-200 bg-white p-5 dark:border-gray-800 dark:bg-gray-900 lg:p-6"
    >
      <div className="mb-3 flex items-center gap-2">
        <div className="h-5 w-5 rounded skeleton-shimmer" />
        <div className="flex-1 space-y-2">
          <div className="h-4 w-24 rounded skeleton-shimmer" />
        </div>
        <div className="h-5 w-16 rounded-full skeleton-shimmer" />
      </div>

      <div className="mb-3 space-y-2">
        <div className="h-5 w-full rounded skeleton-shimmer" />
        <div className="h-5 w-3/4 rounded skeleton-shimmer" />
      </div>

      <div className="mb-3 space-y-2">
        <div className="h-4 w-full rounded skeleton-shimmer" />
        <div className="h-4 w-5/6 rounded skeleton-shimmer" />
      </div>

      <div className="mb-3 flex gap-2">
        <div className="h-6 w-16 rounded-full skeleton-shimmer" />
        <div className="h-6 w-16 rounded-full skeleton-shimmer" />
        <div className="h-6 w-16 rounded-full skeleton-shimmer" />
      </div>

      <div className="flex flex-wrap gap-2">
        <div className="h-6 w-20 rounded skeleton-shimmer" />
        <div className="h-6 w-20 rounded skeleton-shimmer" />
      </div>
    </article>
  );
}

export function NewsSkeleton({ count = 1 }: { count?: number }) {
  const skeletonCount = Math.max(1, count);
  
  return (
    <div className="space-y-4">
      {Array.from({ length: skeletonCount }).map((_, index) => (
        <SkeletonItem key={index} />
      ))}
    </div>
  );
}

export function NewsDetailSkeleton() {
  return (
    <div className="mx-auto max-w-4xl p-4 lg:p-6">
      <div className="rounded-xl border border-gray-200 bg-white p-6 dark:border-gray-800 dark:bg-gray-900 lg:p-8">
        <div className="mb-4 flex items-center gap-3">
          <div className="h-5 w-5 rounded skeleton-shimmer" />
          <div className="h-4 w-24 rounded skeleton-shimmer" />
          <div className="h-4 w-20 rounded skeleton-shimmer" />
        </div>
        
        <div className="mb-4 space-y-2">
          <div className="h-7 w-full rounded skeleton-shimmer" />
          <div className="h-7 w-3/4 rounded skeleton-shimmer" />
        </div>
        
        <div className="mb-4 flex gap-2">
          <div className="h-6 w-16 rounded-full skeleton-shimmer" />
          <div className="h-6 w-16 rounded-full skeleton-shimmer" />
          <div className="h-6 w-16 rounded-full skeleton-shimmer" />
        </div>
        
        <div className="space-y-4">
          <div className="h-4 w-full rounded skeleton-shimmer" />
          <div className="h-4 w-full rounded skeleton-shimmer" />
          <div className="h-4 w-5/6 rounded skeleton-shimmer" />
          <div className="h-4 w-full rounded skeleton-shimmer" />
          <div className="h-4 w-4/5 rounded skeleton-shimmer" />
        </div>
      </div>
    </div>
  );
}
