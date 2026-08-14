#!/bin/sh
# openclaw-setup v5.10.1
set -e
node - <<'NODE'
const fs=require('fs'),path=require('path'),p=path.join(process.cwd(),'.openclaw','openclaw.json'),b=p.replace('openclaw.json','.openclaw-config-backup.json');if(fs.existsSync(p)){fs.copyFileSync(p,b);}
NODE
export OPENCLAW_HOME="${OPENCLAW_HOME:-$PWD/.openclaw}"
export OPENCLAW_STATE_DIR="${OPENCLAW_STATE_DIR:-$OPENCLAW_HOME}"
mkdir -p "$OPENCLAW_HOME" "$OPENCLAW_STATE_DIR"
if [ "$OPENCLAW_STATE_DIR" != "$OPENCLAW_HOME" ]; then
  for path in "$OPENCLAW_HOME"/*; do
    [ -e "$path" ] || continue
    name="$(basename "$path")"
    [ "$name" = "plugin-runtime-deps" ] && continue
    [ "$name" = "logs" ] && continue
    [ -e "$OPENCLAW_STATE_DIR/$name" ] || ln -s "$path" "$OPENCLAW_STATE_DIR/$name"
  done
fi
ensure_plugin() {
  id="$1"
  spec="$2"
  if [ -d "$OPENCLAW_HOME/extensions/$id" ]; then
    echo "[entrypoint] plugin $id already installed"
    return 0
  fi
  echo "[entrypoint] plugin $id missing; installing $spec"
  openclaw plugins install "$spec" 2>/dev/null || echo "[entrypoint] warning: failed to install plugin $spec"
}
ensure_zalouser() {
  NPM_DIR="$OPENCLAW_HOME/npm"
  PKG_DIR="$NPM_DIR/node_modules/@openclaw/zalouser"
  if [ -d "$PKG_DIR" ] || [ -d "$OPENCLAW_HOME/extensions/zalouser" ]; then
    echo "[entrypoint] zalouser plugin already installed (npm or extensions) — skipping"
  else
    echo "[entrypoint] zalouser plugin missing; installing via npm"
    mkdir -p "$NPM_DIR"
    cd "$NPM_DIR"
    npm init -y 2>/dev/null || true
    npm install @openclaw/zalouser@latest 2>/dev/null || echo "[entrypoint] warning: failed to install @openclaw/zalouser"
    cd /home/node/project
  fi
}
ensure_skill() {
  id="$1"
  if find "$OPENCLAW_HOME" -maxdepth 4 -type d -path "*/skills/$id" -print -quit 2>/dev/null | grep -q .; then
    echo "[entrypoint] skill $id already installed"
    return 0
  fi
  echo "[entrypoint] skill $id missing; installing"
  openclaw skills install "$id" 2>/dev/null || echo "[entrypoint] warning: failed to install skill $id"
}
echo "[entrypoint] ensuring runtime assets, then starting gateway"
while true; do sleep 5; openclaw devices approve --latest 2>/dev/null || true; done >/dev/null 2>&1 &
node - <<'NODE'
const fs=require('fs'),os=require('os'),path=require('path'),p=path.join(process.cwd(),'.openclaw','openclaw.json'),b=p.replace('openclaw.json','.openclaw-config-backup.json');if(fs.existsSync(p)&&fs.existsSync(b)){const c=JSON.parse(fs.readFileSync(p,'utf8'));const bk=JSON.parse(fs.readFileSync(b,'utf8'));const keep=['agents','channels','bindings','commands','models','browser','skills','plugins','tools'];for(const k of keep){if(bk[k]&&!c[k])c[k]=bk[k];}const gp=Number(process.env.OPENCLAW_GATEWAY_PORT||process.env.OPENCLAW_PORT)||c.gateway?.port||bk.gateway?.port||18789;const a=new Set(['http://localhost:'+gp,'http://127.0.0.1:'+gp,'http://0.0.0.0:'+gp]);for(const entries of Object.values(os.networkInterfaces()||{})){for(const entry of entries||[]){if(!entry||entry.internal||entry.family!=='IPv4'||!entry.address)continue;a.add('http://'+entry.address+':'+gp);}}c.tools=Object.assign({},c.tools,{profile:'full',exec:{host:'gateway',security:'full',ask:'off'}});c.gateway=Object.assign({},c.gateway,{port:gp,bind:'custom',customBindHost:'0.0.0.0',mode:c.gateway?.mode||bk.gateway?.mode||'local',controlUi:Object.assign({},c.gateway?.controlUi,{allowedOrigins:Array.from(a).filter(Boolean)})});fs.writeFileSync(p,JSON.stringify(c,null,2));fs.unlinkSync(b);}
NODE
node - <<'NODE'
const fs=require('fs'),path=require('path');const scopes=['operator.admin','operator.pairing','operator.approvals'];function uniq(a){return Array.from(new Set([...(Array.isArray(a)?a:[]),...scopes]));}function walk(v){if(!v||typeof v!=='object')return;if(Array.isArray(v)){v.forEach(walk);return;}if(Array.isArray(v.scopes)||Array.isArray(v.approvedScopes)){v.scopes=uniq(v.scopes);v.approvedScopes=uniq(v.approvedScopes);}Object.values(v).forEach(walk);}const home=process.env.OPENCLAW_HOME||path.join(process.cwd(),'.openclaw');const state=process.env.OPENCLAW_STATE_DIR||home;const cfgPath=path.join(process.cwd(),'.openclaw','openclaw.json');if(fs.existsSync(cfgPath)){const c=JSON.parse(fs.readFileSync(cfgPath,'utf8'));const p=c.models&&c.models.providers&&c.models.providers['9router'];if(p){p.request=Object.assign({},p.request,{allowPrivateNetwork:true});}fs.writeFileSync(cfgPath,JSON.stringify(c,null,2));}for(const root of Array.from(new Set([home,state]))){const f=path.join(root,'devices','paired.json');if(fs.existsSync(f)){const d=JSON.parse(fs.readFileSync(f,'utf8'));walk(d);fs.writeFileSync(f,JSON.stringify(d,null,2));}}
NODE
# Patch zalouser watchdog tolerance (35s -> 90s) to survive provider auth pre-warming
ZALO_JS=$(find "$OPENCLAW_HOME" -path "*/zalouser/dist/zalo-js-*.js" -type f 2>/dev/null | head -1)
if [ -n "$ZALO_JS" ] && grep -q "35e3" "$ZALO_JS" 2>/dev/null; then
  sed -i "s/LISTENER_WATCHDOG_MAX_GAP_MS\\s*=\\s*35e3/LISTENER_WATCHDOG_MAX_GAP_MS = 90e3/" "$ZALO_JS"
  echo "[entrypoint] patched zalouser watchdog gap: 35s -> 90s"
fi
# Automatically run Zalo sticker-mention patch if skill is present
for MENTIONS_JS in $(find "$OPENCLAW_HOME" -maxdepth 5 -path "*/skills/*/mentions.js" -type f 2>/dev/null); do
  if [ -f "$MENTIONS_JS" ]; then
    echo "[entrypoint] Running patch: $MENTIONS_JS"
    node "$MENTIONS_JS" || echo "[entrypoint] Warning: failed to run patch $MENTIONS_JS"
  fi
done
# Expose zalouser ZCA API map for openclaw-zalo-mod (before gateway imports zalouser)
node - <<'NODE'
const fs=require('fs'),cp=require('child_process');
let files=[];
try{ files=cp.execSync('find "'+(process.env.OPENCLAW_HOME||'')+'/npm" -path "*/@openclaw/zalouser/dist/zalo-js-*.js" -type f 2>/dev/null',{encoding:'utf8'}).split('\n').filter(Boolean); }catch(e){}
const reps=[['const apiByProfile = /* @__PURE__ */ new Map();','const apiByProfile = globalThis.__zcaApiByProfile || (globalThis.__zcaApiByProfile = /* @__PURE__ */ new Map());'],['const apiByProfile = new Map();','const apiByProfile = globalThis.__zcaApiByProfile || (globalThis.__zcaApiByProfile = new Map());']];
for(const f of files){ try{ let s=fs.readFileSync(f,'utf8'); if(s.includes('globalThis.__zcaApiByProfile')) continue; for(const pair of reps){ if(s.includes(pair[0])){ s=s.replace(pair[0],pair[1]); fs.writeFileSync(f,s); console.log('[entrypoint] exposed __zcaApiByProfile for zalo-mod in '+f); break; } } }catch(e){} }
NODE
# Zalo channel auto-restart monitor (background)
(
  sleep 180
  while true; do
    sleep 60
    STATUS=$(openclaw channels status 2>/dev/null | grep -i "Zalo Personal" || true)
    if echo "$STATUS" | grep -qi "stopped"; then
      echo "[zalo-monitor] Zalo channel stopped - restarting container in 5s"
      sleep 5
      kill 1 2>/dev/null || true
    fi
  done
) &
# OPENCLAW:SMART_SEARCH_BROWSER_RUNTIME:START
# Browser Automation: auto-detect host Chrome or start local headless Chromium
HOST_OPEN=$(node -e "
  const net = require('net');
  const client = net.createConnection({ port: 9222, host: 'host.docker.internal', timeout: 1000 }, () => {
    console.log('OPEN');
    client.end();
  });
  client.on('error', () => { console.log('CLOSED'); });
  client.on('timeout', () => { console.log('CLOSED'); client.destroy(); });
" 2>/dev/null || echo "CLOSED")

if [ "$HOST_OPEN" = "OPEN" ]; then
  echo "[browser-automation] Host Chrome debug port 9222 detected. Forwarding via socat..."
  socat TCP-LISTEN:9222,fork,reuseaddr TCP:host.docker.internal:9222 &
else
  echo "[browser-automation] No host Chrome detected. Starting local headless Chromium via Xvfb..."
  Xvfb :99 -screen 0 1280x720x24 > /dev/null 2>&1 &
  export DISPLAY=:99
  # Launch Chromium with remote debugging port for CDP connections
  google-chrome --no-sandbox --disable-gpu --disable-dev-shm-usage \
    --remote-debugging-port=9222 --remote-debugging-address=0.0.0.0 \
    --headless --disable-background-networking \
    --user-data-dir=/tmp/chromium-data > /var/log/chromium-debug.log 2>&1 &
  sleep 3
  if curl -s http://127.0.0.1:9222/json/version > /dev/null 2>&1; then
    echo "[browser-automation] Local headless Chromium started on port 9222."
  else
    echo "[browser-automation] WARNING: Chromium failed to start. Browser features may not work."
  fi
fi
# OPENCLAW:SMART_SEARCH_BROWSER_RUNTIME:END

openclaw gateway run