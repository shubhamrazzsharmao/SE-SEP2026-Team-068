/**
 * Shared skeleton and empty-state wrappers for chart components.
 */
import { EmptyState } from "@/app/empty-state";

export function ChartSkeleton() {
  return (
    <div className="animate-pulse">
      <div className="h-[200px] rounded-2xl bg-paper-hero" />
    </div>
  );
}

export function ChartEmpty({ message }: { message: string }) {
  return <EmptyState title="No data" text={message} />;
}
