---
name: browser-automation
description: Use when controlling a real web page with the browser-tool CLI - open pages, read rendered text/links, click, fill forms, screenshot, manage tabs. For plain web search use the built-in web_search instead.
user-invocable: false
---

# Browser Automation

This skill owns browser automation only. For normal web search, use OpenClaw's built-in `web_search` capability.

Run commands from the workspace root:

- `node skills/browser-automation/browser-tool.js status`
- or `cd skills/browser-automation && node browser-tool.js status`

## Chrome Debug Mode

On a desktop machine, start real Chrome in debug mode before asking the bot to browse:

- Windows: run `skills/browser-automation/start-chrome-debug.bat`
- macOS/Linux: run `./skills/browser-automation/start-chrome-debug.sh`

The tool will try real host Chrome first. If Chrome debug is not available, it falls back to local headless Chromium, which is suitable for VPS/server use.

## Browser Commands

- `node skills/browser-automation/browser-tool.js status`: check the active browser/tab
- `node skills/browser-automation/browser-tool.js open <url>`: open a page
- `node skills/browser-automation/browser-tool.js get_text [max_chars]`: read rendered page text
- `node skills/browser-automation/browser-tool.js get_links [filter]`: list links
- `node skills/browser-automation/browser-tool.js click "<selector>"`: click an element
- `node skills/browser-automation/browser-tool.js fill "<selector>" "<text>"`: fill an input
- `node skills/browser-automation/browser-tool.js scroll [px]`: scroll the page
- `node skills/browser-automation/browser-tool.js screenshot [path]`: capture the viewport
- `node skills/browser-automation/browser-tool.js tabs`: list tabs

Do not use `search-tool.js`; this plugin does not provide search. Use `web_search` for search and this browser tool only when a rendered browser is needed.
