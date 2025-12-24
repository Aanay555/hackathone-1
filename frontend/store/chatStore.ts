// Chat state management using Zustand.

import { create } from "zustand";
import apiClient from "@/lib/api";

interface ChatMessage {
  id: number;
  session_id: number;
  role: "user" | "assistant";
  content: string;
  selected_text?: string;
  sources?: Array<{
    title: string;
    content: string;
    source: string;
    confidence: number;
  }>;
  created_at: string;
}

interface ChatSession {
  id: number;
  user_id: number;
  chapter_id: string;
  title: string;
  created_at: string;
  updated_at: string;
  is_archived: boolean;
}

interface ChatState {
  // State
  sessionId: number | null;
  chapterId: string | null;
  messages: ChatMessage[];
  isLoading: boolean;
  error: string | null;
  selectedText: string | null;

  // Actions
  setChapterId: (chapterId: string) => void;
  createSession: (chapterId: string, token: string) => Promise<void>;
  getOrCreateSession: (chapterId: string, token: string) => Promise<void>;
  loadHistory: (sessionId: number, token: string) => Promise<void>;
  sendMessage: (
    message: string,
    selectedText?: string,
    token?: string
  ) => Promise<void>;
  clearSession: () => void;
  setSelectedText: (text: string | null) => void;
  setError: (error: string | null) => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  // Initial state
  sessionId: null,
  chapterId: null,
  messages: [],
  isLoading: false,
  error: null,
  selectedText: null,

  // Actions
  setChapterId: (chapterId: string) => set({ chapterId }),

  createSession: async (chapterId: string, token: string) => {
    try {
      set({ isLoading: true, error: null });
      const response = await apiClient.post("/api/chat/sessions", {
        chapter_id: chapterId,
      });
      set({
        sessionId: response.data.id,
        chapterId,
        messages: [],
        isLoading: false,
      });
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail || "Failed to create chat session";
      set({ error: errorMessage, isLoading: false });
      throw error;
    }
  },

  getOrCreateSession: async (chapterId: string, token: string) => {
    try {
      set({ isLoading: true, error: null });
      const response = await apiClient.get(
        `/api/chat/chapters/${chapterId}/session`
      );
      const session = response.data;
      set({ sessionId: session.id, chapterId, isLoading: false });

      // Load message history
      await get().loadHistory(session.id, token);
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail ||
        "Failed to get or create chat session";
      set({ error: errorMessage, isLoading: false });
      throw error;
    }
  },

  loadHistory: async (sessionId: number, token: string) => {
    try {
      const response = await apiClient.get(
        `/api/chat/sessions/${sessionId}/messages`
      );
      set({ messages: response.data });
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail || "Failed to load chat history";
      set({ error: errorMessage });
      throw error;
    }
  },

  sendMessage: async (
    message: string,
    selectedText?: string,
    token?: string
  ) => {
    const state = get();
    if (!state.sessionId) {
      set({ error: "Session not initialized" });
      return;
    }

    try {
      set({ isLoading: true, error: null });

      const response = await apiClient.post(
        `/api/chat/sessions/${state.sessionId}/messages`,
        {
          message,
          selected_text: selectedText,
        }
      );

      // Add both messages to state
      const { user_message, assistant_message } = response.data;
      set((state) => ({
        messages: [...state.messages, user_message, assistant_message],
        isLoading: false,
        selectedText: null,
      }));
    } catch (error: any) {
      const errorMessage =
        error.response?.data?.detail || "Failed to send message";
      set({ error: errorMessage, isLoading: false });
      throw error;
    }
  },

  clearSession: () => {
    set({ sessionId: null, chapterId: null, messages: [], selectedText: null });
  },

  setSelectedText: (text: string | null) => set({ selectedText: text }),

  setError: (error: string | null) => set({ error }),
}));
