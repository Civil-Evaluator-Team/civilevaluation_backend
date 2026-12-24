import type { ButtonHTMLAttributes, HTMLAttributes, ReactNode } from 'react'

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: 'primary' | 'outline' | 'text'
  compact?: boolean
}

export function Button({ variant = 'primary', compact = false, className = '', type = 'button', ...props }: ButtonProps) {
  const classes = [
    variant === 'primary' ? 'primary-button' : variant === 'outline' ? 'outline-button' : 'text-button',
    compact && variant === 'primary' ? 'compact' : '',
    className,
  ].filter(Boolean).join(' ')
  return <button {...props} type={type} className={classes} />
}

export function Card({ className = '', children, ...props }: HTMLAttributes<HTMLElement>) {
  return <section {...props} className={['ce-card', className].filter(Boolean).join(' ')}>{children}</section>
}

export function FormField({ label, hint, required = false, children, className = '' }: {
  label: string
  hint?: string
  required?: boolean
  children: ReactNode
  className?: string
}) {
  return <label className={['ce-form-field', className].filter(Boolean).join(' ')}>
    <span>{label}{required && <span className="required-mark" aria-hidden="true"> *</span>}</span>
    {children}
    {hint && <small>{hint}</small>}
  </label>
}

export type DataTableColumn = { key: string; label: string; align?: 'left' | 'right' }

export function DataTable({ columns, rows, caption, rowKey }: {
  columns: DataTableColumn[]
  rows: Array<Record<string, ReactNode> & { id?: string | number }>
  caption?: string
  rowKey?: (row: Record<string, ReactNode> & { id?: string | number }, index: number) => string | number
}) {
  return <div className="ce-data-table-wrap"><table className="ce-data-table">
    {caption && <caption>{caption}</caption>}
    <thead><tr>{columns.map((column) => <th key={column.key} scope="col" className={column.align === 'right' ? 'is-right' : undefined}>{column.label}</th>)}</tr></thead>
    <tbody>{rows.map((row, index) => <tr key={rowKey?.(row, index) ?? row.id ?? index}>{columns.map((column) => <td key={column.key} className={column.align === 'right' ? 'is-right' : undefined}>{row[column.key]}</td>)}</tr>)}</tbody>
  </table></div>
}