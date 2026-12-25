import type { EvidenceHit } from '../../types/evidence';
import { EXPRESSION_LABELS, LICENSE_LABELS } from '../../constants/labels';
import { QuoteText } from '../evidence/QuoteText';

interface PaneProps {
  hit: EvidenceHit;
  title: string;
}

function Pane({ hit, title }: PaneProps) {
  return (
    <section className="flex h-full flex-col rounded-[var(--radius-card)] border border-[var(--border)] bg-[var(--surface-card)] p-4">
      <div className="flex flex-wrap items-center gap-2 text-xs">
        <span
          className="rounded-[var(--radius-control)] px-2 py-0.5 font-medium"
          style={{
            background: 'var(--surface-muted)',
            color: hit.expression_type === 'translation' ? 'var(--translation)' : 'var(--original)',
          }}
        >
          {title}
        </span>
        <span style={{ color: 'var(--muted-foreground)' }}>
          {LICENSE_LABELS[hit.license_status] ?? hit.license_status}
        </span>
        <span style={{ color: 'var(--muted-foreground)' }}>{hit.language}</span>
      </div>
      <p className="mt-3 flex-1 text-base leading-8" style={{ fontFamily: 'var(--font-quote)' }}>
        <QuoteText text={hit.quote} />
      </p>
      <p className="mt-3 break-all text-xs" style={{ fontFamily: 'var(--font-code)', color: 'var(--muted-foreground)' }}>
        {hit.urn}
      </p>
    </section>
  );
}

/** 桌面双栏并排，窄于 768px 上下堆叠；高度随内容自适应，不裁切长译本。 */
export function CollationPanel({ primary }: { primary: EvidenceHit }) {
  const counterpart = primary.counterparts[0];
  const titlePrimary = EXPRESSION_LABELS[primary.expression_type] ?? primary.expression_type;
  const titleCounterpart = counterpart
    ? EXPRESSION_LABELS[counterpart.expression_type] ?? counterpart.expression_type
    : '';

  return (
    <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
      <Pane hit={primary} title={titlePrimary} />
      {counterpart ? (
        <Pane hit={counterpart} title={titleCounterpart} />
      ) : (
        <p className="rounded-[var(--radius-card)] border border-[var(--border)] bg-[var(--surface-card)] p-4 text-xs" style={{ color: 'var(--muted-foreground)' }}>
          此版本在该坐标无对应段落，不跨坐标借用。
        </p>
      )}
    </div>
  );
}
