const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const MAX_LEN = 2000;
const RATE_LIMIT_WINDOW_SECONDS = 900;
const RATE_LIMIT_MAX_REQUESTS = 5;

const SUCCESS_HTML =
  '<p class="form-success">Thank you — your request has been received. We’ll be in touch within one working day.</p>';
const ERROR_HTML = '<p class="form-status is-error">Please check the form and try again.</p>';
const RATE_LIMIT_HTML =
  '<p class="form-status is-error">Too many requests. Please wait 15 minutes before trying again.</p>';
const FORM_LEDE =
  "Share the essentials and our team will get back to you within one working day. You can leave optional fields blank.</p>";

function clean(value, limit = MAX_LEN) {
  return String(value || "")
    .trim()
    .slice(0, limit);
}

function validate(name, email, message) {
  const errors = [];
  if (!name) errors.push("Please enter your full name.");
  if (!email) errors.push("Please enter your email address.");
  else if (!EMAIL_RE.test(email)) errors.push("Please enter a valid email address.");
  if (!message) errors.push("Please tell us a little about your project.");
  return errors;
}

function wantsJson(request) {
  const accept = request.headers.get("accept") || "";
  const requestedWith = (request.headers.get("x-requested-with") || "").toLowerCase();
  return accept.includes("application/json") || requestedWith === "fetch";
}

function json(body, status) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json; charset=utf-8" },
  });
}

function redirect(path) {
  return new Response(null, {
    status: 303,
    headers: { Location: path },
  });
}

function clientIp(request) {
  return (
    request.headers.get("cf-connecting-ip") ||
    (request.headers.get("x-forwarded-for") || "").split(",")[0].trim() ||
    "unknown"
  );
}

async function hashIp(ip, secret) {
  const data = new TextEncoder().encode(`${secret || "fcce-pages"}:${ip}`);
  const digest = await crypto.subtle.digest("SHA-256", data);
  return [...new Uint8Array(digest)].map((byte) => byte.toString(16).padStart(2, "0")).join("");
}

async function isRateLimited(db, ipHash) {
  const now = Math.floor(Date.now() / 1000);
  const windowStart = now - RATE_LIMIT_WINDOW_SECONDS;
  await db.prepare("DELETE FROM contact_rate_limits WHERE created_at < ?").bind(windowStart).run();
  const row = await db
    .prepare(
      "SELECT COUNT(*) AS n FROM contact_rate_limits WHERE client_key = ? AND created_at >= ?",
    )
    .bind(ipHash, windowStart)
    .first();
  const attempts = Number(row && row.n ? row.n : 0);
  if (attempts >= RATE_LIMIT_MAX_REQUESTS) return true;
  await db
    .prepare("INSERT INTO contact_rate_limits (client_key, created_at) VALUES (?, ?)")
    .bind(ipHash, now)
    .run();
  return false;
}

async function saveSubmission(db, fields, createdAt) {
  const result = await db
    .prepare(
      `INSERT INTO contact_submissions
        (name, organisation, email, phone, address, city, country, service, message, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`,
    )
    .bind(
      fields.name,
      fields.organisation,
      fields.email,
      fields.phone,
      fields.address,
      fields.city,
      fields.country,
      fields.service,
      fields.message,
      createdAt,
    )
    .run();
  return Number(result.meta && result.meta.last_row_id ? result.meta.last_row_id : 0);
}

function escapeHtml(value) {
  return String(value || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function notificationConfigured(env) {
  return Boolean(
    (env.RESEND_API_KEY || "").trim() &&
      (env.CONTACT_NOTIFY_TO || "").trim() &&
      (env.CONTACT_FROM || env.CONTACT_NOTIFY_FROM || "").trim(),
  );
}

async function notifyByEmail(env, submissionId, fields) {
  if (!notificationConfigured(env)) return;

  const apiKey = env.RESEND_API_KEY.trim();
  const recipient = env.CONTACT_NOTIFY_TO.trim();
  const sender = (env.CONTACT_FROM || env.CONTACT_NOTIFY_FROM).trim();
  const submittedAt = fields.createdAt || new Date().toISOString();
  const rows = [
    ["Submission ID", String(submissionId)],
    ["Name", fields.name],
    ["Email", fields.email],
    ["Phone", fields.phone || "Not provided"],
    ["Organisation", fields.organisation || "Not provided"],
    ["Service", fields.service || "Not specified"],
    ["Time", submittedAt],
    ["Message", fields.message],
  ];
  const text = rows.map(([label, value]) => `${label}: ${value}`).join("\n");
  const html =
    "<table>" +
    rows
      .map(
        ([label, value]) =>
          `<tr><th align="left">${escapeHtml(label)}</th><td>${escapeHtml(value).replace(/\n/g, "<br>")}</td></tr>`,
      )
      .join("") +
    "</table>";

  const response = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      from: sender,
      to: [recipient],
      reply_to: fields.email,
      subject: `New FCCE callback request #${submissionId}`,
      text,
      html,
    }),
  });
  if (!response.ok) {
    console.error(`Callback submission ${submissionId} was stored but email delivery failed`);
  }
}

function fail(request, errors, status, redirectPath) {
  if (wantsJson(request)) return json({ ok: false, errors }, status);
  return redirect(redirectPath);
}

async function handlePost(context) {
  const { request, env } = context;
  const form = await request.formData();
  const fields = {
    name: clean(form.get("name"), 200),
    organisation: clean(form.get("organisation"), 200),
    email: clean(form.get("email"), 254),
    phone: clean(form.get("phone"), 50),
    address: clean(form.get("address"), 300),
    city: clean(form.get("city"), 100),
    country: clean(form.get("country"), 100),
    service: clean(form.get("service"), 100),
    message: clean(form.get("message")),
    website: clean(form.get("website"), 200),
  };

  if (fields.website) {
    return fail(request, ["Submission rejected."], 422, "/contact?error=1#callback");
  }

  if (!env.DB) {
    return fail(request, ["The contact form is unavailable."], 500, "/contact?error=1#callback");
  }

  const ipHash = await hashIp(clientIp(request), env.RATE_LIMIT_SECRET);
  if (await isRateLimited(env.DB, ipHash)) {
    return fail(
      request,
      ["Too many requests. Please wait 15 minutes before trying again."],
      429,
      "/contact?rate_limited=1#callback",
    );
  }

  const errors = validate(fields.name, fields.email, fields.message);
  if (errors.length) {
    return fail(request, errors, 422, "/contact?error=1#callback");
  }

  let submissionId;
  const createdAt = new Date().toISOString().replace(/\.\d{3}Z$/, "Z");
  try {
    submissionId = await saveSubmission(env.DB, fields, createdAt);
  } catch (error) {
    console.error("Failed to store callback submission", error);
    return fail(request, ["We couldn’t send your request. Please try again."], 500, "/contact?error=1#callback");
  }

  try {
    await notifyByEmail(env, submissionId, { ...fields, createdAt });
  } catch (error) {
    console.error(`Callback submission ${submissionId} was stored but email delivery failed`, error);
  }

  if (wantsJson(request)) {
    return json(
      {
        ok: true,
        id: submissionId,
        message: "Thank you — your request has been received. We’ll be in touch within one working day.",
      },
      201,
    );
  }

  return redirect("/contact?sent=1#callback");
}

function applyContactState(html, url) {
  let next = html;
  const sent = url.searchParams.get("sent") === "1";
  const error = url.searchParams.get("error") === "1";
  const rateLimited = url.searchParams.get("rate_limited") === "1";
  const banners = [];
  if (sent) banners.push(SUCCESS_HTML);
  if (error) banners.push(ERROR_HTML);
  if (rateLimited) banners.push(RATE_LIMIT_HTML);
  if (banners.length && next.includes(FORM_LEDE)) {
    next = next.replace(FORM_LEDE, FORM_LEDE + "\n      " + banners.join("\n      "));
  }

  const service = url.searchParams.get("service");
  if (service && /^[a-z0-9-]+$/.test(service)) {
    next = next.replace(`<option value="${service}">`, `<option value="${service}" selected>`);
  }
  return next;
}

async function handleGet(context) {
  const url = new URL(context.request.url);
  if (url.pathname === "/contact/") {
    url.pathname = "/contact";
    return Response.redirect(url.toString(), 301);
  }

  const assetResponse = await context.next();
  const needsRewrite =
    url.searchParams.get("sent") === "1" ||
    url.searchParams.get("error") === "1" ||
    url.searchParams.get("rate_limited") === "1" ||
    Boolean(url.searchParams.get("service"));
  if (!needsRewrite) return assetResponse;

  const html = applyContactState(await assetResponse.text(), url);
  const headers = new Headers(assetResponse.headers);
  headers.delete("content-length");
  return new Response(html, { status: assetResponse.status, headers });
}

export async function onRequest(context) {
  const method = context.request.method.toUpperCase();
  if (method === "POST") return handlePost(context);
  if (method === "GET" || method === "HEAD") return handleGet(context);
  return new Response("Method Not Allowed", {
    status: 405,
    headers: { Allow: "GET, HEAD, POST" },
  });
}
