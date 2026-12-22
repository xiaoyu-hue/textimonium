import { Fragment } from 'react';

interface QuoteTextProps {
  text: string;
  highlight?: string;
}

/** 以 React 文本节点切分高亮，禁止拼接 HTML，保证逐字保真与防 XSS。 */
export function QuoteText({ text, highlight }: QuoteTextProps) {
  if (!highlight || !text.includes(highlight)) {
    return <span>{text}</span>;
  }
  const parts: Array<{ value: string; marked: boolean }> = [];
  let cursor = 0;
  let index = text.indexOf(highlight, cursor);
  while (index >= 0) {
    if (index > cursor) {
      parts.push({ value: text.slice(cursor, index), marked: false });
    }
    parts.push({ value: highlight, marked: true });
    cursor = index + highlight.length;
    index = text.indexOf(highlight, cursor);
  }
  if (cursor < text.length) {
    parts.push({ value: text.slice(cursor), marked: false });
  }
  return (
    <span>
      {parts.map((part, i) => (
        <Fragment key={i}>
          {part.marked ? (
            <mark
              style={{
                background: 'var(--surface-muted)',
                color: 'var(--foreground)',
                padding: '0 2px',
              }}
            >
              {part.value}
            </mark>
          ) : (
            part.value
          )}
        </Fragment>
      ))}
    </span>
  );
}
