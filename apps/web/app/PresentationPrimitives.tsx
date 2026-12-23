import type { ComponentPropsWithoutRef, ReactNode } from "react";
import styles from "./PresentationPrimitives.module.css";

/**
 * Reusable presentation primitives for the DeepPharma web app.
 *
 * Scope (per DESIGN_SYSTEM.md): these are styling-only wrappers over native
 * elements. They own no state, no timers, no focus management, and no product
 * logic — copy, validation, API behavior, and state transitions stay with the
 * caller. Not included on purpose: Modal/dialog, Sidebar/Nav, and a
 * time-based Toast (the app has no dialog or sidebar, alert details remain
 * inline, and no new behavior may be added); InlineAlert provides the
 * toast-like visual treatment in normal document flow instead.
 */

function classNames(...values: Array<string | false | null | undefined>) {
  return values.filter(Boolean).join(" ");
}

/* ------------------------------------------------------------------ Button */

export type ButtonVariant = "primary" | "secondary";

export type ButtonProps = ComponentPropsWithoutRef<"button"> & {
  /** Primary is the default action style; secondary is the quieter variant. */
  variant?: ButtonVariant;
  /** Marks the control busy: aria-busy + disabled, without changing copy. */
  loading?: boolean;
  /** Renders the control at full container width (login-style forms). */
  fullWidth?: boolean;
};

export function Button({
  variant = "primary",
  loading = false,
  fullWidth = false,
  disabled,
  className,
  children,
  ...rest
}: ButtonProps) {
  return (
    <button
      {...rest}
      disabled={disabled === true || loading}
      aria-busy={loading || undefined}
      className={classNames(
        styles.button,
        variant === "secondary" ? styles.buttonSecondary : styles.buttonPrimary,
        fullWidth ? styles.buttonBlock : null,
        loading ? styles.buttonLoading : null,
        className,
      )}
    >
      {children}
    </button>
  );
}

/* ------------------------------------------------------------- Card / Panel */

export type CardProps = ComponentPropsWithoutRef<"div"> & {
  /** Reduces inner padding for dense groupings (summary-style cards). */
  compact?: boolean;
};

export function Card({ compact = false, className, children, ...rest }: CardProps) {
  return (
    <div
      {...rest}
      className={classNames(styles.card, compact && styles.cardCompact, className)}
    >
      {children}
    </div>
  );
}

type HeadingTag = "h2" | "h3" | "h4";

export type PanelProps = Omit<ComponentPropsWithoutRef<"section">, "children"> & {
  /** Panel heading text (Spanish copy comes from the caller). */
  title: ReactNode;
  /** Heading level; defaults to h3 to match existing section headings. */
  titleLevel?: 2 | 3 | 4;
  /** id for the heading; when set it also becomes the section's label. */
  titleId?: string;
  /** Optional trailing controls rendered in a header row (e.g. a Button). */
  actions?: ReactNode;
  children: ReactNode;
};

export function Panel({
  title,
  titleLevel = 3,
  titleId,
  actions,
  className,
  children,
  ...rest
}: PanelProps) {
  const Heading: HeadingTag = titleLevel === 2 ? "h2" : titleLevel === 4 ? "h4" : "h3";
  return (
    <section
      {...rest}
      aria-labelledby={titleId}
      className={classNames(styles.panel, className)}
    >
      <div className={styles.panelHeader}>
        <Heading id={titleId} className={styles.panelTitle}>
          {title}
        </Heading>
        {actions ? <div className={styles.panelActions}>{actions}</div> : null}
      </div>
      {children}
    </section>
  );
}

/* ----------------------------------------------------------- Input / Select */

export type InputProps = Omit<ComponentPropsWithoutRef<"input">, "children"> & {
  /** Renders a wrapping label with the given text (implicit association). */
  label?: ReactNode;
  /** Helper text; wired via aria-describedby when `id` is provided. */
  hint?: ReactNode;
};

export function Input({ label, hint, id, className, ...rest }: InputProps) {
  const describedBy = [
    rest["aria-describedby"],
    hint && id ? `${id}-hint` : undefined,
  ]
    .filter(Boolean)
    .join(" ") || undefined;
  const control = (
    <input
      {...rest}
      id={id}
      aria-describedby={describedBy}
      className={classNames(styles.control, styles.input, className)}
    />
  );
  if (!label && !hint) return control;
  const Wrapper = label ? "label" : "div";
  return (
    <Wrapper className={styles.field}>
      {label ? <span className={styles.fieldLabel}>{label}</span> : null}
      {control}
      {hint ? (
        <small id={id ? `${id}-hint` : undefined} className={styles.fieldHint}>
          {hint}
        </small>
      ) : null}
    </Wrapper>
  );
}

export type SelectOption = {
  value: string;
  label: string;
  disabled?: boolean;
};

export type SelectProps = Omit<ComponentPropsWithoutRef<"select">, "children"> & {
  /** Optional declarative options; inline <option> children also work. */
  options?: SelectOption[];
  label?: ReactNode;
  hint?: ReactNode;
  children?: ReactNode;
};

export function Select({
  options,
  label,
  hint,
  id,
  className,
  children,
  ...rest
}: SelectProps) {
  const describedBy = [
    rest["aria-describedby"],
    hint && id ? `${id}-hint` : undefined,
  ]
    .filter(Boolean)
    .join(" ") || undefined;
  const control = (
    <select
      {...rest}
      id={id}
      aria-describedby={describedBy}
      className={classNames(styles.control, styles.select, className)}
    >
      {options?.map((option) => (
        <option key={option.value} value={option.value} disabled={option.disabled}>
          {option.label}
        </option>
      ))}
      {children}
    </select>
  );
  if (!label && !hint) return control;
  const Wrapper = label ? "label" : "div";
  return (
    <Wrapper className={styles.field}>
      {label ? <span className={styles.fieldLabel}>{label}</span> : null}
      {control}
      {hint ? (
        <small id={id ? `${id}-hint` : undefined} className={styles.fieldHint}>
          {hint}
        </small>
      ) : null}
    </Wrapper>
  );
}

/* ------------------------------------------------------------ Table / List */

export type TableProps = ComponentPropsWithoutRef<"table"> & {
  /** Table caption; strongly recommended as the accessible name. */
  caption?: ReactNode;
};

export function Table({ caption, className, children, ...rest }: TableProps) {
  return (
    <div className={styles.tableWrap}>
      <table
        {...rest}
        className={classNames(styles.table, className)}
      >
        {caption ? <caption className={styles.tableCaption}>{caption}</caption> : null}
        {children}
      </table>
    </div>
  );
}

export function THead({ className, ...rest }: ComponentPropsWithoutRef<"thead">) {
  return <thead {...rest} className={classNames(styles.thead, className)} />;
}

export function TBody({ className, ...rest }: ComponentPropsWithoutRef<"tbody">) {
  return <tbody {...rest} className={classNames(styles.tbody, className)} />;
}

export function TR({ className, ...rest }: ComponentPropsWithoutRef<"tr">) {
  return <tr {...rest} className={classNames(styles.tr, className)} />;
}

export type THProps = ComponentPropsWithoutRef<"th"> & {
  /** Defaults to "col"; pass scope="row" for row headers. */
  scope?: "col" | "row" | "colgroup" | "rowgroup";
};

export function TH({ scope = "col", className, ...rest }: THProps) {
  return <th {...rest} scope={scope} className={classNames(styles.th, className)} />;
}

export function TD({ className, ...rest }: ComponentPropsWithoutRef<"td">) {
  return <td {...rest} className={classNames(styles.td, className)} />;
}

export type ListProps = ComponentPropsWithoutRef<"ul"> & {
  /** "compact" drops card chrome for dense, divider-based rows. */
  density?: "comfortable" | "compact";
};

export function List({ density = "comfortable", className, ...rest }: ListProps) {
  return (
    <ul
      {...rest}
      className={classNames(
        styles.list,
        density === "compact" && styles.listCompact,
        className,
      )}
    />
  );
}

export function ListItem({ className, ...rest }: ComponentPropsWithoutRef<"li">) {
  return <li {...rest} className={classNames(styles.listItem, className)} />;
}

/* ------------------------------------------------------------------- Badge */

export type BadgeTone = "neutral" | "info" | "success" | "warning" | "danger";

export type BadgeProps = ComponentPropsWithoutRef<"span"> & {
  /** Semantic tone mapped to the existing color triplets. */
  tone?: BadgeTone;
};

const badgeToneClass: Record<BadgeTone, string | false> = {
  neutral: styles.badgeNeutral,
  info: styles.badgeInfo,
  success: styles.badgeSuccess,
  warning: styles.badgeWarning,
  danger: styles.badgeDanger,
};

export function Badge({ tone = "neutral", className, children, ...rest }: BadgeProps) {
  return (
    <span
      {...rest}
      className={classNames(styles.badge, badgeToneClass[tone], className)}
    >
      {children}
    </span>
  );
}

/* ----------------------------------------------------------- InlineAlert */

export type InlineAlertTone = "info" | "success" | "warning" | "danger";

export type InlineAlertProps = ComponentPropsWithoutRef<"div"> & {
  /** Semantic tone mapped to the existing color triplets. */
  tone?: InlineAlertTone;
  /** Optional strong first line (e.g. a short status title). */
  title?: ReactNode;
  /**
   * Live-region role. Defaults to "alert" for danger, "status" otherwise;
   * renders in normal document flow — no timers, no dismissal, no portal.
   */
  role?: "alert" | "status";
};

export function InlineAlert({
  tone = "info",
  title,
  role,
  className,
  children,
  ...rest
}: InlineAlertProps) {
  const toneClass =
    tone === "danger"
      ? styles.alertDanger
      : tone === "success"
        ? styles.alertSuccess
        : tone === "warning"
          ? styles.alertWarning
          : styles.alertInfo;
  return (
    <div
      {...rest}
      role={role ?? (tone === "danger" ? "alert" : "status")}
      className={classNames(styles.inlineAlert, toneClass, className)}
    >
      {title ? <strong className={styles.inlineAlertTitle}>{title}</strong> : null}
      <div>{children}</div>
    </div>
  );
}

/* ------------------------------------------------------------- EmptyState */

export type EmptyStateProps = ComponentPropsWithoutRef<"div"> & {
  /** Optional short heading for the empty result. */
  title?: ReactNode;
  /** Optional call to action rendered below the message. */
  action?: ReactNode;
};

export function EmptyState({
  title,
  action,
  className,
  children,
  ...rest
}: EmptyStateProps) {
  return (
    <div {...rest} className={classNames(styles.emptyState, className)}>
      {title ? <p className={styles.emptyStateTitle}>{title}</p> : null}
      {children ? <div className={styles.emptyStateBody}>{children}</div> : null}
      {action ? <div className={styles.emptyStateAction}>{action}</div> : null}
    </div>
  );
}

/* ------------------------------------------------------ Loading / Skeleton */

export type LoadingProps = ComponentPropsWithoutRef<"p"> & {
  /** Required status message (Spanish copy comes from the caller). */
  children: ReactNode;
};

export function Loading({
  role = "status",
  className,
  children,
  ...rest
}: LoadingProps) {
  return (
    <p {...rest} role={role} className={classNames(styles.loading, className)}>
      {children}
    </p>
  );
}

export type SkeletonProps = {
  /** Number of placeholder lines; minimum 1. Decorative only (aria-hidden). */
  lines?: number;
  className?: string;
};

export function Skeleton({ lines = 3, className }: SkeletonProps) {
  const count = Number.isFinite(lines) ? Math.max(1, Math.floor(lines)) : 1;
  return (
    <div
      aria-hidden="true"
      className={classNames(styles.skeleton, className)}
    >
      {Array.from({ length: count }, (_, index) => (
        <span key={index} className={styles.skeletonBar} />
      ))}
    </div>
  );
}
