import { X } from 'lucide-react';
import type { ContextResponse } from '../types/evidence';
import { QuoteText } from './evidence/QuoteText';
import { Button } from './ui/Button';

interface ContextViewProps {
  data: ContextResponse;
  onClose: () => void;
}

export function ContextView({ data, onClose }: ContextViewProps) {
  const { start, end } = data.highlight;
  return (
    <section
      aria-label="原文上下文"
      className="rounded-[var(--radius-card)] border border-[var(--border)] bg-[var(--surface-card)] p-4"
    >
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-medium">上下文 · {data.logical_passage}</span>
        <Button variant="secondary" onClick={onClose} aria-label="关闭上下文">
          <X size={14} aria-hidden="true" />
        </Button>
      </div>
      <div className="mt-3 space-y-3">
        {data.passages.map((p) => {
          const localStart = start !== null && start >= p.char_start && start <= p.char_end
            ? start - p.char_start
            : null;
          const localEnd = end !== null && localStart !== null ? end - p.char_start : null;
          const snippet =
            localStart !== null && localEnd !== null
              ? p.body.slice(localStart, localEnd)
              : undefined;
          return (
            <p key={p.logical_passage} className="text-base leading-8" style={{ fontFamily: 'var(--font-quote)' }}>
              <span className="mr-2 text-xs" style={{ fontFamily: 'var(--font-code)', color: 'var(--muted-foreground)' }}>
                {p.logical_passage}
              </span>
              <QuoteText text={p.body} highlight={snippet} />
            </p>
          );
        })}
      </div>
    </section>
  );
}
