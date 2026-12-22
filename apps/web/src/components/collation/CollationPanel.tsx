import { useEffect, useState } from 'react';
import { Group, Panel, Separator } from 'react-resizable-panels';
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

export function CollationPanel({ primary }: { primary: EvidenceHit }) {
  const [narrow, setNarrow] = useState(false);
  useEffect(() => {
    const mq = window.matchMedia('(max-width: 767px)');
    const sync = () => setNarrow(mq.matches);
    sync();
    mq.addEventListener('change', sync);
    return () => mq.removeEventListener('change', sync);
  }, []);

  const counterpart = primary.counterparts[0];
  const titlePrimary = EXPRESSION_LABELS[primary.expression_type] ?? primary.expression_type;
  const titleCounterpart = counterpart
    ? EXPRESSION_LABELS[counterpart.expression_type] ?? counterpart.expression_type
    : '';

  if (!counterpart || narrow) {
    return (
      <div className="space-y-3">
        <Pane hit={primary} title={titlePrimary} />
        {counterpart && <Pane hit={counterpart} title={titleCounterpart} />}
        {!counterpart && (
          <p className="text-xs" style={{ color: 'var(--muted-foreground)' }}>
            此版本在该坐标无对应段落，不跨坐标借用。
          </p>
        )}
      </div>
    );
  }

  return (
    <div className="h-64">
      <Group orientation="horizontal" defaultLayout={{ primary: 50, counterpart: 50 }}>
        <Panel id="primary" minSize="25%">
          <Pane hit={primary} title={titlePrimary} />
        </Panel>
        <Separator id="sep" className="w-2 bg-transparent" aria-label="调整对勘栏宽度" />
        <Panel id="counterpart" minSize="25%">
          <Pane hit={counterpart} title={titleCounterpart} />
        </Panel>
      </Group>
    </div>
  );
}
