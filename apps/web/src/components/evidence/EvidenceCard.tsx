import { useState } from 'react';
import { BookOpen, Check, Copy } from 'lucide-react';
import type { EvidenceHit } from '../../types/evidence';
import { getCitation } from '../../api/client';
import { EXPRESSION_LABELS, LICENSE_LABELS } from '../../constants/labels';
import { QuoteText } from './QuoteText';
import { Button } from '../ui/Button';

interface EvidenceCardProps {
  hit: EvidenceHit;
  query: string;
  selected: boolean;
  onSelect: (urn: string) => void;
}

export function EvidenceCard({ hit, query, selected, onSelect }: EvidenceCardProps) {
  const isTranslation = hit.expression_type === 'translation';
  const label = EXPRESSION_LABELS[hit.expression_type] ?? hit.expression_type;
  const [copied, setCopied] = useState(false);
  const highlight = query.length >= 3 && hit.quote.includes(query) ? query : undefined;

  async function copyCitation() {
    const { text } = await getCitation(hit.urn);
    await navigator.clipboard.writeText(text);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 2000);
  }
  return (
    <article
      className="rounded-[var(--radius-card)] border bg-[var(--surface-card)] p-4"
      style={{ borderColor: selected ? 'var(--accent)' : 'var(--border)' }}
    >
      <div className="flex flex-wrap items-center gap-2 text-xs">
        <span
          className="rounded-[var(--radius-control)] px-2 py-0.5 font-medium"
          style={{
            background: 'var(--surface-muted)',
            color: isTranslation ? 'var(--translation)' : 'var(--original)',
          }}
        >
          {label}
        </span>
        <span style={{ color: 'var(--muted-foreground)' }}>{hit.language}</span>
        {hit.translator && <span>译者：{hit.translator}</span>}
        <span style={{ color: 'var(--muted-foreground)' }}>
          {LICENSE_LABELS[hit.license_status] ?? hit.license_status}
        </span>
        <span className="inline-flex items-center gap-1" style={{ color: 'var(--translation)' }}>
          <Check size={12} aria-hidden="true" />
          {isTranslation ? '译文 · 逐字命中' : '逐字命中'}
        </span>
      </div>
      <p
        className="mt-3 text-base leading-8"
        style={{ fontFamily: 'var(--font-quote)' }}
      >
        <QuoteText text={hit.quote} highlight={highlight} />
      </p>
      <div className="mt-3 flex flex-wrap items-center justify-between gap-2 text-xs">
        <span className="break-all" style={{ fontFamily: 'var(--font-code)', color: 'var(--muted-foreground)' }}>
          {hit.work_title} · {hit.urn} · 偏移 {hit.char_start}-{hit.char_end}
        </span>
        <div className="flex flex-wrap gap-2">
          <Button variant="secondary" onClick={copyCitation} aria-label="复制可回查引文">
            <Copy size={14} aria-hidden="true" />
            {copied ? '已复制' : '复制引文'}
          </Button>
          <Button variant="secondary" onClick={() => onSelect(hit.urn)}>
            <BookOpen size={14} aria-hidden="true" />
            查看上下文
          </Button>
        </div>
      </div>
    </article>
  );
}
