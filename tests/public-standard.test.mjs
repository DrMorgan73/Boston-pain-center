// CURA6 website standard guard (DrMorgan, Dec 13 2026).
import { test } from "node:test";
import assert from "node:assert";
import { readFileSync, existsSync, readdirSync } from "node:fs";
import { join } from "node:path";
const ROOT = new URL("../", import.meta.url).pathname;
const pages = readdirSync(ROOT).filter((f) => f.endsWith(".html"));
const read = (p) => readFileSync(join(ROOT, p), "utf8");

test("no dead placeholder links on public + admin pages", () => {
  for (const p of [...pages, "admin/login.html", "admin/index.html"]) {
    assert.ok(!read(p).includes('href="#"'), `${p} href="#"`);
    assert.ok(!read(p).includes("javascript:void"), `${p} javascript:void`);
  }
});
test("public pages are short sections (h2 <= 5, homepage cards are h3)", () => {
  for (const p of pages) {
    const h2 = read(p).match(/<h2[\s>]/g)?.length ?? 0;
    assert.ok(h2 <= 5, `${p} has ${h2} h2`);
  }
  assert.ok((read("medical-city.html").match(/<h2[\s>]/g)?.length ?? 0) <= 3);
  assert.ok(existsSync(join(ROOT, "medical-city-mission.html")));
});
test("internal .html links resolve", () => {
  for (const p of pages) {
    for (const m of read(p).matchAll(/href="([a-z0-9-]+\.html)(#[^"]*)?"/g)) {
      assert.ok(existsSync(join(ROOT, m[1])), `${p} -> ${m[1]}`);
    }
  }
});
test("credentials standard: eye + forgot + passkey", () => {
  const login = read("admin/login.html");
  assert.match(login, /data-eye-for="password"/);
  assert.match(login, /Forgot password\?/);
  assert.match(login, /passkeyBtn/);
  assert.ok(existsSync(join(ROOT, "api/bpc-passkey.js")));
  assert.match(read("patient-portal.html"), /data-eye-for="demoPassword"/);
  assert.match(read("patient-portal.html"), /Forgot password\?|¿Olvidó su contraseña\?/);
});
