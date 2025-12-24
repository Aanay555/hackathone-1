// Individual chat message component.

import React, { useState } from "react";
import ReactMarkdown from "react-markdown";
import type { Pluggable } from "unified";
import remarkGfm from "remark-gfm";
import rehypeHighlight from "rehype-highlight";
import "highlight.js/styles/atom-one-dark.css";

interface Source {
  title: string;
  content: string;
  source: string;
  confidence: number;
}

interface CodeComponentProps {
  inline?: boolean;
  className?: string;
  children?: React.ReactNode;
  [key: string]: unknown;
}

interface ChatMessageProps {
  role: "user" | "assistant";
  content: string;
  selectedText?: string;
  sources?: Source[];
  timestamp?: string;
}

export const ChatMessage: React.FC<ChatMessageProps> = ({
  role,
  content,
  selectedText,
  sources,
  timestamp,
}) => {
  const [showSources, setShowSources] = useState(false);
  const isUser = role === "user";

  return (
    <div className={`flex gap-3 mb-4 ${isUser ? "flex-row-reverse" : ""}`}>
      {/* Avatar */}
      <div
        className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center text-white text-xs font-bold ${
          isUser ? "bg-indigo-600" : "bg-gray-400"
        }`}
      >
        {isUser ? "U" : "A"}
      </div>

      {/* Message bubble */}
      <div className={`flex flex-col gap-2 flex-grow ${isUser ? "items-end" : ""}`}>
        {/* Selected text badge (if present) */}
        {selectedText && !isUser && (
          <div className="text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded italic max-w-sm">
            Selected: "{selectedText.substring(0, 50)}
            {selectedText.length > 50 ? "..." : ""}"
          </div>
        )}

        {/* Message content */}
        <div
          className={`px-4 py-2 rounded-lg max-w-lg ${
            isUser
              ? "bg-indigo-600 text-white"
              : "bg-gray-100 text-gray-800"
          }`}
        >
          {isUser ? (
            <p className="m-0 whitespace-pre-wrap">{content}</p>
          ) : (
            <ReactMarkdown
              remarkPlugins={[remarkGfm] as Pluggable[]}
              rehypePlugins={[rehypeHighlight] as Pluggable[]}
              className="m-0 prose prose-sm dark:prose-invert max-w-none"
              components={{
                p: ({ node, ...props }) => (
                  <p {...props} className="m-1 text-sm" />
                ),
                strong: ({ node, ...props }) => (
                  <strong {...props} className="font-bold" />
                ),
                em: ({ node, ...props }) => <em {...props} className="italic" />,
                a: ({ node, ...props }) => (
                  <a
                    {...props}
                    className="text-blue-400 hover:underline"
                    target="_blank"
                    rel="noopener noreferrer"
                  />
                ),
                // eslint-disable-next-line @typescript-eslint/no-explicit-any
                code: ({ inline, className, children, ...props }: any) => {
                  const match = /language-(\w+)/.exec(className || "");
                  const language = match ? match[1] : "";

                  if (inline) {
                    return (
                      <code
                        {...props}
                        className="bg-gray-900 text-orange-300 px-1 py-0.5 rounded text-xs font-mono"
                      >
                        {children}
                      </code>
                    );
                  }

                  return (
                    <div className="relative my-2 rounded-lg overflow-hidden bg-gray-900">
                      {language && (
                        <div className="absolute top-0 right-0 text-xs text-gray-400 bg-gray-800 px-2 py-1">
                          {language}
                        </div>
                      )}
                      <pre className="p-3 overflow-x-auto">
                        <code {...props} className={className}>
                          {children}
                        </code>
                      </pre>
                    </div>
                  );
                },
                ul: ({ node, ...props }) => (
                  <ul {...props} className="list-disc list-inside ml-2 space-y-1" />
                ),
                ol: ({ node, ...props }) => (
                  <ol {...props} className="list-decimal list-inside ml-2 space-y-1" />
                ),
                li: ({ node, ...props }) => <li {...props} className="text-sm" />,
                blockquote: ({ node, ...props }) => (
                  <blockquote
                    {...props}
                    className="border-l-2 border-gray-400 pl-2 italic text-gray-600 my-1"
                  />
                ),
              }}
            >
              {content}
            </ReactMarkdown>
          )}
        </div>

        {/* Sources (for assistant messages) */}
        {sources && sources.length > 0 && !isUser && (
          <div className="max-w-lg">
            <button
              onClick={() => setShowSources(!showSources)}
              className="text-xs text-indigo-600 hover:underline font-medium"
            >
              {showSources ? "Hide" : "Show"} sources ({sources.length})
            </button>
            {showSources && (
              <div className="mt-2 bg-gray-50 rounded p-2 text-xs space-y-2">
                {sources.map((source, idx) => (
                  <div key={idx} className="border-l-2 border-indigo-400 pl-2">
                    <div className="font-semibold text-gray-700">
                      {source.title}
                    </div>
                    <div className="text-gray-600 line-clamp-2">
                      {source.content}
                    </div>
                    <div className="text-gray-500 mt-1">
                      Confidence: {(source.confidence * 100).toFixed(0)}%
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Timestamp */}
        {timestamp && (
          <span className="text-xs text-gray-500">
            {new Date(timestamp).toLocaleTimeString()}
          </span>
        )}
      </div>
    </div>
  );
};
