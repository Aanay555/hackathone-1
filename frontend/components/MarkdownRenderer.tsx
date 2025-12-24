// Enhanced markdown renderer with syntax highlighting, tables, and math support.

import React from "react";
import ReactMarkdown from "react-markdown";
import type { Pluggable } from "unified";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeHighlight from "rehype-highlight";
import rehypeKatex from "rehype-katex";
import "highlight.js/styles/atom-one-dark.css";
import "katex/dist/katex.min.css";

interface MarkdownRendererProps {
  content: string;
  className?: string;
}

/**
 * Enhanced Markdown Renderer
 * Features:
 * - Syntax highlighting for code blocks
 * - Tables with remark-gfm
 * - Strikethrough and task lists
 * - LaTeX math equations
 * - Custom styling for all elements
 */
export const MarkdownRenderer: React.FC<MarkdownRendererProps> = ({
  content,
  className = "",
}) => {
  const remarkPlugins: Pluggable[] = [remarkGfm, remarkMath];
  const rehypePlugins: Pluggable[] = [rehypeHighlight, rehypeKatex];

  return (
    <ReactMarkdown
      remarkPlugins={remarkPlugins}
      rehypePlugins={rehypePlugins}
      className={`prose prose-lg max-w-none ${className}`}
      components={{
        // Headings
        h1: ({ node, ...props }) => (
          <h1
            {...props}
            className="text-4xl font-bold text-gray-900 mt-8 mb-4 scroll-mt-20"
          />
        ),
        h2: ({ node, ...props }) => (
          <h2
            {...props}
            className="text-3xl font-bold text-gray-900 mt-8 mb-4 scroll-mt-20"
          />
        ),
        h3: ({ node, ...props }) => (
          <h3
            {...props}
            className="text-2xl font-semibold text-gray-800 mt-6 mb-3 scroll-mt-20"
          />
        ),
        h4: ({ node, ...props }) => (
          <h4
            {...props}
            className="text-xl font-semibold text-gray-800 mt-4 mb-2 scroll-mt-20"
          />
        ),
        h5: ({ node, ...props }) => (
          <h5
            {...props}
            className="text-lg font-semibold text-gray-800 mt-3 mb-2"
          />
        ),
        h6: ({ node, ...props }) => (
          <h6 {...props} className="font-semibold text-gray-700 mt-2 mb-1" />
        ),

        // Paragraphs
        p: ({ node, ...props }) => (
          <p {...props} className="text-gray-700 mb-4 leading-relaxed" />
        ),

        // Links
        a: ({ node, ...props }) => (
          <a
            {...props}
            className="text-indigo-600 hover:text-indigo-700 hover:underline font-medium"
          />
        ),

        // Lists
        ul: ({ node, ...props }) => (
          <ul
            {...props}
            className="list-disc list-inside mb-4 text-gray-700 space-y-2"
          />
        ),
        ol: ({ node, ...props }) => (
          <ol
            {...props}
            className="list-decimal list-inside mb-4 text-gray-700 space-y-2"
          />
        ),
        li: ({ node, ...props }) => (
          <li {...props} className="text-gray-700 mb-1" />
        ),

        // Code blocks with syntax highlighting
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        code: ({ inline, className, children, ...props }: any) => {
          const match = /language-(\w+)/.exec(className || "");
          const language = match ? match[1] : "";

          if (inline) {
            return (
              <code
                {...props}
                className="bg-gray-200 text-red-600 px-2 py-0.5 rounded text-sm font-mono"
              >
                {children}
              </code>
            );
          }

          return (
            <div className="relative mb-4 rounded-lg overflow-hidden bg-gray-900">
              {language && (
                <div className="absolute top-0 right-0 text-xs text-gray-400 bg-gray-800 px-3 py-1 rounded-bl">
                  {language}
                </div>
              )}
              <pre className="p-4 overflow-x-auto">
                <code {...props} className={className}>
                  {children}
                </code>
              </pre>
            </div>
          );
        },

        // Blockquotes
        blockquote: ({ node, ...props }) => (
          <blockquote
            {...props}
            className="border-l-4 border-indigo-500 pl-4 italic text-gray-600 my-4 py-2"
          />
        ),

        // Tables
        table: ({ node, ...props }) => (
          <div className="overflow-x-auto my-4">
            <table
              {...props}
              className="w-full border-collapse border border-gray-300"
            />
          </div>
        ),
        thead: ({ node, ...props }) => (
          <thead
            {...props}
            className="bg-indigo-50 border-b border-indigo-200"
          />
        ),
        tbody: ({ node, ...props }) => <tbody {...props} />,
        tr: ({ node, ...props }) => (
          <tr {...props} className="border-b border-gray-300" />
        ),
        th: ({ node, ...props }) => (
          <th
            {...props}
            className="px-4 py-2 text-left font-semibold text-gray-900 border-r border-gray-300"
          />
        ),
        td: ({ node, ...props }) => (
          <td
            {...props}
            className="px-4 py-2 text-gray-700 border-r border-gray-300"
          />
        ),

        // Horizontal rule
        hr: ({ node, ...props }) => (
          <hr {...props} className="my-6 border-t-2 border-gray-300" />
        ),

        // Images
        img: ({ node, ...props }) => (
          <img
            {...props}
            className="max-w-full h-auto rounded-lg shadow-md my-4"
            alt={props.alt || "Image"}
          />
        ),

        // Strong/Bold
        strong: ({ node, ...props }) => (
          <strong {...props} className="font-bold text-gray-900" />
        ),

        // Emphasis/Italic
        em: ({ node, ...props }) => <em {...props} className="italic" />,

        // Strikethrough (from remark-gfm)
        del: ({ node, ...props }) => (
          <del {...props} className="line-through text-gray-500" />
        ),
      }}
    >
      {content}
    </ReactMarkdown>
  );
};
