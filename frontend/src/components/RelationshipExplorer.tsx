import { useEffect, useMemo, useState } from "react";
import { X } from "@phosphor-icons/react";
import { api } from "../api/client";
import type { RelationshipGraph, RelationshipGraphEdge } from "../types/simulation";
import { useWorldStore } from "../store/useWorldStore";

function edgeColor(sentiment: RelationshipGraphEdge["sentiment"]) {
  if (sentiment === "bond") return "#34d399";
  if (sentiment === "warm") return "#e8a849";
  if (sentiment === "tense") return "#f87171";
  return "#71717a";
}

export function RelationshipExplorer() {
  const setActiveModal = useWorldStore((s) => s.setActiveModal);
  const selectResident = useWorldStore((s) => s.selectResident);
  const [graph, setGraph] = useState<RelationshipGraph | null>(null);
  const [selectedEdgeKey, setSelectedEdgeKey] = useState<string | null>(null);
  const [focusNode, setFocusNode] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    const load = () => {
      api
        .getRelationships()
        .then((g) => {
          if (active) setGraph(g);
        })
        .catch(() => undefined);
    };
    load();
    const timer = window.setInterval(load, 4000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  const layout = useMemo(() => {
    if (!graph) return {};
    const map: Record<string, { x: number; y: number; lx: number; ly: number }> = {};
    const cx = 260;
    const cy = 225;
    const r = 148;
    graph.nodes.forEach((n, idx) => {
      const angle = (idx / graph.nodes.length) * Math.PI * 2 - Math.PI / 2;
      map[n.id] = {
        x: cx + Math.cos(angle) * r,
        y: cy + Math.sin(angle) * r,
        lx: Math.cos(angle) * 34,
        ly: Math.sin(angle) * 34,
      };
    });
    return map;
  }, [graph]);

  const activeEdge = useMemo(() => {
    if (!graph || !graph.edges.length) return null;
    if (selectedEdgeKey) {
      const found = graph.edges.find((e) => `${e.source}-${e.target}` === selectedEdgeKey);
      if (found) return found;
    }
    return graph.edges[0];
  }, [graph, selectedEdgeKey]);

  const nameOf = (id: string) => graph?.nodes.find((n) => n.id === id)?.name ?? id;

  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/65 backdrop-blur-sm p-4">
      <div className="w-full max-w-4xl max-h-[88vh] echo-panel rounded-2xl flex flex-col overflow-hidden shadow-2xl">
        <div className="p-4 border-b border-white/10 flex items-center justify-between">
          <div>
            <h2 className="title-2 text-[#f5f3ee]">Relationship Explorer</h2>
            <p className="caption-5 text-white/55">
              Click any connection or villager to inspect trust, familiarity, affinity, respect, and shared history.
            </p>
          </div>
          <button
            type="button"
            aria-label="Close relationship explorer"
            onClick={() => setActiveModal("none")}
            className="p-2 rounded-lg bg-[#1f1f1f] border border-white/10 text-white/65 hover:text-white hover:bg-[#313131]"
          >
            <X size={16} />
          </button>
        </div>

        <div className="flex-1 grid grid-cols-1 md:grid-cols-12 overflow-y-auto">
          {/* Interactive SVG Graph */}
          <div className="md:col-span-7 p-4 flex flex-col items-center justify-center bg-[#181818]">
            {graph ? (
              <svg viewBox="0 0 520 450" className="w-full max-w-[480px] h-auto">
                {/* Edges */}
                {graph.edges.map((e) => {
                  const a = layout[e.source];
                  const b = layout[e.target];
                  if (!a || !b) return null;
                  const key = `${e.source}-${e.target}`;
                  const isSel = activeEdge && `${activeEdge.source}-${activeEdge.target}` === key;
                  const matchesFocus = !focusNode || e.source === focusNode || e.target === focusNode;
                  const opacity = isSel ? 1 : matchesFocus ? (e.strength >= 68 ? 0.85 : 0.38) : 0.08;
                  return (
                    <line
                      key={key}
                      x1={a.x}
                      y1={a.y}
                      x2={b.x}
                      y2={b.y}
                      stroke={edgeColor(e.sentiment)}
                      strokeWidth={isSel ? 4.2 : 1.2 + (e.strength / 100) * 2.2}
                      strokeOpacity={opacity}
                      className="cursor-pointer transition-opacity"
                      onClick={() => setSelectedEdgeKey(key)}
                    />
                  );
                })}

                {/* Nodes */}
                {graph.nodes.map((n) => {
                  const pos = layout[n.id];
                  if (!pos) return null;
                  const active = focusNode === n.id;
                  return (
                    <g
                      key={n.id}
                      transform={`translate(${pos.x},${pos.y})`}
                      className="cursor-pointer"
                      onClick={() => {
                        setFocusNode(active ? null : n.id);
                      }}
                    >
                      <circle
                        r={active ? 26 : 22}
                        fill={n.color}
                        stroke={active ? "#e8a849" : "rgba(255,255,255,0.28)"}
                        strokeWidth={active ? 3 : 1.5}
                      />
                      <text
                        textAnchor="middle"
                        dy="4"
                        fill="#f5f3ee"
                        fontSize="12"
                        fontWeight="600"
                      >
                        {n.name.split(" ")[0]}
                      </text>
                      <text
                        textAnchor="middle"
                        x={pos.lx}
                        y={pos.ly + 4}
                        fill="rgba(255,255,255,0.62)"
                        fontSize="9"
                      >
                        {n.profession.split(" ")[0]}
                      </text>
                    </g>
                  );
                })}
              </svg>
            ) : (
              <p className="caption-4 text-white/50">Loading social network...</p>
            )}
            <div className="flex items-center gap-4 mt-2 caption-5 text-white/60">
              <span className="flex items-center gap-1.5">
                <i className="w-2.5 h-2.5 rounded-full bg-emerald-400 inline-block" /> Close Bond
              </span>
              <span className="flex items-center gap-1.5">
                <i className="w-2.5 h-2.5 rounded-full bg-[#e8a849] inline-block" /> Warm
              </span>
              <span className="flex items-center gap-1.5">
                <i className="w-2.5 h-2.5 rounded-full bg-zinc-500 inline-block" /> Neutral
              </span>
              <span className="flex items-center gap-1.5">
                <i className="w-2.5 h-2.5 rounded-full bg-rose-400 inline-block" /> Tense
              </span>
            </div>
          </div>

          {/* Edge Detail Panel */}
          <div className="md:col-span-5 p-4 border-l border-white/10 flex flex-col gap-3">
            {activeEdge ? (
              <>
                <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
                  <div className="flex items-center justify-between gap-2">
                    <span className="title-4 text-[#f5f3ee]">
                      {nameOf(activeEdge.source)} &amp; {nameOf(activeEdge.target)}
                    </span>
                    <span className="font-mono title-4 text-[#e8a849]">
                      {activeEdge.strength}
                    </span>
                  </div>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => {
                        selectResident(activeEdge.source, true);
                        setActiveModal("none");
                      }}
                      className="caption-5 px-2 py-1 rounded bg-[#272727] border border-white/10 hover:text-[#e8a849]"
                    >
                      Inspect {nameOf(activeEdge.source).split(" ")[0]}
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        selectResident(activeEdge.target, true);
                        setActiveModal("none");
                      }}
                      className="caption-5 px-2 py-1 rounded bg-[#272727] border border-white/10 hover:text-[#e8a849]"
                    >
                      Inspect {nameOf(activeEdge.target).split(" ")[0]}
                    </button>
                  </div>
                </div>

                <div className="echo-card rounded-xl p-3 flex flex-col gap-2.5">
                  {[
                    ["Trust", activeEdge.trust, "#34d399"],
                    ["Familiarity", activeEdge.familiarity, "#60a5fa"],
                    ["Affinity", activeEdge.affinity, "#e8a849"],
                    ["Respect", activeEdge.respect, "#a78bfa"],
                  ].map(([lbl, val, col]) => (
                    <div key={String(lbl)} className="flex flex-col gap-1">
                      <div className="flex justify-between caption-4">
                        <span className="text-white/65">{lbl}</span>
                        <span className="font-mono text-white/90">{val}</span>
                      </div>
                      <div className="h-1.5 rounded-full bg-[#313131] overflow-hidden">
                        <div
                          className="h-full rounded-full"
                          style={{ width: `${val}%`, backgroundColor: String(col) }}
                        />
                      </div>
                    </div>
                  ))}
                </div>

                <div className="echo-card rounded-xl p-3 flex flex-col gap-2">
                  <div className="flex items-center justify-between">
                    <span className="title-5 text-white/55 uppercase tracking-wider">
                      Shared Experiences
                    </span>
                    <span className="caption-5 font-mono text-white/50">
                      {activeEdge.shared_experiences_count} total
                    </span>
                  </div>
                  {activeEdge.recent_experiences.length === 0 ? (
                    <p className="caption-5 text-white/45">No notable shared history yet.</p>
                  ) : (
                    activeEdge.recent_experiences.map((exp, idx) => (
                      <div
                        key={idx}
                        className="p-2 rounded-lg bg-[#272727] border border-white/5 caption-5 text-white/80"
                      >
                        <span className="text-[#e8a849] font-mono mr-1.5">D{exp.day}</span>
                        {exp.summary}
                      </div>
                    ))
                  )}
                </div>
              </>
            ) : null}
          </div>
        </div>
      </div>
    </div>
  );
}
