// Wrapper component for selectable content with chat integration.

import React, { useRef, useCallback } from "react";
import { useAuthStore } from "@/store/authStore";
import { useChatStore } from "@/store/chatStore";
import { SelectionTooltip } from "./chat/SelectionTooltip";

interface SelectableContentProps {
  children: React.ReactNode;
}

export const SelectableContent: React.FC<SelectableContentProps> = ({
  children,
}) => {
  const contentRef = useRef<HTMLDivElement>(null);
  const { selectedText, setSelectedText, sendMessage } = useChatStore();
  const { token } = useAuthStore();

  const handleMouseUp = useCallback(() => {
    const selection = window.getSelection();

    if (!selection || !selection.toString()) {
      setSelectedText(null);
      return;
    }

    const selectedLength = selection.toString().length;

    // Only show tooltip for selections > 10 characters
    if (selectedLength > 10) {
      setSelectedText(selection.toString());
    } else {
      setSelectedText(null);
    }
  }, [setSelectedText]);

  const handleMouseDown = useCallback(() => {
    // Clear selection tooltip when user clicks
    setSelectedText(null);
  }, [setSelectedText]);

  const handleAskAbout = useCallback(
    async (text: string) => {
      if (!token) {
        alert("Please sign in to use chat");
        return;
      }

      try {
        await sendMessage(
          `Can you explain this part: "${text.substring(0, 100)}"`,
          text,
          token
        );
      } catch (error) {
        console.error("Error sending message:", error);
      }
    },
    [sendMessage, token]
  );

  return (
    <div
      ref={contentRef}
      onMouseUp={handleMouseUp}
      onMouseDown={handleMouseDown}
      className="prose prose-indigo max-w-none"
    >
      {children}
      <SelectionTooltip
        selectedText={selectedText}
        onAskAbout={handleAskAbout}
      />
    </div>
  );
};
