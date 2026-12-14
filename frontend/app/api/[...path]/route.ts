// `web` → `api` 넘김 (설계 10.4, R-13): 요청마다 API_ORIGIN을 읽어 같은 경로·쿼리·본문으로 보내고, 응답 본문을 그대로 흘려보낸다.
export const runtime = "nodejs";
export const dynamic = "force-dynamic";

type Ctx = { params: Promise<{ path: string[] }> };

async function proxy(req: Request, ctx: Ctx): Promise<Response> {
  const { path } = await ctx.params;
  const origin = process.env.API_ORIGIN;
  if (!origin) return Response.json({ error: "API_ORIGIN이 설정되지 않음" }, { status: 500 });
  const url = new URL(req.url);
  const target = `${origin}/api/${path.map(encodeURIComponent).join("/")}${url.search}`;
  const init: RequestInit = {
    method: req.method,
    headers: { "content-type": req.headers.get("content-type") ?? "application/json" },
    cache: "no-store",
  };
  if (req.method !== "GET" && req.method !== "HEAD") init.body = await req.text();
  let upstream: Response;
  try {
    upstream = await fetch(target, init);
  } catch {
    return Response.json({ error: "처리 서버(api)에 닿지 못함" }, { status: 502 });
  }
  return new Response(upstream.body, {
    status: upstream.status,
    headers: {
      "content-type": upstream.headers.get("content-type") ?? "application/json",
      "cache-control": "no-store",
    },
  });
}

export { proxy as GET, proxy as POST };
