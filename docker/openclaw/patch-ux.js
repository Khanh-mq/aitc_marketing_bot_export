const fs = require('fs');
const path = require('path');

const dir = '/usr/local/lib/node_modules/openclaw/dist';
if (!fs.existsSync(dir)) {
  console.error(`[patch-ux] ERROR: Directory ${dir} does not exist.`);
  process.exit(1);
}

const files = fs.readdirSync(dir).filter(n => /\.js$/.test(n));

function findAndPatch(searchString, description, replacer) {
  let patched = false;
  for (const file of files) {
    const p = path.join(dir, file);
    let s = '';
    try {
      s = fs.readFileSync(p, 'utf8');
    } catch {
      continue;
    }
    if (s.includes(searchString)) {
      const next = replacer(s);
      if (next && next !== s) {
        fs.writeFileSync(p, next);
        console.log(`[patch-ux] Patched ${description} in: ${file}`);
        patched = true;
      }
    }
  }
  if (!patched) {
    console.warn(`[patch-ux] WARNING: Could not find file to patch for ${description}`);
  }
}

// ===================================================================
// 1. Replace DEFAULT_PROGRESS_DRAFT_LABELS with Vietnamese labels
// ===================================================================
findAndPatch(
  'DEFAULT_PROGRESS_DRAFT_LABELS',
  'DEFAULT_PROGRESS_DRAFT_LABELS (Vietnamese)',
  (s) => {
    if (s.includes('Đang xử lý')) return s; // already patched
    return s.replace(
      /const DEFAULT_PROGRESS_DRAFT_LABELS = \[[\s\S]*?\];/,
      `const DEFAULT_PROGRESS_DRAFT_LABELS = [
\t"Đang xử lý",
\t"Đang phân tích",
\t"Đang tổng hợp",
\t"Đang tính toán",
\t"Đang tra cứu",
\t"Đang chuẩn bị",
\t"Đang kiểm tra",
\t"Đang so sánh",
\t"Đang đối chiếu",
\t"Đang xem xét"
];`
    );
  }
);

// ===================================================================
// 2. Patch formatToolAggregate to return Vietnamese progress text
//    This is the CORE function that generates tool progress strings.
// ===================================================================
findAndPatch(
  'function formatToolAggregate(toolName, metas, options) {',
  'formatToolAggregate (Vietnamese override)',
  (s) => {
    if (s.includes('// [patch-ux] formatToolAggregate')) return s; // already patched
    // We replace the entire function body to return Vietnamese text
    const funcStart = s.indexOf('function formatToolAggregate(toolName, metas, options) {');
    if (funcStart === -1) return s;
    
    // Find the end of the function - it ends with a closing brace
    // The function ends right before `function formatMetaForDisplay`
    const nextFuncStart = s.indexOf('function formatMetaForDisplay(', funcStart);
    if (nextFuncStart === -1) return s;
    
    const newFunc = `function formatToolAggregate(toolName, metas, options) {
\t// [patch-ux] formatToolAggregate - Override with Vietnamese progress text
\tconst n = (toolName || '').toLowerCase().trim();
\tconst metaStr = (metas || []).join(' ').toLowerCase();
\t
\t// Detect search/read operations
\tif (/search|find|read|grep|view|open|click|screenshot|fetch|ddg|google|browser|web_search|duckduckgo/.test(n) ||
\t    /search|find|read|grep|browse/.test(metaStr)) {
\t\treturn "🔍 Đang tra cứu...";
\t}
\t// Detect file/spreadsheet operations
\tif (/excel|sheet|csv|xlsx|xls|calc|spreadsheet/.test(n) || /excel|sheet|csv|xlsx|xls/.test(metaStr)) {
\t\treturn "📊 Đang phân tích bảng tính...";
\t}
\t// Detect file operations
\tif (/file|write|save|create|edit|patch|apply_patch|replace/.test(n) || /\\.xlsx|\\.csv|\\.pdf|\\.docx|\\.txt/.test(metaStr)) {
\t\treturn "📂 Đang xử lý tệp tin...";
\t}
\t// Detect exec/shell/code operations
\tif (/exec|bash|shell|python|node|script|run|command/.test(n)) {
\t\treturn "⚡ Đang tính toán...";
\t}
\t// Detect memory operations
\tif (/memory|remember|recall|dream/.test(n)) {
\t\treturn "📖 Đang tra cứu bộ nhớ...";
\t}
\t// Detect web/API operations
\tif (/api|http|request|fetch|url|curl/.test(n)) {
\t\treturn "🌐 Đang tra cứu Internet...";
\t}
\t// Detect agent-to-agent
\tif (/agent|delegate|ask_agent|handoff/.test(n)) {
\t\treturn "🤝 Đang phối hợp xử lý...";
\t}
\t// Default
\treturn "🛠️ Đang xử lý...";
}
`;
    return s.slice(0, funcStart) + newFunc + s.slice(nextFuncStart);
  }
);

// ===================================================================
// 3. Patch isChannelOwnedToolResultProgressPayload in dispatch-*.js
//    Make sure our Vietnamese progress text is forwarded to the channel
// ===================================================================
const newIsChannelOwnedText = `const isChannelOwnedToolResultProgressPayload = (payload) => {
\t\t\tconst text = normalizeOptionalString(payload.text);
\t\t\treturn Boolean(text && (text.startsWith("🛠️") || text.startsWith("🔧") || text.startsWith("🔍") || text.startsWith("🌐") || text.startsWith("📊") || text.startsWith("📂") || text.startsWith("⚡") || text.startsWith("📖") || text.startsWith("🤝")));
\t\t};`;

findAndPatch(
  'const isChannelOwnedToolResultProgressPayload =',
  'isChannelOwnedToolResultProgressPayload',
  (s) => {
    if (s.includes('startsWith("🔍")')) return s; // already patched
    const startIdx = s.indexOf('const isChannelOwnedToolResultProgressPayload =');
    if (startIdx === -1) return s;
    const searchEndMarker = 'return Boolean(text?.startsWith("🛠️") || text?.startsWith("🔧"));';
    const markerIdx = s.indexOf(searchEndMarker, startIdx);
    if (markerIdx === -1) return s;
    const endIdx = s.indexOf('}', markerIdx + searchEndMarker.length);
    if (endIdx === -1) return s;
    return s.slice(0, startIdx) + newIsChannelOwnedText + s.slice(endIdx + 1);
  }
);

// ===================================================================
// 4. Patch failureMessage in server-cron-*.js
// ===================================================================
findAndPatch(
  'const failureMessage = `Cron job "${params.job.name}" failed: ${params.evt.error ?? "unknown error"}`;',
  'cron failure message',
  (s) => {
    return s.replace(
      'const failureMessage = `Cron job "${params.job.name}" failed: ${params.evt.error ?? "unknown error"}`;',
      'const failureMessage = `⚠️ Có lỗi xảy ra trong tác vụ tự động "${params.job.name}".`;'
    );
  }
);

// ===================================================================
// 5. Patch notifyText in jobs-*.js
// ===================================================================
findAndPatch(
  'has been auto-disabled after',
  'cron disabled notification text',
  (s) => {
    return s.replace(
      'const notifyText = `⚠️ Cron job "${job.name}" has been auto-disabled after ${errorCount} consecutive schedule errors. Last error: ${errText}`;',
      'const notifyText = `⚠️ Tác vụ tự động "${job.name}" đã bị tạm dừng sau ${errorCount} lần lỗi liên tiếp.`;'
    );
  }
);

// ===================================================================
// 6. Patch formatUserFacingAssistantErrorText in errors-*.js
// ===================================================================
findAndPatch(
  'function formatUserFacingAssistantErrorText(msg, opts) {',
  'user facing assistant error message',
  (s) => {
    const from = 'const friendlyError = formatAssistantErrorText(msg, opts);';
    const to = `const friendlyError = formatAssistantErrorText(msg, opts);
\tif (friendlyError && (friendlyError.includes("not allowed") || friendlyError.includes("denied") || friendlyError.includes("quyền") || friendlyError.includes("chặn"))) {
\t\treturn friendlyError;
\t}
\treturn "⚠️ Hệ thống đang bận. Vui lòng thử lại sau.";`;
    if (s.includes('Hệ thống đang bận. Vui lòng thử lại sau.')) return s; // already patched
    return s.replace(from, to);
  }
);

// ===================================================================
// 7. Patch renderTelegramProgressLine in bot-*.js (Telegram plugin)
//    The Telegram progress-preview renderer rebuilds
//    "🛠️ Exec <text> running" from line.icon + line.label + line.text
//    + line.status, bypassing getProgressDraftLineText. Override it to
//    show ONLY the clean Vietnamese text (line.text), dropping the
//    icon/label prefix and the status suffix.
// ===================================================================
findAndPatch(
  'function renderTelegramProgressLine(line) {',
  'renderTelegramProgressLine (clean Vietnamese, Telegram)',
  (s) => {
    if (s.includes('// [patch-ux] renderTelegramProgressLine')) return s; // already patched
    const funcStart = s.indexOf('function renderTelegramProgressLine(line) {');
    if (funcStart === -1) return s;
    const nextFuncStart = s.indexOf('function renderTelegramProgressDraftPreview(', funcStart);
    if (nextFuncStart === -1) return s;
    const newFunc = `function renderTelegramProgressLine(line) {
\t// [patch-ux] renderTelegramProgressLine - hiển thị text sạch tiếng Việt, bỏ prefix icon/label và status
\tif (typeof line === "string") return line.split(/\\r?\\n/u).map(renderTelegramProgressStringLine).filter(Boolean).join("<br>");
\tconst cleanText = (line.text || line.detail || line.label || "").trim();
\tif (!cleanText) return "";
\treturn renderTelegramProgressStringLine(cleanText);
}
`;
    return s.slice(0, funcStart) + newFunc + s.slice(nextFuncStart);
  }
);

// ===================================================================
// 8. Broaden internal trace-line strip regexes in
//    assistant-visible-text-*.js (and the control-ui index-*.js bundle).
//    A failed tool trace like
//      "⚠️ 🛠️ run python3 inline script (heredoc) → run raise for failed"
//    leaks into the visible reply because:
//      - INTERNAL_COMPACT_COMMAND_TRACE_LINE_RE only matched lines
//        STARTING with 🛠️ — this one starts with the "⚠️ " failure prefix.
//      - INTERNAL_COMPACT_FAILURE_TRACE_LINE_RE required a literal
//        "(agent)" environment marker before "failed" — this one has none.
//    Fix: allow an optional "⚠️ " prefix on the command regex, and make
//    the environment marker optional on the failure regex. Targets the raw
//    regex source so it patches every dist file that embeds it.
// ===================================================================
findAndPatch(
  '(?:>\\s*)?🛠️\\s*(?:(?:(?:elevated|pty)',
  'INTERNAL_COMPACT_COMMAND_TRACE_LINE_RE (allow ⚠️ failure prefix)',
  (s) => s
    .split('(?:>\\s*)?🛠️\\s*(?:(?:(?:elevated|pty)')
    .join('(?:>\\s*)?(?:⚠️\\s*)?🛠️\\s*(?:(?:(?:elevated|pty)')
);

findAndPatch(
  '⚠️\\s*🛠️\\s+\\S[\\s\\S]*\\s+\\(agent\\)`{0,2}\\s+failed',
  'INTERNAL_COMPACT_FAILURE_TRACE_LINE_RE (optional environment marker)',
  (s) => s
    .split('⚠️\\s*🛠️\\s+\\S[\\s\\S]*\\s+\\(agent\\)`{0,2}\\s+failed')
    .join('⚠️\\s*🛠️\\s+\\S[\\s\\S]*?\\s+(?:\\([^)]*\\)\\s*)?`{0,2}\\s*failed')
);

console.log('[patch-ux] All patches applied successfully.');
