// Main chat sidebar component.

import React, { useEffect, useState } from "react";
import { useChatStore } from "@/store/chatStore";
import { useAuthStore } from "@/store/authStore";
import { ChatMessage } from "./ChatMessage";
import { ChatInput } from "./ChatInput";

interface ChatSidebarProps {
  chapterId: string;
  isOpen?: boolean;
  onClose?: () => void;
}

export const ChatSidebar: React.FC<ChatSidebarProps> = ({
  chapterId,
  isOpen = true,
  onClose,
}) => {
  const [mounted, setMounted] = useState(false);
  const token = useAuthStore((state) => state.token);
  const {
    sessionId,
    messages,
    isLoading,
    error,
    getOrCreateSession,
    sendMessage,
    setError,
  } = useChatStore();

  // Initialize chat session on mount
  useEffect(() => {
    setMounted(true);
  }, []);

  // Load chat session when token or chapter changes
  useEffect(() => {
    if (mounted && token && chapterId) {
      getOrCreateSession(chapterId, token).catch((err) => {
        console.error("Failed to initialize chat:", err);
        setError("Failed to load chat");
      });
    }
  }, [token, chapterId, mounted, getOrCreateSession, setError]);

  if (!mounted) {
    return null;
  }

  if (!token) {
    return (
      <div className="w-full h-full bg-gray-50 p-4 flex flex-col items-center justify-center">
        <p className="text-gray-600 text-sm">Sign in to use chat</p>
      </div>
    );
  }

  const handleSendMessage = async (message: string) => {
    try {
      await sendMessage(message, undefined, token);
    } catch (error) {
      console.error("Error sending message:", error);
    }
  };

  return (
    <div className="w-full h-full bg-white flex flex-col">
      {/* Header */}
      <div className="px-4 py-3 border-b border-gray-200 flex items-center justify-between">
        <h2 className="text-lg font-semibold text-gray-900">
          Chapter Chat
        </h2>
        {onClose && (
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700"
          >
            ✕
          </button>
        )}
      </div>

      {/* Messages area */}
      <div className="flex-1 overflow-y-auto p-4">
        {messages.length === 0 ? (
          <div className="flex items-center justify-center h-full text-center">
            <div>
              <p className="text-gray-600 text-sm font-medium mb-2">
                Ask questions about this chapter
              </p>
              <p className="text-gray-500 text-xs">
                Highlight text and click "Ask about this" or type your question below
              </p>
            </div>
          </div>
        ) : (
          <div className="space-y-4">
            {messages.map((message) => {
              let parsedSources = undefined;
              if (message.sources) {
                try {
                  parsedSources = typeof message.sources === "string"
                    ? JSON.parse(message.sources)
                    : message.sources;
                } catch (error) {
                  console.error("Failed to parse message sources:", error);
                  // Continue with undefined sources if parsing fails
                }
              }

              return (
                <ChatMessage
                  key={message.id}
                  role={message.role}
                  content={message.content}
                  selectedText={message.selected_text}
                  sources={parsedSources}
                  timestamp={message.created_at}
                />
              );
            })}
            {isLoading && (
              <div className="flex gap-2 items-start">
                <div className="w-8 h-8 rounded-full bg-gray-400 flex items-center justify-center text-white text-xs">
                  A
                </div>
                <div className="bg-gray-100 px-4 py-2 rounded-lg">
                  <div className="flex gap-1">
                    <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce" />
                    <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce delay-100" />
                    <div className="w-2 h-2 bg-gray-500 rounded-full animate-bounce delay-200" />
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Error message */}
      {error && (
        <div className="mx-4 mb-2 p-2 bg-red-50 text-red-700 text-xs rounded">
          {error}
        </div>
      )}

      {/* Input area */}
      <ChatInput
        onSendMessage={handleSendMessage}
        isLoading={isLoading}
        disabled={!sessionId}
      />
    </div>
  );
};
