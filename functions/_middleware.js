const PRODUCTION_PAGES_HOST = "fcce-site.pages.dev";

function requestHost(request) {
  const host = (request.headers.get("host") || new URL(request.url).host || "").trim().toLowerCase();
  return host.replace(/:\d+$/, "");
}

function isPreviewHost(host) {
  return host.endsWith(".fcce-site.pages.dev") && host !== PRODUCTION_PAGES_HOST;
}

export async function onRequest(context) {
  const canonicalHost = (context.env.CANONICAL_HOST || "").trim().toLowerCase().replace(/:\d+$/, "");
  if (!canonicalHost) return context.next();

  const host = requestHost(context.request);
  if (!host || host === canonicalHost || isPreviewHost(host)) return context.next();

  const url = new URL(context.request.url);
  const destination = `https://${canonicalHost}${url.pathname}${url.search}`;
  const method = context.request.method.toUpperCase();
  const status = method === "GET" || method === "HEAD" ? 301 : 308;
  return Response.redirect(destination, status);
}
