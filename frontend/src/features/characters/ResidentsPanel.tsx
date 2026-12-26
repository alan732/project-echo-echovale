import { useEffect, useState } from "react";
import { ChatCircleText, PaperPlaneRight, X } from "@phosphor-icons/react";
import { echoApi } from "../../services/api";
import { useEchoStore } from "../../stores/useEchoStore";

function Bar({ label, val, color }: { label: string; val: number; color: string }) {
  return (
    <div className="flex flex-col gap-0.5">
      <div className="flex justify-between caption-5">
        <span className="text-white/65 capitalize">{label.replace("_", " ")}</span>
        <span className="font-mono text-white/90">{Math.round(val)}</span>
      </div>
      <div className="h-1.5 rounded-full bg-[#313131] overflow-hidden">
        <div className="h-full rounded-full" style={{ width: `${Math.max(2, Math.min(100, val))}%`, backgroundColor: color }} />
      </div>
    </div>
  );
}

export function ResidentsPanel() {
  const world = useEchoStore((s) => s.world);
  const selectedId = useEchoStore((s) => s.selectedResidentId);
  const selectResident = useEchoStore((s) => s.selectResident);
  const setActiveSection = useEchoStore((s) => s.setActiveSection);

  const [detail, setDetail] = useState<any | null>(null);
  const [chatInput, setChatInput] = useState("");
  const [chatBusy, setChatBusy] = useState(false);

  const refresh = () => {
    if (!selectedId) return;
    echoApi.getResident(selectedId, true).then(setDetail).catch(console.error);
  };

  useEffect(() => {
    refresh();
    const timer = window.setInterval(refresh, 3000);
    return () => clearInterval(timer);
  }, [selectedId]);

  const sendChat = async () => {
    if (!selectedId || !chatInput.trim()) return;
    setChatBusy(true);
    try {
      await echoApi.chatResident(selectedId, chatInput.trim());
      setChatInput("");
      refresh();
    } catch (e) { console.error(e); } finally {
      setChatBusy(false);
    }
  };

  return (
    <aside className="fixed top-20 right-3 bottom-3 w-[430px] max-w-[calc(100vw-88px)] z-20 echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
      <div className="p-4 border-b border-white/10 flex items-center justify-between">
        <div>
          <h2 className="title-2 text-[#f5f3ee]">Residents &amp; Inner World</h2>
          <p className="caption-5 text-white/50">Emotions, traits, secrets, skills &amp; direct dialogue</p>
        </div>
        <button type="button" aria-label="Close panel" onClick={() => setActiveSection("world")} className="p-1.5 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white">
          <X size={15} />
        </button>
      </div>

      {/* Selector strip */}
      <div className="px-3 py-2 border-b border-white/10 flex gap-1 overflow-x-auto">
        {world?.residents.map((r) => (
          <button
            key={r.id}
            type="button"
            onClick={() => selectResident(r.id, true)}
            className={`px-2 py-1 rounded-lg caption-4 shrink-0 border echo-transition ${
              selectedId === r.id ? "bg-[#e8a849] text-[#131209] border-[#e8a849]" : "bg-[#1f1f1f] text-white/75 border-white/5"
            }`}
          >
            {r.name.split(" ")[0]}
          </button>
        ))}
      </div>

      {detail && (
        <div className="flex-1 overflow-y-auto p-3 flex flex-col gap-3">
          <div className="echo-card rounded-xl p-3 flex flex-col gap-1.5">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="title-3 text-[#f5f3ee]">{detail.name}</h3>
                <p className="caption-4 text-[#e8a849]">{detail.profession} · Age {detail.age_years} ({detail.life_stage})</p>
              </div>
              <span className="font-mono caption-4 text-emerald-400">{Math.round(detail.currency)} cr</span>
            </div>
            <p className="caption-5 text-white/70">{detail.bio}</p>
            <p className="caption-4 text-white/90 pt-1">{detail.activity_label}</p>
          </div>

          {/* Direct AI Conversation */}
          <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
            <div className="flex items-center gap-1.5 title-5 text-white/60 uppercase tracking-wider">
              <ChatCircleText size={13} /> Speak Directly with {detail.name.split(" ")[0]}
            </div>
            <div className="max-h-36 overflow-y-auto flex flex-col gap-1.5">
              {detail.recent_conversations?.slice(0, 2).map((cv: any) =>
                cv.messages.map((m: any, i: number) => (
                  <div key={`${cv.conversation_id}-${i}`} className="p-2 rounded-lg bg-[#272727] border border-white/5 caption-5">
                    <span className="text-[#e8a849] font-medium mr-1">{m.speaker}:</span>
                    <span className="text-white/85">{m.content}</span>
                  </div>
                ))
              )}
            </div>
            <div className="flex gap-1.5">
              <input
                type="text"
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && sendChat()}
                placeholder={`Ask ${detail.name.split(" ")[0]} anything...`}
                className="flex-1 bg-[#181818] border border-white/10 rounded-lg px-2.5 py-1.5 caption-4 text-[#f5f3ee] focus:outline-none focus:border-[#e8a849]"
              />
              <button
                type="button"
                disabled={chatBusy}
                onClick={sendChat}
                aria-label="Send message"
                className="px-2.5 py-1.5 rounded-lg bg-[#e8a849] text-[#131209] hover:bg-[#f2b85f] disabled:opacity-50"
              >
                <PaperPlaneRight size={14} weight="fill" />
              </button>
            </div>
          </div>

          {/* 10 Inner World Emotions */}
          <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
            <div className="flex justify-between items-center">
              <span className="title-5 text-white/60 uppercase tracking-wider">Inner World &amp; Emotions</span>
              <span className="caption-5 text-[#e8a849] capitalize">{detail.emotions?.dominant_mood}</span>
            </div>
            <div className="grid grid-cols-2 gap-x-3 gap-y-2">
              {Object.entries(detail.emotions || {})
                .filter(([k]) => k !== "dominant_mood")
                .map(([k, v]) => (
                  <Bar key={k} label={k.replace("_state", "")} val={Number(v)} color={["sadness", "frustration", "fear"].includes(k) ? "#f87171" : "#34d399"} />
                ))}
            </div>
          </div>

          {/* Personality Traits */}
          <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
            <span className="title-5 text-white/60 uppercase tracking-wider">Personality Traits</span>
            <div className="grid grid-cols-2 gap-x-3 gap-y-2">
              {Object.entries(detail.traits || {}).map(([k, v]) => (
                <Bar key={k} label={k} val={Number(v) * 100} color="#e8a849" />
              ))}
            </div>
          </div>

          {/* Skills & Secrets */}
          <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
            <span className="title-5 text-white/60 uppercase tracking-wider">Skills &amp; Private Secrets</span>
            <div className="flex flex-wrap gap-1.5">
              {detail.skills?.map((s: any) => (
                <span key={s.key} className="caption-5 px-2 py-0.5 rounded bg-[#272727] border border-white/10 text-white/85 capitalize">
                  {s.key} Lv {s.level} ({Math.round(s.xp)} XP)
                </span>
              ))}
            </div>
            {detail.secrets?.map((sec: any) => (
              <div key={sec.id} className="p-2 rounded-lg bg-[#181818] border border-amber-500/25 caption-5">
                <span className="text-[#e8a849] font-medium">Secret ({sec.category}): {sec.title}</span>
                <p className="text-white/75 mt-0.5">{sec.content}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </aside>
  );
}
