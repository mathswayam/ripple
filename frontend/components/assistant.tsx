import { Fragment, useEffect, useRef, useState } from "react";
import SpeechRecognition, {
  useSpeechRecognition,
} from "react-speech-recognition";
import {
  ArrowRight,
  Ban,
  ChevronRight,
  CircleAlert,
  CircleCheck,
  CircleDashed,
  CircleHelp,
  CircleX,
  Clock3,
  Loader2,
  Mic,
} from "lucide-react";
import type { Package, PackageItem } from "./types";

const day = (d?: string | null) =>
  d
    ? new Intl.DateTimeFormat("en-US", {
        month: "short",
        day: "numeric",
      })
        .format(new Date(d + "T12:00:00"))
        .replace(" ", "\u00a0")
    : null;
const usd = (v?: string | null) =>
  v == null
    ? ""
    : new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: "USD",
      }).format(Number(v));

const statusIcon: Record<Package["status"], typeof CircleX> = {
  NOT_FEASIBLE_AS_PLANNED: CircleX,
  AT_RISK: CircleAlert,
  OPEN_QUESTIONS: CircleHelp,
  ON_TRACK: CircleCheck,
  INCOMPLETE: CircleDashed,
};

// Joins the non-empty parts of an item's detail line with a middle dot.
function Meta({ parts }: { parts: React.ReactNode[] }) {
  const shown = parts.filter(Boolean);
  return (
    <small>
      {shown.map((part, i) => (
        <Fragment key={i}>
          {i > 0 && " · "}
          {part}
        </Fragment>
      ))}
    </small>
  );
}

function Voice({
  text,
  onText,
  disabled,
}: {
  text: string;
  onText: (value: string) => void;
  disabled: boolean;
}) {
  const {
    transcript,
    listening,
    resetTranscript,
    browserSupportsSpeechRecognition,
  } = useSpeechRecognition();
  const base = useRef("");
  useEffect(() => {
    if (listening) onText((base.current + " " + transcript).trim());
  }, [transcript, listening, onText]);
  if (!browserSupportsSpeechRecognition) return null;
  return (
    <button
      type="button"
      className={`button ghost mic ${listening ? "on" : ""}`}
      disabled={disabled}
      aria-pressed={listening}
      onClick={() => {
        if (listening) return void SpeechRecognition.stopListening();
        base.current = text;
        resetTranscript();
        void SpeechRecognition.startListening({
          continuous: true,
          language: "en-US",
        });
      }}
    >
      {listening ? (
        <span className="rec-dot" aria-hidden="true" />
      ) : (
        <Mic size={15} aria-hidden="true" />
      )}
      {listening ? "Stop" : "Speak"}
    </button>
  );
}

function Items({
  title,
  icon,
  tone,
  items,
  render,
  onOpen,
}: {
  title: string;
  icon: React.ReactNode;
  tone: string;
  items: PackageItem[];
  render: (item: PackageItem) => React.ReactNode;
  onOpen: (id: string) => void;
}) {
  if (!items.length) return null;
  return (
    <section className={`pack-col ${tone}`}>
      <h3>
        {icon}
        {title}
        <span className="count">{items.length}</span>
      </h3>
      <ul>
        {items.map((item) => (
          <li key={item.id}>
            <button className="pack-item" onClick={() => onOpen(item.id)}>
              <span>
                <b>{item.text}</b>
                {render(item)}
              </span>
              <ChevronRight size={16} aria-hidden="true" />
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function Assistant({
  pkg,
  said,
  busy,
  readOnly,
  text,
  onText,
  onAsk,
  onMove,
  onOpen,
}: {
  pkg: Package;
  said: string | null;
  busy: boolean;
  readOnly: boolean;
  text: string;
  onText: (value: string) => void;
  onAsk: () => Promise<unknown>;
  onMove: (date: string) => void;
  onOpen: (id: string) => void;
}) {
  const [asked, setAsked] = useState(false);
  const Icon = statusIcon[pkg.status];
  const money = [
    { value: pkg.money.not_with_funds, label: "not allowed", tone: "fail" },
    {
      value: pkg.money.needs_approval,
      label: "needs approval",
      tone: "action",
    },
    { value: pkg.money.avoidable, label: "avoidable", tone: "muted" },
  ].filter((m) => Number(m.value) > 0);
  return (
    <div className="assistant">
      <form
        className="ask"
        onSubmit={(ev) => {
          ev.preventDefault();
          if (!text.trim() || busy || readOnly) return;
          void SpeechRecognition.stopListening();
          setAsked(true);
          void onAsk().finally(() => setAsked(false));
        }}
      >
        <label htmlFor="ask-text">What are you planning?</label>
        <div className="composer">
          <textarea
            id="ask-text"
            name="plan"
            rows={3}
            autoComplete="off"
            value={text}
            disabled={readOnly}
            placeholder={
              said
                ? "Add a detail or change something…"
                : "Fall carnival on the lawn Nov 15, about 120 students, food from Pine & Plate, free shirts, a bounce house, SGA funds…"
            }
            onChange={(ev) => onText(ev.target.value)}
            onKeyDown={(ev) => {
              if (ev.key === "Enter" && (ev.metaKey || ev.ctrlKey))
                ev.currentTarget.form?.requestSubmit();
            }}
          />
          <div className="composer-bar">
            <Voice text={text} onText={onText} disabled={busy || readOnly} />
            <button
              type="submit"
              className="button primary"
              disabled={busy || readOnly || !text.trim()}
            >
              {busy && asked ? (
                <Loader2 size={15} className="spin" aria-hidden="true" />
              ) : (
                <ArrowRight size={15} aria-hidden="true" />
              )}
              {busy && asked ? "Checking…" : "Check my plan"}
            </button>
          </div>
        </div>
      </form>
      <section
        className={`package ${pkg.status.toLowerCase()}`}
        aria-label="Your plan"
        aria-busy={busy}
      >
        {said && (
          <p className="you-said">
            <span>You</span>
            <q>{said}</q>
          </p>
        )}
        <div className="pack-head">
          <span className="pack-icon" aria-hidden="true">
            <Icon size={20} />
          </span>
          <div aria-live="polite">
            <h2 data-testid="feasibility-status">{pkg.title}</h2>
            <p>{pkg.headline}</p>
          </div>
          {pkg.earliest_date && (
            <button
              className="button primary"
              disabled={busy || readOnly}
              onClick={() => onMove(pkg.earliest_date!)}
            >
              Move to {day(pkg.earliest_date)}
              <ArrowRight size={15} aria-hidden="true" />
            </button>
          )}
        </div>
        {pkg.missing.length > 0 && (
          <p className="pack-missing">
            <b>Still need:</b> {pkg.missing.map((m) => m.question).join(" · ")}
          </p>
        )}
        {money.length > 0 && (
          <div className="pack-money">
            {money.map((m) => (
              <div className={`money ${m.tone}`} key={m.label}>
                <b>{usd(m.value)}</b> <span>{m.label}</span>
              </div>
            ))}
          </div>
        )}
        <div className="pack-grid">
          <Items
            title="Do next"
            icon={<Clock3 size={15} aria-hidden="true" />}
            tone="action"
            items={pkg.do_next}
            onOpen={onOpen}
            render={(i) => (
              <Meta
                parts={[
                  i.office,
                  i.due ? (
                    i.late ? (
                      <span className="late">Late · {day(i.due)}</span>
                    ) : (
                      `By ${day(i.due)}`
                    )
                  ) : null,
                ]}
              />
            )}
          />
          <Items
            title="Not with university money"
            icon={<Ban size={15} aria-hidden="true" />}
            tone="fail"
            items={pkg.not_allowed}
            onOpen={onOpen}
            render={(i) => <Meta parts={[usd(i.amount)]} />}
          />
          <Items
            title="Ask first"
            icon={<CircleHelp size={15} aria-hidden="true" />}
            tone="unknown"
            items={pkg.ask_first}
            onOpen={onOpen}
            render={(i) => (
              <Meta
                parts={[
                  i.office,
                  i.recheck ? (
                    <span className="recheck">
                      Re-check last year&apos;s answer
                    </span>
                  ) : null,
                ]}
              />
            )}
          />
        </div>
      </section>
    </div>
  );
}
