import { useEffect, useRef, useState, type MouseEvent } from "react";
import type { Pages, Schema } from "./schema";

interface Subject {
  domain: string;
  pages: Pages;
  entries: Record<string, string>;
}

interface ThemeWindow extends Window {
  DOCUMENTATION_OPTIONS?: { pagename: string };
  bootstrap?: { ScrollSpy?: { getInstance(element: Element): { refresh(): void } | null } };
}

function readSubject(host: HTMLElement): Subject {
  const { domain, pages, entries } = host.dataset;
  return { domain: domain!, pages: JSON.parse(pages!), entries: JSON.parse(entries!) };
}

function subjectPath(url: URL) {
  return url.pathname.replace(/\/index\.html$/, "/");
}

// Sphinx renders a different introduction and reference links for each area.
// Keep the live explorer attached so fullscreen and panel state survive the swap.
function updateArticle(host: HTMLElement, next: HTMLElement, doc: Document, top: number) {
  const section = host.parentElement!;
  while (host.previousSibling) host.previousSibling.remove();
  while (host.nextSibling) host.nextSibling.remove();
  const incoming = next.parentElement!;
  const siblings = Array.from(incoming.childNodes);
  const index = siblings.indexOf(next);
  host.before(...siblings.slice(0, index));
  host.after(...siblings.slice(index + 1));
  section.id = incoming.id;
  Object.assign(host.dataset, next.dataset);
  document.title = doc.title;
  for (const selector of [".bd-breadcrumbs .active", 'link[rel="canonical"]', 'link[rel="prev"]', 'link[rel="next"]']) {
    const replacement = doc.querySelector(selector);
    if (replacement) document.querySelector(selector)?.replaceWith(replacement);
  }
  const theme = window as ThemeWindow;
  if (theme.DOCUMENTATION_OPTIONS) theme.DOCUMENTATION_OPTIONS.pagename = "model/" + next.dataset.domain;
  // The theme's scroll observer indexes sections by their heading IDs.
  theme.bootstrap?.ScrollSpy?.getInstance(document.body)?.refresh();
  if (!document.fullscreenElement) {
    window.scrollBy({ top: host.getBoundingClientRect().top - top, behavior: "instant" });
  }
}

export function useSubjectNavigation(schema: Schema, host: HTMLElement) {
  const [subject, setSubject] = useState(() => readSubject(host));
  const [hash, setHash] = useState(location.hash);
  const { tables, start } = schema.domains[subject.domain];
  const selected = tables.includes(hash.slice(1)) ? hash.slice(1) : start;
  const pending = useRef<AbortController | null>(null);

  // Resolve the Sphinx paths once, before Back or Forward changes location.
  const [paths] = useState(() => new Map(Object.entries(subject.pages).map(
    ([domain, path]) => [subjectPath(new URL(path, location.href)), domain],
  )));
  function navigate(url: URL, push = true) {
    const domain = paths.get(subjectPath(url));
    if (!domain || url.origin !== location.origin) return false;
    pending.current?.abort();
    function commit() {
      // A fragment such as #claim also names a Sphinx heading. Setting
      // location.hash directly would scroll the document to that heading.
      if (push && location.href !== url.href) history.pushState(null, "", url);
      setHash(url.hash);
    }
    if (domain === subject.domain) {
      commit();
      return true;
    }

    pending.current = new AbortController();
    const { signal } = pending.current;
    async function switchArea() {
      const response = await fetch(url, { signal });
      if (!response.ok) throw new Error(response.statusText);
      const doc = new DOMParser().parseFromString(await response.text(), "text/html");
      const next = doc.querySelector<HTMLElement>("section > .pcdm-diagram");
      if (!next || next.dataset.domain !== domain) throw new Error("Missing subject diagram");
      const destination = readSubject(next);
      if (signal.aborted) return;
      const top = host.getBoundingClientRect().top;
      commit();
      updateArticle(host, next, doc, top);
      setSubject(destination);
    }
    switchArea().catch(() => {
      if (signal.aborted) return;
      if (location.href !== url.href) location.assign(url);
      else location.reload();
    });
    return true;
  }

  useEffect(() => {
    // Subject introductions vary in height. Keep the diagram at the same
    // screen position instead of restoring the old document's pixel offset.
    const previous = history.scrollRestoration;
    history.scrollRestoration = "manual";
    const restore = () => navigate(new URL(location.href), false);
    window.addEventListener("popstate", restore);
    return () => {
      history.scrollRestoration = previous;
      window.removeEventListener("popstate", restore);
    };
  }, [subject]);

  function onClick(event: MouseEvent) {
    if (event.defaultPrevented || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target instanceof Element && event.target.closest("a");
    if (link instanceof HTMLAnchorElement && !link.target && navigate(new URL(link.href))) event.preventDefault();
  }

  return { ...subject, selected, onClick, navigate: (path: string) => navigate(new URL(path, location.href)) };
}
