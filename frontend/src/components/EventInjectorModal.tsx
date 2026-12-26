import { useState } from "react";
import {
  CloudRain,
  Compass,
  Fire,
  MagnifyingGlass,
  Sparkle,
  X,
} from "@phosphor-icons/react";
import { api } from "../api/client";
import type { WorldEventType } from "../types/simulation";
import { useWorldStore } from "../store/useWorldStore";

const PRESETS: {
  type: WorldEventType;
  label: string;
  desc: string;
  icon: typeof CloudRain;
  accent: string;
}[] = [
  {
    type: "rainfall",
    label: "Unexpected Rainfall",
    desc: "Triggers live rain across Echovale; cautious residents shelter while scouts inspect the brook.",
    icon: CloudRain,
    accent: "text-sky-400",
  },
  {
    type: "resource_shortage",
    label: "Resource Shortage",
    desc: "Cuts food and timber reserves, prompting urgent gathering and debate.",
    icon: Fire,
    accent: "text-rose-400",
  },
  {
    type: "opportunity",
    label: "New Opportunity",
    desc: "A valley trade opportunity draws curious and bold residents to investigate.",
    icon: Compass,
    accent: "text-emerald-400",
  },
  {
    type: "lost_object",
    label: "Lost Heirloom Object",
    desc: "Spawns a glowing keepsake marker in Echovale for residents to search and return.",
    icon: MagnifyingGlass,
    accent: "text-[#e8a849]",
  },
  {
    type: "community_gathering",
    label: "Community Gathering",
    desc: "Strings festival lanterns around Town Square and invites villagers to celebrate.",
    icon: Sparkle,
    accent: "text-violet-400",
  },
];

export function EventInjectorModal() {
  const setActiveModal = useWorldStore((s) => s.setActiveModal);
  const setWorld = useWorldStore((s) => s.setWorld);
  const [selected, setSelected] = useState<WorldEventType>("rainfall");
  const [severity, setSeverity] = useState<"low" | "medium" | "high">("medium");
  const [duration, setDuration] = useState(120);
  const [description, setDescription] = useState("");
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState<string | null>(null);

  const handleInject = async () => {
    setBusy(true);
    setFeedback(null);
    try {
      const res = await api.injectEvent({
        event_type: selected,
        severity,
        duration_minutes: duration,
        description: description.trim() || undefined,
      });
      setWorld(res.world);
      setFeedback("Event injected. Residents are reacting independently.");
      window.setTimeout(() => setActiveModal("none"), 900);
    } catch (e) {
      setFeedback(`Failed: ${(e as Error).message}`);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/65 backdrop-blur-sm p-4">
      <div className="w-full max-w-lg echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
        <div className="p-4 border-b border-white/10 flex items-center justify-between">
          <div>
            <h2 className="title-2 text-[#f5f3ee]">Inject World Event</h2>
            <p className="caption-5 text-white/55">
              Introduce an unexpected shift and watch Echovale adapt autonomously.
            </p>
          </div>
          <button
            type="button"
            aria-label="Close event injector"
            onClick={() => setActiveModal("none")}
            className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white hover:bg-[#313131]"
          >
            <X size={16} />
          </button>
        </div>

        <div className="p-4 flex flex-col gap-3">
          <div className="flex flex-col gap-2">
            {PRESETS.map((p) => {
              const Icon = p.icon;
              const active = selected === p.type;
              return (
                <button
                  key={p.type}
                  type="button"
                  onClick={() => setSelected(p.type)}
                  className={`p-3 rounded-xl border text-left flex items-start gap-3 echo-transition ${
                    active
                      ? "bg-[#272727] border-[#e8a849]"
                      : "bg-[#1f1f1f] border-white/10 hover:bg-[#272727]"
                  }`}
                >
                  <Icon size={20} weight="duotone" className={`${p.accent} shrink-0 mt-0.5`} />
                  <div>
                    <div className="title-4 text-[#f5f3ee]">{p.label}</div>
                    <div className="caption-5 text-white/60 mt-0.5">{p.desc}</div>
                  </div>
                </button>
              );
            })}
          </div>

          <div className="grid grid-cols-2 gap-3 pt-1">
            <label className="flex flex-col gap-1">
              <span className="caption-4 text-white/65">Severity</span>
              <select
                value={severity}
                onChange={(e) => setSeverity(e.target.value as "low" | "medium" | "high")}
                className="bg-[#1f1f1f] border border-white/10 rounded-lg px-2.5 py-2 body-6 text-[#f5f3ee] focus:outline-none focus:border-[#e8a849]"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </label>
            <label className="flex flex-col gap-1">
              <span className="caption-4 text-white/65">Duration (sim min)</span>
              <input
                type="number"
                min={20}
                max={720}
                value={duration}
                onChange={(e) => setDuration(Number(e.target.value) || 120)}
                className="bg-[#1f1f1f] border border-white/10 rounded-lg px-2.5 py-2 font-mono body-6 text-[#f5f3ee] focus:outline-none focus:border-[#e8a849]"
              />
            </label>
          </div>

          <label className="flex flex-col gap-1">
            <span className="caption-4 text-white/65">Optional note</span>
            <input
              type="text"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Leave blank for default world narrative"
              className="bg-[#1f1f1f] border border-white/10 rounded-lg px-3 py-2 body-6 text-[#f5f3ee] placeholder:text-white/35 focus:outline-none focus:border-[#e8a849]"
            />
          </label>

          {feedback && <p className="caption-4 text-[#e8a849]">{feedback}</p>}

          <div className="flex justify-end gap-2 pt-1">
            <button
              type="button"
              onClick={() => setActiveModal("none")}
              className="button-sm px-3 py-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/75 hover:bg-[#313131]"
            >
              Cancel
            </button>
            <button
              type="button"
              disabled={busy}
              onClick={handleInject}
              className="button-sm px-4 py-2 rounded-lg bg-[#e8a849] text-[#131209] hover:bg-[#f2b85f] disabled:opacity-50 echo-transition"
            >
              {busy ? "Triggering..." : "Trigger Event"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
