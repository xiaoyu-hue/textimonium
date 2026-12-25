import { useState } from 'react';
import type { FormEvent } from 'react';
import { BookMarked, Search } from 'lucide-react';
import { useEvidenceQuery } from './hooks/useQuery';
import { usePassageContext } from './hooks/useContext';
import { useUiStore } from './store/ui';
import { EXAMPLES, ROUTE_LABELS } from './constants/labels';
import { Button } from './components/ui/Button';
import { EvidenceCard } from './components/evidence/EvidenceCard';
import { CollationPanel } from './components/collation/CollationPanel';
import { ContextView } from './components/ContextView';
import { DegradedNotice, ErrorRetry, LoadingSkeleton, RefusalEmpty } from './components/states/States';

export function App() {
  const [input, setInput] = useState('');
  const [submitted, setSubmitted] = useState('');
  const selectedUrn = useUiStore((s) => s.selectedUrn);
  const setSelectedUrn = useUiStore((s) => s.setSelectedUrn);
  const evidence = useEvidenceQuery(submitted);
  const context = usePassageContext(selectedUrn);

  const handleSubmit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const value = input.trim();
    if (!value) return;
    setSelectedUrn(null);
    setSubmitted(value);
  };

  const data = evidence.data;
  const primary = data?.status === 'ok' ? data.groups[0]?.hits[0] : undefined;

  return (
    <div className="mx-auto max-w-5xl px-4 py-6">
      <header className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border)] pb-4">
        <div className="flex items-center gap-2">
          <BookMarked size={20} aria-hidden="true" />
          <h1 className="text-lg font-semibold">文证 · Textimonium</h1>
          <span className="text-xs" style={{ color: 'var(--muted-foreground)' }}>
            公版原典本机证据引擎 · 不总结，只让原文作证
          </span>
        </div>
        <span
          className="rounded-[var(--radius-control)] border border-[var(--border)] px-2 py-0.5 text-xs"
          style={{ background: 'var(--surface-card)', color: 'var(--muted-foreground)' }}
        >
          本地库 · 离线
        </span>
      </header>

      <main className="mt-6 space-y-5">
        <form onSubmit={handleSubmit} className="flex gap-2">
          <label htmlFor="query-input" className="sr-only">
            输入问题或原句
          </label>
          <input
            id="query-input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="输入问题或原句，例如：仁是什么"
            className="flex-1 rounded-[var(--radius-control)] border border-[var(--border)] bg-[var(--surface-card)] px-3 py-2 text-sm"
          />
          <Button type="submit" disabled={!input.trim() || evidence.isFetching}>
            <Search size={15} aria-hidden="true" />
            查证
          </Button>
        </form>

        <div className="flex flex-wrap items-center gap-2 text-xs">
          <span style={{ color: 'var(--muted-foreground)' }}>示例：</span>
          {EXAMPLES.map((example) => (
            <Button
              key={example}
              variant="secondary"
              onClick={() => {
                setInput(example);
                setSelectedUrn(null);
                setSubmitted(example);
              }}
            >
              {example}
            </Button>
          ))}
        </div>

        {evidence.isFetching && <LoadingSkeleton />}
        {evidence.isError && (
          <ErrorRetry
            message={evidence.error instanceof Error ? evidence.error.message : '本机服务错误'}
            onRetry={() => evidence.refetch()}
          />
        )}

        {data?.status === 'refusal' && <RefusalEmpty gapRecorded={data.gap_recorded} />}

        {data?.status === 'ok' && (
          <>
            <div className="flex flex-wrap items-center gap-2">
              {data.degraded && <DegradedNotice />}
              {data.conflict_note && (
                <span
                  role="status"
                  className="rounded-[var(--radius-control)] border border-[var(--border)] px-3 py-1.5 text-xs font-medium"
                  style={{ color: 'var(--conflict)', background: 'var(--surface-card)' }}
                >
                  {data.conflict_note}
                </span>
              )}
            </div>

            {primary && (
              <section aria-label="原本与译本对勘" className="space-y-2">
                <h2 className="text-sm font-medium">原本与译本对勘 · 共用坐标 {primary.logical_passage}</h2>
                <CollationPanel primary={primary} />
              </section>
            )}

            {data.groups.map((group) => (
              <section key={group.route} aria-label={ROUTE_LABELS[group.route] ?? group.route} className="space-y-2">
                <h2 className="text-sm font-medium">
                  {ROUTE_LABELS[group.route] ?? group.route}（{group.hits.length}）
                </h2>
                <div className="space-y-2">
                  {group.hits.map((hit) => (
                    <EvidenceCard
                      key={hit.urn}
                      hit={hit}
                      query={submitted}
                      selected={selectedUrn === hit.urn}
                      onSelect={setSelectedUrn}
                    />
                  ))}
                </div>
              </section>
            ))}
          </>
        )}

        {selectedUrn && context.isFetching && <LoadingSkeleton />}
        {selectedUrn && context.isError && (
          <ErrorRetry
            message={context.error instanceof Error ? context.error.message : '上下文读取失败'}
            onRetry={() => context.refetch()}
          />
        )}
        {selectedUrn && context.data && (
          <ContextView data={context.data} onClose={() => setSelectedUrn(null)} />
        )}
      </main>
    </div>
  );
}

export default App;
