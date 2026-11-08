"""Diagnóstico do servidor MCP oficial do OpenSubtitles (v1.5.0) a correr localmente.
Compara os endereços /message e /json com um cliente que não se identifica como Node."""
import asyncio, json, time, urllib.request

BASE = "http://127.0.0.1:1620"
INIT = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                   "clientInfo": {"name": "teste", "version": "1"}}}


def wait_up():
    for _ in range(60):
        try:
            urllib.request.urlopen(BASE + "/health", timeout=1).read()
            return True
        except Exception:
            time.sleep(0.5)
    return False


def raw_post(path, ua):
    req = urllib.request.Request(BASE + path, data=json.dumps(INIT).encode(), method="POST",
                                 headers={"Content-Type": "application/json",
                                          "Accept": "application/json, text/event-stream",
                                          "User-Agent": ua})
    with urllib.request.urlopen(req, timeout=10) as r:
        body = r.read().decode("utf-8", "replace")
    try:
        json.loads(body)
        ok = "JSON válido"
    except Exception as e:
        ok = f"JSON INVÁLIDO ({type(e).__name__})"
    print(f"  POST {path:9s} UA={ua!r:22s} -> {ok}; início do corpo: {body[:40]!r}")


async def sdk(path):
    try:
        from mcp.client.streamable_http import streamablehttp_client as client
    except ImportError:
        from mcp.client.streamable_http import streamable_http_client as client
    from mcp import ClientSession
    try:
        async with asyncio.timeout(15):
            async with client(BASE + path) as streams:
                read, write = streams[0], streams[1]
                async with ClientSession(read, write) as s:
                    init = await s.initialize()
                    tools = await s.list_tools()
                    print(f"  SDK  {path:9s} -> LIGADO: servidor {(getattr(init,"server_info",None) or getattr(init,"serverInfo")).name}; "
                          f"ferramentas: {[t.name for t in tools.tools]}")
    except BaseException as e:  # noqa
        msg = str(e) or type(e).__name__
        if hasattr(e, "exceptions"):
            msg = "; ".join(f"{type(x).__name__}: {x}" for x in e.exceptions)
        print(f"  SDK  {path:9s} -> FALHOU: {type(e).__name__}: {msg[:200]}")


if __name__ == "__main__":
    if not wait_up():
        raise SystemExit("servidor local não arrancou")
    print("1) Pedido de ligação (initialize) em bruto:")
    for path in ("/message", "/json"):
        for ua in ("Claude-User", "python-httpx/0.28.1", "node"):
            raw_post(path, ua)
    print("2) Cliente MCP oficial (Python SDK):")
    for path in ("/message", "/json"):
        asyncio.run(sdk(path))
