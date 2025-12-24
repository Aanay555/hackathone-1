// Tooltip that appears when user selects text.

import React, { useEffect, useState, useRef } from "react";

interface SelectionTooltipProps {
  selectedText: string | null;
  onAskAbout: (text: string) => void;
}

export const SelectionTooltip: React.FC<SelectionTooltipProps> = ({
  selectedText,
  onAskAbout,
}) => {
  const [position, setPosition] = useState<{
    top: number;
    left: number;
  } | null>(null);
  const tooltipRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!selectedText) {
      setPosition(null);
      return;
    }

    // Get selection position
    const selection = window.getSelection();
    if (!selection || !selection.toString()) {
      return;
    }

    const range = selection.getRangeAt(0);
    const rect = range.getBoundingClientRect();

    // Position tooltip above the selection
    setPosition({
      top: rect.top + window.scrollY - 50,
      left: rect.left + window.scrollX + rect.width / 2 - 60,
    });
  }, [selectedText]);

  if (!selectedText || !position) {
    return null;
  }

  return (
    <div
      ref={tooltipRef}
      className="fixed z-50 bg-indigo-600 text-white px-3 py-2 rounded-lg shadow-lg text-sm font-medium flex items-center gap-2 whitespace-nowrap"
      style={{
        top: `${position.top}px`,
        left: `${position.left}px`,
      }}
    >
      <span>Ask about this</span>
      <button
        onClick={() => onAskAbout(selectedText)}
        className="ml-2 bg-white text-indigo-600 px-2 py-1 rounded hover:bg-indigo-100 text-xs font-bold"
      >
        →
      </button>
    </div>
  );
};
