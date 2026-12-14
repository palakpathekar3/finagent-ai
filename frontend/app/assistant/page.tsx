"use client";

import { useEffect, useRef, useState } from "react";
import {
  Bot,
  User,
  Send,
  Plus,
  Loader2,
  AlertCircle,
  Sparkles,
  Clock,
  Cpu,
  MessageSquare,
  ShieldCheck,
  Database,
  Layers,
} from "lucide-react";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import AppShell from "@/components/layout/app-shell";
import SourceCitations from "@/components/assistant/source-citations";
import AgentExecutionTrace from "@/components/assistant/agent-execution-trace";
import IntentClassificationCard from "@/components/assistant/intent-classification";
import SafetyStatus from "@/components/assistant/safety-status";
import AgentDraft from "@/components/assistant/agent-draft";
import { sendAgentMessage } from "@/lib/api";
import type { ChatMessage, AgentResponse } from "@/types/api";

type AgentChatMessage = ChatMessage & {
  agentResponse?: AgentResponse;
};

const suggestions = [
  "What is a personal loan?",
  "What documents are required for a home loan?",
  "Submit a personal loan enquiry for Demo Customer for INR 200000.",
  "Create a new lead for Demo Lead interested in a home loan of INR 2500000.",
];

export default function AssistantPage() {
  const [messages, setMessages] = useState<AgentChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const bottomRef = useRef<HTMLDivElement>(null);
  const busyRef = useRef(false);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading]);

  const totalTokens = messages.reduce(
    (total, message) =>
      total + (message.agentResponse?.total_tokens ?? 0),
    0
  );

  const lastResponse = [...messages]
    .reverse()
    .find((message) => message.role === "assistant");

  async function handleSend(question = input) {
    const text = question.trim();

    if (busyRef.current) return;

    if (text.length < 3 || text.length > 4000) {
      setError("Enter a question between 3 and 4000 characters.");
      return;
    }

    busyRef.current = true;
    setError("");
    setLoading(true);
    setInput("");

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: "[Checking request safety...]",
      createdAt: new Date().toISOString(),
    };

    setMessages((previous) => [
      ...previous,
      userMessage,
    ]);

    try {
      const data = await sendAgentMessage(text);

      const assistantMessage: AgentChatMessage = {
        id: data.request_id,
        role: "assistant",
        content: data.answer,
        createdAt: new Date().toISOString(),
        agentResponse: data,
      };

      setMessages((previous) =>
        previous.map((message) =>
          message.id === userMessage.id
            ? {
                ...message,
                content: !data.safety.is_safe
                  ? "[Request blocked by safety checks]"
                  : data.error
                    ? "[Request processed with fallback]"
                    : "[Request processed]",
              }
            : message
        )
      );

      setMessages((previous) => [
        ...previous,
        assistantMessage,
      ]);
    } catch {
      setError(
        "Unable to process your request. Please try again using non-sensitive information."
      );

      setMessages((previous) =>
        previous.map((message) =>
          message.id === userMessage.id
            ? {
                ...message,
                content: "[Request could not be processed]",
              }
            : message
        )
      );

      setInput("");
    } finally {
      busyRef.current = false;
      setLoading(false);
    }
  }

  function newConversation() {
    if (busyRef.current) return;

    setMessages([]);
    setInput("");
    setError("");
  }

  return (
    <AppShell>
      <div className="space-y-6">

        {/* Page header */}
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="rounded-xl bg-teal-500/15 p-3">
              <Bot className="h-8 w-8 text-teal-400" />
            </div>

            <div>
              <h1 className="text-2xl font-bold text-white">
                FinAgent AI Assistant
              </h1>

              <p className="mt-1 text-sm text-slate-400">
                Intelligent multi-agent financial automation
              </p>
            </div>
          </div>

          <button
            onClick={newConversation}
            disabled={loading}
            className="flex items-center gap-2 rounded-lg border border-slate-700 px-4 py-2 text-sm text-white hover:bg-slate-800 disabled:opacity-50"
          >
            <Plus size={16} />
            New Chat
          </button>
        </div>

        {/* AI metrics */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-5">
          {[
            {
              label: "Messages",
              value: messages.length,
              icon: MessageSquare,
            },
            {
              label: "Total Tokens",
              value: totalTokens,
              icon: Cpu,
            },
            {
              label: "Last Response",
              value: lastResponse?.agentResponse
                ? `${(lastResponse.agentResponse.latency_ms / 1000).toFixed(2)}s`
                : "--",
              icon: Clock,
            },
            {
              label: "Execution Steps",
              value: lastResponse?.agentResponse?.execution_steps.length ?? 0,
              icon: Layers,
            },
            {
              label: "Source Citations",
              value: lastResponse?.agentResponse?.sources.length ?? 0,
              icon: Database,
            },
          ].map((metric) => (
            <div
              key={metric.label}
              className="rounded-xl border border-slate-800 bg-slate-900 p-4"
            >
              <div className="flex items-center justify-between">
                <p className="text-sm text-slate-400">
                  {metric.label}
                </p>

                <metric.icon
                  size={18}
                  className="text-teal-400"
                />
              </div>

              <p className="mt-2 text-2xl font-bold text-white">
                {metric.value}
              </p>
            </div>
          ))}
        </div>

        {/* Chat container */}
        <section className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900">

          {/* Chat header */}
          <div className="flex items-center gap-3 border-b border-slate-800 p-4">
            <Sparkles className="text-teal-400" size={20} />

            <div>
              <p className="font-semibold text-white">
                Financial AI Assistant
              </p>

              <p className="text-xs text-slate-400">
                Powered by LangGraph, Gemini and Qdrant
              </p>
            </div>
          </div>

          {/* Messages */}
          <div
            role="log"
            aria-label="Chat messages"
            aria-live="polite"
            className="h-[480px] space-y-6 overflow-y-auto p-5"
          >
            {messages.length === 0 && (
              <div className="flex h-full flex-col items-center justify-center text-center">

                <Bot className="mb-4 h-14 w-14 text-teal-400" />

                <h2 className="text-xl font-bold text-white">
                  How can I help you today?
                </h2>

                <p className="mt-2 max-w-md text-sm text-slate-400">
                  Ask questions about personal loans,
                  home loans, business loans, credit cards,
                  and general financial information.
                </p>

                <div className="mt-6 grid w-full max-w-2xl grid-cols-1 gap-3 sm:grid-cols-2">
                  {suggestions.map((question) => (
                    <button
                      key={question}
                      onClick={() => handleSend(question)}
                      disabled={loading}
                      className="rounded-xl border border-slate-700 p-3 text-left text-sm text-slate-300 hover:border-teal-500 hover:bg-slate-800 disabled:opacity-50"
                    >
                      {question}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((message) => (
              <div
                key={message.id}
                className={`flex items-start gap-3 ${
                  message.role === "user"
                    ? "flex-row-reverse"
                    : ""
                }`}
              >
                <div
                  className={`shrink-0 rounded-lg p-2 ${
                    message.role === "user"
                      ? "bg-blue-500/20 text-blue-400"
                      : "bg-teal-500/20 text-teal-400"
                  }`}
                >
                  {message.role === "user"
                    ? <User size={20} />
                    : <Bot size={20} />}
                </div>

                <div
                  className={`max-w-[85%] overflow-hidden break-words rounded-xl p-4 ${
                    message.role === "user"
                      ? "bg-teal-700 text-white"
                      : "bg-slate-800 text-slate-200"
                  }`}
                >
                  {message.role === "assistant" ? (
                    <div className="space-y-3 text-sm leading-7 [&_p]:mb-3 [&_ul]:list-disc [&_ul]:pl-5 [&_ol]:list-decimal [&_ol]:pl-5 [&_strong]:text-white [&_pre]:overflow-x-auto [&_a]:text-teal-300">
                      <ReactMarkdown
                        remarkPlugins={[remarkGfm]}
                        disallowedElements={["img", "a"]}
                        unwrapDisallowed
                        skipHtml
                      >
                        {message.content}
                      </ReactMarkdown>
                    </div>
                  ) : (
                    <p className="whitespace-pre-wrap text-sm">
                      {message.content}
                    </p>
                  )}

                  {message.agentResponse && (
                    <div className="mt-4 space-y-4">
                      <SafetyStatus
                        safety={message.agentResponse.safety}
                        requiresHuman={message.agentResponse.requires_human}
                      />

                      <IntentClassificationCard
                        classification={message.agentResponse.classification}
                      />

                      <AgentExecutionTrace
                        steps={message.agentResponse.execution_steps}
                      />

                      <SourceCitations
                        sources={message.agentResponse.sources}
                      />

                      <AgentDraft response={message.agentResponse} />

                      {message.agentResponse.error && (
                        <p className="text-sm text-amber-400">
                          Workflow completed with a fallback.
                          Manual review may be required.
                        </p>
                      )}

                      <div className="flex flex-wrap gap-3 border-t border-slate-700 pt-3 text-xs text-slate-400">
                        <span>LangGraph Multi-Agent</span>
                        <span>
                          {message.agentResponse.total_tokens} tokens
                        </span>
                        <span>
                          {(message.agentResponse.latency_ms / 1000).toFixed(2)}s
                        </span>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="flex items-center gap-3 text-sm text-slate-400">
                <Bot className="text-teal-400" size={24} />

                <Loader2
                  className="animate-spin text-teal-400"
                  size={18}
                />

                Executing multi-agent workflow...
              </div>
            )}

            <div ref={bottomRef} />
          </div>

          {/* Error message */}
          {error && (
            <div
              role="alert"
              className="mx-4 mb-3 flex items-center gap-2 rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-400"
            >
              <AlertCircle size={18} />
              {error}
            </div>
          )}

          {/* Message input */}
          <form
            onSubmit={(event) => {
              event.preventDefault();
              void handleSend();
            }}
            className="border-t border-slate-800 p-4"
          >
            <div className="flex items-end gap-3">
              <textarea
                value={input}
                onChange={(event) =>
                  setInput(event.target.value)
                }
                onKeyDown={(event) => {
                  if (
                    event.key === "Enter" &&
                    !event.shiftKey &&
                    !event.nativeEvent.isComposing
                  ) {
                    event.preventDefault();
                    void handleSend();
                  }
                }}
                placeholder="Ask a financial question..."
                aria-label="Financial question"
                autoComplete="off"
                autoCorrect="off"
                spellCheck={false}
                rows={2}
                maxLength={4000}
                disabled={loading}
                className="w-full resize-none rounded-xl border border-slate-700 bg-slate-950 p-3 text-sm text-white outline-none placeholder:text-slate-500 focus:border-teal-500"
              />

              <button
                type="submit"
                aria-label="Send message"
                disabled={loading || input.trim().length < 3}
                className="rounded-xl bg-teal-600 p-4 text-white hover:bg-teal-500 disabled:cursor-not-allowed disabled:opacity-40"
              >
                {loading ? (
                  <Loader2
                    size={20}
                    className="animate-spin"
                  />
                ) : (
                  <Send size={20} />
                )}
              </button>
            </div>

            <div className="mt-2 flex justify-between text-xs text-slate-500">
              <span>Enter to send · Shift+Enter for new line</span>
              <span>{input.length}/4000</span>
            </div>
          </form>
        </section>

        {/* Financial safety notice */}
        <div className="flex items-start gap-3 rounded-xl border border-teal-500/20 bg-teal-500/5 p-4">
          <ShieldCheck
            size={20}
            className="shrink-0 text-teal-400"
          />

          <p className="text-xs leading-6 text-slate-400">
            FinAgent AI provides general financial information,
            not personalized financial advice or loan approval
            decisions. Use synthetic data only. Never share
            passwords, OTPs, account numbers or sensitive
            personal information. Responses may contain errors.
            Conversation history is displayed locally but is
            not used as context for subsequent answers yet.
          </p>
        </div>

      </div>
    </AppShell>
  );
}
