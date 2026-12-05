import { expect } from "bun:test";
import { JSDOM } from "jsdom";

const dom = new JSDOM("<!doctype html><html><body></body></html>", {
  url: "http://localhost",
});
expect.extend({
  toBeInTheDocument(received: Element) {
    return {
      pass: Boolean(received),
      message: () => "Expected element to be in the document",
    };
  },
  toHaveTextContent(received: Element, expected: string | RegExp) {
    const text = received?.textContent ?? "";
    const pass =
      typeof expected === "string"
        ? text.includes(expected)
        : expected.test(text);
    return {
      pass,
      message: () => `Expected text ${String(expected)} in ${text}`,
    };
  },
});

Object.assign(globalThis, {
  window: dom.window,
  document: dom.window.document,
  navigator: dom.window.navigator,
  HTMLElement: dom.window.HTMLElement,
  Node: dom.window.Node,
  localStorage: dom.window.localStorage,
  sessionStorage: dom.window.sessionStorage,
});
