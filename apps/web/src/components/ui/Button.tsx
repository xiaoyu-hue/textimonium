import { Slot } from '@radix-ui/react-slot';
import type { ButtonHTMLAttributes, ReactNode } from 'react';

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  asChild?: boolean;
  variant?: 'primary' | 'secondary';
  children: ReactNode;
};

export function Button({
  asChild = false,
  variant = 'primary',
  className = '',
  children,
  ...props
}: ButtonProps) {
  const Comp = asChild ? Slot : 'button';
  const base =
    'inline-flex items-center justify-center gap-2 rounded-[var(--radius-control)] px-3 py-1.5 text-sm font-medium transition-colors cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed';
  const style =
    variant === 'primary'
      ? 'bg-[var(--accent)] text-[var(--accent-foreground)] hover:opacity-90 border border-transparent'
      : 'bg-[var(--surface-card)] text-[var(--foreground)] border border-[var(--border)] hover:bg-[var(--surface-muted)]';
  return (
    <Comp className={`${base} ${style} ${className}`} {...props}>
      {children}
    </Comp>
  );
}
