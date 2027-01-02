import assert from "node:assert/strict";
import { onRequest } from "../functions/_middleware.js";

async function run(url, env = {}, method = "GET") {
  let passed = false;
  const response = await onRequest({
    request: new Request(url, { method }),
    env,
    next: async () => {
      passed = true;
      return new Response("ok");
    },
  });
  return { response, passed };
}

{
  const { response, passed } = await run("https://fcce-site.pages.dev/about?x=1");
  assert.equal(passed, true);
  assert.equal(await response.text(), "ok");
}

{
  const { response, passed } = await run("https://fcce-site.pages.dev/about?x=1", {
    CANONICAL_HOST: "fcceconsulting.mw",
  });
  assert.equal(passed, false);
  assert.equal(response.status, 301);
  assert.equal(response.headers.get("Location"), "https://fcceconsulting.mw/about?x=1");
}

{
  const { response, passed } = await run("https://www.fcceconsulting.mw/contact", {
    CANONICAL_HOST: "fcceconsulting.mw",
  });
  assert.equal(passed, false);
  assert.equal(response.status, 301);
  assert.equal(response.headers.get("Location"), "https://fcceconsulting.mw/contact");
}

{
  const { response, passed } = await run("https://preview.fcce-site.pages.dev/services", {
    CANONICAL_HOST: "fcceconsulting.mw",
  });
  assert.equal(passed, true);
  assert.equal(await response.text(), "ok");
}

{
  const { response, passed } = await run("https://fcceconsulting.mw/health", {
    CANONICAL_HOST: "fcceconsulting.mw",
  });
  assert.equal(passed, true);
  assert.equal(await response.text(), "ok");
}

{
  const { response, passed } = await run(
    "https://fcce-site.pages.dev/contact",
    { CANONICAL_HOST: "fcceconsulting.mw" },
    "POST",
  );
  assert.equal(passed, false);
  assert.equal(response.status, 308);
  assert.equal(response.headers.get("Location"), "https://fcceconsulting.mw/contact");
}

console.log("canonical middleware tests passed");
