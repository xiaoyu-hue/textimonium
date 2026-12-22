import { AlertCircle, RotateCcw, SearchX } from 'lucide-react';
import { Button } from '../ui/Button';
import { DEGRADED_MESSAGE, EMPTY_MESSAGE } from '../../constants/labels';

export function LoadingSkeleton() {
  return (
    <section aria-busy="true" aria-label="正在检索原典" className="space-y-3">
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          className="h-20 rounded-[var(--radius-card)] border border-[var(--border)] animate-pulse"
          style={{ background: 'var(--surface-muted)' }}
        />
      ))}
    </section>
  );
}

export function ErrorRetry({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <section
      role="alert"
      className="rounded-[var(--radius-card)] border border-[var(--border)] bg-[var(--surface-card)] p-4"
    >
      <div className="flex items-center gap-2 font-medium">
        <AlertCircle size={16} aria-hidden="true" />
        <span>检索未能完成</span>
      </div>
      <p className="mt-1 text-sm" style={{ color: 'var(--muted-foreground)' }}>
        {message}
      </p>
      <div className="mt-3">
        <Button variant="secondary" onClick={onRetry}>
          <RotateCcw size={14} aria-hidden="true" />
          重试
        </Button>
      </div>
    </section>
  );
}

export function RefusalEmpty({ gapRecorded }: { gapRecorded: boolean }) {
  return (
    <section
      role="status"
      className="rounded-[var(--radius-card)] border border-[var(--border)] bg-[var(--surface-card)] p-6 text-center"
    >
      <SearchX size={20} aria-hidden="true" className="mx-auto" />
      <p className="mt-2 font-medium">{EMPTY_MESSAGE}</p>
      {gapRecorded && (
        <p className="mt-1 text-xs" style={{ color: 'var(--muted-foreground)' }}>
          本次查询已记录至缺口清单
        </p>
      )}
    </section>
  );
}

export function DegradedNotice() {
  return (
    <div
      role="status"
      className="rounded-[var(--radius-control)] border border-[var(--border)] px-3 py-1.5 text-xs"
      style={{ background: 'var(--surface-muted)', color: 'var(--muted-foreground)' }}
    >
      {DEGRADED_MESSAGE}；逐字校验按原文用字执行，不做简繁转换。
    </div>
  );
}
