import { Component, type ErrorInfo, type ReactNode } from "react";

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
  message: string;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false, message: "" };

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, message: error.message };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("Echovale UI boundary caught error:", error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="w-full h-full flex items-center justify-center bg-[#000000] text-[#f5f3ee] p-6">
          <div className="max-w-md w-full echo-card rounded-2xl p-6 flex flex-col gap-3">
            <h2 className="heading-6 text-[#e8a849]">Viewport recovery needed</h2>
            <p className="body-6 text-white/70">
              The 3D renderer encountered an unexpected error. Your simulation state remains saved on the backend.
            </p>
            <code className="caption-5 font-mono bg-[#181818] border border-white/10 rounded-lg p-3 text-rose-300 break-words">
              {this.state.message}
            </code>
            <button
              type="button"
              onClick={() => window.location.reload()}
              className="button-sm px-3 py-2 rounded-lg bg-[#e8a849] text-[#131209] hover:bg-[#f2b85f] echo-transition self-start"
            >
              Reload view
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
