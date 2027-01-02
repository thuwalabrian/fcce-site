import assert from "node:assert/strict";
import { onRequest } from "../functions/contact.js";

function createDb() {
  const submissions = [];
  const limits = [];
  return {
    submissions,
    limits,
    prepare(sql) {
      const statement = {
        args: [],
        bind(...args) {
          statement.args = args;
          return statement;
        },
        async run() {
          if (sql.includes("DELETE FROM contact_rate_limits")) {
            const cutoff = statement.args[0];
            for (let i = limits.length - 1; i >= 0; i -= 1) {
              if (limits[i].created_at < cutoff) limits.splice(i, 1);
            }
            return { meta: {} };
          }
          if (sql.includes("INSERT INTO contact_rate_limits")) {
            limits.push({ client_key: statement.args[0], created_at: statement.args[1] });
            return { meta: {} };
          }
          if (sql.includes("INSERT INTO contact_submissions")) {
            submissions.push({
              name: statement.args[0],
              email: statement.args[2],
              message: statement.args[8],
            });
            return { meta: { last_row_id: submissions.length } };
          }
          throw new Error("Unexpected run SQL: " + sql);
        },
        async first() {
          if (sql.includes("SELECT COUNT(*) AS n FROM contact_rate_limits")) {
            const [clientKey, windowStart] = statement.args;
            const n = limits.filter(
              (row) => row.client_key === clientKey && row.created_at >= windowStart,
            ).length;
            return { n };
          }
          throw new Error("Unexpected first SQL: " + sql);
        },
      };
      return statement;
    },
  };
}

function formRequest(fields, headers = {}) {
  const body = new URLSearchParams(fields);
  return new Request("https://fcce-site.pages.dev/contact", {
    method: "POST",
    headers: {
      "content-type": "application/x-www-form-urlencoded",
      "cf-connecting-ip": "203.0.113.10",
      ...headers,
    },
    body,
  });
}

async function post(db, fields, headers, env = {}) {
  return onRequest({
    request: formRequest(fields, headers),
    env: { DB: db, ...env },
    next: async () => new Response("static"),
  });
}

const valid = {
  name: "Test User",
  email: "test@example.com",
  message: "Project enquiry",
};

const db = createDb();

{
  const response = await post(db, valid);
  assert.equal(response.status, 303);
  assert.equal(response.headers.get("Location"), "/contact?sent=1#callback");
  assert.equal(db.submissions.length, 1);
}

{
  const response = await post(db, { ...valid, website: "spam" }, { accept: "application/json" });
  assert.equal(response.status, 422);
  assert.equal(db.submissions.length, 1);
}

{
  const response = await post(db, { name: "", email: "bad", message: "" });
  assert.equal(response.status, 303);
  assert.equal(response.headers.get("Location"), "/contact?error=1#callback");
}

{
  const jsonResponse = await post(
    db,
    { ...valid, email: "json@example.com" },
    { accept: "application/json", "x-requested-with": "fetch" },
  );
  assert.equal(jsonResponse.status, 201);
  const payload = await jsonResponse.json();
  assert.equal(payload.ok, true);
}

{
  const limitedDb = createDb();
  const statuses = [];
  for (let i = 0; i < 6; i += 1) {
    const response = await post(limitedDb, { ...valid, email: `person${i}@example.com` }, { accept: "application/json" });
    statuses.push(response.status);
  }
  assert.deepEqual(statuses, [201, 201, 201, 201, 201, 429]);
  assert.equal(limitedDb.submissions.length, 5);
}

{
  const getResponse = await onRequest({
    request: new Request("https://fcce-site.pages.dev/contact?sent=1"),
    env: {},
    next: async () =>
      new Response(
        '<p class="form-lede">Share the essentials and our team will get back to you within one working day. You can leave optional fields blank.</p>',
        { headers: { "content-type": "text/html" } },
      ),
  });
  const html = await getResponse.text();
  assert.match(html, /Thank you — your request has been received/);
}

{
  const getResponse = await onRequest({
    request: new Request("https://fcce-site.pages.dev/contact?service=design-development"),
    env: {},
    next: async () => new Response('<option value="design-development">Design development</option>'),
  });
  const html = await getResponse.text();
  assert.match(html, /<option value="design-development" selected>/);
}

{
  const originalFetch = globalThis.fetch;
  let called = 0;
  globalThis.fetch = async () => {
    called += 1;
    return new Response("{}", { status: 200 });
  };
  const response = await post(createDb(), valid);
  globalThis.fetch = originalFetch;
  assert.equal(response.status, 303);
  assert.equal(called, 0);
}

{
  const originalFetch = globalThis.fetch;
  let payload;
  globalThis.fetch = async (url, options) => {
    payload = { url, options, body: JSON.parse(options.body) };
    return new Response("{}", { status: 200 });
  };
  const notifyDb = createDb();
  const response = await post(
    notifyDb,
    { ...valid, name: "Ada <script>", message: "Need <b>design</b> help" },
    {},
    {
      RESEND_API_KEY: "re_test",
      CONTACT_FROM: "FCCE Website <website@fcceconsulting.mw>",
      CONTACT_NOTIFY_TO: "info@fcceconsulting.mw",
    },
  );
  globalThis.fetch = originalFetch;
  assert.equal(response.status, 303);
  assert.equal(notifyDb.submissions.length, 1);
  assert.equal(payload.url, "https://api.resend.com/emails");
  assert.equal(payload.body.reply_to, "test@example.com");
  assert.match(payload.body.html, /Ada &lt;script&gt;/);
  assert.match(payload.body.html, /Need &lt;b&gt;design&lt;\/b&gt; help/);
  assert.doesNotMatch(payload.body.html, /<script>/);
  assert.match(payload.body.text, /Time: /);
}

{
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async () => new Response("nope", { status: 500 });
  const failDb = createDb();
  const response = await post(
    failDb,
    valid,
    {},
    {
      RESEND_API_KEY: "re_test",
      CONTACT_FROM: "FCCE Website <website@fcceconsulting.mw>",
      CONTACT_NOTIFY_TO: "info@fcceconsulting.mw",
    },
  );
  globalThis.fetch = originalFetch;
  assert.equal(response.status, 303);
  assert.equal(response.headers.get("Location"), "/contact?sent=1#callback");
  assert.equal(failDb.submissions.length, 1);
}

console.log("contact function tests passed");
