import { useEffect } from "react";
import {
  Brain,
  Crosshair,
  Handshake,
  MapPin,
  Sparkle,
  Target,
  X,
} from "@phosphor-icons/react";
import { api } from "../api/client";
import { useWorldStore } from "../store/useWorldStore";

const TRAIT_LABELS: Record<string, string> = {
  curiosity: "Curiosity",
  sociability: "Sociability",
  empathy: "Empathy",
  conscientiousness: "Conscientiousness",
  independence: "Independence",
  risk_tolerance: "Risk Tolerance",
};

function MetricBar({
  label,
  value,
  color,
  invertHint,
}: {
  label: string;
  value: number;
  color: string;
  invertHint?: string;
}) {
  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-center justify-between">
        <span className="caption-4 text-white/70">{label}</span>
        <span className="caption-4 font-mono text-white/90">
          {Math.round(value)}%{invertHint ? ` ${invertHint}` : ""}
        </span>
      </div>
      <div className="h-1.5 w-full rounded-full bg-[#313131] overflow-hidden">
        <div
          className="h-full rounded-full echo-transition"
          style={{ width: `${Math.max(2, Math.min(100, value))}%`, backgroundColor: color }}
        />
      </div>
    </div>
  );
}

export function CharacterInspector() {
  const world = useWorldStore((s) => s.world);
  const selectedId = useWorldStore((s) => s.selectedResidentId);
  const selectedDetail = useWorldStore((s) => s.selectedDetail);
  const followSelected = useWorldStore((s) => s.followSelected);
  const locations = useWorldStore((s) => s.locations);
  const setSelectedDetail = useWorldStore((s) => s.setSelectedDetail);
  const selectResident = useWorldStore((s) => s.selectResident);
  const setFollowSelected = useWorldStore((s) => s.setFollowSelected);
  const setSidePanel = useWorldStore((s) => s.setSidePanel);

  const liveResident = world?.residents.find((r) => r.id === selectedId) ?? null;

  useEffect(() => {
    if (!selectedId) {
      setSelectedDetail(null);
      return;
    }
    let cancelled = false;
    const load = () => {
      api
        .getResidentDetail(selectedId)
        .then((d) => {
          if (!cancelled) setSelectedDetail(d);
        })
        .catch(() => undefined);
    };
    load();
    const timer = window.setInterval(load, 2600);
    return () => {
      cancelled = true;
      clearInterval(timer);
    };
  }, [selectedId, setSelectedDetail]);

  if (!liveResident) {
    return (
      <aside className="fixed top-20 right-3 bottom-3 w-[340px] z-20 echo-panel rounded-2xl p-4 flex flex-col items-center justify-center text-center gap-2">
        <p className="title-3 text-white/85">Select a resident</p>
        <p className="caption-5 text-white/50">
          Click any villager inside Echovale to inspect their personality, goals, memories, and bonds.
        </p>
      </aside>
    );
  }

  const locName =
    locations.find((l) => l.id === liveResident.current_location)?.name ?? liveResident.current_location;
  const hungerColor =
    liveResident.needs.hunger > 68
      ? "#f87171"
      : liveResident.needs.hunger > 42
        ? "#e8a849"
        : "#34d399";
  const energyColor = liveResident.needs.energy < 30 ? "#f87171" : "#60a5fa";
  const socialColor = liveResident.needs.social < 35 ? "#e8a849" : "#34d399";

  const sourceBadge =
    liveResident.last_decision_source === "ai"
      ? { label: "AI Planned", bg: "bg-violet-500/20 text-violet-300 border-violet-400/30" }
      : liveResident.last_decision_source === "fallback"
        ? { label: "Fallback", bg: "bg-amber-500/20 text-amber-300 border-amber-400/30" }
        : { label: "Rules", bg: "bg-emerald-500/15 text-emerald-300 border-emerald-400/30" };

  return (
    <aside className="fixed top-20 right-3 bottom-3 w-[348px] max-w-[92vw] z-20 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      {/* Header */}
      <div className="p-4 border-b border-white/10 flex items-start justify-between gap-2">
        <div className="flex items-center gap-3 min-w-0">
          <div
            className="w-10 h-10 rounded-xl shrink-0 border border-white/15 flex items-center justify-center title-3 text-[#f5f3ee]"
            style={{ backgroundColor: liveResident.appearance.primary_color }}
          >
            {liveResident.name[0]}
          </div>
          <div className="min-w-0">
            <h2 className="title-3 text-[#f5f3ee] truncate">{liveResident.name}</h2>
            <p className="caption-4 text-[#e8a849] truncate">{liveResident.profession}</p>
          </div>
        </div>
        <div className="flex items-center gap-1">
          <button
            type="button"
            onClick={() => {
              const next = !followSelected;
              setFollowSelected(next);
              if (next) selectResident(liveResident.id, true);
            }}
            className={`p-1.5 rounded-lg border echo-transition ${
              followSelected
                ? "bg-[#e8a849] text-[#131209] border-[#e8a849]"
                : "bg-[#1f1f1f] text-white/70 border-white/10 hover:bg-[#313131]"
            }`}
            title="Follow resident camera"
          >
            <Crosshair size={14} />
          </button>
          <button
            type="button"
            aria-label="Collapse inspector"
            onClick={() => setSidePanel("none")}
            className="p-1.5 rounded-lg bg-[#1f1f1f] text-white/60 border border-white/10 hover:bg-[#313131] hover:text-white echo-transition"
            title="Collapse inspector"
          >
            <X size={14} />
          </button>
        </div>
      </div>

      {/* Scrollable Body */}
      <div className="flex-1 overflow-y-auto p-3 flex flex-col gap-3">
        {/* Live Activity & Location */}
        <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-1.5 caption-4 text-white/65">
              <MapPin size={13} className="text-[#e8a849]" />
              <span>{locName}</span>
            </div>
            <span className={`caption-4 px-2 py-0.5 rounded-full border ${sourceBadge.bg}`}>
              {sourceBadge.label}
            </span>
          </div>
          <p className="body-5 text-[#f5f3ee]">{liveResident.activity_label}</p>
          {liveResident.intent_summary && (
            <p className="caption-5 text-white/60">{liveResident.intent_summary}</p>
          )}
          <div className="flex items-center gap-2 pt-1">
            <span className="caption-5 px-2 py-0.5 rounded-md bg-[#272727] border border-white/10 text-white/80 capitalize">
              Mood: {liveResident.mood}
            </span>
            <span className="caption-5 px-2 py-0.5 rounded-md bg-[#272727] border border-white/10 text-white/65 capitalize">
              {liveResident.is_moving ? "Walking" : liveResident.current_activity.replace("_", " ")}
            </span>
          </div>
        </div>

        {/* Needs */}
        <div className="echo-card rounded-xl p-3 flex flex-col gap-2.5">
          <span className="title-5 text-white/55 uppercase tracking-wider">Vital Needs</span>
          <MetricBar
            label="Hunger"
            value={liveResident.needs.hunger}
            color={hungerColor}
            invertHint={liveResident.needs.hunger > 65 ? "hungry" : "fed"}
          />
          <MetricBar label="Energy" value={liveResident.needs.energy} color={energyColor} />
          <MetricBar label="Social" value={liveResident.needs.social} color={socialColor} />
        </div>

        {/* Goals */}
        <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
          <div className="flex items-center gap-1.5 title-5 text-white/55 uppercase tracking-wider">
            <Target size={13} />
            <span>Goals</span>
          </div>
          <div>
            <span className="caption-5 text-white/45">Immediate</span>
            <p className="caption-4 text-[#f5f3ee] mt-0.5">{liveResident.short_term_goal}</p>
          </div>
          <div>
            <span className="caption-5 text-white/45">Long Term</span>
            <p className="caption-5 text-white/75 mt-0.5">{liveResident.long_term_goal}</p>
          </div>
        </div>

        {/* Personality */}
        <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
          <div className="flex items-center gap-1.5 title-5 text-white/55 uppercase tracking-wider">
            <Sparkle size={13} />
            <span>Personality</span>
          </div>
          <div className="grid grid-cols-2 gap-x-3 gap-y-2">
            {Object.entries(liveResident.personality).map(([key, val]) => (
              <div key={key} className="flex flex-col gap-1">
                <div className="flex justify-between">
                  <span className="caption-5 text-white/65">{TRAIT_LABELS[key] ?? key}</span>
                  <span className="caption-5 font-mono text-white/85">{Math.round(val * 100)}</span>
                </div>
                <div className="h-1 rounded-full bg-[#313131] overflow-hidden">
                  <div
                    className="h-full rounded-full bg-[#e8a849]"
                    style={{ width: `${Math.round(val * 100)}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Top Relationships */}
        {selectedDetail && (
          <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
            <div className="flex items-center gap-1.5 title-5 text-white/55 uppercase tracking-wider">
              <Handshake size={13} />
              <span>Bonds</span>
            </div>
            <div className="flex flex-col gap-1.5">
              {selectedDetail.relationships.slice(0, 5).map((rel) => {
                const other = world?.residents.find((x) => x.id === rel.to_id);
                if (!other) return null;
                const avg = Math.round(
                  0.3 * rel.trust + 0.25 * rel.familiarity + 0.25 * rel.affinity + 0.2 * rel.respect
                );
                return (
                  <button
                    key={rel.to_id}
                    type="button"
                    onClick={() => selectResident(other.id, true)}
                    className="flex items-center justify-between px-2 py-1.5 rounded-lg bg-[#272727] hover:bg-[#313131] border border-white/5 echo-transition text-left"
                  >
                    <div className="flex items-center gap-2 min-w-0">
                      <span
                        className="w-2 h-2 rounded-full shrink-0"
                        style={{ backgroundColor: other.appearance.accent_color }}
                      />
                      <span className="caption-4 text-[#f5f3ee] truncate">{other.name}</span>
                    </div>
                    <span
                      className={`caption-4 font-mono ${
                        avg >= 70 ? "text-emerald-400" : avg >= 52 ? "text-[#e8a849]" : "text-rose-400"
                      }`}
                    >
                      {avg}
                    </span>
                  </button>
                );
              })}
            </div>
          </div>
        )}

        {/* Memory Summary & Episodic History */}
        {selectedDetail && (
          <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
            <div className="flex items-center gap-1.5 title-5 text-white/55 uppercase tracking-wider">
              <Brain size={13} />
              <span>Memories</span>
            </div>
            <p className="caption-5 text-white/70 bg-[#181818] border border-white/5 rounded-lg p-2">
              {selectedDetail.memory_summary.summary_text}
            </p>
            <div className="flex flex-col gap-1.5">
              {selectedDetail.memories.slice(0, 6).map((m) => (
                <div
                  key={m.id}
                  className="p-2 rounded-lg bg-[#272727] border border-white/5 flex flex-col gap-1"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="caption-5 capitalize text-[#e8a849]">
                      {m.event_type.replace("_", " ")}
                    </span>
                    <span className="caption-5 font-mono text-white/45">
                      Day {m.day} · Imp {m.importance}
                    </span>
                  </div>
                  <p className="caption-5 text-white/85">{m.summary}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </aside>
  );
}
